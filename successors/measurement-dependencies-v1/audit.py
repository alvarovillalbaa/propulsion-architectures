"""Separate source lexemes,shared physical-definition corners and root proofs."""
import argparse
from collections import Counter
from decimal import Decimal,localcontext
from fractions import Fraction as F
from html import unescape
from itertools import product
import re
import time
from urllib.parse import urljoin
import record


def require(ok,message):
    if not ok:raise ValueError(message)


def parse(spec):
    fields=['RPM','CT','CP'] if spec['kind']=='static' else ['J','CT','CP','eta']
    lines=(record.OWNER/spec['path']).read_text().splitlines();require(lines[0].split()==fields,'audit source header')
    result=[]
    for index,line in enumerate(lines[1:],2):
        if not line.strip():continue
        words=re.findall(r'\S+',line);require(len(words)==len(fields),'audit source width')
        values={k:F(Decimal(v)) for k,v in zip(fields,words,strict=True)}
        j=F(0) if spec['kind']=='static' else values['J'];require(values['CP']>0 and j>=0,'audit source domain')
        result.append({'curve_id':spec['id'],'kind':spec['kind'],'row_index':len(result),'source_line':index,
            'lexemes':dict(zip(fields,words,strict=True)),'J':j,'CT':values['CT'],'CP':values['CP'],
            'eta_from_coefficients':j*values['CT']/values['CP'],'eta_printed':values.get('eta')})
    return result


def definitions(factors):
    v,t,q,n,r,d=[factors[k] for k in ['V','T','Q','n','rho','D']]
    # Common 2*pi cancels in normalization. Derived P has factor n*q.
    power=n*q
    j=v/(n*d);ct=t/(r*n*n*d**4);cp=power/(r*n**3*d**5)
    return {'J':j,'CT':ct,'CP':cp,'eta':j*ct/cp}


def corners(p,name,width):
    selected={name[7:]} if name.startswith('single_') else set(p['reduced_variables'])
    box={v:[1-F(width),1+F(width)] if v in selected else [F(1),F(1)] for v in p['reduced_variables']}
    values=[]
    for vertex in product(*(sorted(set(box[v])) for v in p['reduced_variables'])):
        values.append(definitions(dict(zip(p['reduced_variables'],vertex,strict=True))))
    bounds={k:[min(r[k] for r in values),max(r[k] for r in values)] for k in ['J','CT','CP','eta']}
    relaxation=[bounds['J'][0]*bounds['CT'][0]/bounds['CP'][1],bounds['J'][1]*bounds['CT'][1]/bounds['CP'][0]]
    return {'id':name,'reduced_variable_factor_box':box,'ratio_bounds':bounds,'independent_coefficient_eta_relaxation':relaxation,
        'extra_normalized_width':relaxation[1]-relaxation[0]-bounds['eta'][1]+bounds['eta'][0]},len(values)


def certified_root(x):
    scale=1<<128
    with localcontext() as c:
        c.prec=100;n=int((Decimal(x.numerator)/Decimal(x.denominator)).sqrt()*scale)
    target=x.numerator*scale*scale
    while n*n*x.denominator>target:n-=1
    while (n+1)**2*x.denominator<=target:n+=1
    require(n*n*x.denominator<=target<(n+1)**2*x.denominator,'root integer proof')
    return F(n,scale),F(n if n*n*x.denominator==target else n+1,scale)


def index_links(specs):
    raw=(record.STAGE/'source/volume1.html').read_text()
    found=re.findall(r'<a\b[^>]*href\s*=\s*[\"\']([^\"\']+)[\"\'][^>]*>(.*?)</a\s*>',raw,re.I|re.S)
    base='https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html';rows=[]
    for s in specs:
        labels=[unescape(re.sub('<[^>]+>','',label)).strip() for href,label in found if urljoin(base,unescape(href))==s['url']]
        require(labels==['Static' if s['kind']=='static' else str(s['RPM_label'])],'audit index anchor')
        rows.append({'curve_id':s['id'],'source_url':s['url'],'anchor_label':labels[0],'body_sha256':record.sha(record.OWNER/s['path'])})
    return rows


