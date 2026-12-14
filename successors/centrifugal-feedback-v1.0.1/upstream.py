"""Read-only, source-bound constitutive and exact finite-matrix primitives."""
import importlib.util
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parent.parent/'axial-torsion-v1'
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    out=importlib.util.module_from_spec(spec);spec.loader.exec_module(out);return out
old=module('feedback_axial_upstream',BASE/'upstream.py')
I,PI,solver,reference,parameters=old.I,old.PI,old.solver,old.reference,old.parameters
axial_dynamics=module('feedback_axial_dynamics',BASE/'dynamics.py')
axial_reference=module('feedback_axial_reference',BASE/'reference.py')
trig_box=reference.trig_box

