"""All retained source rows under authored shared reduced-variable boxes."""
import argparse
from collections import Counter
import time
import kernel
import record


def run(p,pin):
    began=time.monotonic();specs=record.specifications();cards=kernel.factor_boxes(p)
    source=[r for s in specs for r in kernel.parse(s)];roles=[]
    for row in source:
        kind='STATIC_ZERO_MODEL_PROPULSIVE' if row['kind']=='static' else 'POSITIVE_THRUST_ADVANCING' if row['CT']>0 else 'SIGNED_OUTSIDE_POSITIVE_PROPULSION'
        for card in cards:
            bounds={v:kernel.scaled(row['eta_from_coefficients'] if v=='eta' else row[v],card['ratio_bounds'][v]) for v in ['J','CT','CP','eta']}
            relaxed=kernel.scaled(row['eta_from_coefficients'],card['independent_coefficient_eta_relaxation'])
            roles.append({'curve_id':row['curve_id'],'row_index':row['row_index'],'card_id':card['id'],'domain':kind,'bounds':bounds,
                'independent_coefficient_eta_relaxation':relaxed,'extra_eta_width':relaxed[1]-relaxed[0]-bounds['eta'][1]+bounds['eta'][0],
                'physical_uncertainty_admission':'REFUSED_FULL_JOINT_METROLOGY_UNBOUND'})
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('primary phase cap')
    counts={'source_curves':len(specs),'source_rows':len(source),'numeric_source_lexemes':sum(len(r['lexemes']) for r in source),
        'factor_cards':len(cards),'sensitivity_roles':len(roles),'domain_roles':dict(Counter(r['domain'] for r in roles)),
        'strict_extra_width_roles':sum(r['extra_eta_width']>0 for r in roles),'physical_uncertainty_admissions':0,
        'physical_uncertainty_refusals':len(roles),'pitot_proxy_roles':3,'point_controls':3}
    if (counts['source_curves'],counts['source_rows'],counts['numeric_source_lexemes'])!=(9,154,568):raise ValueError('complete source matrix')
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'source_index_links':kernel.source_links(specs),
        'review_anchor_checks':kernel.review_anchors(),'source_review_sha256':record.sha(record.STAGE/'source-review.json'),
        'source_rows':source,'factor_cards':cards,'roles':roles,'pitot_proxy':kernel.pitot_proxy(),'point_controls':kernel.point_controls(),
        'counts':counts,'critical_scope':p['critical_scope'],'limits':p['limits']}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256');args=parser.parse_args()
    p=record.checked(args.freeze_sha256);path=record.STAGE/'results/study.json';result=run(p,args.freeze_sha256)
    if args.action=='capture':record.write(path,result)
    elif record.sha(path)!=args.study_sha256 or path.read_bytes()!=record.encoded(result):raise ValueError('strict study replay')
    print({'status':'PASS','study_sha256':record.sha(path),'counts':result['counts']})
