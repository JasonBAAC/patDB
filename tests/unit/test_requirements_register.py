import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTER = json.loads((ROOT / 'requirements.json').read_text(encoding='utf-8'))
RECON = {r['id']: r for r in json.loads((ROOT / 'reports' / 'source-reconciliation.json').read_text(encoding='utf-8'))}
QS = [r for r in REGISTER if r['id'] in RECON]


def test_all_questions_confirmed_with_evidence():
    assert [r['id'] for r in QS] == [f'Q{n}' for n in range(1, 301)]
    for r in QS:
        assert r['status'] in ('CONFIRMED_SOURCE', 'CONFIRMED_OWNER_DECISION', 'SUPERSEDED_BY_OWNER_DECISION'), r['id']
        assert r['production_blocker'] is False, r['id']
        assert r['evidence']['source'] == '2026_patentDB_PRD.md'
        assert r['answer'] not in (None, '', '권장안 적용'), r['id']


def test_register_matches_reconciliation():
    for r in QS:
        if r['status'] == 'CONFIRMED_OWNER_DECISION':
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


DECISIONS = {r['id']: r for r in REGISTER if r['id'].startswith('DEC-')}


def test_owner_decisions_recorded():
    assert DECISIONS['DEC-001']['answer'] == 'MongoDB 유지'
    assert set(DECISIONS['DEC-001']['evidence']['affirms']) == {'Q15', 'Q52', 'Q54'}
    assert DECISIONS['DEC-002']['evidence']['affirms'] == ['Q3']
    assert DECISIONS['DEC-002']['evidence']['supersedes'] == ['Q93']
    for d in DECISIONS.values():
        assert d['status'] == 'CONFIRMED_OWNER_DECISION'
        assert d['evidence']['decided'] == '2026-12-24'


def test_superseded_entries_point_to_decision():
    sup = [r for r in QS if r['status'] == 'SUPERSEDED_BY_OWNER_DECISION']
    assert [r['id'] for r in sup] == ['Q93']
    assert sup[0]['evidence']['superseded_by'] == 'DEC-002'
