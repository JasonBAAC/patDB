"""KIPRIS 공개특허 전문 XML 파서. 경로 Mapping: 원문 9100~9120, 규칙 KR-XML-001~014 (원문 9180~9200).
Fixture는 실제 샘플 구조를 따르되 텍스트는 합성(EUC-KR)."""
from pathlib import Path

import pytest

from patent_collector.core import CoreError, ErrorCode, sha256_bytes
from patent_collector.parser import parse_kipris
from patent_collector.storage import Store, application_key

RAW = Path('tests/fixtures/kr_open_patent_synthetic.xml').read_bytes()


@pytest.fixture(scope='module')
def rec():
    return parse_kipris(RAW)


def test_identifiers_dates_and_document_type(rec):
    assert rec['identifier'] == {'country': 'KR', 'number': '1020150101093', 'kind_code': 'A'}
    assert rec['source_provider'] == 'KIPRIS' and rec['document_type'] == 'PUBLICATION'  # KR-XML-013
    assert rec['publication_date'] == '2015-09-03'
    assert rec['application_reference'] == {'country': 'KR', 'doc-number': '10-2014-0022331', 'date': '2014-02-26'}
    assert application_key(rec) == 'KR1020140022331'


def test_title_claims_and_line_breaks(rec):
    assert rec['title'] == '가상 분사 장치{SYNTHETIC SPRAY DEVICE}'  # KR-XML-007 원문 보존
    assert [c['number'] for c in rec['claims']] == ['1', '2']  # KR-XML-006, comment-only claim ignored (KR-XML-003)
    assert rec['claims'][0]['text'] == '본체(1);\n노즐(2)을 포함하는 분사 장치.'  # KR-XML-004
    assert rec['claims'][1]['text'] == '삭제'  # Q60-A: 삭제 청구항 포함


def test_sections_keep_paragraph_numbers(rec):
    assert [s['tag'] for s in rec['sections']] == [
        'invention-title', 'technical-field', 'background-art', 'citation-list', 'summary-of-invention',
        'description-of-drawings', 'description-of-embodiments', 'reference-signs-list']
    summary = next(s for s in rec['sections'] if s['tag'] == 'summary-of-invention')
    assert 'num="0006"' in summary['xml'] and '<tech-solution>' in summary['xml']  # KR-XML-005, KR-XML-009


def test_abstract_excludes_representative_figure(rec):
    assert rec['abstract'] == '요약 문단.\n둘째 줄'  # KR-XML-008
    assert 'img' not in rec['abstract_xml']
    assets = [(a['section'], a['attributes']['file']) for a in rec['assets']]
    assert assets == [('abstract-figure', 'P1020140022331.tif'), ('drawings', 'pat00001.tif'), ('drawings', 'pat00002.tif')]


def test_patent_citations_extracted(rec):
    cites = [r for r in rec['references'] if r['tag'] == 'patcit']  # KR-XML-010
    assert [(c['attributes']['num'], c['text']) for c in cites] == [
        ('0001', '(특허문헌 1) 가상 인용 제10-0000000-0000호'), ('0002', '(특허문헌 2) 가상 인용 둘')]


def test_ipc_kept_as_ipc_not_cpc(rec):
    assert [(c['tag'], c['role']) for c in rec['classifications']] == [
        ('KR_MainClassification', None), ('KR_SubClassification', None)]  # KR-XML-014


def test_encoding_must_match_declaration():
    lossy = RAW.decode('euc-kr').replace('가상', '��').encode('utf-8')
    with pytest.raises(CoreError) as e:
        parse_kipris(lossy)  # KR-XML-001: 이미 손상된 텍스트 거부
    assert e.value.code == ErrorCode.VALIDATION
    with pytest.raises(CoreError):
        parse_kipris(RAW.decode('euc-kr').encode('utf-8'))  # 선언(EUC-KR)과 실제 바이트 불일치


@pytest.mark.parametrize('bad', [
    b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY e "x">]><KR_OpenPatent/>',
    b'<?xml version="1.0"?><us-patent-grant/>',
    b'<?xml version="1.0"?><KR_CorrectionPatent><KR_Bibliographic/><PatentCAFDOC/></KR_CorrectionPatent>',
    b'<?xml version="1.0"?><KR_OpenPatent><KR_Bibliographic/></KR_OpenPatent>'])
def test_rejects_unsafe_or_unknown_documents(bad):
    with pytest.raises(CoreError):
        parse_kipris(bad)


def test_invalid_date_rejected():
    with pytest.raises(CoreError):
        parse_kipris(RAW.replace('2015년09월03일'.encode('euc-kr'), '2015년13월03일'.encode('euc-kr')))


def test_store_accepts_kipris_record(tmp_path, rec):
    store = Store(tmp_path, 'KR', 2015, minimum=0)
    try:
        assert store.put(rec, RAW) == 1
        assert store.db.execute('SELECT document_key FROM document_revision').fetchone() == ('KR1020140022331',)
    finally:
        store.close()


REAL = Path('tests/fixtures/kr_open_patent_1020140022331.xml')


