"""Sample logical file sizes during a synthetic migration; not an upper bound."""
import json, sys, tempfile, threading, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tests/unit')]
from test_parser_storage import RAW
from patent_collector.pipeline import collect
from patent_collector.migration import migrate
from patent_collector.journal import connect
from patent_collector.core import sha256_bytes

def measure(size):
    with tempfile.TemporaryDirectory() as d:
        root=Path(d); f=root/'source.xml'; f.write_bytes(RAW)
        data=b'x'*size; (root/'a.TIF').write_bytes(data)
        assert collect(root,[f],2026,0)['succeeded']==1
        db=connect(root); db.execute('DELETE FROM recovery_asset_manifest'); db.commit(); db.close()
        (root/'recovery/assets'/sha256_bytes(data)).unlink()
        def sample():
            totals=dict(total=0,wal=0,journal=0,other=0)
            for p in root.rglob('*'):
                try:
                    if not p.is_file(): continue
                    n=p.stat().st_size
                except FileNotFoundError: continue
                totals['total']+=n
                k='wal' if p.name.endswith('-wal') else 'journal' if p.name.endswith('-journal') else 'other'
                totals[k]+=n
            return totals
        before=sample(); peak=before.copy(); stop=threading.Event(); count=0
        def observe():
            nonlocal count
            while not stop.is_set():
                for k,v in sample().items(): peak[k]=max(peak[k],v)
                count+=1; stop.wait(.001)
        t=threading.Thread(target=observe); t.start()
        try: result=migrate(root,0)
        finally: stop.set(); t.join()
        after=sample()
        for k,v in after.items(): peak[k]=max(peak[k],v)
        assert result['migrated']==1
        return dict(asset_bytes=size,before=before,after=after,sampled_peak=peak,samples=count)
if __name__=='__main__':
    print(json.dumps({'scope':'workspace logical bytes; 1ms requested sampling; transient files may be missed; external temp excluded','cases':[measure(n) for n in (65536,1048576,8388608)]},indent=2))
