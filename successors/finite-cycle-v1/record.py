"""Strict immutable records and accepted, unchanged source norm/spectral evidence."""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; OWNER=HERE.parents[1]; VERSION='ae03/finite-cycle/1.0.0'
PINS={
 'successors/sine-onset-v1/freeze.json':'b32f849f595e3ba837bca9f6c6b15e719d2b1f9affb4817ce4cadfc683614226',
 'successors/sine-onset-v1/results/study.json':'8ff7c94d72154a6d7e4cd1cd3aa3f30607a10c9725971ee66f367c887c5411ec',
 'successors/sine-onset-v1/results/audit.json':'663a7b40186b00fbbade762ee8385e2e0017ce3474b432e6c002672a8917d01d',
 'successors/bending-dynamics-v1/results/study.json':'64e69c2f635101ac7941a75fb91c6b89207f1ddb5062fe9ff6f297fde78797cc',
 'successors/bending-dynamics-v1/results/audit.json':'bf8c8b7e224bbba16e21e24ca286cc05059c0267c2c8b79f0ac42d4148226cca'}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def pack(x):
    if isinstance(x,F): return str(x)
    if isinstance(x,dict): return {k:pack(v) for k,v in x.items()}
    return [pack(v) for v in x] if isinstance(x,(list,tuple)) else x
def encoded(x): return (json.dumps(pack(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def digest(x): return hashlib.sha256(encoded(x)).hexdigest()
def decode(raw):
    def unique(items):
        d={}
        for k,v in items:
            if k in d: raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def load(p): return decode(p.read_bytes())
def write(p,obj):
    raw=encoded(obj)
    if len(raw)>8388608: raise ValueError('8MiB report cap')
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f: f.write(raw)
def parents():
    for n,h in PINS.items():
        if sha(OWNER/n)!=h: raise ValueError('source identity:'+n)
    s=load(OWNER/'successors/sine-onset-v1/results/study.json');a=load(OWNER/'successors/sine-onset-v1/results/audit.json')
    d=load(OWNER/'successors/bending-dynamics-v1/results/study.json');b=load(OWNER/'successors/bending-dynamics-v1/results/audit.json')
    if s['status']!=a['status'] or s['status']!='PASS' or d['status']!=b['status'] or d['status']!='PASS' or a['study_sha256']!=PINS['successors/sine-onset-v1/results/study.json'] or b['study_sha256']!=PINS['successors/bending-dynamics-v1/results/study.json']: raise ValueError('accepted parent audits')
    if (len(s['views']),len(s['queries']),len(s['decisions']))!=(26,156,468): raise ValueError('complete source cohort')
    return s,d
def checked(pin):
    if sha(HERE/'freeze.json')!=pin: raise ValueError('external freeze identity')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in mapping.items():
            p=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p)!=h: raise ValueError('source/path identity:'+n)
    return load(HERE/'protocol.json')
