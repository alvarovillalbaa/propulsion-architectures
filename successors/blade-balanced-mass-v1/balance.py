"""Moment-constrained density witnesses and continuous polynomial bounds."""

from fractions import Fraction as Q
from itertools import combinations, product


def integral(poly,a,b):
    return sum(c*(b**(i+1)-a**(i+1))/(i+1) for i,c in enumerate(poly))


def value(poly,x):
    return sum(c*x**i for i,c in enumerate(poly))


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def solve(matrix,rhs):
    n = len(rhs)
    work = [[*map(Q,row),Q(b)] for row,b in zip(matrix,rhs,strict=True)]
    for i in range(n):
        j = next(k for k in range(i,n) if work[k][i])
        work[i],work[j] = work[j],work[i]
        work[i] = [x/work[i][i] for x in work[i]]
        for j in range(n):
            if j!=i and work[j][i]:
                work[j] = [a-work[j][i]*b for a,b in zip(work[j],work[i],strict=True)]
    return tuple(row[-1] for row in work)


def positive_quadratic(poly,left,right,steps):
    cuts = [left,right]
    if poly[2]:
        vertex = -poly[1]/(2*poly[2])
        if left<vertex<right:
            cuts.insert(1,vertex)
    least,extra = Q(0),Q(0)
    cuts_at_roots = []
    for a,b in zip(cuts,cuts[1:]):
        low,high = value(poly,a),value(poly,b)
        if min(low,high)>=0:
            least+=integral(poly,a,b)
        elif max(low,high)>0:
            lo,hi = a,b
            for _ in range(steps):
                mid = (lo+hi)/2
                v = value(poly,mid)
                if not v:
                    lo=hi=mid
                    break
                if (v>0)==(low>0):
                    lo=mid
                else:
                    hi=mid
            least+=integral(poly,a,lo) if low>0 else integral(poly,hi,b)
            extra+=(hi-lo)*max(0,value(poly,lo),value(poly,hi))
            cuts_at_roots.append((lo+hi)/2)
    return least,least+extra,cuts_at_roots


def continuum(polynomial,load,station,steps):
    p = (*polynomial,*([Q(0)]*(3-len(polynomial))))
    first = positive_quadratic(tuple(-c for c in p),Q(0),station,steps)
    second = positive_quadratic((load[0]-p[0],load[1]-p[1],-p[2]),station,Q(1),steps)
    offset = integral(p,Q(0),Q(1))/2
    return (offset+first[0]+second[0],offset+first[1]+second[1]),[*first[2],*second[2]]


def primal(columns,rhs,residuals):
    assigned = [Q(int(r>0)) for r in residuals]
    zero = [i for i,r in enumerate(residuals) if not r]
    k = len(rhs)
    rest = [b - sum(x*col[j] for x,col in zip(assigned,columns,strict=True)) for j,b in enumerate(rhs)]
    for free in combinations(zero,k):
        fixed = sorted(set(zero)-set(free))
        mat = [[columns[i][j] for i in free] for j in range(k)]
        for values in product((0,1),repeat=len(fixed)):
            other = [b-sum(columns[i][j]*v for i,v in zip(fixed,values,strict=True)) for j,b in enumerate(rest)]
            interior = solve(mat,other)
            if all(0<=x<=1 for x in interior):
                for i,x in zip((*free,*fixed),(*interior,*values),strict=True):
                    assigned[i]=x
                return assigned
    raise ValueError("optimal dual requires an attaining feasible density")


def optimize(points,load,station,moments,steps):
    weights = [integral(load,max(station,a),b) if b>station else Q(0) for a,b in zip(points,points[1:])]
    columns = [tuple((b**(j+1)-a**(j+1))/(j+1) for j in range(moments)) for a,b in zip(points,points[1:])]
    rhs = tuple(Q(1,2*(j+1)) for j in range(moments))
    best = None
    for rows in combinations(range(len(columns)),moments):
        poly = solve([columns[i] for i in rows],[weights[i] for i in rows])
        residuals = [c-dot(poly,features) for c,features in zip(weights,columns,strict=True)]
        lattice = dot(poly,rhs)+sum(max(0,r) for r in residuals)
        if best is not None and lattice>best[0]:
            continue
        upper,roots = continuum(poly,load,station,steps)
        rank = (lattice,upper[1],poly)
        if best is None or rank<best[:3]:
            best = (*rank,residuals,upper,roots)
    attainable,_,dual,residuals,bracket,roots = best
    density = primal(columns,rhs,residuals)
    if dot(density,weights)!=attainable:
        raise ValueError("discrete primal and dual differ")
    return {"breakpoints":points,"density_fraction_of_cap":density,"dual_polynomial":dual,"attained":attainable,
            "continuous_dual_bound_enclosure":bracket},roots


def run_levels(plan,load,station,moments):
    grid = tuple(Q(i,plan["nominal_uniform_bins"]) for i in range(plan["nominal_uniform_bins"]+1))
    levels = []
    used = set()
    ticks = plan["adaptive_coordinate_ticks"]
    for _ in range(plan["maximum_adaptations"]+1):
        if grid in used:
            break
        used.add(grid)
        row,roots = optimize(grid,load,station,moments,plan["root_bisection_steps"])
        levels.append(row)
        grid = tuple(sorted({Q(0),Q(1,4),Q(1,2),Q(3,4),Q(1),station,
                             *(Q(round(ticks*x),ticks) for x in roots)}))
    return levels
