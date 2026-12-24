"""Offline XML extraction; preserve mixed content as XML and ordered text."""
import re
import xml.etree.ElementTree as ET
from .core import DocumentId, normalize_date, sha256_bytes, CoreError, ErrorCode
from .api import parse_cpc
from dataclasses import asdict

def parse_xml(raw, *, allow_external_dtd=False):
    try:
        raw.decode('utf-8')
        if allow_external_dtd:
            raw=re.sub(rb"\A((?:<\?xml[^?]*\?>)?\s*)<!DOCTYPE\s+(us-patent-grant|us-patent-application)\s+(?:SYSTEM\s+['\"][^'\"<>\[\]]+['\"]|PUBLIC\s+['\"][^'\"<>\[\]]+['\"]\s+['\"][^'\"<>\[\]]+['\"])\s*>", rb"\1", raw, count=1)
        if b'\x00'  in raw or b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper(): raise ValueError()
        return ET.fromstring(raw, parser=ET.XMLParser(target=ET.TreeBuilder(insert_pis=True, insert_comments=True)))
    except (ValueError, ET.ParseError): raise CoreError(ErrorCode.VALIDATION) from None

def text(node):
    if node is None: return None
    return ''.join(node.itertext()) if len(node)==0 else (node.text or '')+''.join((text(c) if isinstance(c.tag,str) else '')+(c.tail or '') for c in node)

def xml(node):
    return ET.tostring(node, encoding='unicode') if node is not None else None

def cpc_roles(bib):
    """Q61-D: role from main-cpc / further-cpc ancestry (원문 9261~9262); otherwise absent (None)."""
    roles={}
    for tag,role in (('main-cpc','MAIN'),('further-cpc','FURTHER')):
        for group in bib.iter(tag):
            for n in group.iter('classification-cpc'): roles[id(n)]=role
    return roles

def parse_uspto(raw, *, allow_external_dtd=False):
    root=parse_xml(raw, allow_external_dtd=allow_external_dtd)
    if root.tag not in ('us-patent-grant','us-patent-application'): raise CoreError(ErrorCode.VALIDATION)
    bib=root.find('us-bibliographic-data-grant' if root.tag.endswith('grant') else 'us-bibliographic-data-application')
    if bib is None: raise CoreError(ErrorCode.VALIDATION)
    pub=bib.find('publication-reference/document-id')
    if pub is None: raise CoreError(ErrorCode.VALIDATION)
    try:
        ident=DocumentId(pub.findtext('country') or '',pub.findtext('doc-number') or '',pub.findtext('kind'))
        day=normalize_date(pub.findtext('date'))
    except ValueError: raise CoreError(ErrorCode.VALIDATION) from None
    desc=root.find('description')
    roles=cpc_roles(bib)
    claims=[]
    for c in root.findall('claims/claim'):
        claims.append({'number':c.get('num'),'id':c.get('id'),'text':text(c),'xml':xml(c),'references':[r.get('idref') for r in c.iter('claim-ref')], 'status':None})
    return {'identifier':asdict(ident),'source_provider':'USPTO','document_type':'GRANT' if root.tag=='us-patent-grant' else 'PUBLICATION','raw_sha256':sha256_bytes(raw),'publication_date':day.isoformat() if day else None,'title':text(bib.find('invention-title')),'abstract':text(root.find('abstract')),'abstract_xml':xml(root.find('abstract')),'claims':claims,'description_xml':xml(desc),'sections':[{'tag':n.tag,'attributes':dict(n.attrib),'text':text(n),'xml':xml(n)} for n in desc if isinstance(n.tag,str)] if desc is not None else [],'application_reference': {k:bib.findtext('application-reference/document-id/'+k) for k in ('country','doc-number','kind','date')},'bibliography_xml':xml(bib),'parties':[{ 'tag':n.tag,'xml':xml(n)} for n in bib.iter() if n.tag in ('applicant','assignee','inventor')],'classifications':[{'tag':n.tag,'xml':xml(n),'role':roles.get(id(n))} for n in bib.iter() if n.tag in ('classification-ipcr','classification-cpc','classification-ipc','classification-national')],'assets':[{'tag':n.tag,'attributes':dict(n.attrib)} for n in root.iter() if n.tag in ('img','us-chemistry','sequence-list')],'references':[{'tag':n.tag,'attributes':dict(n.attrib),'text':text(n)} for n in root.iter() if n.tag in ('claim-ref','figref') or 'idref' in n.attrib]}

