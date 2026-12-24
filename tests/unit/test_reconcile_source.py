import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / '2026_patentDB_PRD.md'
SCRIPT = ROOT / 'scripts' / 'reconcile_source.py'


def _load():
    spec = importlib.util.spec_from_file_location('reconcile_source', SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.skipif(not SOURCE.exists(), reason='approved original not present')
def test_every_question_has_source_evidence():
    rows = _load().reconcile(SOURCE, ROOT / 'requirements.json')
    assert [r['id'] for r in rows] == [f'Q{n}' for n in range(1, 301)]
    assert all(r['answer'] is not None and r['answer_line'] for r in rows)
    assert not [r['id'] for r in rows if r['verdict'] != 'RESOLVED']


@pytest.mark.skipif(not SOURCE.exists(), reason='approved original not present')
def test_known_answers_and_option_meanings():
    rows = {r['id']: r for r in _load().reconcile(SOURCE, ROOT / 'requirements.json')}
    assert (rows['Q1']['answer'], rows['Q1']['selected_option_text']) == ('E', '1,000만 건 이상')
    assert rows['Q3']['selected_option_text'].startswith('출원번호 기준으로 하나의 Row')
    assert rows['Q57']['selected_option_text'] == 'XML에 도면 다운로드 경로가 포함됨'
    assert rows['Q38']['answer'] == '미확정'
    assert rows['Q101']['answer'] == rows['Q101']['recommended'] == 'D'


def test_rejects_unexpected_source(tmp_path):
    bad = tmp_path / 'prd.md'
    bad.write_text('# not the approved original\n', encoding='utf-8')
    with pytest.raises(ValueError):
        _load().reconcile(bad, ROOT / 'requirements.json')


def test_cli_writes_report(tmp_path):
    if not SOURCE.exists():
        pytest.skip('approved original not present')
    out = tmp_path / 'r.json'
    assert _load().main([str(SOURCE), str(ROOT / 'requirements.json'), str(out)]) == 0
    assert len(json.loads(out.read_text(encoding='utf-8'))) == 300
