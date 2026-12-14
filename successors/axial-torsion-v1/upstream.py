"""Pinned quasistatic constitutive arithmetic and point interpolation, read-only."""
import importlib.util
from pathlib import Path
import sys
from fractions import Fraction as F

BASE=Path(__file__).resolve().parent.parent/'prestressed-torsion-v1.0.1'
sys.path.append(str(BASE))
spec=importlib.util.spec_from_file_location('axial_retained_reference',BASE/'reference.py')
reference=importlib.util.module_from_spec(spec);spec.loader.exec_module(reference)
solver=reference.solver
I,PI=reference.I,reference.PI


def parameters(card,section,nu,rpm,pitch):
    par=reference.parameters(card,section,nu,rpm,pitch)
    A=F(card['geometry']['chord_m'])*F(card['geometry']['thickness_m'])
    par['d']=par['Ip']/(A*par['L']*par['L'])
    par['chi']=I(2*(1+F(nu))*par['Ip'])/I(section['J_lower_exact'],section['J_upper_exact'])
    return par
