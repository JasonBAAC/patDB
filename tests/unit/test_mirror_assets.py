import pytest
from patent_collector.mirror_assets import missing_assets
from test_reconciliation import setup
from patent_collector.pipeline import sync_partition
from patent_collector.consistency import mirror_report

def test_additive():
    a=('k',1,0,'{"a":1}')
    assert missing_assets([a],[])==[a]
    assert missing_assets([a],[('k',1,0,'{ "a": 1 }')])==[]

@pytest.mark.parametrize('target',[[('k',1,0,'{}')],[('k',1,1,'{"a":1}')]])
def test_conflict(target):
    with pytest.raises(ValueError): missing_assets([('k',1,0,'{"a":1}')],target)

def test_real_mirror(tmp_path):
    duckdb=pytest.importorskip('duckdb')
    setup(tmp_path)
    assert sync_partition(tmp_path,'US',2026,0)==1
    p=tmp_path/'db/duckdb/US/2026.duckdb'
    with duckdb.connect(str(p)) as db: db.execute('DELETE FROM document_asset')
    assert mirror_report(tmp_path)['issues']
    assert sync_partition(tmp_path,'US',2026,0)==0
    assert not mirror_report(tmp_path)['issues']
