"""출원번호 기준 저장 단위 (Q3-C, DEC-002, DEC-008: 키 형식 US18123456, 원문 5.3·7.2·PART 5)."""
import json
import sqlite3

import pytest

from patent_collector.core import normalize_application_number
from patent_collector.parser import parse_uspto
from patent_collector.storage import Store, application_key

APP = b'<application-reference appl-type="utility"><document-id><country>US</country><doc-number>18/123,456</doc-number><date>20240101</date></document-id></application-reference>'


def doc(root_tag, number, kind, extra=b''):
    bib = b'us-bibliographic-data-grant' if root_tag == b'us-patent-grant' else b'us-bibliographic-data-application'
    return (b'<' + root_tag + b'><' + bib + b'><publication-reference><document-id><country>US</country><doc-number>' + number +
            b'</doc-number><kind>' + kind + b'</kind><date>20260707</date></document-id></publication-reference>' + APP +
            b'<invention-title>T' + extra + b'</invention-title></' + bib + b'></' + root_tag + b'>')


GRANT = doc(b'us-patent-grant', b'12345678', b'B2')
PUB = doc(b'us-patent-application', b'20240123456', b'A1')


@pytest.mark.parametrize('country,raw,expected', [
    ('US', '18/123,456', 'US18123456'), ('US', 'US 18/123,456', 'US18123456'), ('US', '18123456', 'US18123456'),
    ('KR', '10-2005-0050026', 'KR1020050050026'), ('KR', 'KR 10-2024-0012345', 'KR1020240012345'),
    ('KR', '1020060118886', 'KR1020060118886')])
def test_normalize_application_number_examples(country, raw, expected):
    assert normalize_application_number(country, raw) == expected


@pytest.mark.parametrize('country,raw', [('US', ''), ('US', None), ('US', '18/12A'), ('US', 'KR 18123456'),
                                         ('us', '18123456'), ('US', '18 123 456 B2'), ('US', '../1')])
def test_normalize_application_number_rejects_unknown_forms(country, raw):
    with pytest.raises(ValueError):
        normalize_application_number(country, raw)


def test_parser_reports_document_type():
    assert parse_uspto(GRANT)['document_type'] == 'GRANT'
    assert parse_uspto(PUB)['document_type'] == 'PUBLICATION'
    assert application_key(parse_uspto(GRANT)) == 'US18123456'


def test_record_without_application_number_rejected():
    rec = parse_uspto(GRANT.replace(APP, b''))
    with pytest.raises(ValueError):
        application_key(rec)


def _rows(store):
    return store.db.execute('SELECT document_key,revision,is_current,raw_sha256 FROM document_revision ORDER BY revision').fetchall()


@pytest.mark.parametrize('order', [(PUB, GRANT), (GRANT, PUB)])
def test_one_row_per_application_grant_preferred(tmp_path, order):
    store = Store(tmp_path, 'US', 2026, minimum=0)
    try:
        for raw in order:
            store.put(parse_uspto(raw), raw)
        current = store.db.execute('SELECT document_key,payload FROM document_revision WHERE is_current=1').fetchall()
        assert len(current) == 1 and current[0][0] == 'US18123456'
        assert json.loads(current[0][1])['document_type'] == 'GRANT'
        docs = store.db.execute('SELECT application_key,document_type,document_number,kind_code,selected FROM application_document ORDER BY document_type').fetchall()
        assert docs == [('US18123456', 'GRANT', '12345678', 'B2', 1), ('US18123456', 'PUBLICATION', '20240123456', 'A1', 0)]
        assert len({r[0] for r in _rows(store)}) == 1
    finally:
        store.close()


def test_repeated_put_is_idempotent(tmp_path):
    store = Store(tmp_path, 'US', 2026, minimum=0)
    try:
        first = store.put(parse_uspto(GRANT), GRANT)
        assert store.put(parse_uspto(GRANT), GRANT) == first
        assert store.put(parse_uspto(PUB), PUB) == first
        assert len(_rows(store)) == 1
    finally:
        store.close()


def test_changed_grant_creates_new_revision(tmp_path):
    store = Store(tmp_path, 'US', 2026, minimum=0)
    try:
        changed = doc(b'us-patent-grant', b'12345678', b'B2', b'x')
        assert store.put(parse_uspto(GRANT), GRANT) == 1
        assert store.put(parse_uspto(changed), changed) == 2
        assert [r[2] for r in _rows(store)] == [0, 1]
    finally:
        store.close()


def test_legacy_document_keyed_partition_refused_and_untouched(tmp_path):
    path = tmp_path / 'db/sqlite/US/2026.sqlite'
    path.parent.mkdir(parents=True)
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE document_revision(document_key VARCHAR NOT NULL, revision INTEGER NOT NULL, raw_sha256 VARCHAR NOT NULL, payload VARCHAR NOT NULL, is_current BOOLEAN NOT NULL, PRIMARY KEY(document_key,revision))')
    db.execute('INSERT INTO document_revision VALUES (?,?,?,?,?)', ('["US","1","B2"]', 1, 'a' * 64, '{}', True))
    db.commit(); db.close()
    before = path.read_bytes()
    with pytest.raises(ValueError, match='Legacy'):
        Store(tmp_path, 'US', 2026, minimum=0)
    assert path.read_bytes() == before


def test_empty_partition_is_stamped_with_key_scheme(tmp_path):
    Store(tmp_path, 'US', 2026, minimum=0).close()
    db = sqlite3.connect(tmp_path / 'db/sqlite/US/2026.sqlite')
    assert db.execute("SELECT value FROM store_meta WHERE key='key_scheme'").fetchone() == ('APPLICATION_NUMBER',)
    db.close()
    Store(tmp_path, 'US', 2026, minimum=0).close()


def test_cpc_dataset_kept_separate_from_document_row(tmp_path):
    store = Store(tmp_path, 'KR', 2006, minimum=0)
    try:
        raw = b'<response/>'
        from patent_collector.core import sha256_bytes
        rec = {'identifier': {'country': 'KR', 'number': '1020060118886', 'kind_code': 'CPC'}, 'source_provider': 'KIPRIS',
               'raw_sha256': sha256_bytes(raw), 'dataset': 'application_cpc', 'classifications': []}
        assert store.put(rec, raw) == 1
        assert store.put(rec, raw) == 1
        assert store.db.execute('SELECT COUNT(*) FROM document_revision').fetchone() == (0,)
        assert store.db.execute('SELECT application_key,dataset,revision FROM application_dataset').fetchall() == [('KR1020060118886', 'application_cpc', 1)]
    finally:
        store.close()
