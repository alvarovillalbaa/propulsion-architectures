"""Corrective registration and raw-source/first-result preservation."""
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent; OWNER = HERE.parents[1]; ORIGINAL = OWNER/'successors/geometry-source-v1'
sys.path.insert(0, str(ORIGINAL))
import record
VERSION = 'ae03/geometry-source/1.0.1'


def checked(pin, acquisition):
    if record.sha(HERE/'freeze.json') != pin: raise ValueError('external corrective freeze')
    for base, files in [(HERE, record.load(HERE/'freeze.json')['files_sha256']), (OWNER, record.load(HERE/'source-binding.json')['owner_files'])]:
        for n, h in files.items():
            if record.sha(record.confined(base, n)) != h: raise ValueError('corrective binding drift:'+n)
    original_pin = record.load(HERE/'protocol.json')['original_freeze_sha256']
    record.checked(original_pin, acquisition)
    return record.load(HERE/'protocol.json')


def module(name, filename):
    sp = importlib.util.spec_from_file_location(name, ORIGINAL/filename); out = importlib.util.module_from_spec(sp); sp.loader.exec_module(out)
    return out
