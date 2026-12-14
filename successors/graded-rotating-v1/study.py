"""Primary graded-grid/adaptive controller over every inherited load class."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json

import geometry
from inherited import I,Influence,primary_api
import record


def groups(sources,hypotheses):
    result=[];lookup={}
    for source in sources:
        h=hypotheses[source['case']]
        key=(Q(h['root_radius_m']),tuple((Q(c['a_m']),Q(c['b_m']),Q(c['EI_N_m2']),Q(c['mass_per_length_kg_m'])) for c in h['cells']))
        if key not in lookup:lookup[key]=len(result);result.append([])
        result[lookup[key]].append(source)
    return result


def graded_grid(source,hypothesis,rpm,n,upper,pi):
    omega2=(pi*rpm/30)**2;cells=[]
    for s,h in zip(source['sections'],hypothesis['cells'],strict=True):
        a,b,EI=(Q(s[k]) for k in ('a','b','EI'));coefficients=list(map(Q,h['N_over_Omega2_local_coefficients']))
        cuts=geometry.points(a,b,n)
        for low,high in zip(cuts,cuts[1:]):
            x=(low if upper else high)-a
            N=omega2*sum(c*x**j for j,c in enumerate(coefficients))
            cells.append({'a':low,'b':high,'EI':EI,'N':N})
    return cells


def row_base(source,slot,rpm,mesh,operator_id=None):
    result={'case':source['case'],'cap_ratio':slot['cap_ratio'],'rpm':rpm,'mesh':mesh,'source_status':slot['status'],
        'inherited_domain_status':slot['inherited_domain_status'],'status':'INFEASIBLE_CLASS' if slot['status'].startswith('INFEASIBLE') else 'CERTIFIED_ENDPOINTS'}
    if operator_id is not None:result['operator_id']=operator_id
    return result


def build(pin,mode):
    p=record.checked(pin);api=primary_api();pi=Q(p['pi_token'])
    if pi!=api.PI:raise ValueError('inherited pi token differs')
    old=record.load(record.OWNER/p['source_load_shape']);parent=record.load(record.OWNER/p['parent_study'])
    spin=record.load(record.OWNER/p['source_prestress']);hyp={h['case']:h for h in spin['prestress_hypotheses']}
    refs={r['case_id']:r for r in record.load(record.OWNER/p['source_continuum'])['continuum_references']}
    src=old['sources'];parent_final={(r['case'],r['cap_ratio'],r['rpm']):r for r in parent['rows'] if r['mesh'] in (0,64)}
    cards=groups(src,hyp)
    if len(src)!=8 or len(cards)!=5 or len(parent_final)!=120:raise ValueError('source/card/view closure differs')
    final=[];trials=[];chains=[];operators=[];peers=[]
    for source in src:
        for slot in [s for s in old['slots'] if s['case']==source['case']]:
            row=row_base(source,slot,0,0)
            if row['status']=='CERTIFIED_ENDPOINTS':
                for name in ('minimum','maximum'):
                    pair=parent_final[(source['case'],slot['cap_ratio'],0)][name+'_interval_m']
                    row[name+'_interval_m']=pair;row[name+'_width_status']=geometry.width_status(pair)
            final.append(row)
        if source['case'] in ('nasa_uniform','nasa_triangular'):
            shape='uniform' if source['case']=='nasa_uniform' else 'outward_triangular';ref=refs[f'nasa6061-{shape}-rpm0']
            x=Q(source['source_aerodynamic_tip_deflection_m'])*50/Q(source['aerodynamic_force_N'])
            if not Q(ref['tip_deflection_m'][0])<=x<=Q(ref['tip_deflection_m'][1]):raise ValueError('old zero-speed continuum parity differs')
            peers.append({'case':source['case'],'rpm':0,'mesh':0,'status':'EXACT_ZERO_INSIDE_OLD_CONTINUUM'})
    for card_id,members in enumerate(cards):
        for rpm in (1500,3000):
            chain_id=len(chains);steps=[];previous={}
            for source in members:
                for slot in [s for s in old['slots'] if s['case']==source['case']]:
                    previous[(source['case'],slot['cap_ratio'])]=parent_final[(source['case'],slot['cap_ratio'],rpm)]
            for n in p['graded_levels_per_original_section']:
                source=members[0];low_cells=graded_grid(source,hyp[source['case']],rpm,n,False,pi);high_cells=graded_grid(source,hyp[source['case']],rpm,n,True,pi)
                low_nodes,high_nodes=api.solve(low_cells),api.solve(high_cells)
                lower,upper=Influence(high_cells,high_nodes),Influence(low_cells,low_nodes)
                opid=len(operators)
                payload={'operator_id':opid,'chain_id':chain_id,'card_id':card_id,'rpm':rpm,'mesh':n,
                    'member_cases':[s['case'] for s in members],'unit_roles':p['unit_roles'],
                    'lower_tension':api.dump_kernel(low_cells,low_nodes),'upper_tension':api.dump_kernel(high_cells,high_nodes)}
                binding=record.operator_record(opid,payload,mode);operators.append(binding)
                if sum(o['canonical_bytes'] for o in operators)>p['maximum_total_canonical_operator_bytes'] or sum(o['gzip_bytes'] for o in operators)>p['maximum_total_gzip_operator_bytes']:raise ValueError('aggregate operator evidence budget exceeded')
                rows=[]
                for source in members:
                    slots=[s for s in old['slots'] if s['case']==source['case']]
                    for slot in slots:
                        row=row_base(source,slot,rpm,n,opid);before=previous[(source['case'],slot['cap_ratio'])]
                        if row['status']=='CERTIFIED_ENDPOINTS':
                            lows,highs=api.score(lower,source,slot),api.score(upper,source,slot)
                            for j,name in enumerate(('minimum','maximum')):
                                candidate=api.published(lows[j].lo,highs[j].hi)
                                row['candidate_'+name+'_interval_m']=candidate
                                pair=geometry.intersect(before[name+'_interval_m'],candidate)
                                row[name+'_interval_m']=pair;row[name+'_width_status']=geometry.width_status(pair)
                        rows.append(row);previous[(source['case'],slot['cap_ratio'])]=row
                    if source['case'] in ('nasa_uniform','nasa_triangular'):
                        shape='uniform' if source['case']=='nasa_uniform' else 'outward_triangular';ref=refs[f'nasa6061-{shape}-rpm{rpm}']
                        load=api.unpack(source['aerodynamic']);F=Q(source['aerodynamic_force_N'])
                        a=(lower.functional(load)*50/F).lo;b=(upper.functional(load)*50/F).hi
                        if not Q(a)<=Q(ref['tip_deflection_m'][0])<=Q(ref['tip_deflection_m'][1])<=Q(b):raise ValueError('graded bracket loses old continuum interval')
                        peers.append({'case':source['case'],'rpm':rpm,'mesh':n,'status':'OLD_CONTINUUM_INSIDE_GRADED_BRACKET'})
                remaining=geometry.unresolved(rows);stop=remaining==0 or n==p['graded_levels_per_original_section'][-1]
                steps.append({'mesh':n,'operator_id':opid,'trial_start':len(trials),'trial_count':len(rows),'unresolved_endpoints':remaining})
                trials.extend(rows)
                print(json.dumps({'chain':chain_id,'mesh':n,'members':[s['case'] for s in members],'rpm':rpm,'unresolved':remaining,'stop':stop}),flush=True)
                del lower,upper,low_nodes,high_nodes,low_cells,high_cells,payload
                if stop:
                    final.extend(rows)
                    chains.append({'chain_id':chain_id,'card_id':card_id,'rpm':rpm,'members':[s['case'] for s in members],
                        'steps':steps,'selected_mesh':n,'stop_reason':'WIDTH_TARGET_MET' if not remaining else 'MAXIMUM_LEVEL_REACHED_UNRESOLVED'})
                    break
    order={s['case']:i for i,s in enumerate(src)};caps={x:i for i,x in enumerate(['1','3/2','2','4','unbounded'])}
    final.sort(key=lambda r:(order[r['case']],caps[r['cap_ratio']],r['rpm']))
    if len(final)!=120 or len(chains)!=10 or not 10<=len(operators)<=40:raise ValueError('adaptive closure differs')
    counts={'source_cases':8,'source_classes':40,'operator_cards':5,'operator_chains':10,'operator_pairs':len(operators),
        'step_BVP_solves':2*len(operators),'trial_rows':len(trials),'final_rows':120,
        'final_status_counts':dict(Counter(r['status'] for r in final)),
        'final_width_counts':dict(Counter(r[k] for r in final if r['status']=='CERTIFIED_ENDPOINTS' for k in ['minimum_width_status','maximum_width_status'])),
        'chain_stop_counts':dict(Counter(c['stop_reason'] for c in chains)),
        'selected_mesh_counts':dict(Counter(str(c['selected_mesh']) for c in chains)),
        'parent_unresolved_endpoints':151,'remaining_unresolved_endpoints':geometry.unresolved(final),'old_continuum_checks':len(peers),
        'total_operator_canonical_bytes':sum(o['canonical_bytes'] for o in operators),'total_operator_gzip_bytes':sum(o['gzip_bytes'] for o in operators)}
    catalogue={'version':record.VERSION,'freeze_sha256':pin,'unit_roles':p['unit_roles'],'operators':operators}
    report={'version':record.VERSION,'freeze_sha256':pin,'status':'PASS_CERTIFIED_GRADED_ENCLOSURES',
        'parent_study_sha256':record.sha(record.OWNER/p['parent_study']),'counts':counts,'chains':chains,'trials':trials,'final':final,
        'parent_continuum_checks':peers,'new_measurements':0,'physical_validation':False,'native_or_consumer_admission':False,
        'shared_inherited_numerical_APIs':True,'formal_proof_checker':False,'operating_authority':'none','limits':p['limits']}
    return report,catalogue


def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256');a=p.parse_args()
    if a.mode=='capture':
        record.checked(a.freeze_sha256);record.exclusive(record.HERE/'results/first-study-attempt.json',{'freeze_sha256':a.freeze_sha256,'preserve_on_failure':True})
    report,catalogue=build(a.freeze_sha256,a.mode);catalog_path=record.HERE/'results/operators.json';path=record.HERE/'results/study.json'
    if a.mode=='capture':record.exclusive(catalog_path,catalogue)
    elif catalog_path.read_bytes()!=record.encoded(catalogue):raise ValueError('operator catalogue exact replay differs')
    report['operator_catalogue_sha256']=record.sha(catalog_path)
    if a.mode=='capture':record.exclusive(path,report)
    elif record.sha(path)!=a.study_sha256 or path.read_bytes()!=record.encoded(report):raise ValueError('study exact replay differs')
    print(json.dumps({'status':report['status'],'sha256':record.sha(path),'counts':report['counts']}))


if __name__=='__main__':main()
