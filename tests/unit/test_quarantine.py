import pytest
from patent_collector.quarantine import quarantine, restore, recover_quarantine, capacity
from patent_collector import quarantine as q

def test_roundtrip(tmp_path):
    p=tmp_path/'assets/sha256/temp'; p.parent.mkdir(parents=True); p.write_bytes(b'abc')
    ident=quarantine(tmp_path,'assets/sha256/temp',0)
    assert not p.exists()
    assert capacity(tmp_path,0)['logical_bytes']['quarantine/files']==3
    restore(tmp_path,ident); assert p.read_bytes()==b'abc'

def test_collision(tmp_path):
    p=tmp_path/'assets/sha256/temp'; p.parent.mkdir(parents=True); p.write_bytes(b'abc')
    ident=quarantine(tmp_path,'assets/sha256/temp',0); p.write_bytes(b'new')
    with pytest.raises(ValueError): restore(tmp_path,ident)
    assert p.read_bytes()==b'new'

def test_interrupted(tmp_path,monkeypatch):
    p=tmp_path/'assets/sha256/temp'; p.parent.mkdir(parents=True); p.write_bytes(b'abc')
    original=q.move
    def crash(a,b,c):
        original(a,b,c); raise OSError('interrupted')
    with monkeypatch.context() as m:
        m.setattr(q,'move',crash)
        with pytest.raises(OSError): quarantine(tmp_path,'assets/sha256/temp',0)
    assert not p.exists()
    assert not recover_quarantine(tmp_path)['failed']; assert p.read_bytes()==b'abc'

def test_unsafe(tmp_path):
    with pytest.raises(ValueError): quarantine(tmp_path,'../outside',0)
