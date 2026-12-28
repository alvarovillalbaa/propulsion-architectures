"""Strict transitive source bindings and exposed modal data intake only."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='ae03/modal-consistency/1.0.0'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(p):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(Path(p).read_bytes(),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))


def pack(x):
    if isinstance(x,Q):return str(x)
    if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [pack(v) for v in x]
    return x
def encoded(x):return (json.dumps(pack(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def digest(x):return hashlib.sha256(encoded(x)).hexdigest()


def write(p,obj):
    raw=encoded(obj)
    if len(raw)>4194304:raise ValueError('4MiB report cap')
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)


def source(inp):
    base=OWNER/'successors/root-inertia-v1/results';recent=OWNER/'successors/two-mode-inference-v1/results'
    assert sha(base/'study.json')==inp['parent_study_sha256'] and sha(base/'audit.json')==inp['parent_audit_sha256']
    assert sha(recent/'study.json')==inp['two_mode_study_sha256'] and sha(recent/'audit.json')==inp['two_mode_audit_sha256']
    parent=load(base/'study.json');audit=load(base/'audit.json');two=load(recent/'study.json')
    assert parent['status']==audit['status']==two['status']=='PASS' and len(parent['rows'])==len(two['cases'])==35
    rows=[]
    for i,(r,t) in enumerate(zip(parent['rows'],two['cases'],strict=True)):
        k,mu=r['kappa_exact'],r['mu_exact'];betas=[m['beta_exact'] for m in r['modes'][:2]]
        assert k==t['kappa'] and mu==t['mu'] and betas==t['core']['beta_source_intervals'] and Q(k)>0 and Q(mu)>=0
        rows.append({'case_id':'parent-row:'+str(i),'parent_row':i,'kappa':k,'mu':mu,'source_beta_intervals':betas,'parent_row_sha256':digest(r)})
    return rows


def checked(pin):
    if sha(HERE/'freeze.json')!=pin:raise ValueError('external freeze')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in mapping.items():
            p=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p)!=h:raise ValueError('frozen source/path:'+n)
    return load(HERE/'protocol.json')
