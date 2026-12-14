# Centrifugal tension preserves load-shape extrema and orders static response

2026-11-20. Owner AE03. Version `ae03/spin-load-order/1.0.0`.

The [successor](../../../../successors/spin-load-order-v1/README.md) extends the
previous unprestressed load-shape argument to the existing static straight
radial centrifugal beam operator. This is a written theorem and source-bound
numerical consequence study; it does not measure a rotor or evaluate new
spinning optimal endpoint values.

For positive piecewise EI and continuous nonnegative **nonincreasing** tension
N, the unit tip influence remains strictly convex. The
[proof](../../../../successors/spin-load-order-v1/derivation.md) reduces the
fourth-order beam to a mixed second-order slope equation, then applies
negative-part and positive Green arguments. Consequently the prior central-band
minimum, outer-band maximum and uncapped relaxed limiting load shapes persist
at every finite real Omega in this fixed-geometry operator. Source class
feasibility is unchanged. All 40 inherited classes remain, including their two
cap/moment incompatibilities; three original outside-domain cases remain.
The load forms are preserved; numerical rotating optimum values remain pending.

For ordered nonnegative N and a fixed nonnegative transverse dead load,
**slope and deflection decrease at every point**, and the root elastic bending
moment decreases. This comparison uses no spanwise monotonicity assumption on
N. For centrifugal N, order is by Omega squared. The result does not order
interior curvature, axial-plus-bending stress, strength or fatigue; axial stress
can increase while flap deflection falls. The fixed body load is preserved
across candidates, and its response can change with spin.

An exact increasing-tension counterexample limits the convexity claim. On unit
span, EI=1 and N=12/(4-5s+2s²)>0, the influence is
w=s²/5-s³/6+s⁴/20 and is concave for 2/3<s<1. At cap12, force1 and moment5/6,
two split ordinary-density bands have displacement **365/7077888 less** than
the central band. Both have the same cap, force and moment. Thus positive
tension alone does not preserve the central-band minimum. This does not
contradict centrifugal tension, whose spanwise derivative is nonpositive.

Verification retains:

- Eight authored source cases, nine centrifugal-coefficient cells and 27
  independent quadratic identity checks. Each cell has positive EI/mass and a
  continuous nonnegative nonincreasing N/Omega². These are mathematical
  hypotheses, with no repaired physical domain or authenticated specimen.
- Six existing continuum references, 65 nodes each, three speed pairs and two
  quantities: 780 profile comparisons plus six root-moment comparisons.
  There are **774 strict orders and 12 exact equalities**, zero overlaps or
  contrary intervals. They are reused intervals, with **zero new continuum
  solves**; source-node signs illustrate rather than prove the continuous result.
- Separate base10 integer/cross-product arithmetic checks every interval and
  rational gap. Separate source prestress construction and five-node Boole
  integration check the counterexample. Written theory, source and strict JSON
  IO are shared; no primary science implementation or formal proof checker is used.
- Nineteen T1/T2 controls per runtime; four exact study/audit replays on existing
  Python 3.11.16 and 3.12.14; twelve complete-report corruption refusals.
- 835 CSV rows and 11,374 cells read back. Six derived FND artifacts and 18
  unit/payload/producer tamper refusals pass; no measured dataset or equipment
  admission is issued.
- Ten native commands pass, preserving 28 units per runtime, 3,536 sizing
  ledgers, 30,400 Decimal interval diagnostics, 45 FND envelopes and the original
  eight-case spanwise diagnostic. Older continuum references are bound and
  inspected, not newly recomputed by this work.

Freeze SHA256:
`db9ed1c61685d7022c23266e1d790a5f8918359d1f6f1d659f39ece506fa5169`.
[Study](../../../../successors/spin-load-order-v1/results/study.json) SHA256:
`4b25a6732680b1efbe035e11feedc7bada5c7d9b03d2b7414529651539516296`.
[Audit](../../../../successors/spin-load-order-v1/results/audit.json) SHA256:
`e38623e8924317fb03974ae5b6bce32b8e532aa92634f15adb00f53984f13e7f`.
The [owner closure](spin-load-verification.json) and
[workspace closure](../../../../../docs/results/2026/11-20/spin-load-verification.json)
bind prior outcomes, source hypotheses and all local preservation checks.

Next: validated numerical rotating influence/optimal endpoint values if needed,
followed by independently supported radial loads/caps, geometry/material
metrology and admissible installed conditions before physical use. The fixed
dead-load one-dimensional static operator excludes aerodynamic feedback,
extension-dependent mass/tension, twist, shear, dynamics, retention and fatigue.
General mathematical Omega is not a qualified RPM envelope. No physical rotor,
native/consumer admission, aircraft, hardware, publication, operating authority
or recovered-laptop merge. Source export/fresh installation remain storage-gated.
The global portfolio goal remains active.
