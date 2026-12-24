"""Reconcile requirements.json (Q1-Q300) against the approved original 2026_patentDB_PRD.md.

Verbatim extraction only: no answer or option meaning is inferred. Line positions are
bound to the approved original by SHA-256; a different file is rejected.
Usage: python scripts/reconcile_source.py SOURCE REGISTER OUT_JSON
"""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

APPROVED_SHA256 = '954302720264d77f15119ed0f9eb71b1537677d74c70faaf41a3b09da1a1b2a3'
USER_REPLY_BLOCKS = [(2278, 2312), (4356, 4380)]  # Round 1 and Round 2 user replies
V04_CONFIRMED_TABLE = (6657, 6700)  # PRD v0.4 PART 1 table: Q36-Q55 confirmed values
CITED_TEXT = {56: 9067, 66: 9425, 67: 10959, 71: 13004}  # free-text answers cited later

HEAD = re.compile(r'^#+ *Q(\d+)\.\s*(.*?)\s*$')
ROW = re.compile(r'^\|\s*([A-H])\s*\|\s*(.*?)\s*\|?\s*$')
REC = re.compile(r'\*\*권장\s*[:：]\s*([A-H])\*\*')
ANS = re.compile(r'^Q(\d+)\.\s*[^:]+:\s*(.+)$')
TABLE = re.compile(r'^\|\s*Q(\d+)\s*\|\s*[^|]+\|\s*([^|]+?)\s*\|$')
CITE = re.compile(r'Q(5[6-9]|6\d|7[0-2])-([A-F])\b')
FORM = re.compile(r'^Q(\d+)\.\s*[^:]+:\s*([A-H])\s*$')


def _questions(lines):
    heads = [(i, int(m.group(1)), m.group(2).rstrip(' ★')) for i, l in enumerate(lines) if (m := HEAD.match(l))]
    heads.append((len(lines), None, None))
    out = {}
    for (i, n, title), (j, _, _) in zip(heads, heads[1:]):
        end = next((k for k in range(i + 1, j) if lines[k].startswith(('# ', '---'))), j)
        opts, rec = {}, None
        for k in range(i + 1, end):
            if (m := ROW.match(lines[k])):
                opts.setdefault(m.group(1), m.group(2).strip(' |'))
            if (m := REC.search(lines[k])):
                rec = m.group(1)
        out[n] = dict(line=i + 1, title=title, options=opts, recommended=rec)
    return out


def _answers(lines):
    ans = {}
    for a, b in USER_REPLY_BLOCKS:
        for k in range(a - 1, b):
            if (m := ANS.match(lines[k])):
                ans[int(m.group(1))] = (m.group(2).strip(), 'USER_REPLY', k + 1)
    a, b = V04_CONFIRMED_TABLE
    for k in range(a, b):
        if (m := TABLE.match(lines[k])) and 36 <= int(m.group(1)) <= 55:
            ans.setdefault(int(m.group(1)), (m.group(2), 'CONFIRMED_TABLE_v0.4', k + 1))
    for k, l in enumerate(lines):
        for m in CITE.finditer(l):
            ans.setdefault(int(m.group(1)), (m.group(2), 'CITED_LETTER', k + 1))
    for k, l in enumerate(lines):
        if (m := FORM.match(l)) and int(m.group(1)) >= 73:
            ans.setdefault(int(m.group(1)), (m.group(2), 'RECOMMENDED_FORM_ACCEPTED', k + 1))
    for n, line in CITED_TEXT.items():
        ans.setdefault(n, (lines[line - 1].strip()[:160], 'CITED_TEXT', line))
    return ans


def reconcile(source, register):
    data = Path(source).read_bytes()
    if hashlib.sha256(data).hexdigest() != APPROVED_SHA256:
        raise ValueError('source is not the approved original')
    lines = data.decode('utf-8').splitlines()
    reg = {r['id']: r for r in json.loads(Path(register).read_text(encoding='utf-8'))}
    qs, ans = _questions(lines), _answers(lines)
    rows = []
    for n in range(1, 301):
        info, a, r = qs.get(n, {}), ans.get(n), reg.get(f'Q{n}', {})
        letter = a[0][0] if a and re.fullmatch(r'[A-H]', a[0][:1]) and (len(a[0]) == 1 or a[0][1] == ' ') else None
        meaning = info.get('options', {}).get(letter) if letter else None
        if a is None:
            verdict = 'ANSWER_NOT_FOUND'
        elif letter and meaning is None:
            verdict = 'OPTION_TEXT_NOT_FOUND'
        elif r.get('answer') not in (None, '권장안 적용') and letter and r['answer'] != letter:
            verdict = 'REGISTER_MISMATCH'
        elif n >= 73 and info.get('recommended') and letter != info['recommended']:
            verdict = 'RECOMMENDATION_MISMATCH'
        else:
            verdict = 'RESOLVED'
        rows.append(dict(id=f'Q{n}', title=info.get('title'), question_line=info.get('line'),
                         answer=a[0] if a else None, answer_source=a[1] if a else None,
                         answer_line=a[2] if a else None, selected_option_text=meaning,
                         recommended=info.get('recommended'), register_answer=r.get('answer'),
                         register_status=r.get('status'), verdict=verdict))
    return rows


def main(argv=None):
    source, register, out = (argv if argv is not None else sys.argv[1:])
    rows = reconcile(source, register)
    Path(out).write_text(json.dumps(rows, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'verdict': Counter(r['verdict'] for r in rows),
                      'answer_source': Counter(r['answer_source'] for r in rows)}, ensure_ascii=False))
    return 0 if all(r['verdict'] == 'RESOLVED' for r in rows) else 1


if __name__ == '__main__':
    sys.exit(main())
