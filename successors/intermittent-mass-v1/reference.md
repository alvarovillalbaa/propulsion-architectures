# Energy decay under intermittent mass damping

The [parent fixed-spin model](../variable-damping-v1/reference.md) supplies the
mass Hilbert space, elastic and centrifugal stiffness form (K), and
(K ge L M > 0) for each frozen operator. The clamped-root (H^2) form
space embeds compactly in the mass space. The positive self-adjoint stiffness
operator therefore has a mass-orthonormal eigenbasis with all angular
frequencies (omega ge sqrt L). Retain (	au=0) and set
(C(t)=alpha(t)M). The damping term acts as a scalar in every conservative
mode, including when (alpha(t)=0). Each real modal coefficient obeys

```
q'' + alpha(t) q' + omega^2 q = 0
E = (q'^2 + omega^2 q^2)/2,    E' = -alpha(t) q'^2.
```

Assume (0lealphale A) is measurable and
(int_s^{s+T}alpha(t)dt ge mu) for every (sge0), with
(0<mule AT). The window duration (T) is in seconds and the
integrated rate (mu) is dimensionless. Periodic square pulses lasting
(mu/A) per period (T) attain the integral floor in every sliding
window and may have their active time split into arbitrarily many pieces.
Hante, Sigalotti and Tucsnak use weighted free-solution observability for
intermittently damped Hilbert-space systems. Their Theorem 3.2 and Example
3.1 provide the context for the modal construction here. The constants below
are derived for this mass-proportional restriction and applied to the frozen
AE-03 stiffness bounds. [Primary source](https://arxiv.org/pdf/1108.4327)

## A uniform observation bound on one window

Translate the window start to zero. The cumulative dose is continuous, so
some prefix of length (ble T) has exactly dose (mu). Let (v_0) denote
the free velocity with the same initial data. In this prefix it has the form
(sqrt{2E(0)}cos(omega t+phi)). In any full period of (|cos|),
the sublevel set (|cos|le z) occupies a fraction
(2arcsin(z)/pile z) for (0le zle1). Cover the prefix by its full
periods and one possibly partial period, all starting from the same phase.
The last part contributes at most the measure of a full period's sublevel
set. For any (0<elllesqrt L), the total sublevel time is at most
(z(T+pi/ell)), uniformly in phase and frequency.

Let (B=T+(22/7)/ell) and (D=AB). In the prefix, the
(alpha(t)dt)-mass above the sublevel is at least (mu-Dz).
Layer cake gives

```
integral_0^b alpha v0^2 dt
    >= 2 E(0) integral_0^(mu/D) 2 z (mu - D z) dz
     = 2 E(0) mu^3/(3 D^2).
```

The integration endpoint is at most one, since (mule ATle D).
Duhamel's formula for the actual velocity (v=q') gives

```
v0(t) - v(t) = integral_0^t cos(omega(t-r)) alpha(r) v(r) dr.
```

Writing (p(t)=int_0^talpha(r)dr) and (I=int_0^balpha v^2 dt),
Cauchy–Schwarz gives (|v_0(t)-v(t)|^2le p(t) I).
Integrating against (alpha(t)dt) gives
(|sqrtalpha(v_0-v)|_2^2le Imu^2/2), since
(int_0^b p,p',dt=mu^2/2). The triangle inequality, with
(1/sqrt2 le 5/7), yields

```
E(s+T) <= (1 - c) E(s),
c = 2 mu^3 / (3 D^2 (1 + 5 mu / 7)^2).
```

The estimate uses the dose prefix, so the comparison penalty depends on
(mu) even if the full window carries much more damping. The rational
bounds follow from (25/49>1/2) and
(22/7-pi=int_0^1 x^4(1-x)^4/(1+x^2),dx>0).
The formula gives (0<c<1) since
(cle 2mu/[3(1+5mu/7)^2]le 7/30).

## Continuum, sufficient horizons and failure cases

For measurable bounded damping the scalar modes have absolutely continuous
states and nonincreasing energy. Their solutions define a unique solution in
the energy space by summing modes: the tail at every time is bounded by its
initial energy, uniformly on every time interval. Any energy-space solution
has these scalar projections. The same contraction holds in every mode and
therefore in the sum, with no mode cutoff. For any start and elapsed time (t),

```
E(s+t) <= (1-c)^floor(t/T) E(s).
```

For target (2^{-n}), the sufficient time is
(Tlceil(7/10)n/cceil), since ((1-c)^mle e^{-mc}) and
(e^{7/10}ge 1+0.7+0.7^2/2+0.7^3/6>2). The guarantee applies to every
later time by monotonicity. The arithmetic audit checks the rounded
frequency and horizon inequalities, while the trajectory diagnostics probe
selected periodic members of the history class.

Peak rate alone permits (alpha=0) indefinitely. Even requiring a positive
long-run mean would leave the uniform-horizon claim false: for any proposed
horizon (H), set (alpha=0) on ([0,H]) and (A) thereafter. Its
long-run mean is (A), yet energy is conserved through (H). The old
zero-peak card cannot satisfy a positive dose and retains its undamped
obstruction. A time-varying Kelvin–Voigt stiffness-form term couples the
conservative modes in general. The result covers homogeneous energy for
fixed spin and the mass term only. Physical damping, forced response and
rotor qualification require separate evidence.
