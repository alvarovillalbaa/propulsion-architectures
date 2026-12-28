# Sufficient energy decay with intermittent mass damping

In the frozen AE-03 fixed-spin bending model, a positive integral floor
in every 250 ms window guarantees energy decay even if mass-proportional
damping repeatedly switches off. Every mode uses the same contraction
bound. The calculation covers 51 positive-peak mass-only families and
retains the parent peak rates of 1, 10 and 100 s⁻¹. The selected
protocol floors are 25% and 50% of peak rate times window length. These
are two synthetic conditions on the damping history, defined in the
[proof](../../../../successors/intermittent-mass-v1/reference.md)
and [protocol](../../../../successors/intermittent-mass-v1/protocol.json).

| Integrated floor | Guaranteed loss per 250 ms window across families, approximate | Sufficient half-energy time, min / median / max | Sufficient time to 2⁻²⁰ energy, min / median / max |
| --- | --- | --- | --- |
| 25% | 0.0232% to 1.1630% | 15.25 / 22.625 / 753.25 s | 301 / 449 / 15,062.5 s |
| 50% | 0.1710% to 5.4328% | 3.25 / 9.375 / 102.5 s | 64.5 / 185.5 / 2,047.25 s |

Time statistics are over 78 inherited views per floor. The ranges of
per-window loss refer to the guaranteed lower bounds, which vary by
operator and peak rate. Stronger floors shrink the allowed history set
and improve the bounds for every covered family. The sufficient times
are conservative. Their variation depends on both the integrated floor
and the lower frequency bound, which ranges from 5.70 to 363.90 rad/s.

All 204 families, 312 views and 936 inherited target rows remain
traceable. Of the 234 covered targets per floor, 135 retain the declared
one-dimensional source domain, 81 lie outside it, and 18 are numerical
benchmark roles. The 78 zero-peak roles still admit undamped motion.
The 624 roles with nonzero material viscosity retain the parent results.
A positive long-run average also admits arbitrarily long initial gaps
without energy loss. Applying the bound to physical damping requires
evidence for the sliding-window floor.

Both full reports replay byte for byte on Python 3.11 and 3.12.
An algebraic audit checks all 102 scenario-family contractions and
468 sufficient times. Another 918 diagnostics evaluate closed-form
propagators for periodic front-loaded, back-loaded and split pulses at
three frequencies. Those trajectories exercise selected cases of the
history class. The guarantee follows from the proof for arbitrary
measurable mass-damping histories and all finite-energy initial states.
Physical damping histories, intermittent material viscosity, forced
response under varying damping and rotor qualification remain open.

[Complete study](../../../../successors/intermittent-mass-v1/results/study.json) ·
[Arithmetic and trajectory audit](../../../../successors/intermittent-mass-v1/results/audit.json) ·
[Owner verification](intermittent-mass-verification.json)
