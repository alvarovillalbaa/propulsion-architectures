"""Consume exposed first/second modes and retain complete inference diagnostics."""
import argparse
from collections import Counter
import time
import record
import model


def run(p,inp,pin):
    parent=record.load(record.OWNER/'successors/root-inertia-v1/results/study.json');assert parent['status']=='PASS';cases=[];began=time.monotonic()
    expected=[(k,m) for k in inp['support_ratios'] for m in inp['root_inertia_ratios']]
    assert [(r['kappa_exact'],r['mu_exact']) for r in parent['rows']]==expected
    for i,source in enumerate(parent['rows']):
        k,mu=source['kappa_exact'],source['mu_exact'];betas=[r['beta_exact'] for r in source['modes'][:2]]
        core=model.infer(k,mu,betas,p);cards=[model.noise(k,mu,core,c,p) for c in inp['independent_log_readout_radius_cards']]
        cases.append({'case_id':f'parent-row:{i}','parent_row':i,'kappa':k,'mu':mu,'core':core,'noise_boxes':cards})
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('phase wall cap')
    boxes=[b for r in cases for b in r['noise_boxes']];vertices=[v for b in boxes for v in b['vertices']]
    counts={'cases':len(cases),'source_modal_brackets_consumed':2*len(cases),'full_local_rank_certificates':sum(r['core']['full_local_rank_certified'] for r in cases),
        'noise_boxes':len(boxes),'linear_vertices':len(vertices),'step_size_diagnostics':dict(Counter(b['step_size_diagnostic'] for b in boxes)),
        'root_inertia_step_statuses':dict(Counter(v['root_inertia_step_status'] for v in vertices)),'zero_root_inertia_source_cases':sum(r['mu']=='0' for r in cases)}
    assert len(cases)==p['cases'] and len(boxes)==p['noise_boxes'] and len(vertices)==p['linear_vertices']
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),'counts':counts,'cases':cases,
        'parent_study_sha256':inp['parent_study_sha256'],'parent_audit_sha256':inp['parent_audit_sha256'],'readouts_are_previously_exposed_model_outputs':True,
        'conditional_exact_model_uniqueness_by_written_proof':True,'new_measurements':0,'material_parameters_identified':False,'physical_validation':False,
        'nonlinear_noise_inverse_enclosed':False,'rotor_qualification':False,'operating_authority':'none'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256');a=p.parse_args()
    protocol=record.checked(a.freeze_sha256);path=record.HERE/'results/study.json'
    if a.mode=='capture' and path.exists():raise ValueError('preserve first capture')
    if a.mode=='replay' and record.sha(path)!=a.study_sha256:raise ValueError('external study pin')
    obj=run(protocol,record.load(record.HERE/'inputs.json'),a.freeze_sha256)
    if a.mode=='capture':record.write(path,obj)
    elif path.read_bytes()!=record.encoded(obj):raise ValueError('exact study replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
