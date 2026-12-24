from datetime import date
import pytest
from test_parser_storage import RAW
from patent_collector.pipeline import collect, split_dates, sync_partition
from patent_collector.parser import parse_uspto
from patent_collector.core import CoreError
from patent_collector.storage import Store
from patent_collector.api import Client, OfflineTransport, Request, Response


def test_resume(tmp_path):
    f=tmp_path/'a.xml'; f.write_bytes(RAW)
    root=tmp_path/'work'
    assert collect(root,[f],2026,0)['succeeded']==1
    assert collect(root,[f],2026,0)['skipped']==1
    f.write_bytes(RAW.replace(b'Test',b'Changed'))
    assert collect(root,[f],2026,0)['succeeded']==1
    s=Store(root,'US',2026,minimum=0)
    try: assert s.db.execute('SELECT count(*) FROM outbox').fetchone()[0]==2
    finally: s.close()


def test_failure(tmp_path):
    f=tmp_path/'bad.xml'; f.write_bytes(b'<bad/>')
    for _ in range(2): assert collect(tmp_path/'work',[f],2026,0)['failed']==1


def test_dtd():
    raw=b'<!DOCTYPE us-patent-grant SYSTEM "https://invalid.example/test.dtd">'+RAW
    assert parse_uspto(raw,allow_external_dtd=True)['raw_sha256']!=parse_uspto(RAW)['raw_sha256']
    with pytest.raises(CoreError): parse_uspto(b'<!DOCTYPE us-patent-grant [<!ENTITY x SYSTEM "file:///etc/passwd">]>'+RAW,allow_external_dtd=True)


def test_manifest_retry(tmp_path):
    c=Client(OfflineTransport([Response(503,b'bad'),Response(200,RAW)]),tmp_path,minimum=0,sleep=lambda _:None)
    assert c.send(Request('USPTO','fixture_xml','GET',''))==RAW
    assert len(list((tmp_path/'manifests').glob('*.json')))==2


def test_dates():
    assert list(split_dates(date(2024,2,28),date(2024,3,1),2))==[(date(2024,2,28),date(2024,2,29)),(date(2024,3,1),date(2024,3,1))]


def test_sync(tmp_path):
    pytest.importorskip('duckdb')
    f=tmp_path/'a.xml'; f.write_bytes(RAW)
    collect(tmp_path,[f],2026,0)
    assert sync_partition(tmp_path,'US',2026,0)==1
    assert sync_partition(tmp_path,'US',2026,0)==0
    f.write_bytes(RAW.replace(b'Test',b'Changed')); collect(tmp_path,[f],2026,0)
    assert sync_partition(tmp_path,'US',2026,0)==1
