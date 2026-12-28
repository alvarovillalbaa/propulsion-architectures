"""Strict bounded records, canonical compressed tapes and frozen source pins."""
import gzip
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='ae03/rotating-extrema/1.0.0'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(raw):return hashlib.sha256(raw).hexdigest()
def load(path):
    def unique(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(path.read_bytes(),object_pairs_hook=unique,parse_float=str,
        parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def encoded(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def exclusive(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(encoded(obj))
def tape(path,obj):
    raw=encoded(obj)
    if len(raw)>8388608:raise ValueError('canonical tape exceeds8MiB')
    with path.open('xb') as stream:stream.write(gzip.compress(raw,compresslevel=9,mtime=0))
    return {'canonical_bytes':len(raw),'canonical_sha256':digest(raw),'gzip_sha256':sha(path)}
def read_tape(path):
    with gzip.open(path,'rb') as stream:raw=stream.read(8388609)
    if len(raw)>8388608:raise ValueError('canonical tape exceeds8MiB')
    obj=json.loads(raw)
    if encoded(obj)!=raw:raise ValueError('noncanonical tape')
    return raw,obj
def checked(pin):
    if sha(HERE/'freeze.json')!=pin:raise ValueError('external freeze differs')
    f=load(HERE/'freeze.json')
    if f['version']!=VERSION:raise ValueError('wrong version')
    for name,h in f['files_sha256'].items():
        p=Path(name)
        if p.is_absolute() or '..' in p.parts or (HERE/p).is_symlink() or sha(HERE/p)!=h:raise ValueError('frozen stage changed:'+name)
    for name,h in load(HERE/'source-binding.json')['owner_files'].items():
        if sha(OWNER/name)!=h:raise ValueError('old source changed:'+name)
    return load(HERE/'protocol.json')
