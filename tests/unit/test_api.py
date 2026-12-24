from pathlib import Path
import json
import pytest
from patent_collector.api import Client, OfflineTransport, Response, Kipris, Uspto, Quota, parse_cpc
from patent_collector.core import CoreError, ErrorCode

def setup(tmp_path, responses, **kw):
    t=OfflineTransport(responses); return Client(t,tmp_path,minimum=0,sleep=lambda _:None,**kw),t

def test_cpc(tmp_path):
    raw=Path('tests/fixtures/kr_cpc.xml').read_bytes(); c,t=setup(tmp_path,[Response(200,raw)])
    rows=Kipris(c,'secret').cpc('1020060118886')
    assert len(rows)==8 and rows[0].code=='H04L1/0009' and rows[0].version=='2013.01' and rows[0].role is None
    assert 'secret' not in repr(t.calls[0]); assert next(tmp_path.rglob('*.bin')).read_bytes()==raw

@pytest.mark.parametrize('raw',[b'<bad/>',b'<!DOCTYPE response><response/>',b'<response><header><resultCode>99</resultCode></header></response>',b'<response><header><resultCode/></header></response>'])
def test_bad_xml(raw):
    with pytest.raises(CoreError): parse_cpc(raw)

def test_pages(tmp_path):
    def page(rows): return Response(200,json.dumps({'patentFileWrapperDataBag':rows}).encode())
    c,t=setup(tmp_path,[page([1,2]),page([3])]); u=Uspto(c,'key')
    assert list(u.pages('20260101','20260131',limit=2))==[[1,2],[3]]
    assert t.calls[1].body['pagination']['offset']==2
    assert t.calls[0].body['rangeFilters'][0]['field']=='applicationMetaData.earliestPublicationDate'

def test_retry_quota(tmp_path):
    q=Quota(2); c,t=setup(tmp_path,[TimeoutError(),Response(429,b'{}'),Response(200,b'{}')],quota=q)
    with pytest.raises(CoreError) as e: Uspto(c,'key').documents('123')
    assert e.value.code==ErrorCode.QUOTA and len(t.calls)==2

def test_retry_success(tmp_path):
    c,t=setup(tmp_path,[Response(503,b'error'),Response(200,b'{}')]); assert Uspto(c,'key').documents('123')=={}
    assert len(list(tmp_path.rglob('*.bin')))==2

def test_auth(tmp_path):
    c,t=setup(tmp_path,[Response(401,b'error')]);
    with pytest.raises(CoreError) as e: Uspto(c,'key').documents('123')
    assert e.value.code==ErrorCode.AUTH and len(t.calls)==1

def test_gate(tmp_path):
    with pytest.raises(CoreError) as e: Client(lambda r,t:None,tmp_path)
    assert e.value.code==ErrorCode.GATE

def test_page_cap(tmp_path):
    c,t=setup(tmp_path,[Response(200,b'{"patentFileWrapperDataBag":[1]}')]);
    with pytest.raises(CoreError) as e: list(Uspto(c,'key').pages('20260101','20260131',limit=1,max_pages=1))
    assert e.value.code==ErrorCode.PARTIAL
