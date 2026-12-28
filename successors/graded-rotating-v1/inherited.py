"""Execute only pinned repository-owned parent numerical APIs, without copies."""
import importlib.util
from pathlib import Path
import sys
import record

PARENT=record.OWNER/'successors/rotating-extrema-v1'
PINS={'analytic.py':'0914a3f5424ee8e599f96975f2168b4a8075938e606d753305ff1ff0e0ec53cb',
    'solver.py':'55357c7db63fca57d4851635a073471857b3a4ef15b2f4607ceb8259a4998e5c',
    'audit.py':'6330af2b7a4048980de52f91659ae6f142115349a4e3e23bd6360bb42e707a00'}
if record.HERE!=Path(__file__).resolve().parent:raise ValueError('unexpected record module origin')
def pinned(name,module_name):
    path=PARENT/name;raw=path.read_bytes()
    if record.digest(raw)!=PINS[name]:raise ValueError('pinned inherited API changed:'+name)
    if module_name in sys.modules:
        module=sys.modules[module_name]
        if Path(module.__file__).resolve()!=path.resolve():raise ValueError('inherited module name already belongs to another source')
        return module
    spec=importlib.util.spec_from_file_location(module_name,path);module=importlib.util.module_from_spec(spec)
    sys.modules[module_name]=module
    exec(compile(raw,str(path),'exec'),module.__dict__)
    return module
analytic=pinned('analytic.py','analytic')
def primary_api():return pinned('solver.py','_graded_parent_primary')
def secondary_api():return pinned('audit.py','_graded_parent_secondary')
I,Influence=analytic.I,analytic.Influence
