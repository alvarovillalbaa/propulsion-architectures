"""Separate source/grid/load assembly and right-to-left interval elimination.

Directed arithmetic and analytic layer/moment primitives are shared explicitly.
This imports neither the primary solver nor its scoring/selection code.
"""
import argparse
from collections import Counter
from decimal import Decimal
from fractions import Fraction as Q
import json

from analytic import I,Influence,dtn
import record


def sources(p):
    raw=json.loads((record.OWNER/p['source_spanwise']).read_bytes(),parse_float=Decimal)
    out=[]
    for row in raw['rows']:
        inp,result=row['input'],row['result'];origin=Q(inp['segments'][0]['r_inner_m'])
        mats={m['material_id']:m for m in result['materials']};sections=[];aero=[];body=[]
        for s in inp['segments']:
            a,b=Q(s['r_inner_m'])-origin,Q(s['r_outer_m'])-origin
            mat=mats[s['material_id']];area=Q(s['chord_m'])*Q(s['thickness_m'])
            mass=Q(mat['density_kg_m3'])*area;EI=Q(mat['youngs_modulus_Pa'])*area*Q(s['thickness_m'])**2/12
            sections.append({'a':a,'b':b,'EI':EI,'mass':mass})
            aero.append({'a':a,'b':b,'q0':Q(s['aerodynamic_load_inner_N_m']),'q1':Q(s['aerodynamic_load_outer_N_m'])})
            q=mass*Q(inp['equivalent_transverse_acceleration_m_s2']);body.append({'a':a,'b':b,'q0':q,'q1':q})
        _,F,M=static_value(sections,aero)
        out.append({'case':row['case'],'origin':origin,'sections':sections,'aero':aero,'body':body,
            'F':F,'M':M,'source_domain':result['status']})
    return out


def static_value(sections,loads):
    cuts=sorted({x for s in sections+loads for x in [s['a'],s['b']]});cells=[]
    for a,b in zip(cuts,cuts[1:]):
        EI=next(s['EI'] for s in sections if s['a']<=a and b<=s['b']);q0=q1=Q(0)
        for q in loads:
            if q['a']<=a and b<=q['b']:
                d=(q['q1']-q['q0'])/(q['b']-q['a']);q0+=q['q0']+d*(a-q['a']);q1+=q['q0']+d*(b-q['a'])
        cells.append([b-a,EI,q0,q1])
    V=M=Q(0)
    for c in reversed(cells):
        h,EI,p,q=c;c.extend([V,M]);M,V=M+V*h+h*h*(p+2*q)/6,V+h*(p+q)/2
    slope=y=Q(0)
    for h,EI,p,q,V1,M1 in cells:
        y+=slope*h+(M1*h*h/2+V1*h**3/3+(4*p+11*q)*h**4/120)/EI
        slope+=(M1*h+V1*h*h/2+(p+3*q)*h**3/24)/EI
    return y,V,M


def grid(case,rpm,mesh,upper,pi):
    cells=[];origin=case['origin'];omega2=(pi*rpm/30)**2
    for index,s in enumerate(case['sections']):
        for j in range(mesh):
            a=s['a']+(s['b']-s['a'])*Q(j,mesh);b=s['a']+(s['b']-s['a'])*Q(j+1,mesh)
            x=a if upper else b
            axial=omega2*sum(t['mass']*((origin+t['b'])**2-(origin+max(x,t['a']))**2)/2 for t in case['sections'][index:])
            cells.append({'a':a,'b':b,'EI':s['EI'],'N':axial})
    return cells


def reverse_solve(cells):
    local=[dtn(s['EI'],s['N'],s['b']-s['a']) for s in cells];n=len(local)
    D=[local[i][0]+(local[i+1][0] if i+1<n else I(0)) for i in range(n)]
    R=[local[i][2]+(local[i+1][2] if i+1<n else I(0)) for i in range(n)]
    B=[local[i+1][1] for i in range(n-1)]
    for i in range(n-2,-1,-1):
        if D[i+1].lo<=0:raise ValueError('secondary pivot uncertified')
        D[i],R[i]=D[i]-B[i]*B[i]/D[i+1],R[i]+B[i]*R[i+1]/D[i+1]
    u=[]
    for i in range(n):
        if D[i].lo<=0:raise ValueError('secondary pivot uncertified')
        u.append((R[i]+(B[i-1]*u[-1] if i else I(0)))/D[i])
    return [I(0)]+u


def class_loads(case,label):
    F,M=case['F'],case['M'];L=case['sections'][-1]['b']
    if not F:return 'UNIQUE_ZERO_LOAD',[],[]
    mu=M/F
    if label=='unbounded':return 'SHARP_UNATTAINED_DENSITY_LIMITS',None,None
    ratio=Q(label);ell=L/ratio;cap=F/ell
    if ell>L or mu<ell/2 or mu>L-ell/2:return 'INFEASIBLE_CAP_MOMENTS',None,None
    def bands(values):return [{'a':a,'b':b,'q0':cap,'q1':cap} for a,b in values if b>a]
    lower=bands([(mu-ell/2,mu+ell/2)])
    if ell==L:upper=bands([(Q(0),L)])
    else:
        outer=ell*(mu-ell/2)/(L-ell);upper=bands([(Q(0),ell-outer),(L-outer,L)])
    return ('ATTAINED_UNIQUE_LOAD' if lower==upper else 'ATTAINED_DISTINCT_EXTREMA'),lower,upper


