"""KIPRIS 공개특허 전문 XML 파서. 경로 Mapping: 원문 9100~9120, 규칙 KR-XML-001~014 (원문 9180~9200).
Fixture는 실제 샘플 구조를 따르되 텍스트는 합성(EUC-KR)."""
from pathlib import Path

import pytest

from patent_collector.core import CoreError, ErrorCode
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