def parse_kipris_cpc(raw):
    return [dict(asdict(c),code=c.code,version=c.version) for c in parse_cpc(raw)]

# KIPRIS full-text XML (KR_OpenPatent). Paths: original PRD 9100~9120; rules KR-XML-001~014 (9180~9200).
_DECL = re.compile(rb'\A\s*<\?xml[^>]*?encoding=["\']([A-Za-z0-9._-]+)["\'][^>]*\?>')
_KR_DATE = re.compile(r'(\d{4})\D+(\d{1,2})\D+(\d{1,2})\D*')
_KR_KIND = re.compile(r'\(([A-Z][0-9]?)\)\s*$')
KR_ROOTS = {'KR_OpenPatent': 'PUBLICATION', 'KR_RegisterPatent': 'GRANT'}  # KR-XML-013; grant root observed on the live API 2026-12-24


def _kr_decode(raw):
    """KR-XML-001: decode strictly with the declared encoding; refuse lossy or mismatched bytes."""
    m = _DECL.match(raw)
    enc = m.group(1).decode('ascii') if m else 'utf-8'
    if enc.replace('_', '-').lower() == 'euc-kr':
        enc = 'cp949'  # KIPRIS EUC-KR files carry CP949-only syllables (observed 2026-12-25); WHATWG maps EUC-KR to windows-949
    try:
        text = raw.decode(enc)
        if enc.replace('_', '-').lower() not in ('utf-8', 'utf8') and not raw.isascii():
            try: raw.decode('utf-8')
            except UnicodeDecodeError: pass
            else: raise ValueError('Declared encoding does not match bytes')
    except (LookupError, UnicodeDecodeError, ValueError):
        raise CoreError(ErrorCode.VALIDATION) from None
    if '�' in text or '\x00' in text:
        raise CoreError(ErrorCode.VALIDATION)
    return re.sub(r'\A\s*<\?xml[^>]*\?>', '', text, count=1)  # declaration already honoured


def _kr_text(node):
    """Ordered text with <br/> as a line break (KR-XML-004)."""
    if node is None: return None
    out = [node.text or '']
    for c in node:
        if isinstance(c.tag, str):
            out.append('\n' if c.tag == 'br' else _kr_text(c))
        out.append(c.tail or '')
    return ''.join(out)


def _kr_date(value):
    if value is None or not value.strip(): return None
    m = _KR_DATE.fullmatch(value.strip())
    if not m: raise CoreError(ErrorCode.VALIDATION)
    try: return normalize_date(f'{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}').isoformat()
    except ValueError: raise CoreError(ErrorCode.VALIDATION) from None


