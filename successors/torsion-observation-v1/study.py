"""Exclusive capture of torsion-observation geometry and inverse diagnostics."""
import argparse
import importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='ae03/torsion-observation/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json',
       'observe.py','reference.py','audit.py','study.py','tests/unit/test_observe.py')
spec=importlib.util.spec_from_file_location('torsion_frozen_evidence_io',HERE.parent/'blade-identifiability-v1/study.py')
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
    raw=(OWNER/'successors/blade-identifiability-v1/results/study.json').read_bytes()
    audit=load((OWNER/'successors/blade-identifiability-v1/results/independent.json').read_bytes())
    if audit['status']!='PASS' or audit['study_sha256']!=sha(raw):raise ValueError('parent information audit not admitted')
    return (load((OWNER/'successors/centrifugal-stiffening-v1/card.json').read_bytes()),
            load((HERE/'protocol.json').read_bytes()),load(raw),audit)


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze digest differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen source drift:'+rel)
    return sources()


def source_pair(primary,audit,nu,basis):
    if basis=='FE128':
        rows=[r for r in primary['FE_sensitivities'] if r['nu']==nu and r['elements']==128]
        pair=next(r for r in primary['FE_inverse_pairs'] if r['nu']==nu and r['elements']==128)
    elif basis=='polynomial24':
        rows=[r for r in audit['reference_sensitivities'] if r['nu']==nu and r['order']==24]
        pair=next(r for r in audit['reference_inverse_pairs'] if r['nu']==nu and r['order']==24)
    else:raise ValueError('unknown exposed parent space')
    rows=sorted(rows,key=lambda r:r['harmonic'])
    if [r['harmonic'] for r in rows]!=[2,3]:raise ValueError('incomplete parent crossing derivatives')
    return rows,pair


def build(digest):
    import observe
    card,p,parent,audit=checked(digest);sections=[];frequencies=[];designs=[]
    for n in p['Saint_Venant_series_terms']:
        try:sections.append(observe.section(card,n))
        except Exception as exc:sections.append({'terms':n,'retained_failure':type(exc).__name__+':'+str(exc)})
    for nu in p['poisson_ratios']:
        for section in sections:
            try:frequencies.append({'nu':nu,'terms':section['terms'],'prediction':observe.frequency(card,nu,section)})
            except Exception as exc:frequencies.append({'nu':nu,'terms':section['terms'],'retained_failure':type(exc).__name__+':'+str(exc)})
        for basis in p['source_sensitivity_spaces']:
            try:
                rows,old=source_pair(parent,audit,nu,basis)
                designs.append({'nu':nu,'parent_space':basis,'parent_sensitivities_exact':[r['log_sigma_sensitivity_exact'] for r in rows],
                                'design':observe.augmented(*(r['log_sigma_sensitivity_exact'] for r in rows),nu,p['authored_log_frequency_budgets'],p['authored_log_Q_budgets'])})
            except Exception as exc:designs.append({'nu':nu,'parent_space':basis,'retained_failure':type(exc).__name__+':'+str(exc)})
    checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),
            'pi_certificate':observe.pi_certificate(),'sections':sections,'torsional_predictions':frequencies,'augmented_designs':designs,
            'known_Q_group_rank':3,'common_absolute_scale_identified':False,'free_logQ_geometry_ambiguity_retained':True,
            'material_parameters_identified':False,'empirical_validation':False,'physical_confidence_intervals':False,
            'coupled_spinning_torsion_model':False,'control_authority':'none','proof_limits':p['limits'],
            'units':{'torsion_frequency':'Hz','J_and_Ip':'m^4','Q':'1/m^2','log_errors_and_sensitivities':'dimensionless local perturbations'}}


def audit(digest,study_sha):
    import audit as independent
    card,p,parent,parent_audit=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study digest differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report identity differs')
    out=independent.check(report,card,p,parent,parent_audit);checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'study_sha256':study_sha,**out}


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for key in ['freeze','study','audit']:p.add_argument('--'+key+'-sha256')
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
        if sha(raw)!=(a.study_sha256 if a.action=='replay' else a.audit_sha256):raise ValueError('first output digest differs')
        out=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(out):raise ValueError('exact replay differs')
        print('PASS exact '+a.action+' bytes '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
