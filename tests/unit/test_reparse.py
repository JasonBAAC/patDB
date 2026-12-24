"""저장된 원본에서 KR 문헌 다시 파싱 (API 호출 없음), CLI reparse·load."""
import json
from pathlib import Path

import pytest

import patent_collector.kr_pipeline as kr
from patent_collector.canonical import CanonicalStore
from patent_collector.cli import main
from patent_collector.parser import parse_kipris
from patent_collector.reparse import reparse_kr
from patent_collector.storage import Store
from test_kr_pipeline import FILE_URL, api, info, page

GRANT = Path('tests/fixtures/kr_register_patent_1020140083007.xml').read_bytes()
OPEN = Path('tests/fixtures/kr_open_patent_1020140083007.xml').read_bytes()
KEY = 'KR1020140083007'


def collect_with_old_parser(tmp_path, monkeypatch):
    """Simulate documents stored by an older parser that lacked body_tag."""
    def old(raw):
        r = parse_kipris(raw); r.pop('body_tag'); r.pop('other_elements'); return r
    monkeypatch.setattr(kr, 'parse_kipris', old)
    a, _ = api(tmp_path, [page(['1020140083007'], 1), info(FILE_URL, FILE_URL), GRANT, OPEN])
    assert kr.collect_kr(tmp_path, a, '20150903', minimum=0)['succeeded'] == 1
    monkeypatch.undo()


def current(root):
    s = Store(root, 'KR', 2015, minimum=0)
    try:
        rev, payload = s.db.execute('SELECT revision,payload FROM document_revision WHERE is_current=1').fetchone()
        return rev, json.loads(payload)
    finally:
        s.close()


def test_reparse_updates_rows_from_raw_without_api(tmp_path, monkeypatch):
    collect_with_old_parser(tmp_path, monkeypatch)
    rev, p = current(tmp_path)
    assert 'body_tag' not in p and p['document_type'] == 'GRANT'
    raw_before = {f: f.read_bytes() for f in (tmp_path / 'raw').rglob('*.bin')}
    r = reparse_kr(tmp_path, minimum=0)
    assert (r['applications'], r['documents'], r['changed'], r['unchanged'], r['missing_raw'], r['failed']) == (1, 2, 1, 0, 0, 0)
    rev2, p2 = current(tmp_path)
    assert rev2 == rev + 1 and p2['body_tag'] == 'PatentCAFDOC' and p2['document_type'] == 'GRANT'  # grant still preferred
    h = CanonicalStore(tmp_path, 0).history('KR', KEY)
    assert h[-1]['payload'] == p2 and h[-1]['job_id'] == 'reparse'
    assert {f: f.read_bytes() for f in (tmp_path / 'raw').rglob('*.bin')} == raw_before  # raw only read (DEC-004)
    r2 = reparse_kr(tmp_path, minimum=0)
    assert (r2['changed'], r2['unchanged']) == (0, 1) and len(CanonicalStore(tmp_path, 0).history('KR', KEY)) == len(h)


def test_reparse_reports_missing_raw(tmp_path, monkeypatch):
    collect_with_old_parser(tmp_path, monkeypatch)
    victim = next(f for f in (tmp_path / 'raw/KIPRIS/fulltext_file').glob('*.bin') if f.read_bytes() == OPEN)
    victim.rename(victim.with_suffix('.moved'))  # test data only
    r = reparse_kr(tmp_path, minimum=0)
    assert r['missing_raw'] == 1 and r['errors'] == {KEY: 'MISSING_RAW'}


def test_reparse_ignores_loader_only_partitions(tmp_path, monkeypatch):
    from patent_collector.duckdb_loader import load_sqlite
    collect_with_old_parser(tmp_path, monkeypatch)
    load_sqlite(tmp_path, 'KR', minimum=0)  # creates db/sqlite/KR/2016.sqlite (grant year) with application_current only
    import sqlite3
    reparse_kr(tmp_path, minimum=0)
    with sqlite3.connect(tmp_path / 'db/sqlite/KR/2016.sqlite') as db:
        tables = {t for t, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert 'document_revision' not in tables


def test_cli_reparse_and_load(tmp_path, monkeypatch, capsys):
    pytest.importorskip('duckdb')
    collect_with_old_parser(tmp_path, monkeypatch)
    assert main(['reparse', '--workspace', str(tmp_path), '--country', 'KR']) == 0
    assert json.loads(capsys.readouterr().out)['changed'] == 1
    assert main(['load', '--workspace', str(tmp_path), '--country', 'KR']) == 0
    out = json.loads(capsys.readouterr().out)
    assert out['sqlite']['inserted'] == 1 and out['duckdb']['inserted'] == 1 and out['issues'] == []
    assert main(['load', '--workspace', str(tmp_path), '--country', 'KR', '--target', 'sqlite']) == 0
    out = json.loads(capsys.readouterr().out)
    assert out['sqlite']['unchanged'] == 1 and 'duckdb' not in out
    assert main(['reparse', '--workspace', str(tmp_path), '--country', 'US']) == 2  # KR only for now
