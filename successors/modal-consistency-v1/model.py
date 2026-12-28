"""Exact global modal-image conditions with finite readout certificates."""
from fractions import Fraction as Q
import record
from numeric import I,ALPHA,boundary


class Image:
    def __init__(self,p):self.p=p;self.boundaries={}

    def decide(self,S,T):
        answer={'S_interval':S.dump(),'T_interval':T.dump(),'boundary_id':None,'status':None}
        if S.hi<=0 or T.hi<=0:return dict(answer,status='NO_POSITIVE_READOUT')
        if S.lo>=ALPHA.hi:return dict(answer,status='NO_FIRST_SIGNATURE')
        if T.hi<=ALPHA.lo:return dict(answer,status='NO_SECOND_SIGNATURE')
        if S.lo<=0 or S.hi>=ALPHA.lo or T.lo<=ALPHA.hi:return dict(answer,status='UNRESOLVED_NUMERICAL_BOUNDARY')
        if S.hi<=1:return dict(answer,status='PHYSICAL_UNIQUE')
        key=record.digest(S.dump())
        if key not in self.boundaries:self.boundaries[key]=boundary(S,self.p)
        answer['boundary_id']=key;limit=self.boundaries[key]['massless_T_interval']
        if Q(T.hi)<=Q(limit[0]):return dict(answer,status='PHYSICAL_UNIQUE')
        if limit[1] is not None and Q(T.lo)>Q(limit[1]):return dict(answer,status='NO_NONNEGATIVE_ROOT_INERTIA')
        return dict(answer,status='UNRESOLVED_NUMERICAL_BOUNDARY')
