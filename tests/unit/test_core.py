import pytest
from patent_collector.core import *

def test_identifier():
    assert DocumentId('US','00123','B2').number == '00123'
    with pytest.raises(ValueError): DocumentId('US','../x','B2')

def test_dates():
    assert normalize_date('20240229').isoformat() == '2024-02-29'
    with pytest.raises(ValueError): normalize_date('20230229')
    assert normalize_date(None) is None

def test_hash():
    assert sha256_bytes(b'abc') == 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'

def test_storage(tmp_path):
    p = safe_path(tmp_path,'raw/a.xml')
    atomic_create(p,b'abc',0)
    assert p.read_bytes()==b'abc'
    assert sha256_file(p)==sha256_bytes(b'abc')
    with pytest.raises(FileExistsError): atomic_create(p,b'new',0)
    assert p.read_bytes()==b'abc'
    with pytest.raises(ValueError): safe_path(tmp_path,'../escape')
    with pytest.raises(CoreError): atomic_create(tmp_path/'b',b'x',10**30)

def test_state():
    assert transition(State.PENDING,State.RUNNING)==State.RUNNING
    with pytest.raises(CoreError): transition(State.SUCCEEDED,State.PENDING)
    with pytest.raises(CoreError): transition(State.FAILED,State.PENDING)
    assert transition(State.FAILED,State.PENDING,retryable=True)==State.PENDING

def test_credentials(monkeypatch):
    monkeypatch.setenv('USPTO_API_KEY','secret123')
    c=Credentials.from_env()
    assert 'secret123' not in repr(c)
    assert 'secret123' not in structured_log('test',c,url='https://x?accessKey=secret123')

def test_model():
    r=PatentRecord(DocumentId('KR','001','A'), 'KIPRIS',sha256_bytes(b'x'))
    assert r.partition_year is None and r.title is None
    assert Classification('H04L 1/0009','(2013.01)').code=='H04L1/0009'
    assert Classification('H04L 1/0009','(2013.01)').role is None

def test_log_allowed_fields():
    c=Credentials(uspto='secret123')
    result=structured_log('secret123',c,job_id='secret123',headers={'key':'other'})
    assert 'secret123' not in result and 'headers' not in result

def test_symlink_escape(tmp_path):
    root=tmp_path/'root'; root.mkdir()
    (root/'link').symlink_to(tmp_path,target_is_directory=True)
    with pytest.raises(ValueError): safe_path(root,'link/file')

def test_empty_distinct():
    assert Claim('1','').text != Claim('1',None).text
    assert Classification('H04L 1/0009','(2013.01)').version=='2013.01'
