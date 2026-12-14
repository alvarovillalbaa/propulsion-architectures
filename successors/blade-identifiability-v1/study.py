"""Source-sealed material-group identifiability from exposed shear crossings."""
import argparse
from copy import deepcopy
from decimal import Decimal as D
from fractions import Fraction as F
import importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='ae03/blade-identifiability/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json',
       'identify.py','reference.py','audit.py','study.py','tests/unit/test_identify.py')
spec=importlib.util.spec_from_file_location('identify_frozen_evidence_io',HERE.parent/'blade-shear-v1/study.py')
io=importlib.util.module_from_spec(spec)
spec.loader.exec_module(io)
sha,encoded,load,exclusive=io.sha,io.encoded,io.load,io.exclusive


def sources():
    for rel,b in load((HERE/'source-contract.json').read_bytes())['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='successors':raise ValueError('unconfined source path')
        p=(OWNER/p).resolve()
        if not p.is_relative_to(OWNER):raise ValueError('source escape')
        raw=p.read_bytes()
        if sha(raw)!=b['sha256'] or len(raw)!=b['bytes']:raise ValueError('upstream drift:'+rel)
    raw=(OWNER/'successors/blade-shear-v1/results/study.json').read_bytes()
    parent_audit=load((OWNER/'successors/blade-shear-v1/results/independent.json').read_bytes())
    if parent_audit['status']!='PASS' or parent_audit['study_sha256']!=sha(raw):raise ValueError('parent shear audit not admitted')
    return (load((OWNER/'successors/centrifugal-stiffening-v1/card.json').read_bytes()),
            load((HERE/'protocol.json').read_bytes()),load(raw),parent_audit)


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze hash differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen source drift:'+rel)
    return sources()


def parent_case(parent,nu,n,h):
    return next(row for row in parent['roots'] if row['nu']==nu and row['elements']==n and row['harmonic']==h)


def similarities(card,protocol):
    import identify as i
    output=[]
    for nu in protocol['poisson_ratios']:
        eta,_,scale=i.e.r.spectral.physical(card,'3000');tau,sigma=i.e.parameters(card,nu,protocol['shear_factor'])
        for name,Efactor,rhofactor,ratio in [('common-half','1/2','1/2','1'),('common-double','2','2','1'),('stiffness-four','4','1','2'),('density-four','1','4','1/2')]:
            transformed=deepcopy(card)
            for field,factor in [('youngs_modulus_Pa',Efactor),('density_kg_m3',rhofactor)]:
                transformed['material'][field]=str(F(card['material'][field])*F(factor))
            eta2,_,scale2=i.e.r.spectral.physical(transformed,'3000');tau2,sigma2=i.e.parameters(transformed,nu,protocol['shear_factor'])
            output.append({'nu':nu,'name':name,'E_and_G_multiplier_exact':Efactor,'rho_multiplier_exact':rhofactor,
                           'eta_tau_sigma_invariant':(eta,tau,sigma)==(eta2,tau2,sigma2),
                           'scale_squared_ratio_exact':str(scale2/scale),'RPM_ratio_exact':ratio,
                           'control_kind':'exact operator-parameter similarity;no transformed eigen solve or measured card'})
    left=i.e.parameters(card,'1/3','5/6');right=i.e.parameters(card,'1/4','25/32')
    return {'scaling_controls':output,'reciprocal_shear_factor_control':{'left_nu':'1/3','left_kappa_s':'5/6','right_nu':'1/4','right_kappa_s':'25/32','left_tau_sigma_exact':list(map(str,left)),'right_tau_sigma_exact':list(map(str,right)),'identical':left==right}}


def build(digest):
    import identify
    card,p,parent,_=checked(digest);cases=[];pairs=[]
    for nu in p['poisson_ratios']:
        for n in p['FE_elements']:
            group=[]
            for h in p['harmonics']:
                try:
                    row=identify.fe_sensitivity(card,nu,p['shear_factor'],parent_case(parent,nu,n,h));cases.append(row);group.append(row)
                except Exception as exc:cases.append({'nu':nu,'elements':n,'harmonic':h,'retained_failure':type(exc).__name__+':'+str(exc)})
            try:
                if len(group)!=2:raise ArithmeticError('missing derivative in inverse pair')
                pairs.append({'nu':nu,'elements':n,'inverse':identify.pair(*(r['log_sigma_sensitivity_exact'] for r in group),nu,p['authored_log_RPM_error_budgets'])})
            except Exception as exc:pairs.append({'nu':nu,'elements':n,'retained_failure':type(exc).__name__+':'+str(exc)})
    controls=similarities(card,p);checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),
            'FE_sensitivities':cases,'FE_inverse_pairs':pairs,'structural_controls':controls,
            'structural_scale_ambiguity_proved_for_model':True,'shear_factor_modulus_ambiguity_proved_for_model':True,
            'material_parameters_identified':False,'empirical_validation':False,'physical_confidence_intervals':False,
            'continuum_sensitivity_error_certified':False,'control_authority':'none','proof_limits':p['limits'],
            'units':{'crossing':'RPM','log_sensitivity':'dimensionless','log_error_budget':'dimensionless','nu_error':'dimensionless local linearization'}}


def audit(digest,study_sha):
    import audit as independent
    card,p,parent,parent_audit=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study hash differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report identity differs')
    out=independent.check(report,card,p,parent,parent_audit);checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'study_sha256':study_sha,**out}


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for name in ['freeze','study','audit']:p.add_argument('--'+name+'-sha256')
    a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists;cannot seal')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha((HERE/n).read_bytes()) for n in FILES}}))
    elif a.action in ['capture','audit']:
        checked(a.freeze_sha256);exclusive(HERE/('results/first-attempt.json' if a.action=='capture' else 'results/first-audit-attempt.json'),{'action':a.action,'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256})
        out=build(a.freeze_sha256) if a.action=='capture' else audit(a.freeze_sha256,a.study_sha256)
        print(exclusive(HERE/('results/study.json' if a.action=='capture' else 'results/independent.json'),out));return int(a.action=='audit' and out['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if a.action=='replay' else 'results/independent.json')).read_bytes()
        if sha(raw)!=(a.study_sha256 if a.action=='replay' else a.audit_sha256):raise ValueError('first output differs')
        out=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(out):raise ValueError('exact replay differs')
        print('PASS exact '+a.action+' bytes '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
