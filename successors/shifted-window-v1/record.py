"""Externally pinned immutable source/phase records;old proofs stay in place."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
STAGE=Path(__file__).resolve().parent;OWNER=STAGE.parents[1];VERSION='ae03/shifted-window/1.0.0'
def pack(x):
    if isinstance(x,Q):return str(x)
    if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
    return [pack(v) for v in x] if isinstance(x,(list,tuple)) else x
def encoded(obj):return (json.dumps(pack(obj),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def digest(obj):return hashlib.sha256(encoded(obj)).hexdigest()
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(path):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate key:'+k)
            d[k]=v
        return d
    return json.loads(Path(path).read_bytes(),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def write(path,obj):
    path=Path(path);raw=encoded(obj)
    if len(raw)>8388608:raise ValueError('report cap')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
def checked(pin):
    if sha(STAGE/'freeze.json')!=pin:raise ValueError('external freeze pin')
    for base,bindings in [(STAGE,load(STAGE/'freeze.json')['files_sha256']),(OWNER,load(STAGE/'source-binding.json')['owner_files'])]:
        for name,h in bindings.items():
            path=base/name
            if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or sha(path)!=h:raise ValueError('source/path:'+name)
    p=load(STAGE/'protocol.json')
    if p['version']!=VERSION:raise ValueError('version')
    return p
def parent(p):
    for label,s in p['sources'].items():
        path=OWNER/s['path']
        if path.is_symlink() or not path.resolve().is_relative_to(OWNER) or sha(path)!=s['sha256']:raise ValueError('named producer:'+label)
    d=load(OWNER/p['sources']['parent_study']['path']);a=load(OWNER/p['sources']['parent_audit']['path'])
    if d['status']!=a['status'] or a['status']!='PASS' or d['counts']!=a['counts'] or a['study_sha256']!=p['sources']['parent_study']['sha256']:raise ValueError('accepted source audit')
    if (len(d['views']),len(d['queries']),len(d['thresholds']))!=(26,156,468):raise ValueError('complete source cohort')
    return d
