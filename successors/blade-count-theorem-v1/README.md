# Conditional continuum count for1P/2P/3P

Last updated: 2026-11-17

This separate analytic successor follows the already exposed
[numerical crossing study](../blade-critical-speeds-v1/README.md). Its proof was
derived after that capture. The earlier numerical source/outcomes stay frozen;
their finite-basis-only certificate fields are not changed. This is a conditional
mathematical result on recorded parameters, not a new empirical confirmation.

Let phi belong to the clamped beam space H2(0,1), with phi(0)=phi'(0)=0, and put
`M=integral(phi^2)`, `Kb=integral(phi''^2)` and
`G=integral([eta*(1-s)+(1-s^2)/2]*phi'^2)`.
Assume uniform positive EI/mass and eta>=0, as in the source model.

For smooth clamped phi, write phi=s*y. Integration by parts gives

```
integral((1-s^2)*phi'^2/2)-integral(phi^2)
    = integral((1-s^2)*s^2*y'^2/2) >= 0.
```

The boundary term `s*(1-s^2)*y^2/2` vanishes at both ends. The inequality extends
to the clamped H2 space by density and continuity of the left-hand forms.
The eta term is nonnegative, hence `G>=M`. Also
`phi(s)=integral_0^s(s-t)*phi''(t)dt`; Cauchy and integration give `M<=Kb/12`.
Thus the ordered eigenvalues satisfy `lambda_n(kappa)>=lambda_n(0)+kappa`,
and `lambda_1(0)>=12`. In particular lambda_1(kappa)>kappa: no1P crossing exists.

To exclude higher modes, use the exact clamped-free characteristic equation
`F(beta)=cosh(beta)*cos(beta)+1=0` and `lambda_n(0)=beta_n^4` from the
[modal reference](../blade-modes-v1/reference.md). There is one first root on
(pi/2,pi), where F strictly decreases. On(pi,3pi/2), F''=-2*sinh(beta)*sin(beta)>0;
F(pi)<0 and F(3pi/2)=1 imply one second root on this interval.

That second root exceeds23/5=4.6. To check F(4.6)<0 rigorously, write
`delta=3pi/2-23/5`. The rational bounds157/50<pi<22/7 give
`11/100<delta<4/35`, so

```
cosh(23/5)*sin(delta)
  >= [1+(23/5)^2/2]*[11/100-(4/35)^3/6] > 1.
```

Therefore F(23/5)<0 and beta_2>23/5. The software independently encloses pi
using alternating rational arctan series and Machin's identity. For completeness,
tan(2*atan(1/5))=5/12 and tan(4*atan(1/5))=120/119, so subtracting atan(1/239)
gives tangent1 in the first quadrant: pi=16*atan(1/5)-4*atan(1/239).
The mathematical pi enclosure here bounds the characteristic roots. The source's
fixed finite decimal Pi remains its separate RPM-conversion convention.

If `(23/5)^4>8*kappa_cap`, then for every h<=3 and kappa<=kappa_cap,
`lambda_2(kappa)-h^2*kappa>(23/5)^4-8*kappa_cap>0`.
No mode2 or higher can cross these lines anywhere in the interval.

For the first mode, `g_h(kappa)=lambda_1(kappa)-h^2*kappa` is continuous and
concave: it is the infimum of affine Rayleigh forms. It starts positive.
The trial phi=s^2 has `Kb=4,M=1/5,G=eta/3+4/15`. If its dynamic form at the
cap is negative, g_h(cap)<0, giving a root. It is unique: if0<a<b and g_h(a)=0,
concavity gives `g_h(b)<=-(b-a)*g_h(0)/a<0`.
For h=2,3 the software checks that trial condition exactly. The root lies in

```
12/(h^2-1) <= kappa_root <= 4/[h^2/5-eta/3-4/15] < kappa_cap.
```

These are deliberately coarse rigorous model bounds. The finer FE/polynomial
RPM point estimates remain approximations. Exact source guards establish
the hypothesis margins for one recorded card; unit tests only check algebra
and arithmetic, not the universal proof or physical truth. No parameter fit,
physical uncertainty interval, actual forcing/damping, resonance amplitude,
fatigue allowable, rotor or operating qualification follows.

From this directory with an existing Python3.11+ runtime:

```
python3 -B -m unittest discover -s tests/unit
python3 -B prove.py seal
python3 -B prove.py capture --freeze-sha256 FREEZE
python3 -B prove.py replay --freeze-sha256 FREEZE --report-sha256 REPORT
```

Inspect raw digests between actions. First claims/reports are exclusive and
survive failure. Never overwrite or retry them; a changed proof needs a successor.
