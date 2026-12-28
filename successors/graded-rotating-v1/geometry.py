"""Pure exact mesh/intersection/target rules; no numeric-source selection."""
from fractions import Fraction as Q

def points(a,b,n):
    if a<0 or b<=a or type(n) is not int or n<=0:raise ValueError('positive section and integer resolution required')
    return [a+(b-a)*(2*Q(j,n)-Q(j,n)**2) for j in range(n+1)]
def intersect(a,b):
    low=max(Q(a[0]),Q(b[0]));high=min(Q(a[1]),Q(b[1]))
    if low>high:raise ValueError('independent valid enclosures have empty intersection')
    return [str(low),str(high)]
def width(pair):
    low,high=map(Q,pair)
    if high<low:raise ValueError('reversed interval')
    return (high-low)/max(abs((low+high)/2),Q('1e-12'))
def width_status(pair):return 'WITHIN_NUMERICAL_WIDTH_TARGET' if width(pair)<=Q(1,100) else 'UNRESOLVED_NUMERICAL_WIDTH'
def unresolved(rows):return sum(row[key]!='WITHIN_NUMERICAL_WIDTH_TARGET' for row in rows if row['status']=='CERTIFIED_ENDPOINTS' for key in ['minimum_width_status','maximum_width_status'])
