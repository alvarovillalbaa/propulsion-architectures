"""Exact shared-factor sensitivity;no metrology or fixture re-correction."""
from fractions import Fraction as F
from html.parser import HTMLParser
from math import isqrt
import re
from urllib.parse import urljoin
import record

EXPONENTS={'J':{'V':1,'n':-1,'D':-1},'CT':{'T':1,'rho':-1,'n':-2,'D':-4},
           'CP':{'Q':1,'rho':-1,'n':-2,'D':-5},'eta':{'V':1,'T':1,'n':-1,'Q':-1}}


def factor_boxes(p):
    answer=[]
    for name,width in p['authored_relative_halfwidths'].items():
        selected=[name.removeprefix('single_')] if name.startswith('single_') else p['reduced_variables']
        box={v:(1-F(width),1+F(width)) if v in selected else (F(1),F(1)) for v in p['reduced_variables']}
        bounds={k:monomial(box,e) for k,e in EXPONENTS.items()}
        relaxed=(bounds['J'][0]*bounds['CT'][0]/bounds['CP'][1],bounds['J'][1]*bounds['CT'][1]/bounds['CP'][0])
        answer.append({'id':name,'reduced_variable_factor_box':box,'ratio_bounds':bounds,'independent_coefficient_eta_relaxation':relaxed,
            'extra_normalized_width':relaxed[1]-relaxed[0]-bounds['eta'][1]+bounds['eta'][0]})
    return answer


def monomial(box,powers):
    lo=hi=F(1)
    for v,e in powers.items():
        a,b=box[v]
        if not 0<a<=b:raise ValueError('positive factors')
        lo*=a**e if e>=0 else b**e
        hi*=b**e if e>=0 else a**e
    return lo,hi


def scaled(x,interval):return sorted([x*interval[0],x*interval[1]])


def parse(spec):
    lines=(record.OWNER/spec['path']).read_text().splitlines()
    header=['RPM','CT','CP'] if spec['kind']=='static' else ['J','CT','CP','eta']
    if lines[0].split()!=header:raise ValueError('coefficient header')
    rows=[]
    for line_number,line in enumerate(lines[1:],2):
        if not line.strip():continue
        cells=line.split()
        if len(cells)!=len(header) or any(not re.fullmatch(r'-?\d+(?:\.\d+)?',x) for x in cells):raise ValueError('complete numeric row')
        values=dict(zip(header,map(F,cells),strict=True))
        j=F(0) if spec['kind']=='static' else values['J']
        if values['CP']<=0 or j<0:raise ValueError('source denominator/domain')
        rows.append({'curve_id':spec['id'],'kind':spec['kind'],'row_index':len(rows),'source_line':line_number,
            'lexemes':dict(zip(header,cells,strict=True)),'J':j,'CT':values['CT'],'CP':values['CP'],
            'eta_from_coefficients':j*values['CT']/values['CP'],'eta_printed':values.get('eta')})
    if not rows:raise ValueError('nonempty source')
    return rows


class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.href=None;self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':self.href=dict(attrs).get('href');self.parts=[]
    def handle_data(self,data):
        if self.href is not None:self.parts.append(data)
    def handle_endtag(self,tag):
        if tag=='a' and self.href is not None:self.links.append((self.href,''.join(self.parts).strip()));self.href=None


def source_links(specs):
    parser=Links();parser.feed((record.STAGE/'source/volume1.html').read_text())
    base='https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html';result=[]
    for s in specs:
        found=[label for href,label in parser.links if urljoin(base,href)==s['url']]
        expected='Static' if s['kind']=='static' else str(s['RPM_label'])
        if found!=[expected]:raise ValueError('exact selected index anchor:'+s['id'])
        result.append({'curve_id':s['id'],'source_url':s['url'],'anchor_label':found[0],'body_sha256':record.sha(record.OWNER/s['path'])})
    return result


def review_anchors():
    review=record.load(record.STAGE/'source-review.json');checks=[]
    for source in ['methods2011','fixture2015']:
        pages=(record.STAGE/('source/'+source+'.txt')).read_text().split('\f')
        for claim in review[source]['claims']:
            text=' '.join(pages[claim['page']-1].split())
            for anchor in claim['anchors']:
                if anchor not in text:raise ValueError('source page anchor:'+claim['id'])
            checks.append({'id':claim['id'],'source':source,'page':claim['page'],'anchors_present':True})
    return checks


def root(x,bits=96):
    if x<0:raise ValueError('positive root')
    s=1<<bits;n=isqrt(x.numerator*s*s//x.denominator)
    return F(n,s),F(n if n*n*x.denominator==x.numerator*s*s else n+1,s)


def pitot_proxy():
    answer=[]
    for v in ['q_dyn','T_air','p_atm']:
        interval=(F(99,100),F(101,100)) if v!='p_atm' else (F(100,101),F(100,99))
        answer.append({'varied_proxy_input':v,'relative_halfwidth':'1/100','eta0_factor_bounds':[root(interval[0])[0],root(interval[1])[1]],
            'actual_corrected_source_eta':False})
    return answer


def point_controls():
    controls=[]
    for v in ['n','rho','D']:
        box={x:(F(101,100),)*2 if x==v else (F(1),)*2 for x in ['V','T','Q','n','rho','D']}
        controls.append({'varied_factor':v,'factor':'101/100','ratios':{k:monomial(box,e)[0] for k,e in EXPONENTS.items()},
            'fixed_power_counterfactual_eta_ratio':F(1) if v=='n' else None})
    return controls
