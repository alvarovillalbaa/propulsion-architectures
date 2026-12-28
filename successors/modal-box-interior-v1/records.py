"""Strict records and explicit reuse of the pinned independent legacy auditor."""
from fractions import Fraction as Q
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];PARENT=OWNER/'successors/modal-consistency-v1';VERSION='ae03/modal-box-interior/1.0.0'
_legacy_modules=None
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
    b=encoded(obj)
    if len(b)>4194304:raise ValueError('4MiB report cap')
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)


def legacy_modules():
    global _legacy_modules
    if _legacy_modules is not None:return _legacy_modules
    def module(name,path):
        spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
    parent_record=module('_box_interior_legacy_record',PARENT/'record.py');previous=sys.modules.get('record')
    try:
        sys.modules['record']=parent_record;parent_audit=module('_box_interior_legacy_audit',PARENT/'audit.py')
    finally:
        if previous is None:sys.modules.pop('record',None)
        else:sys.modules['record']=previous
    _legacy_modules=(parent_record,parent_audit);return _legacy_modules


def parent():
    inp=load(HERE/'inputs.json');p=PARENT/'results'
    assert sha(PARENT/'freeze.json')==inp['parent_freeze_sha256'] and sha(p/'study.json')==inp['parent_study_sha256'] and sha(p/'audit.json')==inp['parent_audit_sha256']
    data=load(p/'study.json');receipt=load(p/'audit.json');old_record,old_audit=legacy_modules()
    reconstructed=old_audit.verify(data,inp['parent_freeze_sha256'])
    assert old_record.encoded(reconstructed)==old_record.encoded(receipt)
    assert data['status']==receipt['status']=='PASS' and len(data['source_cases'])==35 and len(data['boxes'])==70 and len(data['vertices'])==560
    assert data['counts']['box_statuses']=={'ALL_READOUTS_PHYSICAL_CERTIFIED':31,'HAS_INCOMPATIBLE_CORNER':34,'INTERIOR_NOT_CERTIFIED':5}
    assert not any(v['status'].startswith('UNRESOLVED') for v in data['vertices'])
    return data


def checked(pin):
    if sha(HERE/'freeze.json')!=pin:raise ValueError('external freeze')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in mapping.items():
            p=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p)!=h:raise ValueError('frozen source/path:'+n)
    return load(HERE/'protocol.json')
