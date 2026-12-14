"""Bounded per-operator records and immutable adaptive-study provenance."""
import gzip
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1]
VERSION='ae03/graded-rotating/1.0.0'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(raw):return hashlib.sha256(raw).hexdigest()
def encoded(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def load(path):
    def unique(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(path.read_bytes(),object_pairs_hook=unique,parse_float=str,
        parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def exclusive(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(encoded(obj))
def checked(pin):
    if sha(HERE/'freeze.json')!=pin:raise ValueError('external freeze differs')
    f=load(HERE/'freeze.json')
    if f['version']!=VERSION:raise ValueError('version differs')
    for name,h in f['files_sha256'].items():
        p=Path(name)
        if p.is_absolute() or '..' in p.parts or (HERE/p).is_symlink() or sha(HERE/p)!=h:raise ValueError('frozen source changed:'+name)
    for name,h in load(HERE/'source-binding.json')['owner_files'].items():
        if sha(OWNER/name)!=h:raise ValueError('older owner source changed:'+name)
    return load(HERE/'protocol.json')
def operator_path(index):return HERE/f'results/operators/{index:03d}.json.gz'
def operator_record(index,obj,mode):
    raw=encoded(obj)
    if len(raw)>8388608:raise ValueError('single operator exceeds8MiBcanonical budget')
    path=operator_path(index)
    if mode=='capture':
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as stream:stream.write(gzip.compress(raw,compresslevel=9,mtime=0))
    else:
        with gzip.open(path,'rb') as stream:old=stream.read(8388609)
        if old!=raw:raise ValueError('exact operator replay differs')
    return {'operator_id':index,'path':str(path.relative_to(HERE)),'canonical_bytes':len(raw),
        'canonical_sha256':digest(raw),'gzip_sha256':sha(path),'gzip_bytes':path.stat().st_size}
def read_operator(binding):
    relative=Path(binding['path']);path=HERE/relative
    if relative.is_absolute() or '..' in relative.parts or path.is_symlink() or not path.resolve().is_relative_to(HERE):raise ValueError('operator path escapes')
    if sha(path)!=binding['gzip_sha256'] or path.stat().st_size!=binding['gzip_bytes']:raise ValueError('operator container differs')
    with gzip.open(path,'rb') as stream:raw=stream.read(8388609)
    if len(raw)>8388608 or len(raw)!=binding['canonical_bytes'] or digest(raw)!=binding['canonical_sha256']:raise ValueError('operator canonical identity differs')
    obj=json.loads(raw)
    if encoded(obj)!=raw:raise ValueError('operator canonical encoding differs')
    return obj
