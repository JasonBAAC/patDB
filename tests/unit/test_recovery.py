import json
from test_parser_storage import RAW
from patent_collector.pipeline import collect
from patent_collector.storage import Store

def test_missing_asset_replay(tmp_path):
    f=tmp_path/'doc.xml'; f.write_bytes(RAW)
    assert collect(tmp_path,[f],2026,0)['succeeded']==1
    s=Store(tmp_path,'US',2026,minimum=0)
    try:
        assert json.loads(s.db.execute('SELECT payload FROM document_asset').fetchone()[0])['status']=='MISSING'
        (tmp_path/'a.TIF').write_bytes(b'fixture')
        assert collect(tmp_path,[f],2026,0)['skipped']==1
        row=json.loads(s.db.execute('SELECT payload FROM document_asset').fetchone()[0])
        assert row['status']=='PRESENT'
        assert (tmp_path/row['relative_path']).read_bytes()==b'fixture'
        assert s.db.execute('SELECT count(*) FROM document_revision').fetchone()[0]==1
    finally: s.close()

def test_zip_ratio(tmp_path):
    import zipfile, pytest
    from patent_collector.operations import import_assets
    p=tmp_path/'bomb.zip'
    with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('a',b'0'*100000)
    with pytest.raises(ValueError,match='Compression ratio'):
        import_assets(tmp_path,p,minimum=0,max_ratio=10)
