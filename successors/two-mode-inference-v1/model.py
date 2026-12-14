"""Rational interval Jacobians and complete local linear error boxes."""
from fractions import Fraction as Q
from itertools import product

BITS=160


class I:
    def __init__(self,lo,hi=None):
        self.lo=Q(lo);self.hi=self.lo if hi is None else Q(hi)
        if self.lo>self.hi:raise ValueError('ordered interval')
    @staticmethod
    def box(v):return v if isinstance(v,I) else I(v)
    @staticmethod
    def out(lo,hi):
        s=2**BITS;return I(Q(lo.numerator*s//lo.denominator,s),Q(-((-hi.numerator*s)//hi.denominator),s))
    def __add__(self,b):
        b=I.box(b);return I.out(self.lo+b.lo,self.hi+b.hi)
    __radd__=__add__
    def __neg__(self):return I(-self.hi,-self.lo)
    def __sub__(self,b):return self+-I.box(b)
    def __rsub__(self,b):return I.box(b)+-self
    def __mul__(self,b):
        b=I.box(b);v=[x*y for x in [self.lo,self.hi] for y in [b.lo,b.hi]];return I.out(min(v),max(v))
    __rmul__=__mul__
    def __truediv__(self,b):
        b=I.box(b)
        if b.lo<=0<=b.hi:raise ValueError('division across zero')
        return self*I.out(1/b.hi,1/b.lo)
    def __rtruediv__(self,b):return I.box(b)/self
    def square(self):return I.out(Q(0) if self.lo<=0<=self.hi else min(self.lo**2,self.hi**2),max(self.lo**2,self.hi**2))
    def absolute(self):return I(Q(0),max(-self.lo,self.hi)) if self.lo<=0<=self.hi else self if self.lo>0 else -self
    def dump(self):return [str(self.lo),str(self.hi)]
    def contains(self,q):return self.lo<=q<=self.hi


def matvec(a,v):return [sum((x*y for x,y in zip(row,v,strict=True)),I(0)) for row in a]
def minor(a,i,j):
    m=[[a[r][c] for c in range(3) if c!=j] for r in range(3) if r!=i];return m[0][0]*m[1][1]-m[0][1]*m[1][0]


def infer(k,mu,betas,p):
    k,mu=Q(k),Q(mu)
    if k<=0 or mu<0 or len(betas)!=2:raise ValueError('positive support,nonnegative inertia,two modes')
    beta=[I(*b) for b in betas];lam=[b.square() for b in beta]
    if beta[0].lo<=0 or lam[1].lo<=lam[0].hi:raise ValueError('positive ordered simple modes')
    B=[k+(1+mu)*l+(k-mu*l).square() for l in lam];B0=k*(k+1)
    jac=[[I(-k/(k+1)),I(-1/(k+1)),I(0)]]+[[Q(1,2)-k/b,k/b,-l/b] for l,b in zip(lam,B,strict=True)]
    common=(lam[1]-lam[0])*(B0+mu*mu*lam[0]*lam[1])
    det=common/(2*(k+1)*B[0]*B[1])
    if det.lo<=0:raise ValueError('positive determinant unresolved')
    inverse=[[(-1 if (i+j)%2 else 1)*minor(jac,j,i)/det for j in range(3)] for i in range(3)]
    identity_width=Q(0)
    for a,b in [(jac,inverse),(inverse,jac)]:
        for i in range(3):
            for j in range(3):
                v=sum((a[i][n]*b[n][j] for n in range(3)),I(0));assert v.contains(Q(i==j))
                identity_width=max(identity_width,v.hi-v.lo)
    if identity_width>Q(p['identity_interval_width_max']):raise ValueError('identity enclosure width gate')
    mu_prime=(2*B0-B[0])/(2*B0*lam[0]);second_prime=-common/(2*B0*lam[0]*B[1])
    if mu_prime.lo<=0 or second_prime.hi>=0:raise ValueError('physical-family derivative signs unresolved')
    scale_forward=matvec(jac,list(map(I,[2,2,0])));scale_inverse=matvec(inverse,list(map(I,[-2,1,1])))
    assert all(v.contains(q) for v,q in zip(scale_forward,[-2,1,1])) and all(v.contains(q) for v,q in zip(scale_inverse,[2,2,0]))
    return {'beta_source_intervals':betas,'lambda': [l.dump() for l in lam],'B':[b.dump() for b in B],
        'jacobian':[[v.dump() for v in row] for row in jac],'inverse_jacobian':[[v.dump() for v in row] for row in inverse],
        'determinant':det.dump(),'identity_max_interval_width':str(identity_width),'mu_prime_fixed_pair':mu_prime.dump(),'second_log_frequency_prime_fixed_pair':second_prime.dump(),
        'scale_forward':[v.dump() for v in scale_forward],'scale_inverse':[v.dump() for v in scale_inverse],
        'full_local_rank_certified':True,'conditional_global_uniqueness_by_written_proof':True,'nonlinear_inverse_existence_or_noise_set_computed':False}


def noise(k,mu,core,card,p):
    inverse=[[I(*v) for v in row] for row in core['inverse_jacobian']];eps=list(map(Q,card['radii']));vertices=[];mu=Q(mu)
    if len(eps)!=3 or any(e<0 for e in eps):raise ValueError('three nonnegative differential-log radii')
    radii=[sum((v.absolute()*e for v,e in zip(row,eps,strict=True)),I(0)) for row in inverse]
    for signs in product([-1,1],repeat=3):
        errors=[e*s for e,s in zip(eps,signs,strict=True)];delta=matvec(inverse,list(map(I,errors)));m=I(mu)+delta[2]
        vertices.append({'signs':list(signs),'readout_delta':list(map(str,errors)),'parameter_delta':[v.dump() for v in delta],
            'root_inertia_step_status':'NEGATIVE_MU' if m.hi<0 else 'NONNEGATIVE_MU' if m.lo>=0 else 'UNRESOLVED'})
    scaled=[radii[0],radii[1],radii[2]/(1+mu)];lo=max(v.lo for v in scaled);hi=max(v.hi for v in scaled);gate=Q(p['parameter_step_diagnostic_radius'])
    return {'card_id':card['id'],'radii':card['radii'],'parameter_radius_bounds':[v.dump() for v in radii],'maximum_scaled_step_radius':[str(lo),str(hi)],
        'step_size_diagnostic':'WITHIN_AUTHORED_RADIUS' if hi<=gate else 'OUTSIDE_AUTHORED_RADIUS' if lo>gate else 'UNRESOLVED',
        'vertices':vertices,'negative_mu_steps_clipped':False,'nonlinear_error_or_physical_coverage_claimed':False}