def verify(report,pin,study_pin):
    began=time.monotonic();p=record.checked(pin);specs=record.specifications();source=[r for s in specs for r in parse(s)]
    require(report['version']==record.VERSION and report['freeze_sha256']==pin and report['status']=='PASS','version/freeze')
    require(report['source_rows']==record.pack(source),'all source values and lexemes')
    require(report['limits']==p['limits'] and report['critical_scope']==p['critical_scope'],'physical/reduction scope')
    require(report['source_index_links']==index_links(specs),'selected source links')
    require(report['source_review_sha256']==record.sha(record.STAGE/'source-review.json'),'review hash')
    reviewed=record.load(record.STAGE/'source-review.json');checks=[]
    for s in ['methods2011','fixture2015']:
        pages=(record.STAGE/('source/'+s+'.txt')).read_text().split('\f')
        for claim in reviewed[s]['claims']:
            page=re.sub(r'\s+',' ',pages[claim['page']-1])
            require(all(anchor in page for anchor in claim['anchors']),'page anchor')
            checks.append({'id':claim['id'],'source':s,'page':claim['page'],'anchors_present':True})
    require(report['review_anchor_checks']==checks,'review anchors')
    require(len(report['factor_cards'])==8 and len(report['roles'])==1232,'complete sensitivity cohort')
    cards=[];corner_count=0
    for (name,width),card in zip(p['authored_relative_halfwidths'].items(),report['factor_cards'],strict=True):
        rebuilt,n=corners(p,name,width);require(record.pack(rebuilt)==card,'corner factor bounds:'+name);cards.append(rebuilt);corner_count+=n
    roles=[]
    for row in source:
        domain='STATIC_ZERO_MODEL_PROPULSIVE' if row['kind']=='static' else 'POSITIVE_THRUST_ADVANCING' if row['CT']>0 else 'SIGNED_OUTSIDE_POSITIVE_PROPULSION'
        for card in cards:
            bounds={}
            for v,interval in card['ratio_bounds'].items():
                center=row['eta_from_coefficients'] if v=='eta' else row[v]
                bounds[v]=sorted(center*x for x in interval)
            relaxed=sorted(row['eta_from_coefficients']*x for x in card['independent_coefficient_eta_relaxation'])
            rebuilt={'curve_id':row['curve_id'],'row_index':row['row_index'],'card_id':card['id'],'domain':domain,'bounds':bounds,
                'independent_coefficient_eta_relaxation':relaxed,'extra_eta_width':relaxed[1]-relaxed[0]-bounds['eta'][1]+bounds['eta'][0],
                'physical_uncertainty_admission':'REFUSED_FULL_JOINT_METROLOGY_UNBOUND'}
            require(record.pack(rebuilt)==report['roles'][len(roles)],'complete signed sensitivity role')
            require(relaxed[0]<=bounds['eta'][0]<=bounds['eta'][1]<=relaxed[1],'relaxation containment')
            roles.append(rebuilt)
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('audit phase cap')
    require(len(report['pitot_proxy'])==3,'proxy denominator')
    for v,card in zip(['q_dyn','T_air','p_atm'],report['pitot_proxy'],strict=True):
        ratio=(F(99,100),F(101,100)) if v!='p_atm' else (F(100,101),F(100,99))
        finer=[certified_root(ratio[0])[0],certified_root(ratio[1])[1]];lo,hi=map(F,card['eta0_factor_bounds'])
        require(card['varied_proxy_input']==v and card['relative_halfwidth']=='1/100' and card['actual_corrected_source_eta'] is False,'uncorrected proxy scope')
        require(lo<=finer[0]<=finer[1]<=hi and finer[0]-lo<=F(1,1<<95) and hi-finer[1]<=F(1,1<<95),'proxy root enclosure')
    require(len(report['point_controls'])==3,'point controls')
    for v,c in zip(['n','rho','D'],report['point_controls'],strict=True):
        factors={x:F(101,100) if x==v else F(1) for x in p['reduced_variables']}
        expected={'varied_factor':v,'factor':'101/100','ratios':definitions(factors),'fixed_power_counterfactual_eta_ratio':F(1) if v=='n' else None}
        require(c==record.pack(expected),'derived-power point control')
    counts={'source_curves':len(specs),'source_rows':len(source),'numeric_source_lexemes':sum(len(r['lexemes']) for r in source),
        'factor_cards':8,'sensitivity_roles':len(roles),'domain_roles':dict(Counter(r['domain'] for r in roles)),
        'strict_extra_width_roles':sum(r['extra_eta_width']>0 for r in roles),'physical_uncertainty_admissions':0,
        'physical_uncertainty_refusals':len(roles),'pitot_proxy_roles':3,'point_controls':3}
    require(counts==report['counts'],'summary reconstruction')
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'study_sha256':study_pin,'counts':counts,
        'distinct_factor_corners_checked':corner_count,'numeric_source_lexemes_rebuilt':568,'source_links_rebuilt':9,
        'primary_kernel_or_study_imported':False,'source_IO_and_written_conventions_shared':True,
        'semantic_review_independently_proven':False,'formal_verification':False,'limits':p['limits']}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256',required=True);parser.add_argument('--audit-sha256');args=parser.parse_args()
    source=record.STAGE/'results/study.json';path=record.STAGE/'results/audit.json';require(record.sha(source)==args.study_sha256,'external study pin')
    result=verify(record.load(source),args.freeze_sha256,args.study_sha256)
    if args.action=='capture':record.write(path,result)
    else:require(record.sha(path)==args.audit_sha256 and path.read_bytes()==record.encoded(result),'strict audit replay')
    print({'status':'PASS','audit_sha256':record.sha(path),'counts':result['counts']})
