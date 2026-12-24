import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTER = {r['id']: r for r in json.loads((ROOT / 'requirements.json').read_text(encoding='utf-8'))}
DESIGN = sorted(p for p in (ROOT / 'docs').glob('*.md') if re.match(r'(0[02-9]|1\d|20)_', p.name))
TAG = re.compile(r'\[(Q\d+(?:-[A-H])?|DEC-\d{3}|Q55-(?:US-FIX|KR-CPC))')


def test_design_doc_tags_exist_in_register():
    for p in DESIGN:
        for tag in TAG.findall(p.read_text(encoding='utf-8')):
            base = re.sub(r'-[A-H]$', '', tag) if tag.startswith('Q') and not tag.startswith('Q55-') else tag
            assert base in REGISTER, (p.name, tag)


def test_tagged_option_letters_match_register():
    for p in DESIGN:
        for q, letter in re.findall(r'\[Q(\d+)-([A-H])\]', p.read_text(encoding='utf-8')):
            assert REGISTER[f'Q{q}']['answer'] == letter, (p.name, q, letter)


def test_traceability_has_no_unlinked_active_requirement():
    text = (ROOT / 'docs' / '19_TRACEABILITY_MATRIX.md').read_text(encoding='utf-8')
    rows = {m.group(1): m.group(3) for m in re.finditer(r'^\| (\S+) \| (\S+) \| (.+) \|$', text, re.M)}
    for rid, r in REGISTER.items():
        assert rid in rows, rid
        if r['status'] != 'SUPERSEDED_BY_OWNER_DECISION':
            assert rows[rid] != '미연결', rid
