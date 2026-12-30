# Temperature, gas pressure and the complete work boundary

The first coupled reference calculation completed all 18 EN02 producer outputs
and all 36 AE03 consumer rows. All 36 registered comparisons are available and
pass the declared arithmetic support. The required oxygen-fit diagnostic also
completed. There were no producer, consumer or diagnostic failures.

Pressure changes alter gross reversible reaction work, but reversible
conditioning cancels that change when all pure streams begin and end at the
same temperature and reference pressure. This is a state-function identity
checked by the implementation, not a new empirical discovery. The authored
0.8 compression/expansion work efficiencies introduce nonnegative lost work.

| Temperature, K | Standard reversible voltage, V | Standard work, kJ/mol water | Largest absolute gross pressure change, kJ/mol | Largest authored lost work, kJ/mol |
|---|---:|---:|---:|---:|
| 500 | 1.135151 | 219.050862 | 9.572379 | 5.504118 |
| 700 | 1.082094 | 208.812466 | 13.401330 | 7.705765 |
| 1000 | 0.998029 | 192.590397 | 19.144758 | 11.008236 |

Each temperature is a separate reference case. The calculation does not supply
the resources needed to heat feeds to those temperatures. Each row uses one
mole H2, half a mole O2 and one mole gaseous water, with separate pure ideal-gas
reservoirs. The six pressure profiles are all streams at 0.1, 1 or 10 bar, and
H2-only, O2-only or water-only at 10 bar with the other streams at 1 bar.
The consumer crosses these 18 conditions with reversible efficiencies and the
explicitly hypothetical 0.8/0.8 isothermal work-efficiency sensitivity.

The [EN02 producer](https://github.com/alvarovillalbaa/storage-density/blob/932ccd72635caec05f2bead04072f6fd01666c75/successors/gas-thermodynamics-v1/README.md)
evaluates the NIST WebBook Shomate Cp, sensible enthalpy and standard entropy
fits. It uses each fit's own formation-enthalpy reference coefficient, including
water's −241826.4 J/mol anchor. Elemental sensible enthalpy is retained; a
species' fixed-reference h(T) is not its formation enthalpy relative to elements
already at T. The old JANAF 298.15 K reference remains a separate dataset and
version. No gas-water fit is extrapolated below 500 K.

Activities are dimensionless pressure ratios to 100000 Pa. Both entropy and
Gibbs energy receive the ideal pressure correction. AE03 independently
reconstructs every incoming species/reaction ledger from a pinned source
contract before calculating each conditioning leg. It imports no producer code.

For each leg, reversible work input is `n*R*T*ln(p_out/p_in)`. Positive compression
work is divided by its efficiency; negative expansion work is multiplied by
its efficiency. The difference from reversible work is nonnegative loss L.
The [domain derivation](pressure-conditioning-boundary-v1.md)
shows `Wnet=-dG_standard-L`, total heat plus net work equal to enthalpy release,
and total entropy generation `L/T`. Negative conditioning heat/work remains
signed. Treating an expansion with the compression divisor is rejected even
when aggregate energy closure and positive total loss would conceal the error.

NIST uses two O2 fits at 700 K. Their upper-minus-lower differences are
`−1.714022032 J/mol` in h, `−0.003446130728 J/(mol K)` in entropy and
`+0.00067994165 J/(mol K)` in Cp. The selected upper branch and both evaluations
are retained. These are approximation differences between published fits,
with no imposed offset and no interpretation as a physical discontinuity or
an uncertainty interval. Cross-branch numerical checks explicitly include them.

Both computational sources, protocols, data contracts and tests were sealed
before the first 18-output capture. The externally reviewed producer receipt
was then registered before the first 36-row consumer capture. Exposed unit
fixtures and same-team review preceded this local registration; there is no
blinded or independent empirical confirmation. A later-written review summary
records its actual timing without relabeling it as a pre-capture document.

Verification is bound in the [AE03 receipt](pressure-conditioning-v1-verification.json)
and [EN02 receipt](https://github.com/alvarovillalbaa/storage-density/blob/932ccd72635caec05f2bead04072f6fd01666c75/docs/results/2026/11-17/gas-thermodynamics-v1-verification.json):

- 33 focused tests on Python 3.11 and 3.12; original 25 EN02 and 28 AE03 units
  remain separately verified, with all retained old outcomes unchanged.
- Independent coefficient/integral, source-reference, pressure, leg-direction,
  heat, mass and entropy checks: 5,513 comparisons across the complete captured
  matrix. Maximum absolute discrepancy is `1.3721e-64`, below `1e-50` numerical
  support; this is arithmetic support, not physical accuracy or uncertainty.
- Exact replay of all 18 producer payloads, the fit diagnostic and all 36
  consumer rows on Python 3.12.14 and 3.11.16.
- All 54 domain result schemas and 19 FND 0.1.0 artifact envelopes, actual
  payload bytes and 18 producer-parent identities; four format tamper refusals.
- Typed upstream failures and unavailable comparisons remain explicit; a failed
  required diagnostic forces unsuccessful overall status while retaining rows.

The first producer receipt has SHA256
`bfcba605a938abad4f4a0142b18fcf5caad9def54d5f644fd7bed7af7aaf0f8c`;
the first [consumer study](../../../../successors/pressure-conditioning-v1/results/study.json)
has SHA256 `904ee45b76a007936a0f9a3ed86954ef5ace464bfe058fefd551e44160d7c1aa`.
All 24 sealed new-stage files remain unchanged. Initial development failures,
the diagnostic completion-gate correction and the failure-retention clarification
remain recorded; no first scientific outcome was replaced.

The model supplies central property-fit reference arithmetic and complete
consumed-reactant mass only. Kinetics, actual current/power, nonideal gases,
phase stability, air separation, cryogenic feed conditioning, real compressor
performance, equipment mass, cooling, installation and aircraft feasibility
remain unqualified. No physical experiment was added and no source uncertainty
model was invented. Copied code-export and fresh-install proof remain behind
the storage reserve; no installation or publication occurred.

The separate [6061 fatigue-source readiness note](6061-fatigue-source-readiness-v1.md)
preserves a later empirical candidate with unresolved stress definition and
planned-versus-tabulated denominator. It supplies no blade fatigue curve or
life. The full portfolio research objective and recovered-laptop reconciliation
remain active and unfinished.
