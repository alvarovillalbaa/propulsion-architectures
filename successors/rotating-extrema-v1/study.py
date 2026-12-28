"""Capture every inherited load class with certified step-tension endpoint bounds."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json

from analytic import Influence
import record
import solver


def build(pin):
    p=record.checked(pin)
    if Q(p['pi_token'])!=solver.PI:raise ValueError('inherited pi token differs')
    old=record.load(record.OWNER/p['source_load_shape'])
    spin=record.load(record.OWNER/p['source_prestress'])
    sources=old['sources'];hyp={x['case']:x for x in spin['prestress_hypotheses']}
    refs=record.load(record.OWNER/p['source_continuum'])['continuum_references']
    rows=[];tapes=[];operators={};kernels={};peer=[]
    for source in sources:
        case=source['case'];slots=[s for s in old['slots'] if s['case']==case]
        for s in slots:
            r={'case':case,'cap_ratio':s['cap_ratio'],'rpm':0,'mesh':0,'source_status':s['status'],
                'inherited_domain_status':s['inherited_domain_status'],'status':'INFEASIBLE_CLASS' if s['status'].startswith('INFEASIBLE') else 'CERTIFIED_ENDPOINTS'}
            if r['status']=='CERTIFIED_ENDPOINTS':
                r.update(minimum_interval_m=[s['total_lower_m']]*2,maximum_interval_m=[s['total_upper_m']]*2,
                    minimum_width_status='WITHIN_NUMERICAL_WIDTH_TARGET',maximum_width_status='WITHIN_NUMERICAL_WIDTH_TARGET')
            rows.append(r)
        if case in ('nasa_uniform','nasa_triangular'):
            shape='uniform' if case=='nasa_uniform' else 'outward_triangular'
            ref=next(r for r in refs if r['case_id']==f'nasa6061-{shape}-rpm0')
            normalized=Q(source['source_aerodynamic_tip_deflection_m'])*50/Q(source['aerodynamic_force_N'])
            if not Q(ref['tip_deflection_m'][0])<=normalized<=Q(ref['tip_deflection_m'][1]):raise ValueError('zero-speed old continuum parity differs')
            peer.append({'case':case,'rpm':0,'mesh':0,'status':'EXACT_ANALYTIC_VALUE_INSIDE_PARENT_INTERVAL'})
        for rpm in (1500,3000):
            for mesh in p['nonzero_rpm_meshes_per_geometry_section']:
                low_cells=solver.grid(source,hyp[case],rpm,mesh,False)
                high_cells=solver.grid(source,hyp[case],rpm,mesh,True)
                key=tuple(tuple(c[k] for k in ('a','b','EI','N')) for c in low_cells+high_cells)
                if key not in operators:
                    opid=len(tapes);operators[key]=opid
                    low_nodes,high_nodes=solver.solve(low_cells),solver.solve(high_cells)
                    # Larger tension gives the lower influence/deflection.
                    kernels[opid]=(Influence(high_cells,high_nodes),Influence(low_cells,low_nodes))
                    tapes.append({'operator_id':opid,'rpm':rpm,'mesh':mesh,
                        'lower_tension':solver.dump_kernel(low_cells,low_nodes),'upper_tension':solver.dump_kernel(high_cells,high_nodes)})
                    print(json.dumps({'certified_operator_pair':opid,'first_case':case,'rpm':rpm,'mesh':mesh}),flush=True)
                opid=operators[key];lower,upper=kernels[opid]
                for s in slots:
                    r={'case':case,'cap_ratio':s['cap_ratio'],'rpm':rpm,'mesh':mesh,'operator_id':opid,
                        'source_status':s['status'],'inherited_domain_status':s['inherited_domain_status'],
                        'status':'INFEASIBLE_CLASS' if s['status'].startswith('INFEASIBLE') else 'CERTIFIED_ENDPOINTS'}
                    if r['status']=='CERTIFIED_ENDPOINTS':
                        lows,highs=solver.score(lower,source,s),solver.score(upper,source,s)
                        for j,name in enumerate(('minimum','maximum')):
                            pair=solver.published(lows[j].lo,highs[j].hi)
                            r[name+'_interval_m']=pair;r[name+'_width_status']=solver.width_status(pair)
                    rows.append(r)
                if case in ('nasa_uniform','nasa_triangular'):
                    shape='uniform' if case=='nasa_uniform' else 'outward_triangular'
                    ref=next(r for r in refs if r['case_id']==f'nasa6061-{shape}-rpm{rpm}')
                    force=Q(source['aerodynamic_force_N']);load=solver.unpack(source['aerodynamic'])
                    bounds=[(lower.functional(load)*Q(50)/force).lo,(upper.functional(load)*Q(50)/force).hi]
                    if not Q(bounds[0])<=Q(ref['tip_deflection_m'][0])<=Q(ref['tip_deflection_m'][1])<=Q(bounds[1]):raise ValueError('step bracket does not contain old continuum interval')
                    peer.append({'case':case,'rpm':rpm,'mesh':mesh,'status':'PARENT_CONTINUUM_INTERVAL_INSIDE_STEP_BRACKET'})
    if len(rows)!=280 or len(tapes)!=30 or len(peer)!=14:raise ValueError('registered matrix/operator closure differs')
    for source in sources:
        for cap in [r['cap_ratio'] for r in old['slots'] if r['case']==source['case']]:
            for rpm in (1500,3000):
                path=[r for r in rows if r['case']==source['case'] and r['cap_ratio']==cap and r['rpm']==rpm]
                if path[0]['status']=='INFEASIBLE_CLASS':continue
                for a,b in zip(path,path[1:]):
                    for field in ['minimum_interval_m','maximum_interval_m']:
                        x,y=list(map(Q,a[field])),list(map(Q,b[field]))
                        if not x[0]<=y[0]<=y[1]<=x[1]:raise ValueError('nested step-tension enclosure lost')
    final=[r for r in rows if r['mesh'] in (0,64)]
    counts={'source_cases':8,'source_classes':40,'score_rows':len(rows),'final_rows':len(final),
        'distinct_operator_pairs':len(tapes),'step_BVP_solves':2*len(tapes),'parent_continuum_checks':len(peer),
        'all_row_statuses':dict(Counter(r['status'] for r in rows)),
        'final_row_statuses':dict(Counter(r['status'] for r in final)),
        'final_width_statuses':dict(Counter(r[k] for r in final if r['status']=='CERTIFIED_ENDPOINTS' for k in ['minimum_width_status','maximum_width_status']))}
    report={'version':record.VERSION,'freeze_sha256':pin,'status':'PASS_CERTIFIED_OPERATOR_ENCLOSURES_WIDTHS_RETAINED',
        'counts':counts,'rows':rows,'parent_continuum_checks':peer,'new_measurements':0,'physical_validation':False,
        'native_or_consumer_admission':False,'formal_proof_checker':False,'shared_interval_arithmetic_and_layer_primitives':True,
        'operating_authority':'none','limits':p['limits']}
    return report,tapes


def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256')
    a=p.parse_args()
    if a.mode=='capture':
        record.checked(a.freeze_sha256);record.exclusive(record.HERE/'results/first-study-attempt.json',{'freeze_sha256':a.freeze_sha256,'preserve_on_failure':True})
    report,tapes=build(a.freeze_sha256);path=record.HERE/'results/study.json';tape_path=record.HERE/'results/operators.json.gz'
    if a.mode=='capture':report['tape']=record.tape(tape_path,tapes);record.exclusive(path,report)
    else:
        raw,old=record.read_tape(tape_path);report['tape']={'canonical_bytes':len(raw),'canonical_sha256':record.digest(raw),'gzip_sha256':record.sha(tape_path)}
        if old!=tapes or record.sha(path)!=a.study_sha256 or path.read_bytes()!=record.encoded(report):raise ValueError('exact operator/study replay differs')
    print(json.dumps({'status':report['status'],'sha256':record.sha(path),'counts':report['counts']}))


if __name__=='__main__':main()
