"""Synthetic SQLite journal benchmark, no external API calls."""
import json, os, sqlite3, tempfile, time, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from patent_collector.operation_journal import OperationJournal, fingerprint
from patent_collector.pagination import journal_page
from patent_collector.revision_recovery import report_journal

def main():
    os.environ['PATENT_COLLECTOR_CURSOR_KEY']='benchmark-only-'*3
    results=[]
    for n in (1000,10000,100000):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); op=OperationJournal(root); db=op.db
            db.execute('PRAGMA journal_mode=WAL')
            db.executemany('INSERT INTO operation VALUES (?,?,?,?,?,?,?)', ((f'{i:08}', 'US',2026,'DONE','h',f'{i:08}',None) for i in range(n)));db.commit()
            def measure(fn):
                start=time.perf_counter(); value=fn(); return value,round((time.perf_counter()-start)*1000,3)
            _,hash_ms=measure(lambda:fingerprint(db,'SELECT * FROM operation ORDER BY updated DESC,id ASC'))
            first,first_ms=measure(lambda:journal_page(root,'operations',100))
            _,next_ms=measure(lambda:journal_page(root,'operations',100,first['next_cursor']))
            _,offset_ms=measure(lambda:report_journal(root,100,n-100))
            plan=db.execute('EXPLAIN QUERY PLAN SELECT * FROM operation WHERE updated <= ? AND (updated < ? OR (updated = ? AND id > ?)) ORDER BY updated DESC,id ASC LIMIT ?',('x','x','x','x',101)).fetchall()
            results.append(dict(rows=n,hash_ms=hash_ms,first_ms=first_ms,next_ms=next_ms,deep_offset_ms=offset_ms,plan=plan,wal_bytes=(root/'mirror-operations.sqlite-wal').stat().st_size));op.close()
    print(json.dumps(results,indent=2))
if __name__=='__main__': main()
