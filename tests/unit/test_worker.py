from datetime import date
import pytest
from test_parser_storage import RAW
from patent_collector.operations import Operations, PersistentQuota
from patent_collector.worker import run_job
from patent_collector.api import Client, OfflineTransport, Response, Uspto
from patent_collector.core import CoreError


def test_job(tmp_path):
    f=tmp_path/'a.xml'; f.write_bytes(RAW)
    op=Operations(tmp_path,0); job=op.plan('US',date(2026,7,1),date(2026,7,14)); op.close()
    assert run_job(tmp_path,job,[f],0)['states']=={'SUCCEEDED':2}
    assert run_job(tmp_path,job,[f],0)['states']=={'SUCCEEDED':2}


def test_scope(tmp_path):
    f=tmp_path/'a.xml'; f.write_bytes(RAW)
    op=Operations(tmp_path,0); job=op.plan('US',date(2025,1,1),date(2025,1,1)); op.close()
    with pytest.raises(ValueError): run_job(tmp_path,job,[f],0)


def test_renew(tmp_path):
    op=Operations(tmp_path,0); job=op.plan('US',date(2026,7,1),date(2026,7,1)); tid,_,_,token=op.acquire(job)
    op.renew(tid,token)
    with pytest.raises(CoreError): op.renew(tid,'wrong')
    op.close()


def test_persistent_client(tmp_path):
    op=Operations(tmp_path,0)
    c=Client(OfflineTransport([Response(200,b'{}')]),tmp_path,minimum=0,quota=PersistentQuota(op,1))
    assert Uspto(c,'fixture').documents('123')=={}
    op.close(); op=Operations(tmp_path,0)
    c=Client(OfflineTransport([]),tmp_path,minimum=0,quota=PersistentQuota(op,1))
    with pytest.raises(CoreError): Uspto(c,'fixture').documents('123')
    op.close()
