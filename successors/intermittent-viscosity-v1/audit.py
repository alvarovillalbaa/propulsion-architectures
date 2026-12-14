"""Check exact form inequalities, strict duty margins and source target joins."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from math import factorial


def require(predicate, reason):
    if not predicate:
        raise ValueError(reason)


def positive_matrix(a, b, cross_squared):
    require(a>=0 and b>=0 and a*b>=cross_squared,'nonnegative quadratic form')


def check_witness(row, d, h, ell, theta, duty):
    eps,mu,r,g,rate,P = (Q(row[k]) for k in ('epsilon','mu','active_rate_s_minus1',
                                             'inactive_growth_s_minus1','net_rate_s_minus1','prefactor'))
    k = eps/ell
    H = 1/(1/d+h/4)
    require(Q(row['fraction'])==theta and eps==theta*min(H,ell) and
            0<k<=Q(1,2) and 0<eps<=min(H,ell)/2,'registered witness scale')
    require(2*d*mu==4*d*eps-(4+d*h)*eps**2 and mu>0,'rational active lower bound')
    positive_matrix(d-eps-mu/2,eps-mu/2,eps**2*d*h/4)
    require(g*(1-k*k)==2*eps and eps*h<=4,'inactive square completion')
    positive_matrix(g/2-eps,g/2+eps*(1-eps*h/4),(g*k/2)**2)
    require(r*(1+k)==mu and P*(1-k)==1+k and rate==duty*r-(1-duty)*g,
            'coherent window composition')
    return rate,P


def matrix_controls():
    # Elastic and centrifugal matrices in an invented two-coordinate energy space.
    K0 = ((3,1),(1,2))
    K = ((5,1),(1,2))
    eps = Q(1,8)
    mu = Q(11,64)
    g = Q(16,63)
    d = Q(1,2)
    require(K0[0][0]*K[0][1]+K0[0][1]*K[1][1] != K[0][0]*K0[0][1]+K[0][1]*K0[1][1],
            'noncommuting fixture')

    def form(matrix, a, b):
        return sum(a[i]*matrix[i][j]*b[j] for i in (0,1) for j in (0,1))

    def dot(u,v):
        return sum(a*b for a,b in zip(u,v,strict=True))

    checks = 0
    for alpha,tau in [(0,0),(Q(1,10),Q(1,10)),(0,Q(1,2)),(Q(1,2),0),(1,1)]:
        for u0,u1,v0,v1 in product((-1,0,1),repeat=4):
            u,v = (u0,u1),(v0,v1)
            kinetic = dot(v,v)
            potential = form(K,u,u)
            energy = Q(kinetic+potential,2)
            functional = energy+eps*dot(u,v)
            loss = alpha*kinetic+tau*form(K0,v,v)
            cross = alpha*dot(u,v)+tau*form(K0,u,v)
            derivative = -loss+eps*(kinetic-potential-cross)
            require(functional>=0 and loss>=0 and derivative<=g*functional,'noncommuting inactive fixture')
            if alpha+tau>=d:
                require(derivative<=-mu*energy,'noncommuting active fixture')
            checks += 1
    return checks


def run(protocol, parent, study):
    counts = Counter()
    window = Q(protocol['window_s'])
    scale = 1 << protocol['frequency_root_bits']
    fixed = {'mix_'+m:Q(m) for m in protocol['fixed_mix_fractions']}
    require(sum(Q(7,10)**k/factorial(k) for k in range(4))>2,'outward log-two constant')
    by_family = {}
    for i,(old,new) in enumerate(zip(parent['families'],study['families'],strict=True)):
        require(i==old['family_id']==new['family_id'] and old['operator_id']==new['operator_id'] and
                old['status']==new['parent_status'],'preserved family identity')
        alo,ahi = map(Q,old['alpha_interval_s_minus1'])
        tlo,thi = map(Q,old['tau_interval_s'])
        state = ('MIXED_VISCOSITY' if ahi else 'PURE_VISCOSITY') if thi else (
            'MASS_ONLY_PARENT' if ahi else 'ZERO_PEAK_PARENT')
        require(new['status']==state,'material scope')
        by_family[i] = {}
        if thi==0:
            require(new['scenarios']==[],'parent-only family')
            continue
        op = parent['operators'][old['operator_id']]
        L,L0,eta = map(Q,[op['L_s_minus2'],op['L0_s_minus2'],op['relative_centrifugal_form_upper']])
        beta = max(L0,(1-eta)*L)
        d,h = alo+beta*tlo,ahi/L+thi
        ell = Q(new['angular_frequency_lower_s_minus1'])
        require(d==Q(new['active_floor_s_minus1']) and h==Q(new['form_upper_s']) and
                beta==Q(new['beta_s_minus2']) and d>0,'inherited damping form bounds')
        require(ell>0 and (ell*scale).denominator==1 and ell**2<=L<(ell+Q(1,scale))**2,
                'directed spectral floor')
        for name,scenario in zip(protocol['active_fractions'],new['scenarios'],strict=True):
            duty = Q(name)
            require(scenario['duty']==name,'registered duty')
            desired = dict(fixed)
            if duty>Q(1,2):
                desired['adaptive'] = (Q(1,2)-Q(1,4)/duty)
            supplied = scenario['witnesses']
            require(supplied.keys()==desired.keys(),'complete witness set')
            rates = {}
            for label,theta in desired.items():
                r,P = check_witness(supplied[label],d,h,ell,theta,duty)
                if label=='adaptive':
                    require(r>0,'constructive net contraction')
                    counts['adaptive_positive'] += 1
                elif duty==Q(1,2):
                    require(r<0,'half-duty estimate inconclusive')
                if r>0:
                    rates[label] = (r,P)
                counts['matrix_witnesses'] += 1
            require(bool(rates)==(scenario['status']=='CERTIFIED')==(duty>Q(1,2)),
                    'net-rate conclusion')
            by_family[i][name] = rates
    require(parent['views']==study['views'],'complete original views')
    powers = defaultdict(list)
    decisions = Counter()
    for old,row in zip(parent['target_roles'],study['target_roles'],strict=True):
        inherited = {k:v for k,v in row.items() if k not in ('viscosity_scope','scenarios')}
        require(inherited==old,'complete original target')
        w = row['target_power']
        f = row['family_id']
        powers[row['view_role_id']].append(w)
        require(Q(row['energy_fraction'])==1/Q(2)**w and study['families'][f]['status']==row['viscosity_scope'],
                'energy target and family join')
        family = by_family[f]
        require([s['duty'] for s in row['scenarios']]==list(family),'complete targets at each duty')
        for result in row['scenarios']:
            candidates = family[result['duty']]
            if not candidates:
                require(result=={'duty':result['duty'],'status':'BOUND_INCONCLUSIVE'},'uncertified time')
                decisions['inconclusive'] += 1
                continue
            N,label = result['sufficient_windows'],result['candidate']
            r,P = candidates[label]
            threshold = 7*w+10*(P-1)
            require(10*(N-1)*r*window < threshold <= 10*N*r*window,'selected whole-window horizon')
            for other,(other_r,other_P) in candidates.items():
                first_better = N if other<label else N-1
                require(10*first_better*other_r*window < 7*w+10*(other_P-1),'minimal selected candidate')
            require(N>0 and Q(result['sufficient_time_s'])==N*window and result['status']=='CERTIFIED',
                    'sufficient physical-time units')
            decisions['certified'] += 1
    require(all(v==protocol['target_powers'] for v in powers.values()) and len(powers)==312,'target powers per view')
    require(decisions=={'certified':2496,'inconclusive':624},'complete active-fraction matrix')
    return {'status':'PASS','freeze_sha256':study['freeze_sha256'],'counts':study['counts'],**counts,
            'target_horizons_checked':decisions['certified'],'half_duty_roles_retained':decisions['inconclusive'],
            'noncommuting_fixture_states':matrix_controls(),'new_measurements':0,'physical_validation':False}
