"""Complete source-box interior qualification with explicit legacy proof reuse."""
import argparse
from collections import Counter
import time
import records
import numeric
import model


def run(p,inp,pin):
    began=time.monotonic();parent=records.parent();star=numeric.critical(p);sources={s['case_id']:s for s in parent['source_cases']};rows=[]
    for b in parent['boxes']:
        vertices=[v for v in parent['vertices'] if v['box_id']==b['box_id']];assert len(vertices)==8
        rows.append(model.box(b,sources[b['case_id']],vertices,star))
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('phase wall cap')
    counter=model.counterexample(parent,star,inp)
    counts={'source_cases':len(sources),'parent_boxes':len(rows),'parent_vertices_rechecked':len(parent['vertices']),
        'parent_box_statuses':parent['counts']['box_statuses'],'box_statuses':dict(Counter(r['status'] for r in rows)),
        'proof_routes':dict(Counter(r['proof'] for r in rows)),
        'prior_open_interiors_resolved':sum(r['parent_status']=='INTERIOR_NOT_CERTIFIED' and not r['status'].startswith('UNRESOLVED') for r in rows),
        'inherited_incompatible_corner_ids':sum(len(r['incompatible_corner_ids']) for r in rows),'authored_counterexamples':1}
    assert len(rows)==p['parent_boxes'] and len(sources)==p['source_cases'] and counts['parent_vertices_rechecked']==p['parent_vertices']
    return {'version':records.VERSION,'status':'PASS','freeze_sha256':pin,'source_binding_sha256':records.sha(records.HERE/'source-binding.json'),
        'parent_study_sha256':inp['parent_study_sha256'],'parent_audit_sha256':inp['parent_audit_sha256'],'counts':counts,
        'inherited_vertex_statuses':parent['counts']['vertex_statuses'],'critical':star,'boxes':rows,'corners_only_counterexample':counter,
        'parent_independent_auditor_reused_by_both':True,'parent_qualification_rechecked_not_newly_independent':True,
        'all_source_boxes_contain_physical_centers':True,'new_measurements':0,'new_untouched_holdout':False,'material_parameters_identified':False,
        'physical_validation':False,'complete_parameter_noise_inverse_enclosed':False,'physical_error_coverage_verified':False,'rotor_qualification':False,'operating_authority':'none'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256');a=p.parse_args()
    protocol=records.checked(a.freeze_sha256);path=records.HERE/'results/study.json'
    if a.mode=='capture' and path.exists():raise ValueError('preserve first capture')
    if a.mode=='replay' and records.sha(path)!=a.study_sha256:raise ValueError('external study pin')
    obj=run(protocol,records.load(records.HERE/'inputs.json'),a.freeze_sha256)
    if a.mode=='capture':records.write(path,obj)
    elif path.read_bytes()!=records.encoded(obj):raise ValueError('exact study replay')
    print({'status':'PASS','mode':a.mode,'sha256':records.sha(path),'counts':obj['counts']})
