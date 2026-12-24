from test_parser_storage import RAW
from patent_collector.pipeline import collect
from patent_collector.stabilize import audit_partition, replay_revision
from patent_collector.storage import Store
import pytest


def test_audit_backfill_and_corruption(tmp_path):
    f=tmp_path/'doc.xml'; f.write_bytes(RAW)
    (tmp_path/'a.TIF').write_bytes(b'asset')
    assert collect(tmp_path,[f],2026,0)['succeeded']==1
    s=Store(tmp_path,'US',2026,minimum=0)
    key,rev=s.db.execute('SELECT document_key,revision FROM document_revision').fetchone()
    s.db.execute('DELETE FROM document_asset'); s.db.commit(); s.close()
    assert audit_partition(tmp_path,'US',2026,0)['issues'][0]['reason']=='UNINDEXED'
    rows=replay_revision(tmp_path,'US',2026,key,rev,f,0)
    assert not audit_partition(tmp_path,'US',2026,0)['issues']
    (tmp_path/rows[0]['relative_path']).write_bytes(b'corrupt')
    assert audit_partition(tmp_path,'US',2026,0)['issues'][0]['reason']=='BLOB_CORRUPT'
    assert collect(tmp_path,[f],2026,0)['failed']==1
    f.write_bytes(b'wrong')
    with pytest.raises(ValueError): replay_revision(tmp_path,'US',2026,key,rev,f,0)
