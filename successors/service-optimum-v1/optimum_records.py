import gzip
import io
"""Strict bounded records and externally pinned immutable sources."""
from fractions import Fraction as Q
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='ae03/service-optimum/1.0.0';PARENT=OWNER/'successors/positive-service-v1';ANCHOR=OWNER/'successors/anchored-curves-v1';GATE=OWNER/'successors/momentum-admission-v1';PEAK=OWNER/'successors/efficiency-envelope-v1'
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):
    def unique(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(Path(p).read_bytes(),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
def pack(v):
    if isinstance(v,Q):return str(v)
    if isinstance(v,dict):return {k:pack(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)):return [pack(x) for x in v]
    return v
def encoded(v):return (json.dumps(pack(v),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def write(p,v):
    raw=encoded(v)
    if len(raw)>4194304:raise ValueError('report cap')
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
def checked(pin):
    if sha(HERE/'freeze.json')!=pin:raise ValueError('external freeze pin')
    for base,files in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in files.items():
            p=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p)!=h:raise ValueError('source mismatch:'+n)
    binding=load(HERE/'source-binding.json')
    for n,k in [('freeze.json','parent_freeze_sha256'),('results/study.json','parent_study_sha256'),('results/audit.json','parent_audit_sha256')]:
        if sha(PARENT/n)!=binding[k]:raise ValueError('parent pin')
    return load(HERE/'protocol.json')


def cohort():
    prior=load(PARENT/'results/study.json');accepted=load(PARENT/'results/audit.json');source=load(PEAK/'results/study.json')
    assert prior['status']==accepted['status']=='PASS' and accepted['study_sha256']==sha(PARENT/'results/study.json')
    exposed=[(f,c,q) for f in source['families'] for c in f['caps'] for q in c['queries']]
    assert len(exposed)==len(prior['queries'])==432
    result=[]
    for (f,c,q),old in zip(exposed,prior['queries'],strict=True):
        assert [old[k] for k in ['family','shape','L','epsilon']]==[f['id'],f['shape'],c['L'],q['epsilon']]
        result.append((f,c,q,old))
    return result


def write_covers(path,raw):
    if len(raw)>67108864:raise ValueError('cover payload cap')
    buffer=io.BytesIO()
    with gzip.GzipFile(fileobj=buffer,mode='wb',filename='',mtime=0) as f:f.write(raw)
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(buffer.getvalue())

def read_covers(path):
    with gzip.open(path,'rb') as f:raw=f.read(67108865)
    if len(raw)>67108864:raise ValueError('cover payload cap')
    return raw,json.loads(raw)

def digest(raw):return hashlib.sha256(raw).hexdigest()
