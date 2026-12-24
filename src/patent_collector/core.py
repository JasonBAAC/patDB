"""Provider-neutral primitives; no network or database side effects on import."""
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import Enum, IntEnum
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import tempfile

class ErrorCode(IntEnum):
    INPUT=2; CONFIG=3; AUTH=4; API=5; QUOTA=6; DISK=7; VALIDATION=8; DB=9; PARTIAL=10; INTERRUPTED=11; GATE=12; RECOVERY=13; SYNC=14

class CoreError(Exception):
    def __init__(self, code: ErrorCode):
        self.code=code
        super().__init__(code.name)

@dataclass(frozen=True)
class DocumentId:
    country: str
    number: str
    kind_code: str | None = None
    def __post_init__(self):
        if not re.fullmatch(r'[A-Z]{2}',self.country) or not re.fullmatch(r'[A-Za-z0-9-]+',self.number):
            raise ValueError('Invalid document identifier')
        if self.kind_code is not None and not re.fullmatch(r'[A-Za-z0-9]+',self.kind_code):
            raise ValueError('Invalid kind code')

def normalize_date(value: str | None) -> date | None:
    if value is None: return None
    if re.fullmatch(r'[0-9]{8}',value):
        value=f'{value[:4]}-{value[4:6]}-{value[6:]}'
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',value): raise ValueError('Invalid date format')
    return date.fromisoformat(value)

def utc_now(): return datetime.now(timezone.utc)

def normalize_application_number(country, raw) -> str:
    """Country code + digits, per original 5.3/7.2 examples (US18123456, KR1020050050026); DEC-008.
    Removes spaces, '/', ',', '-'; never appends a kind code; rejects anything else."""
    if not isinstance(country,str) or not re.fullmatch('[A-Z]{2}',country) or not isinstance(raw,str): raise ValueError('Invalid application number')
    s=raw.strip()
    if len(s)>=2 and s[:2].isalpha():
        if s[:2]!=country: raise ValueError('Country mismatch')
        s=s[2:]
    s=re.sub(r'[ /,-]','',s)
    if not s.isdigit() or not s.isascii(): raise ValueError('Invalid application number')
    return country+s

def sha256_bytes(data: bytes) -> str: return hashlib.sha256(data).hexdigest()
def sha256_file(path: Path) -> str:
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

@dataclass(frozen=True)
class Classification:
    raw_code: str
    raw_version: str | None = None
    role: str | None = None
    @property
    def code(self): return ''.join(self.raw_code.split())
    @property
    def version(self): return None if self.raw_version is None else self.raw_version.strip().removeprefix('(').removesuffix(')')

@dataclass(frozen=True)
class Claim:
    number: str
    text: str | None
    status: str | None = None

@dataclass(frozen=True)
class Asset:
    source_name: str
    relative_path: str | None = None
    sha256: str | None = None

@dataclass(frozen=True)
class PatentRecord:
    identifier: DocumentId
    source_provider: str
    raw_sha256: str
    revision: str | None = None
    partition_year: int | None = None
    title: str | None = None
    claims: tuple[Claim,...] = ()
    classifications: tuple[Classification,...] = ()
    assets: tuple[Asset,...] = ()
    def __post_init__(self):
        if not re.fullmatch(r'[0-9a-f]{64}',self.raw_sha256): raise ValueError('Invalid SHA-256')

@dataclass(frozen=True)
class Credentials:
    kipris: str | None = field(default=None,repr=False)
    uspto: str | None = field(default=None,repr=False)
    @classmethod
    def from_env(cls): return cls(os.getenv('KIPRIS_ACCESS_KEY'),os.getenv('USPTO_API_KEY'))

def structured_log(event: str, credentials: Credentials, **fields) -> str:
    # Allow only explicitly safe metadata; never serialize URLs, headers or payloads.
    allowed={'provider','job_id','task_id','error_code','status','count'}
    payload={'timestamp':utc_now().isoformat(),'event':event,**{k:v for k,v in fields.items() if k in allowed and isinstance(v,(str,int,bool,type(None)))}}
    for k,v in payload.items():
        if isinstance(v,str):
            for secret in (credentials.kipris,credentials.uspto):
                if secret: v=v.replace(secret,'[REDACTED]')
            payload[k]=v
    return json.dumps(payload,ensure_ascii=False)

def safe_path(root: Path, relative: str) -> Path:
    if '\\' in relative or ':' in relative or not relative or '..' in Path(relative).parts or Path(relative).is_absolute(): raise ValueError('Unsafe path')
    root=root.resolve(); target=(root/relative).resolve()
    if target==root or not target.is_relative_to(root): raise ValueError('Unsafe path')
    return target

class DiskLevel(str,Enum):
    NORMAL='NORMAL'; WARNING='WARNING'; RESTRICTED='RESTRICTED'; CRITICAL='CRITICAL'; EMERGENCY='EMERGENCY'

# 원문 9.2 저장공간 보호 (GB = 10**9 bytes). Enforcement per level is not implemented; require_space remains the write guard.
DISK_LEVEL_FLOORS=((15*10**9,DiskLevel.NORMAL),(10*10**9,DiskLevel.WARNING),(5*10**9,DiskLevel.RESTRICTED),(3*10**9,DiskLevel.CRITICAL))

def disk_level(free: int) -> DiskLevel:
    if free<0: raise ValueError('Negative size')
    return next((level for floor,level in DISK_LEVEL_FLOORS if free>=floor),DiskLevel.EMERGENCY)

def require_space(path: Path, minimum: int, incoming: int=0):
    if minimum<0 or incoming<0: raise ValueError('Negative size')
    path=path.resolve()
    while not path.exists(): path=path.parent
    if shutil.disk_usage(path).free < minimum+incoming: raise CoreError(ErrorCode.DISK)

def atomic_create(path: Path, data: bytes, minimum: int):
    require_space(path.parent,minimum,len(data))
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.link(name,path)  # atomic no-overwrite publication on supported filesystems
    finally:
        Path(name).unlink(missing_ok=True)

class State(str,Enum):
    PENDING='PENDING'; RUNNING='RUNNING'; SUCCEEDED='SUCCEEDED'; FAILED='FAILED'; PAUSED='PAUSED'; CANCELLED='CANCELLED'

def transition(current: State, target: State, *, retryable=False) -> State:
    allowed={State.PENDING:{State.RUNNING},State.RUNNING:{State.SUCCEEDED,State.FAILED,State.PAUSED,State.CANCELLED},State.PAUSED:{State.PENDING}}
    if current==State.FAILED and retryable and target==State.PENDING: return target
    if target not in allowed.get(current,set()): raise CoreError(ErrorCode.RECOVERY)
    return target