def parse_kipris(raw):
    text = _kr_decode(raw)
    if '<!DOCTYPE' in text.upper() or '<!ENTITY' in text.upper(): raise CoreError(ErrorCode.VALIDATION)
    try: root = ET.fromstring(text)  # comments (KR-XML-003) and the stylesheet PI (KR-XML-002) are dropped, never loaded
    except ET.ParseError: raise CoreError(ErrorCode.VALIDATION) from None
    if root.tag not in KR_ROOTS: raise CoreError(ErrorCode.VALIDATION)
    bib = root.find('KR_Bibliographic')
    bodies = [c for c in root if c.tag in ('PatentCAFDOC', 'PCTPatentCAFDOC')]  # PCT national phase: PCTPatentCAFDOC (observed)
    if bib is None or len(bodies) != 1: raise CoreError(ErrorCode.VALIDATION)
    doc = bodies[0]
    from .core import normalize_application_number
    try:
        grant = KR_ROOTS[root.tag] == 'GRANT'
        # Grant: KR_RegisterNumber, document date KR_PublicationDate (the only date after registration in the
        # observed sample). Publication: KR_OpenNumber / KR_OpenDate (original 9100~9120).
        number = normalize_application_number('KR', (bib.findtext('KR_RegisterNumber' if grant else 'KR_OpenNumber') or '').strip())[2:]
        kind = _KR_KIND.search((bib.findtext('KR_DocumentType') or '').strip())
        ident = DocumentId('KR', number, kind.group(1) if kind else None)  # kind code never guessed (original 7.2)
    except ValueError: raise CoreError(ErrorCode.VALIDATION) from None
    app = bib.find('KR_ApplicationInformation')
    desc, summary = doc.find('description'), doc.find('abstract/summary')
    assets = [{'tag': n.tag, 'attributes': dict(n.attrib), 'section': section}
              for section, path in (('abstract-figure', 'abstract/abstract-figure'), ('drawings', 'drawings'))
              for holder in doc.findall(path) for n in holder.iter('img')]
    return {'identifier': asdict(ident), 'source_provider': 'KIPRIS', 'document_type': KR_ROOTS[root.tag], 'body_tag': doc.tag,
            'other_elements': [{'tag': c.tag, 'xml': xml(c)} for c in root if isinstance(c.tag, str) and c is not bib and c is not doc],
            'raw_sha256': sha256_bytes(raw), 'publication_date': _kr_date(bib.findtext('KR_PublicationDate' if grant else 'KR_OpenDate')),
            'kr_numbers': {'open_number': (bib.findtext('KR_OpenNumber') or bib.findtext('KR_PublicationNumber') or '').strip() or None,
                           'open_date': _kr_date(bib.findtext('KR_OpenDate')),
                           'publication_number': (bib.findtext('KR_PublicationNumber') or '').strip() or None,
                           'publication_date': _kr_date(bib.findtext('KR_PublicationDate')),
                           'register_number': (bib.findtext('KR_RegisterNumber') or '').strip() or None,
                           'register_date': _kr_date(bib.findtext('KR_RegisterDate'))},
            'language': (bib.findtext('KR_RequestInformation/KR_LanguageCode') or '').strip() or None,
            'claim_count': (bib.findtext('KR_RequestInformation/KR_ClaimCount') or '').strip() or None,
            'title': (_kr_text(doc.find('description/invention-title')) or '').strip() or None,
            'abstract': _kr_text(summary).strip() if summary is not None else None, 'abstract_xml': xml(summary),
            'claims': [{'number': c.get('num'), 'id': c.get('id'), 'text': _kr_text(c).strip(), 'xml': xml(c),
                        'references': [r.get('idref') for r in c.iter('claim-ref')], 'status': None} for c in doc.findall('claims/claim')],
            'description_xml': xml(desc),
            'sections': [{'tag': n.tag, 'attributes': dict(n.attrib), 'text': _kr_text(n).strip(), 'xml': xml(n)} for n in desc if isinstance(n.tag, str)] if desc is not None else [],
            'application_reference': {'country': 'KR', 'doc-number': (app.findtext('KR_ApplicationNumber') or '').strip() or None if app is not None else None,
                                      'date': _kr_date(app.findtext('KR_ApplicationDate')) if app is not None else None},
            'bibliography_xml': xml(bib),
            'parties': [{'tag': n.tag, 'xml': xml(n)} for n in bib if n.tag in ('KR_Applicant', 'KR_RightHolder', 'KR_Inventor', 'KR_Agent')],
            'classifications': [{'tag': n.tag, 'xml': xml(n), 'role': None} for n in bib.iter() if n.tag in ('KR_MainClassification', 'KR_SubClassification')],
            'assets': assets,
            'references': [{'tag': n.tag, 'attributes': dict(n.attrib), 'text': _kr_text(n)} for n in doc.iter() if n.tag in ('patcit', 'claim-ref', 'figref') or 'idref' in n.attrib]}