def influence0(case,x):
    L=case['sections'][-1]['b'];total=Q(0)
    for s in case['sections']:
        a,b=s['a'],min(x,s['b'])
        if b>a:
            primitive=lambda t:(L*x*t-(L+x)*t*t/2+t**3/3)/s['EI']
            total+=primitive(b)-primitive(a)
    return total


def values(case,label,kernel=None):
    status,lo,hi=class_loads(case,label)
    if status.startswith('INFEASIBLE'):return status,None
    if kernel is None:
        body=static_value(case['sections'],case['body'])[0]
        if lo is None:
            F=case['F'];mu=case['M']/F;L=case['sections'][-1]['b']
            return status,[body+F*influence0(case,mu),body+F*mu/L*influence0(case,L)]
        return status,[body+static_value(case['sections'],q)[0] for q in (lo,hi)]
    body=kernel.functional(case['body'])
    if lo is None:
        F=case['F'];mu=case['M']/F;L=case['sections'][-1]['b']
        return status,[body+F*kernel.value(mu),body+F*mu/L*kernel.value(L)]
    return status,[body+kernel.functional(q) for q in (lo,hi)]


def check_nodes(cells,primary,secondary):
    if len(primary)!=len(secondary) or primary[0].dump()!=['0','0']:raise ValueError('node closure/root boundary differs')
    for a,b in zip(primary,secondary):
        if max(a.lo,b.lo)>min(a.hi,b.hi):raise ValueError('opposite-elimination nodes do not overlap')
    local=[dtn(c['EI'],c['N'],c['b']-c['a']) for c in cells]
    for i,(a,b,f) in enumerate(local):
        at_right=a*primary[i+1]-b*primary[i]-f
        if i+1<len(local):
            a2,b2,f2=local[i+1];at_right=at_right+a2*primary[i+1]-b2*primary[i+2]-f2
        if not at_right.lo<=0<=at_right.hi:raise ValueError('primary node flux residual excludes zero')


