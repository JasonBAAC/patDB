"""Q61-D: CPC 주·부분류 구분은 전문 XML에서 확인 후 저장.
원문 9261~9262: USPTO XML은 `main-cpc` / `further-cpc` Tag로 명확하게 구분."""
from patent_collector.parser import parse_uspto

HEAD = b'<us-patent-grant><us-bibliographic-data-grant><publication-reference><document-id><country>US</country><doc-number>1</doc-number><kind>B2</kind><date>20260707</date></document-id></publication-reference>'
TAIL = b'</us-bibliographic-data-grant></us-patent-grant>'


def _classifications(body):
    return parse_uspto(HEAD + body + TAIL)['classifications']


def test_main_and_further_cpc_roles_from_xml_tags():
    cls = _classifications(
        b'<classifications-cpc><main-cpc><classification-cpc><section>A</section></classification-cpc></main-cpc>'
        b'<further-cpc><classification-cpc><section>C</section></classification-cpc>'
        b'<classification-cpc><section>G</section></classification-cpc></further-cpc></classifications-cpc>')
    assert [(c['tag'], c['role']) for c in cls] == [
        ('classification-cpc', 'MAIN'), ('classification-cpc', 'FURTHER'), ('classification-cpc', 'FURTHER')]
    assert '<section>A</section>' in cls[0]['xml']


def test_role_null_when_xml_does_not_distinguish():
    cls = _classifications(b'<classification-cpc><section>A</section></classification-cpc>'
                           b'<classification-ipcr><section>A</section></classification-ipcr>')
    assert [c['role'] for c in cls] == [None, None]
