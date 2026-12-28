"""Separate graded-grid/adaptive audit using the pinned reverse numerical API."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import sys

from inherited import I,Influence,secondary_api
import record


def cards(cases):
    out=[];seen={}
    for c in cases:
        key=(c['origin'],tuple((s['a'],s['b'],s['EI'],s['mass']) for s in c['sections']))
        if key not in seen:seen[key]=len(out);out.append([])
        out[seen[key]].append(c)
    return out


def direct_grid(case,rpm,n,upper,pi):
    result=[];origin=case['origin'];omega2=(pi*rpm/30)**2
    for index,s in enumerate(case['sections']):
        if s['EI']<=0 or s['mass']<=0 or origin<0:raise ValueError('source positive radial card required')
        cuts=[s['b']-(s['b']-s['a'])*Q(n-j,n)**2 for j in range(n+1)]
        for low,high in zip(cuts,cuts[1:]):
            x=low if upper else high
            N=omega2*sum(t['mass']*((origin+t['b'])**2-(origin+max(x,t['a']))**2)/2 for t in case['sections'][index:])
            result.append({'a':low,'b':high,'EI':s['EI'],'N':N})
    return result


def width(pair):
    a,b=map(Q,pair)
    if b<a:raise ValueError('reversed endpoint interval')
    return (b-a)/max(abs((a+b)/2),Q('1e-12'))


def audit(pin,study_sha,supplied=None,operator_overrides=None):
    p=record.checked(pin);api=secondary_api()
    if record.sha(record.HERE/'results/study.json')!=study_sha:raise ValueError('external study differs')
    report=record.load(record.HERE/'results/study.json') if supplied is None else supplied
    catalogue=record.load(record.HERE/'results/operators.json');bindings=catalogue['operators']
    if report['operator_catalogue_sha256']!=record.sha(record.HERE/'results/operators.json'):raise ValueError('operator catalogue differs')
    if catalogue['version']!=record.VERSION or catalogue['freeze_sha256']!=pin or catalogue['unit_roles']!=p['unit_roles']:raise ValueError('catalogue version/units differ')
    if (report['version']!=record.VERSION or report['freeze_sha256']!=pin or report['status']!='PASS_CERTIFIED_GRADED_ENCLOSURES'
            or report['new_measurements']!=0 or report['physical_validation'] is not False or report['native_or_consumer_admission'] is not False
            or report['shared_inherited_numerical_APIs'] is not True or report['formal_proof_checker'] is not False
            or report['operating_authority']!='none' or report['limits']!=p['limits']):raise ValueError('proof/physical boundary differs')
    parent=record.load(record.OWNER/p['parent_study']);old=record.load(record.OWNER/p['source_load_shape'])
    if report['parent_study_sha256']!=record.sha(record.OWNER/p['parent_study']) or parent['counts']['final_width_statuses']['UNRESOLVED_NUMERICAL_WIDTH']!=151:raise ValueError('parent unresolved boundary differs')
    cases=api.sources(p);groups=cards(cases);pi=Q(p['pi_token'])
    if len(cases)!=8 or len(groups)!=5 or len(report['chains'])!=10 or not 10<=len(bindings)<=40:raise ValueError('source/card/chain closure differs')
    refs={r['case_id']:r for r in record.load(record.OWNER/p['source_continuum'])['continuum_references']}
    parent_final={(r['case'],r['cap_ratio'],r['rpm']):r for r in parent['rows'] if r['mesh'] in (0,64)}
    expected_final=[];expected_peers=[];node_checks=endpoints=0;cursor=opcursor=0
    def base(case,label,rpm,n,operator=None):
        status=api.class_loads(case,label)[0]
        row={'case':case['case'],'cap_ratio':label,'rpm':rpm,'mesh':n,'source_status':status,'inherited_domain_status':case['source_domain'],
            'status':'INFEASIBLE_CLASS' if status.startswith('INFEASIBLE') else 'CERTIFIED_ENDPOINTS'}
        if operator is not None:row['operator_id']=operator
        return row
    def labels(case):return [s['cap_ratio'] for s in old['slots'] if s['case']==case['case']]
    for c in cases:
        for label in labels(c):
            row=base(c,label,0,0);status,values=api.values(c,label)
            if row['status']=='CERTIFIED_ENDPOINTS':
                for j,name in enumerate(['minimum','maximum']):
                    pair=[str(values[j])]*2
                    if parent_final[(c['case'],label,0)][name+'_interval_m']!=pair:raise ValueError('zero analytic parent differs')
                    row[name+'_interval_m']=pair;row[name+'_width_status']='WITHIN_NUMERICAL_WIDTH_TARGET';endpoints+=1
            expected_final.append(row)
        if c['case'] in ('nasa_uniform','nasa_triangular'):
            shape='uniform' if c['case']=='nasa_uniform' else 'outward_triangular';ref=refs[f'nasa6061-{shape}-rpm0']
            x=api.static_value(c['sections'],c['aero'])[0]*50/c['F']
            if not Q(ref['tip_deflection_m'][0])<=x<=Q(ref['tip_deflection_m'][1]):raise ValueError('old zero-speed peer differs')
            expected_peers.append({'case':c['case'],'rpm':0,'mesh':0,'status':'EXACT_ZERO_INSIDE_OLD_CONTINUUM'})
    for card_id,members in enumerate(groups):
        for rpm in [1500,3000]:
            chain_id=2*card_id+(rpm==3000);chain=report['chains'][chain_id]
            if chain['chain_id']!=chain_id or chain['card_id']!=card_id or chain['rpm']!=rpm or chain['members']!=[c['case'] for c in members]:raise ValueError('chain membership differs')
            meshes=[s['mesh'] for s in chain['steps']]
            if not meshes or meshes!=p['graded_levels_per_original_section'][:len(meshes)]:raise ValueError('chain skipped a registered level')
            previous={(c['case'],label):parent_final[(c['case'],label,rpm)] for c in members for label in labels(c)}
            for step_index,step in enumerate(chain['steps']):
                n=step['mesh'];opid=step['operator_id']
                if opid!=opcursor or bindings[opid]['operator_id']!=opid:raise ValueError('operator coverage/order differs')
                payload=record.read_operator(bindings[opid])
                if operator_overrides and opid in operator_overrides:payload=operator_overrides[opid]
                if (payload['operator_id']!=opid or payload['chain_id']!=chain_id or payload['card_id']!=card_id
                        or payload['rpm']!=rpm or payload['mesh']!=n or payload['member_cases']!=[c['case'] for c in members]
                        or payload['unit_roles']!=p['unit_roles']):raise ValueError('operator role/membership differs')
                kernels=[]
                for name,upper in [('lower_tension',False),('upper_tension',True)]:
                    cells=direct_grid(members[0],rpm,n,upper,pi)
                    if payload[name]['cells']!=[{k:str(v) for k,v in s.items()} for s in cells]:raise ValueError('independent graded mass grid differs')
                    u=api.reverse_solve(cells);primary=[I.bounds(*x) for x in payload[name]['nodes']]
                    api.check_nodes(cells,primary,u);node_checks+=len(u);kernels.append(Influence(cells,u))
                low_kernel,high_kernel=kernels[1],kernels[0]
                amount=sum(len(labels(c)) for c in members)
                if step['trial_start']!=cursor or step['trial_count']!=amount:raise ValueError('whole trial slice differs')
                rows=report['trials'][cursor:cursor+amount]
                expected_rows=[];remaining=0;index=0
                for c in members:
                    for label in labels(c):
                        actual=rows[index];index+=1;expected=base(c,label,rpm,n,opid)
                        if expected['status']=='CERTIFIED_ENDPOINTS':
                            low=api.values(c,label,low_kernel)[1];high=api.values(c,label,high_kernel)[1]
                            before=previous[(c['case'],label)]
                            for j,key in enumerate(['minimum','maximum']):
                                candidate=actual['candidate_'+key+'_interval_m'];a,b=map(Q,candidate)
                                if not a<=Q(low[j].lo)<=Q(high[j].hi)<=b:raise ValueError('secondary enclosure outside candidate')
                                oldpair=before[key+'_interval_m'];lo=max(Q(oldpair[0]),a);hi=min(Q(oldpair[1]),b)
                                if lo>hi:raise ValueError('empty inherited/new intersection')
                                pair=[str(lo),str(hi)];status='WITHIN_NUMERICAL_WIDTH_TARGET' if width(pair)<=Q(1,100) else 'UNRESOLVED_NUMERICAL_WIDTH'
                                expected['candidate_'+key+'_interval_m']=candidate;expected[key+'_interval_m']=pair;expected[key+'_width_status']=status
                                remaining+=status!='WITHIN_NUMERICAL_WIDTH_TARGET';endpoints+=1
                        if actual!=expected:raise ValueError('score/intersection/source status differs')
                        previous[(c['case'],label)]=actual;expected_rows.append(actual)
                    if c['case'] in ('nasa_uniform','nasa_triangular'):
                        shape='uniform' if c['case']=='nasa_uniform' else 'outward_triangular';ref=refs[f'nasa6061-{shape}-rpm{rpm}']
                        a=(low_kernel.functional(c['aero'])*50/c['F']).lo;b=(high_kernel.functional(c['aero'])*50/c['F']).hi
                        if not Q(a)<=Q(ref['tip_deflection_m'][0])<=Q(ref['tip_deflection_m'][1])<=Q(b):raise ValueError('old continuum peer bracket differs')
                        expected_peers.append({'case':c['case'],'rpm':rpm,'mesh':n,'status':'OLD_CONTINUUM_INSIDE_GRADED_BRACKET'})
                if step['unresolved_endpoints']!=remaining:raise ValueError('stopping width count differs')
                if not remaining and step_index!=len(chain['steps'])-1:raise ValueError('chain continued after first eligible stop')
                if step_index==len(chain['steps'])-1:
                    reason='WIDTH_TARGET_MET' if not remaining else 'MAXIMUM_LEVEL_REACHED_UNRESOLVED'
                    if remaining and n!=p['graded_levels_per_original_section'][-1]:raise ValueError('chain stopped before target or maximum')
                    if chain['stop_reason']!=reason or chain['selected_mesh']!=n:raise ValueError('selected level/stop reason differs')
                    expected_final.extend(expected_rows)
                cursor+=amount;opcursor+=1
                print(json.dumps({'audited_graded_operator':opid,'chain':chain_id,'mesh':n,'unresolved':remaining}),flush=True)
                del kernels,low_kernel,high_kernel,payload,u,primary,cells
    order={c['case']:i for i,c in enumerate(cases)};caps={x:i for i,x in enumerate(['1','3/2','2','4','unbounded'])}
    expected_final.sort(key=lambda r:(order[r['case']],caps[r['cap_ratio']],r['rpm']))
    if report['final']!=expected_final or len(expected_final)!=120 or cursor!=len(report['trials']) or opcursor!=len(bindings):raise ValueError('complete final/trial/operator closure differs')
    if report['parent_continuum_checks']!=expected_peers:raise ValueError('old continuum peer record differs')
    canonical=sum(b['canonical_bytes'] for b in bindings);compressed=sum(b['gzip_bytes'] for b in bindings)
    if canonical>p['maximum_total_canonical_operator_bytes'] or compressed>p['maximum_total_gzip_operator_bytes']:raise ValueError('operator byte budget exceeded')
    remaining=sum(r[k]!='WITHIN_NUMERICAL_WIDTH_TARGET' for r in expected_final if r['status']=='CERTIFIED_ENDPOINTS' for k in ['minimum_width_status','maximum_width_status'])
    counts={'source_cases':8,'source_classes':40,'operator_cards':5,'operator_chains':10,'operator_pairs':len(bindings),
        'step_BVP_solves':2*len(bindings),'trial_rows':len(report['trials']),'final_rows':120,
        'final_status_counts':dict(Counter(r['status'] for r in expected_final)),
        'final_width_counts':dict(Counter(r[k] for r in expected_final if r['status']=='CERTIFIED_ENDPOINTS' for k in ['minimum_width_status','maximum_width_status'])),
        'chain_stop_counts':dict(Counter(c['stop_reason'] for c in report['chains'])),
        'selected_mesh_counts':dict(Counter(str(c['selected_mesh']) for c in report['chains'])),
        'parent_unresolved_endpoints':151,'remaining_unresolved_endpoints':remaining,'old_continuum_checks':len(expected_peers),
        'total_operator_canonical_bytes':canonical,'total_operator_gzip_bytes':compressed}
    if report['counts']!=counts:raise ValueError('whole adaptive counts differ')
    expected_paths={record.HERE/b['path'] for b in bindings}
    if set((record.HERE/'results/operators').glob('*.json.gz'))!=expected_paths:raise ValueError('operator catalogue file closure differs')
    return {'version':record.VERSION,'freeze_sha256':pin,'study_sha256':study_sha,'status':'PASS',
        'source_cases':8,'source_classes':40,'final_views':120,'trial_rows':len(report['trials']),'operator_chains':10,
        'operator_pairs':len(bindings),'reverse_step_BVP_solves':2*len(bindings),'node_checks':node_checks,
        'endpoint_enclosures_checked':endpoints,'old_continuum_checks':len(expected_peers),'remaining_unresolved_endpoints':remaining,
        'primary_controller_or_left_solver_imported':'study' in sys.modules or '_graded_parent_primary' in sys.modules,
        'shared_hash_pinned_inherited_numerical_APIs':True,'formal_proof_checker':False,'physical_validation':False}


def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256',required=True);p.add_argument('--audit-sha256');a=p.parse_args()
    if a.mode=='capture':
        record.checked(a.freeze_sha256);record.exclusive(record.HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'preserve_on_failure':True})
    result=audit(a.freeze_sha256,a.study_sha256);path=record.HERE/'results/audit.json'
    if a.mode=='capture':record.exclusive(path,result)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(result):raise ValueError('audit exact replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path)}))


if __name__=='__main__':main()
