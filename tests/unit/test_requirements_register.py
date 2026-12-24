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
    for i, d in DECISIONS.items():
        assert d['status'] == 'CONFIRMED_OWNER_DECISION'
        assert d['evidence']['decided'] == ('2026-12-24' if i <= 'DEC-009' else '2026-12-25')


def test_superseded_entries_point_to_decision():
    sup = {r['id']: r['evidence']['superseded_by'] for r in QS if r['status'] == 'SUPERSEDED_BY_OWNER_DECISION'}
    assert sup == {'Q29': 'DEC-006', 'Q93': 'DEC-002', 'Q123': 'DEC-003', 'Q272': 'DEC-005'}
    for q, dec in sup.items():
        assert q in DECISIONS[dec]['evidence']['supersedes']


def test_conflict_decisions_d3_to_d7():
    assert sorted(DECISIONS) == [f'DEC-{i:03d}' for i in range(1, 13)]
    assert DECISIONS['DEC-003']['evidence']['affirms'] == ['Q15']
    assert DECISIONS['DEC-005']['evidence']['affirms'] == ['Q35', 'Q51']
    assert DECISIONS['DEC-006']['evidence']['affirms'] == ['Q67']
    assert DECISIONS['DEC-007']['evidence']['affirms'] == ['Q9']
    assert 'open_question' not in DECISIONS['DEC-004']['evidence']
    assert 'open_question' not in DECISIONS['DEC-007']['evidence']


def test_amended_entries_point_to_decision():
    amended = {r['id']: r['evidence']['amended_by'] for r in QS if r['evidence'].get('amended_by')}
    assert amended == {'Q41': 'DEC-007', 'Q42': 'DEC-009', 'Q86': 'DEC-004', 'Q135': 'DEC-008'}
    for q, dec in amended.items():
        assert q in DECISIONS[dec]['evidence']['amends']
        assert next(r for r in QS if r['id'] == q)['status'] == 'CONFIRMED_SOURCE'
    for d in DECISIONS.values():
        for q in d['evidence'].get('affirms', []) + d['evidence'].get('review', []):
            assert next(r for r in REGISTER if r['id'] == q)['status'] in ('CONFIRMED_SOURCE', 'CONFIRMED_TEXT'), (d['id'], q)


def test_dec008_application_key_format():
    d = DECISIONS['DEC-008']
    assert d['answer'] == 'US18123456'
    assert d['evidence']['affirms'] == ['Q43'] and d['evidence']['amends'] == ['Q135']
    assert d['evidence']['lines'] == [2705, 7149]


def test_dec009_cpc_cell():
    d = DECISIONS['DEC-009']
    assert d['answer'] == "KIPRIS CPC '|' 단일 셀"
    assert d['evidence']['affirms'] == ['Q55-KR-CPC'] and d['evidence']['amends'] == ['Q42']


def test_dec010_to_012():
    d10, d11, d12 = DECISIONS['DEC-010'], DECISIONS['DEC-011'], DECISIONS['DEC-012']
    assert 'KIPRIS_ACCESS_KEY' in d10['answer_meaning'] and d10['evidence']['amends_lines'] == [416, 6052, 6799]
    assert 'KR_PublicationDate' in d11['answer_meaning']
    assert '100' in d12['answer_meaning'] and all(d['evidence']['decided'] == '2026-12-25' for d in (d10, d11, d12))
