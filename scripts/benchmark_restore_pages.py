import json, os, tempfile, time, sys, statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from patent_collector.operation_journal import OperationJournal
from patent_collector.revision_recovery import RevisionJournal
from patent_collector.pagination import journal_page, _signed, TABLES
from patent_collector.page_generation import token
import hashlib, sqlite3
from contextlib import closing
os.environ['PATENT_COLLECTOR_CURSOR_KEY']='benchmark-only-'*3
results=[]
for kind in TABLES:
  for tied in (False, True):
    with tempfile.TemporaryDirectory() as d:
        root=Path(d); op=OperationJournal(root); db=op.db; RevisionJournal(db,'op'); db.execute('PRAGMA journal_mode=WAL')
        table,keys=TABLES[kind]; n=100000; depth=90000
        if kind=='operations': db.executemany('INSERT INTO operation VALUES (?,?,?,?,?,?,?)',((str(i),'US',2026,'DONE','h','same' if tied else f'{i:08}',None) for i in range(n)))
        else: db.executemany('INSERT INTO revision_checkpoint VALUES (?,?,?,?,?)',(('op',str(i),1,'COMMITTED','same' if tied else f'{i:08}') for i in range(n)))
        db.commit(); order=', '.join(k+(' DESC' if i==0 else ' ASC') for i,k in enumerate(keys)); anchor=db.execute('SELECT '+','.join(keys)+' FROM '+table+' ORDER BY '+order+' LIMIT 1 OFFSET ?', (depth-1,)).fetchone(); st=(root/'mirror-operations.sqlite').stat(); snap=hashlib.sha256(f'{st.st_dev}:{st.st_ino}:{token(db,table)}'.encode()).hexdigest(); cursor=_signed(kind,list(anchor),str(root.resolve()),snap)
        a=[]; b=[]
        for _ in range(30):
            t=time.perf_counter()
            with closing(sqlite3.connect((root/'mirror-operations.sqlite').as_uri()+'?mode=ro',uri=True)) as reader:
                reader.execute('BEGIN'); token(reader,table)
                for key in keys: assert not reader.execute(f'SELECT 1 FROM {table} WHERE {key} IS NULL LIMIT 1').fetchone()
                rows=reader.execute('SELECT * FROM '+table+' ORDER BY '+order+' LIMIT 100 OFFSET ?', (depth,)).fetchall()
            a.append((time.perf_counter()-t)*1000)
            t=time.perf_counter(); page=journal_page(root,kind,100,cursor); b.append((time.perf_counter()-t)*1000)
            assert [tuple(r.values()) for r in page['items']]==[tuple(r) for r in rows]
        def stats(x): return dict(median=statistics.median(x),p95=sorted(x)[28],p99=max(x))
        results.append(dict(kind=kind,tied=tied,rows=n,depth=depth,repeats=30,offset_ms=stats(a),cursor_ms=stats(b))); op.close()
print(json.dumps(results,indent=2))
