"""Frozen modal study: exclusive first capture/audit and complete-byte replay."""
import argparse
from decimal import Decimal as D,localcontext
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='ae03/blade-modes/1.0.0'
PARENT='successors/centrifugal-stiffening-v1/'
FILES=('README.md','reference.md','protocol.json','matrix.json','source-contract.json','development.json',
       'modal.py','spectral.py','independent_check.py','study.py','tests/unit/test_modal.py')


def sha(raw):return hashlib.sha256(raw).hexdigest()


def encoded(obj):
    def convert(x):
        if isinstance(x,D):return '0' if x==0 else format(x,'.50E')
        if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
        if isinstance(x,(tuple,list)):return [convert(v) for v in x]
        return x
    return (json.dumps(convert(obj),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def load(raw):
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    def refuse(_):raise ValueError('nonfinite JSON')
    return json.loads(raw,object_pairs_hook=unique,parse_constant=refuse)


def exclusive(path,obj):
    raw=encoded(obj)
    if len(raw)>2097152:raise ValueError('bounded report budget exceeded; claim retained')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)
    return sha(raw)


def sources():
    contract=load((HERE/'source-contract.json').read_bytes())
    for rel,r in contract['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0] not in ('successors','docs'):
            raise ValueError('unconfined owner source')
        target=(OWNER/p).resolve()
        if not target.is_relative_to(OWNER):raise ValueError('source symlink escape')
        raw=target.read_bytes()
        if sha(raw)!=r['sha256'] or len(raw)!=r['bytes']:raise ValueError('source drift: '+rel)
    freeze=load((OWNER/(PARENT+'freeze.json')).read_bytes())
    for rel,h in freeze['files'].items():
        if contract['files'][PARENT+rel]['sha256']!=h:raise ValueError('parent freeze closure differs')
    card=load((OWNER/(PARENT+'card.json')).read_bytes())
    if sha((OWNER/(PARENT+'card.json')).read_bytes())!='619cde67a6eb511deab250d7f9a4db67cfd083349fb5445e8c1f15d66d760db6':
        raise ValueError('selected source card differs')
    old_audit=load((OWNER/(PARENT+'results/independent.json')).read_bytes())
    if old_audit.get('status')!='PASS':raise ValueError('parent audit not passed')
    matrix=load((HERE/'matrix.json').read_bytes());protocol=load((HERE/'protocol.json').read_bytes())
    if matrix['rpm_values']!=protocol['rpm_values'] or matrix['elements']!=protocol['elements'] or matrix['modes']!=[1,2,3]:
        raise ValueError('schedule differs')
    return card,protocol,matrix


def checked(freeze_sha):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=freeze_sha:raise ValueError('external freeze digest differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('local freeze closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen source drift: '+rel)
    return sources()


def crossing_intervals(cases):
    out=[]
    for rank in range(3):
        for harmonic in (1,2,3):
            for a,b in zip(cases,cases[1:]):
                if 'retained_failure' in a or 'retained_failure' in b:continue
                try:
                    x=D(a['meshes'][-1]['modes'][rank]['harmonic_detuning_Hz'][harmonic-1])
                    y=D(b['meshes'][-1]['modes'][rank]['harmonic_detuning_Hz'][harmonic-1])
                except (KeyError,IndexError):continue
                if abs(x)<=D('1e-4') or abs(y)<=D('1e-4'):
                    out.append({'rank':rank+1,'harmonic':harmonic,'rpm_interval':[a['rpm'],b['rpm']],'classification':'endpoint_near_grid_line'})
                elif x*y<0:
                    out.append({'rank':rank+1,'harmonic':harmonic,'rpm_interval':[a['rpm'],b['rpm']],'classification':'finite_basis_sign_change'})
    return out


def build(freeze_sha):
    import modal
    card,protocol,matrix=checked(freeze_sha);cases=[]
    for rpm in matrix['rpm_values']:
        try:
            p=modal.parameters(card,rpm)
            if not p['model_regime_admitted']:raise ValueError('outside authored slender/small-axial-strain regime')
            row={'rpm':rpm,'parameters':{k:modal.token(v) for k,v in p.items() if k!='model_regime_admitted'},
                 'model_regime_admitted':True,'meshes':[],'empirical_validation':False,'flight_authority':'none','control_authority':'none'}
            for n in matrix['elements']:
                try:
                    result=modal.eigensystem(p['eta'],p['kappa'],n)
                    with localcontext(modal.context()):
                        for m in result['modes']:
                            freq=D(m['lambda']).sqrt()*p['omega_scale']/(2*modal.PI)
                            m['frequency_Hz']=modal.token(freq)
                            m['harmonic_detuning_Hz']=[modal.token(freq-D(k)*D(rpm)/60) for k in (1,2,3)]
                    row['meshes'].append(result)
                except Exception as e:row['meshes'].append({'elements':n,'retained_failure':type(e).__name__+': '+str(e)})
            cases.append(row)
        except Exception as e:cases.append({'rpm':rpm,'retained_failure':type(e).__name__+': '+str(e),
                                          'meshes':[{'elements':n,'not_attempted':'case admission failed'} for n in matrix['elements']]})
    checked(freeze_sha)
    with localcontext(modal.context()):crossings=crossing_intervals(cases)
    return {'version':VERSION,'freeze_sha256':freeze_sha,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),
            'scheduled_cases':13,'scheduled_mesh_solves':39,'scheduled_eigenpairs':117,'cases':cases,
            'harmonic_crossing_intervals':crossings,'empirical_validation':False,'independent_physical_confirmation':False,
            'physical_feasibility':'not_established','flight_authority':'none','control_authority':'none',
            'units':{'frequency':'Hz','RPM':'revolutions/min','lambda':'omega_n^2*mu*L^4/EI','shape':'dimensionless arbitrary amplitude'},
            'limits':['Unloaded straight radial uniform Euler-Bernoulli flap vibration, centrifugal prestress only.',
                      'No torsion/lag, Coriolis coupling, precone, rotary inertia, shear, damping or forcing.',
                      'Finite-basis comparisons and refinement are not rigorous continuum error bounds.',
                      '1P/2P/3P are authored kinematic references; sign changes are no physical resonance or safety qualification.']}


def audit(freeze_sha,study_sha):
    import independent_check
    card,protocol,_=checked(freeze_sha);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('first study digest differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=freeze_sha or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):
        raise ValueError('report binding differs')
    result=independent_check.check(report,card,protocol);checked(freeze_sha)
    return {'version':VERSION,'freeze_sha256':freeze_sha,'study_sha256':study_sha,**result}


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=('seal','capture','replay','audit','audit-replay'))
    p.add_argument('--freeze-sha256');p.add_argument('--study-sha256');p.add_argument('--audit-sha256');a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('outcome/claim exists; cannot seal')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{f:sha((HERE/f).read_bytes()) for f in FILES}}))
    elif a.action=='capture':
        checked(a.freeze_sha256);exclusive(HERE/'results/first-attempt.json',{'version':VERSION,'freeze_sha256':a.freeze_sha256,'cases':13,'mesh_solves':39,'eigenpairs':117})
        print(exclusive(HERE/'results/study.json',build(a.freeze_sha256)))
    elif a.action=='replay':
        raw=(HERE/'results/study.json').read_bytes()
        if sha(raw)!=a.study_sha256 or raw!=encoded(build(a.freeze_sha256)):raise ValueError('first primary bytes differ')
        print('PASS exact primary bytes '+sha(raw))
    elif a.action=='audit':
        checked(a.freeze_sha256);exclusive(HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256})
        result=audit(a.freeze_sha256,a.study_sha256);print(exclusive(HERE/'results/independent.json',result))
        return 0 if result['status']=='PASS' else 1
    else:
        raw=(HERE/'results/independent.json').read_bytes()
        if sha(raw)!=a.audit_sha256 or raw!=encoded(audit(a.freeze_sha256,a.study_sha256)):raise ValueError('first independent bytes differ')
        print('PASS exact independent bytes '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
