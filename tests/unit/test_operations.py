from datetime import date
import pytest, zipfile
from patent_collector.operations import Operations, PersistentQuota, import_assets
from patent_collector.core import CoreError

def test_jobs(tmp_path,monkeypatch):
    import patent_collector.operations as mod
    monkeypatch.setattr(mod.time,'time',lambda:100)
    op=Operations(tmp_path,0); job=op.plan('US',date(2026,1,1),date(2026,1,9)); a=op.acquire(job,1); op.close()
    monkeypatch.setattr(mod.time,'time',lambda:102)
    op=Operations(tmp_path,0); b=op.acquire(job); assert a[0]==b[0] and a[3]!=b[3]
    with pytest.raises(CoreError): op.finish(a[0],a[3],True)
    op.finish(b[0],b[3],False); assert op.retry(job)==1
    assert op.report(job)=={'PENDING':2}; op.close()

def test_quota(tmp_path,monkeypatch):
    import patent_collector.operations as mod
    monkeypatch.setattr(mod.time,'time',lambda:100)
    op=Operations(tmp_path,0); PersistentQuota(op,1).consume(); op.close()
    op=Operations(tmp_path,0)
    with pytest.raises(CoreError): PersistentQuota(op,1).consume()
    monkeypatch.setattr(mod.time,'time',lambda:604901); PersistentQuota(op,1).consume(); op.close()

def test_assets(tmp_path):
    z=tmp_path/'a.zip'
    with zipfile.ZipFile(z,'w') as f: f.writestr('figure.tif',b'abc')
    a=import_assets(tmp_path,z,0); assert a==import_assets(tmp_path,z,0)
    assert (tmp_path/a[0]['relative_path']).read_bytes()==b'abc'
    with zipfile.ZipFile(z,'w') as f: f.writestr('../bad',b'x')
    with pytest.raises(ValueError): import_assets(tmp_path,z,0)
