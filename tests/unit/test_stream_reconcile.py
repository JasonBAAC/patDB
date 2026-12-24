import json
import sqlite3
import pytest
from patent_collector.stream_reconcile import assert_equal, missing_ordered, verify_manifest, stream
from patent_collector.core import sha256_bytes


def test_stream():
    db=sqlite3.connect(':memory:')
    db.execute('create table t(x)')
    db.executemany('insert into t values (?)', ((i,) for i in range(1000)))
    assert_equal(stream(db,'select x from t order by x'), ((i,) for i in range(1000)))
    with pytest.raises(ValueError): assert_equal(iter([(1,)]),iter([]))


def test_merge():
    a=('a',1,0,'{"x":1}'); b=('b',1,0,'{}')
    assert list(missing_ordered(iter([a,b]),iter([b]))) == [a]
    with pytest.raises(ValueError): list(missing_ordered([a],[b]))
    with pytest.raises(ValueError): list(missing_ordered([a],[('a',1,0,'{}')]))


def test_manifest(tmp_path):
    db=sqlite3.connect(':memory:')
    db.execute('create table recovery_asset_manifest(year,digest,payload)')
    raw=b'<xml/>'; h=sha256_bytes(raw)
    p=tmp_path/'recovery/raw'/f'{h}.xml'; p.parent.mkdir(parents=True); p.write_bytes(raw)
    payload=json.dumps({'raw_sha256':h})
    item={'status':'MISSING'}; rows=[('a',1,0,json.dumps(item))]
    with pytest.raises(ValueError): verify_manifest(tmp_path,db,2026,h,payload,rows)
    db.execute('insert into recovery_asset_manifest values (?,?,?)',(2026,h,json.dumps([item])))
    verify_manifest(tmp_path,db,2026,h,payload,rows)
    with pytest.raises(ValueError): verify_manifest(tmp_path,db,2026,h,payload,[('a',1,1,json.dumps(item))])
    with pytest.raises(ValueError): verify_manifest(tmp_path,db,2026,h,payload,[])