def audit(pin,study_sha,supplied=None,supplied_tape=None):
    p=record.checked(pin);path=record.HERE/'results/study.json'
    if record.sha(path)!=study_sha:raise ValueError('external study differs')
    report=record.load(path) if supplied is None else supplied
    raw,tapes=record.read_tape(record.HERE/'results/operators.json.gz')
    if supplied_tape is not None:tapes=supplied_tape
    if report['tape']!={'canonical_bytes':len(raw),'canonical_sha256':record.digest(raw),'gzip_sha256':record.sha(record.HERE/'results/operators.json.gz')}:raise ValueError('tape identity differs')
    if (report['status']!='PASS_CERTIFIED_OPERATOR_ENCLOSURES_WIDTHS_RETAINED' or report['freeze_sha256']!=pin
            or report['version']!=record.VERSION or report['new_measurements']!=0 or report['physical_validation'] is not False
            or report['native_or_consumer_admission'] is not False or report['formal_proof_checker'] is not False
            or report['shared_interval_arithmetic_and_layer_primitives'] is not True or report['operating_authority']!='none' or report['limits']!=p['limits']):raise ValueError('evidence boundary differs')
    cases=sources(p);parent=record.load(record.OWNER/p['source_load_shape'])
    pi=Q(p['pi_token']);rows=report['rows'];lookup={};used=set();cache={};node_checks=endpoint_checks=peer=0
    if len(rows)!=280 or len(tapes)!=30 or len(cases)!=8:raise ValueError('whole matrix/tape closure differs')
    for row in rows:
        key=(row['case'],row['cap_ratio'],row['rpm'],row['mesh'])
        if key in lookup:raise ValueError('duplicate score row')
        lookup[key]=row
    old_refs={r['case_id']:r for r in record.load(record.OWNER/p['source_continuum'])['continuum_references']}
    for case in cases:
        labels=[s['cap_ratio'] for s in parent['slots'] if s['case']==case['case']]
        for rpm in [0,1500,3000]:
            for mesh in ([0] if not rpm else [16,32,64]):
                if rpm:
                    op=lookup[(case['case'],labels[0],rpm,mesh)]['operator_id'];used.add(op)
                    tape=tapes[op]
                    if tape['operator_id']!=op or tape['rpm']!=rpm or tape['mesh']!=mesh:raise ValueError('operator identity differs')
                    expected=[grid(case,rpm,mesh,u,pi) for u in (False,True)]
                    for name,cells in zip(['lower_tension','upper_tension'],expected):
                        if tape[name]['cells']!=[{k:str(v) for k,v in c.items()} for c in cells]:raise ValueError('independent outboard mass grid differs')
                    if op not in cache:
                        both=[]
                        for name,cells in zip(['lower_tension','upper_tension'],expected):
                            u=reverse_solve(cells);primary=[I.bounds(*x) for x in tape[name]['nodes']]
                            check_nodes(cells,primary,u);node_checks+=len(u)
                            both.append(Influence(cells,u))
                        cache[op]=(both[1],both[0])
                        print(json.dumps({'audited_operator_pair':op,'case':case['case']}),flush=True)
                    low_kernel,high_kernel=cache[op]
                for label in labels:
                    row=lookup[(case['case'],label,rpm,mesh)];status,baseline=values(case,label)
                    if row['source_status']!=status or row['inherited_domain_status']!=case['source_domain']:raise ValueError('source class/domain changed')
                    if row['status']!=('INFEASIBLE_CLASS' if status.startswith('INFEASIBLE') else 'CERTIFIED_ENDPOINTS'):raise ValueError('invalid cap/moment disposition')
                    if row['status']=='INFEASIBLE_CLASS':continue
                    if rpm:
                        if row['operator_id']!=op:raise ValueError('case operator mismatch')
                        lower=values(case,label,low_kernel)[1];upper=values(case,label,high_kernel)[1]
                    for j,name in enumerate(['minimum','maximum']):
                        pair=list(map(Q,row[name+'_interval_m']))
                        if rpm:
                            if not pair[0]<=Q(lower[j].lo)<=Q(upper[j].hi)<=pair[1]:raise ValueError('independent endpoint enclosure outside published bounds')
                        elif pair!=[baseline[j],baseline[j]]:raise ValueError('zero-speed exact baseline differs')
                        width=(pair[1]-pair[0])/max(abs((pair[0]+pair[1])/2),Q('1e-12'))
                        wanted='WITHIN_NUMERICAL_WIDTH_TARGET' if width<=Q(1,100) else 'UNRESOLVED_NUMERICAL_WIDTH'
                        if row[name+'_width_status']!=wanted:raise ValueError('numerical width status differs')
                        endpoint_checks+=1
                if case['case'] in ('nasa_uniform','nasa_triangular'):
                    shape='uniform' if case['case']=='nasa_uniform' else 'outward_triangular'
                    old=old_refs[f'nasa6061-{shape}-rpm{rpm}']['tip_deflection_m']
                    if rpm:
                        low=low_kernel.functional(case['aero'])*50/case['F'];high=high_kernel.functional(case['aero'])*50/case['F']
                        if not Q(low.lo)<=Q(old[0])<=Q(old[1])<=Q(high.hi):raise ValueError('secondary old-continuum bracket differs')
                    else:
                        exact=static_value(case['sections'],case['aero'])[0]*50/case['F']
                        if not Q(old[0])<=exact<=Q(old[1]):raise ValueError('secondary old-continuum zero parity differs')
                    peer+=1
    for case in cases:
        for label in [s['cap_ratio'] for s in parent['slots'] if s['case']==case['case']]:
            for rpm in (1500,3000):
                path=[lookup[(case['case'],label,rpm,m)] for m in [16,32,64]]
                if path[0]['status']=='INFEASIBLE_CLASS':continue
                for a,b in zip(path,path[1:]):
                    for field in ['minimum_interval_m','maximum_interval_m']:
                        x,y=list(map(Q,a[field])),list(map(Q,b[field]))
                        if not x[0]<=y[0]<=y[1]<=x[1]:raise ValueError('secondary nesting differs')
    final=[r for r in rows if r['mesh'] in (0,64)]
    expected_counts={'source_cases':8,'source_classes':40,'score_rows':280,'final_rows':120,'distinct_operator_pairs':30,
        'step_BVP_solves':60,'parent_continuum_checks':14,'all_row_statuses':dict(Counter(r['status'] for r in rows)),
        'final_row_statuses':dict(Counter(r['status'] for r in final)),
        'final_width_statuses':dict(Counter(r[k] for r in final if r['status']=='CERTIFIED_ENDPOINTS' for k in ['minimum_width_status','maximum_width_status']))}
    if used!=set(range(30)) or peer!=14 or report['counts']!=expected_counts:raise ValueError('whole verified counts differ')
    return {'version':record.VERSION,'freeze_sha256':pin,'study_sha256':study_sha,'status':'PASS',
        'source_cases':8,'score_rows':280,'operator_pairs':30,'secondary_step_BVP_solves':60,
        'node_overlap_and_residual_checks':node_checks,'endpoint_enclosures_verified':endpoint_checks,'old_continuum_checks':peer,
        'primary_solver_or_score_imported':False,'shared_directed_arithmetic_and_analytic_primitives':True,
        'independent_measurement':False,'formal_proof_checker':False,'physical_validation':False}


def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256',required=True);p.add_argument('--audit-sha256')
    a=p.parse_args()
    if a.mode=='capture':
        record.checked(a.freeze_sha256);record.exclusive(record.HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'preserve_on_failure':True})
    result=audit(a.freeze_sha256,a.study_sha256);path=record.HERE/'results/audit.json'
    if a.mode=='capture':record.exclusive(path,result)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(result):raise ValueError('exact audit replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path)}))


if __name__=='__main__':main()
