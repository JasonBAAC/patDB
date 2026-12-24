import sqlite3,json
from patent_collector.references import reference_report
from patent_collector.quarantine import quarantine,reclamation_plan
from hashlib import sha256

def test_pending_reference_blocks_candidate(tmp_path):
    p=tmp_path/'assets/sha256/temp';p.parent.mkdir(parents=True);p.write_bytes(b'abc')
    quarantine(tmp_path,'assets/sha256/temp',0)
    with sqlite3.connect(tmp_path/'quarantine.sqlite') as db: db.execute('UPDATE quarantine SET created_at=1')
    d=sha256(b'abc').hexdigest()
    with sqlite3.connect(tmp_path/'collection.sqlite') as db:
        db.execute('CREATE TABLE recovery_asset_intent(year,digest,payload)')
        db.execute('INSERT INTO recovery_asset_intent VALUES (?,?,?)',(2026,'a'*64,json.dumps([dict(status='PRESENT',sha256=d,relative_path='assets/sha256/'+d)])))
    assert d in reference_report(tmp_path)['references']
    assert not reclamation_plan(tmp_path)['candidates']

def test_unknown_partition_blocks(tmp_path):
    p=tmp_path/'db/unknown.bin';p.parent.mkdir();p.write_bytes(b'x')
    assert reference_report(tmp_path)['issues']

def test_legacy_revision_blocks(tmp_path):
    p=tmp_path/'db/sqlite/US/2026.sqlite';p.parent.mkdir(parents=True)
    with sqlite3.connect(p) as db:
        db.execute('CREATE TABLE document_revision(document_key,revision,raw_sha256)')
        db.execute('INSERT INTO document_revision VALUES (?,?,?)',('x',1,'a'*64))
    r=reference_report(tmp_path);assert r['issues'] and not r['authoritative']
