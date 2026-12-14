"""Strict immutable records and complete retained-curve source specifications."""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

STAGE=Path(__file__).resolve().parent;OWNER=STAGE.parents[1];ROOT=OWNER.parent
VERSION='ae03/measurement-dependencies/1.0.0'


def load(path):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(Path(path).read_bytes(),object_pairs_hook=unique,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))


def pack(x):
    if isinstance(x,F):return str(x)
    if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [pack(v) for v in x]
    return x


def encoded(x):return (json.dumps(pack(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path,obj):
    path=Path(path);raw=encoded(obj)
    if len(raw)>8388608:raise ValueError('bounded report')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)


def specifications():
    rows=[]
    for kind,parent in [('static','uiuc-static-v1'),('advancing','advancing-propeller-v1')]:
        base=OWNER/'successors'/parent
        for c in load(base/'requests.json')['curves']:
            rows.append({**c,'kind':kind,'path':str((base/'raw'/(c['id']+'.txt')).relative_to(OWNER))})
    if len(rows)!=9:raise ValueError('complete source specifications')
    return rows


def checked(pin):
    if sha(STAGE/'freeze.json')!=pin:raise ValueError('external freeze')
    binding=load(STAGE/'source-binding.json')
    for base,mapping in [(STAGE,load(STAGE/'freeze.json')['files_sha256']),(OWNER,binding['owner_files'])]:
        for n,h in mapping.items():
            path=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or sha(path)!=h:raise ValueError('pinned file:'+n)
    return load(STAGE/'protocol.json')
