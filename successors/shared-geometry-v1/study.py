"""Exclusive frozen capture and exact replay for shared geometry analysis."""
import argparse
import importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1]
VERSION='ae03/shared-geometry/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','geometry.py','reference.py','audit.py','study.py','tests/unit/test_geometry.py')
spec=importlib.util.spec_from_file_location('shared_geometry_evidence_io',HERE.parent/'torsion-observation-v1/study.py')
io=importlib.util.module_from_spec(spec);spec.loader.exec_module(io)
sha,encoded,load,exclusive=io.sha,io.encoded,io.load,io.exclusive


def sources():
    for rel,b in load((HERE/'source-contract.json').read_bytes())['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='successors':raise ValueError('unconfined source')
        p=(OWNER/p).resolve()
        if not p.is_relative_to(OWNER):raise ValueError('source escape')
        raw=p.read_bytes()
        if sha(raw)!=b['sha256'] or len(raw)!=b['bytes']:raise ValueError('upstream drift:'+rel)
    card,_,parent,parent_audit=io.sources()
    prior=load((HERE.parent/'torsion-observation-v1/results/independent.json').read_bytes())
    if prior['status']!='PASS':raise ValueError('torsion parent not admitted')
    return card,load((HERE/'protocol.json').read_bytes()),(parent,parent_audit)


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze digest differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen source drift:'+rel)
    return sources()


def build(digest):
    import geometry as g
    import reference as r
    card,p,parents=checked(digest);rows=[];sections=[];designs=[]
    for source in parents[0]['FE_sensitivities']:
        try:rows.append(g.fe_geometry(card,source['nu'],p['shear_factor'],source))
        except Exception as exc:rows.append(dict(nu=source['nu'],elements=source['elements'],harmonic=source['harmonic'],retained_failure=type(exc).__name__+':'+str(exc)))
    for n in p['Saint_Venant_terms']:
        try:sections.append(g.torsion_shape(card,n))
        except Exception as exc:sections.append(dict(terms=n,retained_failure=type(exc).__name__+':'+str(exc)))
    for nu in p['poisson_ratios']:
        for basis in p['source_spaces']:
            try:
                if basis=='FE128':pair=sorted([x for x in rows if x['nu']==nu and x['elements']==128],key=lambda x:x['harmonic'])
                else:pair=[r.polynomial_geometry(card,nu,p['shear_factor'],x) for x in sorted(parents[1]['reference_sensitivities'],key=lambda x:x['harmonic']) if x['nu']==nu and x['order']==24]
                H=[pair[0]['geometry_row_exact'],pair[1]['geometry_row_exact'],sections[0]['geometry_row_exact']]
                designs.append(dict(nu=nu,parent_space=basis,design=g.design(pair[0]['s_exact'],pair[1]['s_exact'],nu,H,p['log_frequency_budgets'],p['geometry_profiles'])))
            except Exception as exc:designs.append(dict(nu=nu,parent_space=basis,retained_failure=type(exc).__name__+':'+str(exc)))
    checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,source_contract_sha256=sha((HERE/'source-contract.json').read_bytes()),FE_geometry=rows,torsion_shape=sections,designs=designs,
                empirical_validation=False,physical_confidence_intervals=False,material_parameters_identified=False,coupled_spinning_torsion_model=False,control_authority='none',proof_limits=p['limits'])


def audit(digest,study_sha):
    import audit as a
    card,p,parents=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external study digest differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report identity differs')
    out=a.check(report,card,p,parents);checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,study_sha256=study_sha,**out)


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for key in ['freeze','study','audit']:p.add_argument('--'+key+'-sha256')
    a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',dict(version=VERSION,files={n:sha((HERE/n).read_bytes()) for n in FILES})))
    elif a.action in ('capture','audit'):
        checked(a.freeze_sha256);exclusive(HERE/('results/first-attempt.json' if a.action=='capture' else 'results/first-audit-attempt.json'),dict(action=a.action,freeze_sha256=a.freeze_sha256,study_sha256=a.study_sha256))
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
