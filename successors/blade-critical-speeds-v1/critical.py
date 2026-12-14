"""Continuous-in-spin finite-element harmonic-crossing count and localization."""
from decimal import Decimal as D,localcontext,Context,ROUND_HALF_EVEN
import importlib.util
from functools import lru_cache
from pathlib import Path


def context():return Context(prec=80,rounding=ROUND_HALF_EVEN,Emin=-999999,Emax=999999)
def text(x):return '0' if x==0 else format(x,'.50E')


@lru_cache(maxsize=1)
def parent():
    p=Path(__file__).resolve().parent.parent/'blade-modes-v1/modal.py'
    spec=importlib.util.spec_from_file_location('frozen_flap_FE',p)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def _indexed_brackets(Kb,B,cap,rank_limit=None):
    """Inertia of Kb-kappa*B counts all positive roots up to the cap."""
    old=parent();cap=D(cap)
    if not cap.is_finite() or cap<=0:raise ValueError('positive finite cap required')
    initial=old.factor(Kb,B,D(0))[2]
    if initial!=0:raise ValueError('positive definite bending metric required')
    end=old.factor(Kb,B,cap)[2]
    if rank_limit is not None and end>rank_limit:raise ValueError('root budget exceeded')
    brackets=[]
    for rank in range(1,end+1):
        lo,hi=D(0),cap
        for _ in range(160):
            for fraction in (D('.5'),D('.375'),D('.625'),D('.3125'),D('.6875')):
                mid=lo+fraction*(hi-lo)
                try:count=old.factor(Kb,B,mid)[2];break
                except ArithmeticError:continue
            else:raise ArithmeticError('all alternative inertia split points ambiguous')
            if count<rank:lo=mid
            else:hi=mid
            if hi-lo<=D('1e-26')*max(1,mid):break
        else:raise ArithmeticError('critical-parameter bisection exhausted')
        brackets.append((lo,hi,old.factor(Kb,B,lo)[2],old.factor(Kb,B,hi)[2]))
    return initial,end,brackets


def indexed_brackets(Kb,B,cap,rank_limit=None):
    with localcontext(context()):return _indexed_brackets(Kb,B,cap,rank_limit)


def overlaps(vector,elements):
    old=parent().helpers();h=D(1)/elements;uniform=triangle=D(0)
    for e in range(elements):
        a,b,c,d=vector[2*e:2*e+4]
        p=[a,h*b,-3*a-2*h*b+3*c-h*d,2*a+h*b-2*c+h*d]
        uniform+=h*old.integrate(p)
        triangle+=h*old.integrate(old.multiply([2*D(e)/elements,2*h],p))
    return uniform,triangle


def solve(eta,kappa_cap,elements,harmonic,omega_scale):
    with localcontext(context()):
        if type(harmonic) is not int or harmonic not in (1,2,3):raise ValueError('harmonics1..3 required')
        eta,cap,scale=D(eta),D(kappa_cap),D(omega_scale);old=parent()
        if not all(v.is_finite() for v in (eta,cap,scale)) or eta<0 or cap<=0 or scale<=0:raise ValueError('finite nonnegative hub and positive cap/scale required')
        _,M,Kb,G=old.assemble(eta,D(1),elements)
        B=[{j:D(harmonic*harmonic)*old.value(M,i,j)-old.value(G,i,j) for j in row} for i,row in enumerate(Kb)]
        initial,end,brackets=indexed_brackets(Kb,B,cap)
        roots=[]
        for rank,(lo,hi,nlo,nhi) in enumerate(brackets,1):
            if nhi-nlo!=1:raise ArithmeticError('repeated-pole eigenspace requires separate treatment')
            factor=old.factor(Kb,B,lo-(hi-lo));x=[]
            for node in range(1,elements+1):s=D(node)/elements;x.extend((s*s,2*s))
            for _ in range(4):
                x=old.solve_factor(factor,old.product(M,x));norm=old.dot(x,old.product(M,x)).sqrt();x=[v/norm for v in x]
            if x[-2]<0:x=[-v for v in x]
            kb,bx=old.product(Kb,x),old.product(B,x)
            denominator=old.dot(x,bx)
            if denominator<=0:raise ArithmeticError('positive critical reciprocal metric required')
            kappa=old.dot(x,kb)/denominator
            if not lo<=kappa<=hi:raise ArithmeticError('critical Rayleigh quotient outside indexed bracket')
            residual=max(abs(a-kappa*b) for a,b in zip(kb,bx))/max(D(1),max(abs(v) for v in kb),max(abs(kappa*v) for v in bx))
            if residual>D('1e-25'):raise ArithmeticError('critical weak residual gate failed')
            full=[D(0),D(0),*x];u,t=overlaps(full,elements)
            rpm=60*kappa.sqrt()*scale/(2*old.PI)
            roots.append({'rank':rank,'kappa':text(kappa),'kappa_bracket':[text(lo),text(hi)],
                          'inertia_at_bracket':[nlo,nhi],'rpm':text(rpm),
                          'rpm_bracket':[text(60*z.sqrt()*scale/(2*old.PI)) for z in (lo,hi)],
                          'frequency_Hz':text(D(harmonic)*rpm/60),'mass_norm':text(old.dot(x,old.product(M,x))),
                          'bending_form':text(old.dot(x,kb)),'geometric_form_unit_kappa':text(old.dot(x,old.product(G,x))),
                          'normalized_weak_residual':text(residual),'vector':[text(v) for v in full],
                          'quarter_span_shape':[text(full[2*(j*elements//4)]) for j in range(5)] if elements%4==0 else None,
                          'uniform_load_overlap':text(u),'outward_triangular_load_overlap':text(t),
                          'uniform_overlap_numerically_nonzero':abs(u)>D('1e-12'),
                          'triangular_overlap_numerically_nonzero':abs(t)>D('1e-12')})
        return {'harmonic':harmonic,'elements':elements,'free_DOF':2*elements,'eta':text(eta),
                'kappa_cap':text(cap),'inertia_at_zero':initial,'inertia_at_cap':end,
                'crossings_count_with_multiplicity':end,'roots':roots,
                'count_scope':'All positive critical parameters through the cap in this finite basis; arithmetic inertia evidence, no continuum certificate',
                'empirical_validation':False,'control_authority':'none'}
