# Windowed damping of the fixed-spin elastic beam

Use the [parent beam and form bounds](../variable-damping-v1/reference.md)
with mass (M), elastic stiffness (K_0), and combined stiffness
(K=K_0+Omega^2 G). All are fixed in time. The damping form is
(C=alpha M+	au K_0). Keep the upper rates from each parent card,
and allow the instantaneous lower rates to reach zero. Let

```text
beta = max(L0,(1-eta)L),      K0 >= beta M,
d = alpha_old_min + tau_old_min beta,
h = alpha_max/L + tau_max,    C <= h K.
```

Here (Kge LM>0), (K_0ge L_0 M), and the parent relative
centrifugal bound gives (K_0ge(1-eta)K). In each window of
length (T), assume a fraction at least (ho) of time satisfies
(alpha+	auetage d). Call that time active. The active
condition implies (Cge dM). It includes pure material damping
and allows the two damping contributions to trade off in mixed
cards. For the registered viscosity cards (d>0). Outside the active
set either coefficient may vanish. There is no minimum dwell time.
Intermittent stabilization in infinite-dimensional systems depends
on the observation and damping structure. [Hante, Sigalotti and Tucsnak](https://www.ljll.fr/sigalotti/doc/hante_sigalotti_tucsnak.pdf)

## Constant pieces and the energy-space evolution

Admit piecewise-constant histories with finitely many jumps on each
compact time interval. On a constant piece use the energy space
(V	imes H), where (V) is the stiffness form domain and (H) is
the mass space. Identify (H) with its image in (V^*) via (M).
The generator takes ((u,v)) to ((v,-Ku-Cv)) in this identification,
with (vin V) and (Ku+Cv) represented by an element of (H).
It is dissipative in the energy norm. Its unit resolvent reduces to
the coercive form (M+K+C) after eliminating the velocity. This
form is continuous on (V), so Lax–Milgram gives surjectivity.
The domain is dense: approximate the target mass velocity by (vin V),
then approximate (Ku+Cvin V^*) by elements of (H) at each such (v)
and use the inverse of (K) to approximate the target displacement.
The contraction semigroup therefore exists on every constant piece,
including (C=0). Concatenation defines the unique continuous
energy-space trajectory. The differential bounds below extend from
the generator domain through semigroup continuity and apply at jump
endpoints. Energy is nonincreasing through all pieces.

## One common quadratic functional

Put (E=[M(v,v)+K(u,u)]/2) and (F=E+epsilon,mathrm{Re},M(u,v)).
With (0<elllesqrt{L}), write (k=epsilon/ell). Cauchy gives
((1-k)Ele Fle(1+k)E). The same functional applies everywhere.
Using (y^2=C(v,v)), (x^2=M(v,v)) and (z^2=K(u,u)),

```text
E' = -y^2,
F' = -y^2 + epsilon (x^2-z^2-Re C(u,v)),
|C(u,v)|^2 <= h z^2 y^2.
```

On the active set, (d x^2le y^2), which gives a lower bound for
(-F') on the pair ((y/sqrt d,z)). The two diagonal entries
are (d-epsilon,epsilon) and the magnitude of the off-diagonal
entry is (epsilonsqrt{dh}/2). Define

```text
H0 = 4d/(4+d h),
mu = 2 epsilon (1-epsilon/H0),
r = mu/(1+k).
```

For (0<epsilonlemin(ell,H_0)/2), the smaller eigenvalue of
that two-by-two bound is
([d-sqrt{(d-2epsilon)^2+epsilon^2 d h}]/2).
Rationalizing its numerator and using that its square root is at
most (d) gives the lower bound (mu/2). Thus
(F'le-mu Ele-rF) on every active piece.

On any piece, completing the square in (y) gives
(F'leepsilon x^2-epsilon(1-epsilon h/4)z^2), with
(b=1-epsilon h/4ge0). Set (g=2epsilon/(1-k^2)).
The inequality (F'le gF) follows because

```text
(g/2-epsilon) x^2 + (g/2+epsilon b) z^2 - g k x z >= 0.
```

Indeed (g/2-epsilon=(g/2)k^2) and (g/2+epsilon bge g/2).
This uses a common cross term without assuming simultaneous modes
for (K) and (K_0).

## Window guarantee and constructive duty threshold

Composition over the pieces of a window gives
(F(s+T)le e^{-gamma T}F(s)), with
(gamma=ho r-(1-ho)g). The product depends only on total
active and inactive durations, so any fragmentation in the stated
piecewise-constant class admits the same bound. Whenever
(gamma>0), after (N) complete windows the energy ratio is at
most (P e^{-gamma NT}), with (P=(1+k)/(1-k)).
Monotonicity of (E) extends the bound to all later times.

Every **strict** (ho>1/2) has an explicit certificate. Set
(	heta=(2ho-1)/(4ho)) and
(epsilon=	hetamin(ell,H_0)). Then
(r/gge(1-	heta)^2), since (kle	heta),
(epsilon/H_0le	heta), and
((1-	heta)(1-	heta^2)/(1+	heta)=(1-	heta)^2).
Therefore

```text
rho (r/g) - (1-rho) >= (2 rho-1)/2 + rho theta^2 > 0.
```

The half-duty case remains inconclusive under this functional.
For each positive candidate rate, a sufficient time to reach
(2^{-n}) of initial energy is

```text
T ceil((0.7 n + P-1)/(gamma T)).
```

This follows from (ln 2<0.7) and (ln Ple P-1).
The study checks the constructive witness and three fixed mixes
and retains the earliest certified time among them. The duty
condition and the times are sufficient. Exact stability at or
below half duty, arbitrary measurable histories with infinitely
accumulating switches, and physical material or rotor validation
remain open. A long-run average alone permits an arbitrarily
long initially undamped interval and gives no uniform horizon
from time zero.
