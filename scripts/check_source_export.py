"""Check gitless source on a second already-installed interpreter, with sockets denied."""
import argparse
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
from common import ROOT, write


def check(interpreter):
    receipt={'fresh_installation':False,'gitless':True,'network':'socket and DNS operations denied',
             'source_python':sys.version.split()[0],'commands':[]}
    wrapper="""import runpy,sys,socket
from pathlib import Path
root=Path.cwd();sys.path[:0]=[str(root/'src'),str(root/'scripts')]
class DisabledSocket(socket.socket):
 def __new__(cls,*a,**k):raise RuntimeError('network disabled')
def denied(*a,**k):raise RuntimeError('network disabled')
socket.socket=DisabledSocket;socket.create_connection=denied;socket.getaddrinfo=denied
"""
    with tempfile.TemporaryDirectory(prefix='ae03-source-',dir='/private/tmp') as temp:
        root=Path(temp)/'source';root.mkdir()
        data=subprocess.check_output(['git','archive','HEAD'],cwd=ROOT)
        with tarfile.open(fileobj=io.BytesIO(data)) as t:t.extractall(root,filter='data')
        assert not (root/'.git').exists()
        (root/'_export_tests.py').write_text("import socket,sys,unittest\ntry:socket.socket()\nexcept RuntimeError:pass\nelse:raise AssertionError('network not blocked')\nr=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests/unit'));sys.exit(not r.wasSuccessful())\n")
        commands=[['_export_tests.py'],['scripts/study.py','replay','pilot'],['scripts/study.py','replay','main'],
                  ['scripts/analyze.py','pilot','--check'],['scripts/analyze.py','main','--check'],
                  ['scripts/diagnostics.py','--check'],['scripts/export.py','--check'],['scripts/verify.py']]
        (root/'_export_cli.py').write_text("import runpy,sys\nsys.argv=['propulsion_architectures','evaluate','examples/evaluate.json'];runpy.run_module('propulsion_architectures',run_name='__main__')\n")
        commands.append(['_export_cli.py'])
        for args in commands:
            result=subprocess.run([str(interpreter),'-I','-S','-B','-c',wrapper+'\nsys.argv='+repr(args)+';runpy.run_path(sys.argv[0],run_name="__main__")'],cwd=root,capture_output=True,text=True,timeout=180)
            receipt['commands'].append({'args':args,'exit_code':result.returncode,'output_tail':(result.stdout+result.stderr)[-1800:]})
            if result.returncode:
                receipt['status']='FAIL';write('docs/results/2026/11-04/source-export-v2-failure.json',receipt)
                raise ValueError(receipt['commands'][-1])
        legacy=Path(temp)/'v1';legacy.mkdir()
        with tarfile.open(root/'experiments/history/v1-source.tar.gz','r:gz') as t:t.extractall(legacy,filter='data')
        for stage in ('pilot','main'):
            args=['scripts/study.py','replay',stage]
            result=subprocess.run([str(interpreter),'-I','-S','-B','-c',wrapper+'\nsys.argv='+repr(args)+';runpy.run_path(sys.argv[0],run_name="__main__")'],cwd=legacy,capture_output=True,text=True,timeout=180)
            receipt['commands'].append({'legacy_v1':True,'args':args,'exit_code':result.returncode,'output_tail':(result.stdout+result.stderr)[-1500:]})
            if result.returncode:raise ValueError(receipt['commands'][-1])
    receipt.update(status='PASS',temporary_resources_removed=True,
        target_python=subprocess.check_output([str(interpreter),'--version'],text=True).strip(),
        source_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        original_v1_source_replayed=True,
        proof='Current v2 and original v1 source replayed. All discrete values exact; floats within 2e-12 normalized. Figures/tables and exchange files checked. No fresh install or empirical validation.')
    write('docs/results/2026/11-04/source-export-v2.json',receipt)
    print(json.dumps({k:v for k,v in receipt.items() if k!='commands'}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--python',type=Path,required=True);check(p.parse_args().python)
