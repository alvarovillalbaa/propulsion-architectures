"""Global nonlinear image and complete new finite readout corners."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import product
import time
import record
from numeric import I,ALPHA
from model import Image


def run(p,inp,pin):
    began=time.monotonic();image=Image(p);sources=record.source(inp);cases=[];vertices=[];boxes=[]
    for source in sources:
        k=Q(source['kappa']);beta=[I(*b) for b in source['source_beta_intervals']];S=beta[0].square()*(1+1/k);T=beta[1].square()*(1+1/k)
        cases.append(dict(source,S0_interval=S.dump(),T0_interval=T.dump()))
        for card in inp['finite_readout_cards']:
            r=Q(card['factor']);name=source['case_id']+':'+card['id'];chosen=[]
            for signs in product(inp['vertex_sign_order'],repeat=3):
                cf,f1,f2=[r**s for s in signs];s=S*cf*f1;t=T*cf*f2;scale=cf*f1==cf*f2==1
                core={'S_interval':s.dump(),'T_interval':t.dump(),'boundary_id':None,'status':'EXACT_SOURCE_SCALE_CONTROL'} if scale else image.decide(s,t)
                v=dict(core,vertex_id=name+':'+','.join(map(str,signs)),box_id=name,case_id=source['case_id'],card_id=card['id'],signs=list(signs),
                    readout_factors=[cf,f1,f2],exact_scale_parameters=None if not scale else {'kappa':Q(source['kappa']),'mu':Q(source['mu']),'rigidity_over_source':1/cf,'root_stiffness_over_source':1/cf})
                chosen.append(v);vertices.append(v)
            bad=[v['vertex_id'] for v in chosen if v['status'].startswith('NO_')];unknown=[v['vertex_id'] for v in chosen if v['status'].startswith('UNRESOLVED')]
            outer=None
            if bad:status='HAS_INCOMPATIBLE_CORNER'
            elif unknown:status='NUMERICAL_UNRESOLVED_CORNER'
            else:
                outer=image.decide(I(Q(S.lo)/r**2,Q(S.hi)*r**2),I(Q(T.lo)/r**2,Q(T.hi)*r**2))
                status='ALL_READOUTS_PHYSICAL_CERTIFIED' if outer['status']=='PHYSICAL_UNIQUE' else 'INTERIOR_NOT_CERTIFIED'
            boxes.append({'box_id':name,'case_id':source['case_id'],'card_id':card['id'],'factor':r,'vertex_statuses':dict(Counter(v['status'] for v in chosen)),
                'incompatible_corner_ids':bad,'unresolved_corner_ids':unknown,'outer_rectangle_decision':outer,'status':status,
                'contains_physical_source_center':True,'empty_parameter_set_claimed':False,'complete_parameter_noise_inverse_enclosed':False})
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('phase wall cap')
    controls=[]
    for c in inp['domain_controls']:
        result=image.decide(I(c['S']),I(c['T']));assert result['status']==c['expected'];controls.append(dict(result,control_id=c['id'],expected=c['expected']))
    counts={'source_cases':len(cases),'source_modal_brackets':2*len(cases),'finite_boxes':len(boxes),'finite_vertices':len(vertices),
        'vertex_statuses':dict(Counter(v['status'] for v in vertices)),'box_statuses':dict(Counter(b['status'] for b in boxes)),
        'exact_scale_vertices':sum(v['status']=='EXACT_SOURCE_SCALE_CONTROL' for v in vertices),'nonlinear_boundary_certificates':len(image.boundaries),'domain_controls':len(controls)}
    assert len(cases)==p['source_cases'] and len(vertices)==p['finite_vertices'] and len(boxes)==p['finite_boxes'] and counts['exact_scale_vertices']==p['exact_scale_vertices']
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),'counts':counts,
        'parent_study_sha256':inp['parent_study_sha256'],'two_mode_study_sha256':inp['two_mode_study_sha256'],'alpha_interval':ALPHA.dump(),
        'source_cases':cases,'vertices':vertices,'boxes':boxes,'boundaries':image.boundaries,'domain_controls':controls,
        'readouts_are_exposed_model_predictions':True,'new_finite_boxes_equal_old_differential_boxes':False,'every_box_contains_a_physical_source_center':True,
        'new_measurements':0,'new_untouched_holdout':False,'material_parameters_identified':False,'physical_validation':False,
        'complete_parameter_noise_inverse_enclosed':False,'physical_error_coverage_verified':False,'rotor_qualification':False,'operating_authority':'none'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256');a=p.parse_args()
    protocol=record.checked(a.freeze_sha256);path=record.HERE/'results/study.json'
    if a.mode=='capture' and path.exists():raise ValueError('preserve first capture')
    if a.mode=='replay' and record.sha(path)!=a.study_sha256:raise ValueError('external study pin')
    obj=run(protocol,record.load(record.HERE/'inputs.json'),a.freeze_sha256)
    if a.mode=='capture':record.write(path,obj)
    elif path.read_bytes()!=record.encoded(obj):raise ValueError('exact study replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
