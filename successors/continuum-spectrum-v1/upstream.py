"""Pinned two-field static enclosures and inherited directed scalar arithmetic."""
import importlib.util
from pathlib import Path

BASE=Path(__file__).resolve().parent.parent/'centrifugal-feedback-v1.0.2'
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    out=importlib.util.module_from_spec(spec);spec.loader.exec_module(out);return out
AXIAL=BASE.parent/'axial-torsion-v1'
old=module('continuum_axial_upstream',AXIAL/'upstream.py')
I,PI,reference=old.I,old.PI,old.reference
trig_box,solver=reference.trig_box,old.solver
axial_dynamics=module('continuum_axial_dynamics',AXIAL/'dynamics.py')
axial_reference=module('continuum_axial_reference',AXIAL/'reference.py')
feedback_bounds=module('continuum_feedback_bounds',BASE/'bounds.py')
feedback_control=module('continuum_feedback_control',BASE/'control.py')
def parameters(card,section,*key):return feedback_bounds.parameters(old.parameters(card,section,*key))

