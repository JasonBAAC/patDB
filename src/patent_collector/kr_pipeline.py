"""KR document collection through KIPRIS Plus (original PART 4, PART 9, 5.2 Fulltext Resolver).

Flow: openDateSearchInfo (discovery, K-DISC-001~008) -> patent applications only (original 4.3: prefix 10
collected, 20 utility excluded, others not collected) -> patentFullTextFileInfo -> every filePathInfo
downloaded as raw bytes (fileToss.jsp) -> parse_kipris -> SQLite collection store (grant preferred,
Q4-D) -> canonical (DEC-003). Document type is taken from the XML itself, never from response order
(original 9.4). An application with no parseable full text goes to the deferred state (original 5.2).

Confirmed: endpoints and parameters (original 3.2, 4.1, 9.1~9.3), KIPRIS limit of 50 requests/second
per ID (original 4362 block), keys and `arg` never logged (original 3.x).
Observed on the live API (2026-12-24, openDate 20150903): docsStart is a 1-based record position, pages hold
30 records, SearchStartNumber echoes docsStart-1 (1 for docsStart=1); next docsStart = docsStart + returned.
PROPOSED: default 10 requests/second;
task table kr_task in collection.sqlite; job id collect-kr:<openDate>; partition year = openDate year.
"""
import re
import time
import xml.etree.ElementTree as ET
from urllib.parse import parse_qsl, urlsplit

from .api import Request
from .canonical import publish_current
from .core import CoreError, ErrorCode
from .fencing import commit
from .locking import writer
from .parser import _kr_decode, parse_kipris
from .storage import Store, application_key
from . import journal

HOST = 'plus.kipris.or.kr'
OPEN_DATE_PATH = '/openapi/rest/patUtiModInfoSearchSevice/openDateSearchInfo'
FULLTEXT_INFO_PATH = '/openapi/rest/patUtiModInfoSearchSevice/patentFullTextFileInfo'
FILE_PATH = '/openapi/fileToss.jsp'
KIPRIS_BASE = f'http://{HOST}'  # original 4362/6819; HTTPS support unconfirmed -> HTTP exception (Q225-D)
DATE = re.compile(r'\d{8}')
NUMBER = re.compile(r'\d{13}')


def application_type(number):
    return {'10': 'PATENT', '20': 'UTILITY'}.get(number[:2], 'OTHER')


def _xml(raw):
    text = _kr_decode(raw)
    if '<!DOCTYPE' in text.upper() or '<!ENTITY' in text.upper(): raise CoreError(ErrorCode.VALIDATION)
    try: root = ET.fromstring(text)
    except ET.ParseError: raise CoreError(ErrorCode.VALIDATION) from None
    if root.tag != 'response': raise CoreError(ErrorCode.VALIDATION)
    if (root.findtext('header/resultCode') or '').strip() not in ('', '00', '0'): raise CoreError(ErrorCode.API)
    items = root.find('body/items')
    if items is None: raise CoreError(ErrorCode.VALIDATION)
    return items


def _int(text):
    if text is None or not text.strip().isdigit(): raise CoreError(ErrorCode.VALIDATION)
    return int(text.strip())


def parse_discovery(raw):
    items = _xml(raw)
    out = []
    for n in items.findall('PatentUtilityInfo'):
        number = (n.findtext('ApplicationNumber') or '').strip()
        if not NUMBER.fullmatch(number): raise CoreError(ErrorCode.VALIDATION)
        out.append({'application_number': number, 'opening_number': (n.findtext('OpeningNumber') or '').strip() or None,
                    'serial_number': (n.findtext('SerialNumber') or '').strip() or None})
    return {'total': _int(items.findtext('TotalSearchCount')), 'start': _int(items.findtext('SearchStartNumber')), 'items': out}


def parse_fulltext_info(raw):
    out = []
    items = _xml(raw)  # live element is fullTextFileInfo (observed 2026-12-24); original 9.3 sample: filePathInfo
    for n in [c for c in items if c.tag in ('fullTextFileInfo', 'filePathInfo')]:
        path = (n.findtext('path') or '').strip()
        if not path: raise CoreError(ErrorCode.VALIDATION)
        out.append({'doc_name': (n.findtext('docName') or '').strip() or None, 'path': path})
    return out


class KiprisLive:
    """KIPRIS Plus calls with a request-rate ceiling below the 50 requests/second limit."""
    def __init__(self, client, key, *, per_second=10, sleep=time.sleep, clock=time.monotonic):
        if not key: raise CoreError(ErrorCode.AUTH)
        if not 0 < per_second < 50: raise ValueError('Invalid rate')
        self.client, self.key, self.interval, self.sleep, self.clock, self.last = client, key, 1 / per_second, sleep, clock, None

    def _send(self, operation, path, params):
        if self.last is not None:
            wait = self.interval - (self.clock() - self.last)
            if wait > 0: self.sleep(wait)
        try: return self.client.send(Request('KIPRIS', operation, 'GET', path, params))
        finally: self.last = self.clock()

    def open_date(self, open_date, docs_start):
        return parse_discovery(self._send('open_date', OPEN_DATE_PATH, {'openDate': open_date, 'docsStart': str(docs_start), 'accessKey': self.key}))

    def fulltext_info(self, number):
        return parse_fulltext_info(self._send('fulltext_info', FULLTEXT_INFO_PATH, {'applicationNumber': number, 'accessKey': self.key}))

    def download(self, url):
        u = urlsplit(url)  # Q226-D: only the registered host, default port and download path
        if u.scheme not in ('http', 'https') or u.hostname != HOST or u.port is not None or u.path != FILE_PATH or u.username or u.fragment:
            raise CoreError(ErrorCode.INPUT)
        params = dict(parse_qsl(u.query, keep_blank_values=True))
        if set(params) != {'arg'} or not params['arg']: raise CoreError(ErrorCode.INPUT)
        return self._send('fulltext_file', FILE_PATH, params)


