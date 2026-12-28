# Both Hunter bending modes under a shared pitch model

At the printed speeds, fitting the first two bending modes jointly across all three pitches needs about **95.67 Hz²** of additional squared-frequency allowance, compared with **15.89 Hz²** for the first mode alone. The extra allowance extends each squared ±0.005 Hz display interval. It cannot be read as a constant offset in hertz. [Hunter, Table 2](https://ntrs.nasa.gov/api/citations/19710003548/downloads/19710003548.pdf#page=62) · [Earlier first-mode result](hunter-shared-pitch-findings.md)

| Speed treatment | Minimum joint allowance (Hz², outward-rounded bounds) |
| --- | ---: |
| Printed speeds | 95.6699170916–95.6699170919 |
| Independent ±0.5 rpm | 93.5916327460–93.5916327463 |

Both exact enclosures are narrower than 3 × 10⁻¹⁰ Hz². The residual widths come from bounding the sine terms from above and below. The minimizing speed corner and the stricter angular constraints admit a shape through all 23 expanded reading windows. [Frozen joint result](../../../../successors/hunter-joint-angle-v1/results/study.json)

The comparison uses all 23 experimental frequencies. At zero speed the three pitch settings share each modal ordinate. At positive speed it enforces ordered eigenvalues, concavity of the first ordinate and of the two-mode sum, and angular limits for both ranks and the sum. The two measured modes use their own original speeds. The common knot grid carries the latent ordinates needed to compare them without pairing readings from different speeds.

Five readings account for the rise in the lower bound. Three second-mode readings combine with two first-mode readings to constrain the curvature of the two-mode sum at 20°. The equal-speed angular bound supplies the unmeasured second-mode ordinate at 20° from the 40° reading. The necessary allowance decreases with the speeds of the 1,484, 2,561 and 4,513 rpm readings and increases with those of the 1,568 and 1,576 rpm readings. Exact interval derivatives establish those directions throughout the complete independent-speed box. The remaining 18 readings are still required for the attaining shape. [Five-reading inequality and model](../../../../successors/hunter-joint-angle-v1/README.md)

| Pitch | Mode | Printed speed (rpm) | Speed at the minimizing corner (rpm) |
| ---: | ---: | ---: | ---: |
| 40° | 2 | 1,484 | 1,484.5 |
| 20° | 1 | 1,568 | 1,567.5 |
| 20° | 2 | 1,576 | 1,575.5 |
| 20° | 2 | 2,561 | 2,561.5 |
| 20° | 1 | 4,513 | 4,513.5 |

The original paper's stationary frequencies, 21.85 and 86.32 Hz, were calculated. There are no stationary observations in Table 2. At the printed-speed minimum, the outer dual puts the first stationary frequency below **0.000074 Hz**. Imposing 21.85 Hz increases the necessary allowance to at least **119.6347 Hz²**. That is a lower bound for the added condition. The second stationary frequency has a marginal upper bound of about 90.4811 Hz at the original optimum. [Source report](https://ntrs.nasa.gov/citations/19710003548)

The fitted objects are piecewise-linear spectral shapes under a symmetric affine-in-squared-speed stiffness hypothesis. Hunter's experiment measured frequencies and gives no measured mode-shape check. The comparison leaves material properties, mounting conditions and actual instrument errors unresolved.

The audit checks 23 measurements, 2,040 shape inequalities, 11 primal–dual certificates and all five derivative signs across the speed box. It also checks the 32 vertices and the eight vertices of the inherited first-mode chord. Python 3.11 reproduces the captured bytes and Python 3.12 audits them in a read-only Gitless stage with networking disabled. Changing a stationary endpoint and rehashing the result still fails the audit. [Verification receipt](hunter-joint-angle-verification.json)