def test_real_kipris_sample_matches_original_facts():
    """원문 9075~9095 표의 값 (실제 KIPRIS 응답 Byte, sha256 고정)."""
    raw = REAL.read_bytes()
    assert sha256_bytes(raw) == '6d390d8bf0f90594e56e95716bde4ac59280db4b4a7cfa1b8dd544763e49b574'
    r = parse_kipris(raw)
    assert application_key(r) == 'KR1020140022331'
    assert (r['publication_date'], r['application_reference']['date']) == ('2015-09-03', '2014-02-26')
    assert [c['number'] for c in r['claims']] == ['1', '2'] and r['claim_count'] == '2'
    drawings = [a['attributes'] for a in r['assets'] if a['section'] == 'drawings']
    assert [d['file'] for d in drawings] == [f'pat0000{i}.tif' for i in range(1, 8)]
    assert [a['attributes']['id'] for a in r['assets'] if a['section'] == 'abstract-figure'] == ['i0008']
    nums = [n for s in r['sections'] for n in __import__('re').findall(r'<p num="(\d{4})"', s['xml'])]
    assert nums == [f'{i:04d}' for i in range(1, 49)]
    assert 'num="0001a"' in r['abstract_xml'] and '�' not in r['abstract']


GRANT = Path('tests/fixtures/kr_register_patent_1020140083007.xml').read_bytes()  # 실제 응답 Byte (2026-12-24)
OPEN = Path('tests/fixtures/kr_open_patent_1020140083007.xml').read_bytes()


def test_real_grant_document():
    r = parse_kipris(GRANT)
    assert r['document_type'] == 'GRANT'  # KR_RegisterPatent
    assert r['identifier'] == {'country': 'KR', 'number': '101683217', 'kind_code': 'B1'}
    assert application_key(r) == 'KR1020140083007'
    assert r['publication_date'] == '2016-12-07'  # 등록공보 발행일 (KR_PublicationDate)
    assert r['kr_numbers'] == {'open_number': '10-2015-0101351', 'open_date': '2015-09-03', 'publication_number': '10-2015-0101351',
                               'publication_date': '2016-12-07', 'register_number': '10-1683217', 'register_date': '2016-11-30'}
    assert [p['tag'] for p in r['parties']] == ['KR_RightHolder', 'KR_Inventor', 'KR_Agent']
    assert r['claims'] and r['sections']


def test_real_publication_of_same_application():
    r = parse_kipris(OPEN)
    assert (r['document_type'], r['identifier']['number'], r['identifier']['kind_code']) == ('PUBLICATION', '1020150101351', 'A')
    assert r['kr_numbers']['register_number'] is None and r['kr_numbers']['open_number'] == '10-2015-0101351'


def test_grant_preferred_over_publication_in_store(tmp_path):
    store = Store(tmp_path, 'KR', 2015, minimum=0)
    try:
        store.put(parse_kipris(OPEN), OPEN)
        store.put(parse_kipris(GRANT), GRANT)
        payload = store.db.execute('SELECT payload FROM document_revision WHERE is_current=1').fetchone()[0]
        assert __import__('json').loads(payload)['document_type'] == 'GRANT'
        assert store.put(parse_kipris(OPEN), OPEN) == 2  # later publication does not replace the grant (Q4-D)
    finally:
        store.close()


PCT = Path('tests/fixtures/kr_open_patent_pct_1020157018726.xml').read_bytes()  # 실제 응답 Byte (2026-12-25)


def test_real_pct_publication():
    """PCT 국내단계 문헌은 본문이 PCTPatentCAFDOC (실측 2026-12-25: 46건)."""
    r = parse_kipris(PCT)
    assert application_key(r) == 'KR1020157018726'
    assert (r['document_type'], r['identifier']['number'], r['identifier']['kind_code']) == ('PUBLICATION', '1020150101456', 'A')
    assert r['body_tag'] == 'PCTPatentCAFDOC' and r['claims'] and r['sections']
    assert parse_kipris(RAW)['body_tag'] == 'PatentCAFDOC'


def test_extra_top_level_elements_kept():
    extra = RAW.replace('<PatentCAFDOC'.encode(), '<KR_QRCodeInformation>QR</KR_QRCodeInformation><PatentCAFDOC'.encode(), 1)
    r = parse_kipris(extra)
    assert [e['tag'] for e in r['other_elements']] == ['KR_QRCodeInformation'] and 'QR' in r['other_elements'][0]['xml']


def test_declared_euc_kr_decoded_as_cp949():
    """실측(2026-12-25): EUC-KR 선언 파일 6건에 CP949 확장 글자. WHATWG Encoding 표준도 EUC-KR 라벨을 windows-949로 처리."""
    text = RAW.decode('euc-kr').replace('가상 분사 장치{', '똠 분사 장치{', 1)  # '똠'은 EUC-KR 2350자 밖, CP949에만 있음
    raw = text.encode('cp949')
    with pytest.raises(UnicodeDecodeError):
        raw.decode('euc-kr')
    assert parse_kipris(raw)['title'].startswith('똠 분사 장치')
    with pytest.raises(CoreError):
        parse_kipris(raw[:200] + b'\xff' + raw[200:])  # still strict: invalid bytes refused
