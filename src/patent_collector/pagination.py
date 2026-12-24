"""Read-only keyset pages for a single journal table; not a cross-page snapshot."""
import base64
import json
import hashlib
import hmac
import os
import time
CURSOR_TTL = 3600
from .operation_journal import fingerprint
from .page_generation import token as generation_token
import sqlite3
from pathlib import Path
from contextlib import closing
from .core import safe_path

TABLES={'operations':('operation',('updated','id')),
        'checkpoints':('revision_checkpoint',('updated','operation_id','document_key','revision'))}

def encode(kind, values):
    return base64.urlsafe_b64encode(json.dumps([1,kind,values],separators=(',',':')).encode()).decode().rstrip('=')

def decode(kind, token, keys):
    try:
        if not isinstance(token,str) or not 1<=len(token)<=16384: raise ValueError()
        version, scope, values=json.loads(base64.b64decode(token+'='*(-len(token)%4),altchars=b'-_',validate=True))
        if type(version) is not int or version!=1 or scope!=kind or not isinstance(values,list) or len(values)!=len(keys): raise ValueError()
        if any(type(v) is not (int if k=='revision' else str) for k,v in zip(keys,values)): raise ValueError()
        if encode(kind,values)!=token: raise ValueError()
        return values
    except (ValueError,TypeError,UnicodeError,OverflowError):
        raise ValueError('Invalid journal cursor') from None

def _secret():
    key=os.environ.get('PATENT_COLLECTOR_CURSOR_KEY','').encode()
    if len(key)<32:
        raise ValueError('PATENT_COLLECTOR_CURSOR_KEY must contain at least 32 bytes')
    return key


def _signed(kind, values, scope, snapshot, issued=None):
    body=encode(kind,values)
    payload=body+'.'+snapshot+'.'+str(int(time.time()) if issued is None else issued)
    signature=hmac.new(_secret(),(scope+'\n'+payload).encode(),hashlib.sha256).hexdigest()
    return payload+'.'+signature


def _verified(kind, token, keys, scope):
    if not isinstance(token,str) or len(token)>16384: raise ValueError('Invalid journal cursor')
    try: body,snapshot,issued,signature=token.split('.')
    except ValueError: raise ValueError('Invalid journal cursor') from None
    values=decode(kind,body,keys)
    expected=_signed(kind,values,scope,snapshot,issued)
    if not hmac.compare_digest(expected.encode(),token.encode()): raise ValueError('Invalid journal cursor signature or workspace')
    try: age=time.time()-int(issued)
    except ValueError: raise ValueError("Invalid journal cursor timestamp") from None
    if age<0 or age>CURSOR_TTL: raise ValueError("Cursor expired; restart pagination")
    return values,snapshot


from .maintenance import guarded

@guarded
def journal_page(root, kind, limit=100, cursor=None):
    if kind not in TABLES or type(limit) is not int or not 1<=limit<=10000: raise ValueError('Invalid page options')
    table,keys=TABLES[kind]
    scope=str(Path(root).resolve())
    values,previous=_verified(kind,cursor,keys,scope) if cursor is not None else (None,None)
    result={'items':[], 'next_cursor':None,'exists':False,'table':kind}
    path=safe_path(Path(root),'mirror-operations.sqlite')
    if not path.is_file():
        if cursor is not None: raise ValueError("Journal changed; restart pagination")
        return result
    initial=path.stat()
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory=sqlite3.Row
        db.execute('BEGIN')
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone():
            if cursor is not None: raise ValueError('Journal changed; restart pagination')
            return result
        result['exists']=True
        order=", ".join(k+(" DESC" if i==0 else " ASC") for i,k in enumerate(keys))
        snapshot=generation_token(db,table)
        if snapshot is None:
            snapshot=fingerprint(db,"SELECT * FROM "+table+" ORDER BY "+order)
        stat=path.stat()
        if (initial.st_dev,initial.st_ino)!=(stat.st_dev,stat.st_ino): raise ValueError("Journal changed; restart pagination")
        snapshot=hashlib.sha256(f"{stat.st_dev}:{stat.st_ino}:{snapshot}".encode()).hexdigest()
        if previous is not None and previous!=snapshot: raise ValueError("Journal changed; restart pagination")
        # Separate indexable NULL probes, including legacy schemas.
        for key in keys:
            if db.execute(f'SELECT 1 FROM {table} WHERE {key} IS NULL LIMIT 1').fetchone():
                raise ValueError('NULL journal sort key')
        if values is None:
            rows=[dict(r) for r in db.execute(f'SELECT * FROM {table} ORDER BY {order} LIMIT ?', (limit+1,))]
        else:
            # Disjoint ranges in global sort order: deepest equal prefix first.
            rows=[]
            for i in reversed(range(len(keys))):
                condition=' AND '.join([k+' = ?' for k in keys[:i]]+[keys[i]+(' < ?' if i==0 else ' > ?')])
                rows.extend(dict(r) for r in db.execute(f'SELECT * FROM {table} WHERE {condition} ORDER BY {order} LIMIT ?', (*values[:i+1],limit+1-len(rows))))
                if len(rows)>=limit+1: break
        final=path.stat()
        if (final.st_dev,final.st_ino)!=(stat.st_dev,stat.st_ino): raise ValueError('Journal changed; restart pagination')
        result['items']=rows[:limit]
        if len(rows)>limit: result['next_cursor']=_signed(kind,[rows[limit-1][k] for k in keys],scope,snapshot)
        return result