def expected_search_start(docs_start):
    return max(1, docs_start - 1)  # observed echo rule, see module docstring


def discover(api, open_date):
    """K-DISC-001~008: start at 1, next start = start + returned, refuse repeated/empty pages and total changes."""
    start, total, returned, seen, order = 1, None, 0, set(), []
    while total is None or returned < total:
        page = api.open_date(open_date, start)
        if page['start'] != expected_search_start(start): raise CoreError(ErrorCode.VALIDATION)
        if total is not None and page['total'] != total: raise CoreError(ErrorCode.VALIDATION)  # K-DISC-007
        total = page['total']
        if total == 0: break
        if not page['items']: raise CoreError(ErrorCode.VALIDATION)  # K-DISC-008
        numbers = [i['application_number'] for i in page['items']]
        if order and set(numbers) <= seen and start > 1: raise CoreError(ErrorCode.VALIDATION)  # K-DISC-003
        returned += len(numbers); start += len(numbers)
        for n in numbers:
            if n not in seen: seen.add(n); order.append(n)
    if returned > total: raise CoreError(ErrorCode.VALIDATION)
    types = {n: application_type(n) for n in order}
    return {'open_date': open_date, 'total': total, 'returned': returned, 'unique': len(order),
            'patents': [n for n in order if types[n] == 'PATENT'],
            'excluded': {'UTILITY': sum(t == 'UTILITY' for t in types.values()), 'OTHER': sum(t == 'OTHER' for t in types.values())}}


def _fetch_documents(api, number):
    docs, unparsed = [], 0
    for entry in api.fulltext_info(number):
        raw = api.download(entry['path'])
        try: record = parse_kipris(raw)
        except CoreError as exc:
            if exc.code != ErrorCode.VALIDATION: raise
            unparsed += 1; continue  # raw already preserved by the client manifest (DEC-004)
        if application_key(record) != f'KR{number}': raise CoreError(ErrorCode.VALIDATION)
        docs.append((record, raw))
    return docs, unparsed


@writer
def collect_kr(root, api, open_date, minimum=10_000_000_000, *, limit=None, repeat=False, on_batch=None):
    """Applications are processed in batches of at most `limit` (owner decision DEC-012: at most 100).
    Without repeat only the first batch runs; with repeat the batches continue until every pending
    application of the discovery has been attempted once in this run."""
    if not isinstance(open_date, str) or not DATE.fullmatch(open_date): raise CoreError(ErrorCode.INPUT)
    if limit is not None and limit < 1: raise CoreError(ErrorCode.INPUT)
    if repeat and limit is None: raise CoreError(ErrorCode.INPUT)
    year, job = int(open_date[:4]), f'collect-kr:{open_date}'
    db = journal.connect(root)
    try:
        db.execute('CREATE TABLE IF NOT EXISTS kr_task(application_number TEXT PRIMARY KEY, open_date TEXT NOT NULL, status TEXT NOT NULL, error TEXT)'); commit(db)
        found = discover(api, open_date)
        report = dict(found, patents=len(found['patents']), succeeded=0, partial=0, skipped=0, deferred=0, failed=0, remaining=0,
                      errors={}, batches=[], production_enabled=False)
        pending = []
        for number in found['patents']:
            row = db.execute('SELECT status FROM kr_task WHERE application_number=?', (number,)).fetchone()
            if row and row[0] == 'SUCCEEDED': report['skipped'] += 1
            else: pending.append(number)
        size = limit or len(pending) or 1
        batches = [pending[k:k + size] for k in range(0, len(pending), size)]
        if not repeat and batches:
            report['remaining'] = len(pending) - len(batches[0]); batches = batches[:1]
        for index, batch in enumerate(batches, 1):
            counts = dict(batch=index, size=len(batch), succeeded=0, partial=0, deferred=0, failed=0)
            for number in batch:
                status, error = _collect_one(root, api, db, number, open_date, year, job, minimum)
                key = {'SUCCEEDED': 'succeeded', 'PARTIAL': 'partial', 'DEFERRED': 'deferred', 'FAILED': 'failed'}[status]
                report[key] += 1; counts[key] += 1
                if status == 'FAILED': report['errors'][number] = error
            report['batches'].append(counts)
            if on_batch: on_batch(counts)
        return report
    finally: db.close()


def _collect_one(root, api, db, number, open_date, year, job, minimum):
    db.execute('INSERT OR REPLACE INTO kr_task VALUES (?,?,?,NULL)', (number, open_date, 'RUNNING')); commit(db)
    try:
        docs, unparsed = _fetch_documents(api, number)
        if docs:
            store = Store(root, 'KR', year, minimum=minimum)
            try:
                for record, raw in docs: store.put(record, raw)
                publish_current(root, store, f'KR{number}', job, minimum)
            finally: store.close()
        if docs and not unparsed: status, error = 'SUCCEEDED', None
        elif docs: status, error = 'PARTIAL', 'UNPARSEABLE_FULLTEXT'  # stored what parsed; retried next run
        else: status, error = 'DEFERRED', 'NO_PARSEABLE_FULLTEXT' if unparsed else 'NO_FULLTEXT'
    except (CoreError, ValueError, OSError) as exc:
        status, error = 'FAILED', exc.code.name if isinstance(exc, CoreError) else type(exc).__name__
    db.execute('UPDATE kr_task SET status=?,error=? WHERE application_number=?', (status, error, number)); commit(db)
    return status, error
