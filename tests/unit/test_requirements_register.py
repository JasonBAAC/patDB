import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTER = json.loads((ROOT / 'requirements.json').read_text(encoding='utf-8'))
RECON = {r['id']: r for r in json.loads((ROOT / 'reports' / 'source-reconciliation.json').read_text(encoding='utf-8'))}
QS = [r for r in REGISTER if r['id'] in RECON]


def test_all_questions_confirmed_with_evidence():
    assert [r['id'] for r in QS] == [f'Q{n}' for n in range(1, 301)]
    for r in QS:
        assert r['status'] in ('CONFIRMED_SOURCE', 'CONFIRMED_OWNER_DECISION'), r['id']
        assert r['production_blocker'] is False, r['id']
        assert r['evidence']['source'] == '2026_patentDB_PRD.md'
        assert r['answer'] not in (None, '', '권장안 적용'), r['id']


def test_register_matches_reconciliation():
    for r in QS:
        if r['status'] != 'CONFIRMED_SOURCE':
            continue
        rec = RECON[r['id']]
        assert r['evidence']['kind'] == rec['answer_source']
        assert r['evidence']['line'] == rec['answer_line']
        assert r['answer_meaning'] == rec['selected_option_text']
        if rec['selected_option_text']:
            assert r['answer'] == rec['answer'][0]
        else:
            assert r['answer'] == rec['answer']


def test_q38_owner_decision():
    q38 = next(r for r in REGISTER if r['id'] == 'Q38')
    assert (q38['answer'], q38['answer_meaning'], q38['status']) == ('A', 'PatentDB 전용 ID', 'CONFIRMED_OWNER_DECISION')
    assert q38['evidence']['decided'] == '2026-12-24'
    assert q38['evidence']['question_line'] == RECON['Q38']['question_line']


def test_non_question_entries_preserved():
    extra = {r['id']: r for r in REGISTER if r['id'] not in RECON}
    assert extra['Q55-US-FIX']['answer'] == 'applicationMetaData.earliestPublicationDate'
    assert extra['Q55-KR-CPC']['answer'] == 'patentCpcInfo'
