# Complete pressure conditioning of the PR reference

The [new AE-03 consumer](../../../../successors/cubic-pressure-conditioning-v1/README.md)
closes36 same-temperature pressure-conditioning rows from the pinned EN-02
H2/O2/H2O PR reference:18 reused conditions crossed with reversible and authored
0.8 directional work efficiencies. All36 first attempts completed. The old
ideal-gas producer/consumer and every earlier first outcome remain unchanged.

The boundary starts with separated H2 and0.5O2 at T,100000Pa and ends with one
mole H2O at that same T,100000Pa. It includes signed conditioning work, real-gas
enthalpy changes, reactor work/heat and conditioning heat/entropy generation.
The [derivation](../../../../successors/cubic-pressure-conditioning-v1/reference.md)
shows why `Wnet=Wreference_PR-sum(lost_work)` at each fixed T.

```mermaid
flowchart LR
  H["H2: T,100000Pa"] --> HC["H2 pressure conditioning"]
  O["0.5 O2: T,100000Pa"] --> OC["O2 pressure conditioning"]
  HC --> R["Reversible reference reactor"]
  OC --> R
  R --> WC["H2O pressure conditioning"]
  WC --> W["H2O: same T,100000Pa"]
```

Every reversible pressure profile returns the same net work at a given T.
For the all-high profile, every reactor reservoir has pressure1MPa:

| T K | Gross PR work J/mol H2 | Reversible conditioning input J/mol H2 | Complete reversible net J/mol H2 | Added loss with eta=0.8 J/mol H2 |
|---|---:|---:|---:|---:|
| 500 | 224009.519020 | 4941.621134 | 219067.897886 | 5478.218026 |
| 700 | 215609.220886 | 6787.164989 | 208822.055897 | 7696.127116 |
| 1000 | 202211.149671 | 9615.909297 | 192595.240374 | 11008.713463 |

Thus the500K all-high gross result is224009.52J/mol, but its reversible complete
net is219067.90J/mol, equal to the PR100000Pa reference. Its0.8-profile net is
213589.68J/mol. Raising pressure supplies no reversible net-work gain between
these endpoints. Loss is zero for unchanged-pressure reference rows and positive
for all15 nonreference0.8 rows. These are authored isothermal work efficiencies,
not measured compressor/expander or isentropic efficiencies.

The complete reversible PR reference differs from the old ideal reference by
+17.035893,+9.590015 and+4.843582J/mol H2 at500,700 and1000K respectively. Those
small model-form offsets are distinct from the producer's larger gross shifts
at high pressure. Across all36 matched lossy/reversible comparisons, net PR
minus old ideal ranges from+1.697357 to+45.817108J/mol. Neither positive difference
establishes improved storage, fuel-cell delivery or installed propulsion.

The largest per-leg enthalpy change is+425.819621J/mol when water goes from1MPa
to100000Pa at500K. Correct heat is `q_into=delta_h-w_on`; using the old ideal-gas
shortcut `q_into=-w_on` would lose that term. Signed expansion work and heat are
retained. Complete energy residual is at most1.6e-55J/mol and entropy residual
at most2.015e-58J/(mol K), arithmetic quantities with no physical precision claim.

The [independent first audit](../../../../successors/cubic-pressure-conditioning-v1/results/independent.json)
passes2052 checks. It solves physical molar volumes and integrates work over log
pressure; a Maxwell derivative supplies entropy and enthalpy changes. It also
reconstructs NIST chemistry using the frozen AE-03 rational Shomate helper and
independent PR departures, with no EN-02 Python import. Maximum normalized
32-to64 refinement is2.1473e-47. EOS assumptions and parameters are shared, so
implementation agreement does not validate their physical accuracy.

Both [first primary bytes](../../../../successors/cubic-pressure-conditioning-v1/results/study.json)
and the independent report replay exactly on existing Python3.12.14 and3.11.16.
Eleven authored tests pass on each runtime. The
[replay/forgery receipt](cubic-conditioning-replay-and-forgeries.json) retains all
six registered denials, including a false net-work gain whose compensating heat
change preserves the first law, and omission of real-gas enthalpy from heat.
The [FND receipt](cubic-conditioning-fnd.json) records one new envelope and three
integrity/schema denials on existing3.12 only; no FND thermodynamic proof follows.
The [development record](../../../../successors/cubic-pressure-conditioning-v1/development.json)
records28 native tests,3536 native ledgers,30400 independent intervals, native
replay/analysis/diagnostics/export checks and45 native FND envelopes.
[Canonical verification](cubic-pressure-conditioning-v1-verification.json) binds
the evidence and preservation boundary.

Different temperatures have different feed and heat-reservoir states; the table
is not net output from ambient or cryogenic feeds. Mixtures/actual air,
dissociation, kinetics, feed thermal preparation, equipment/tank/cooling mass,
validated PR accuracy and delivered device/shaft performance remain unresolved.
All source conditions were already exposed; this is no new independent physical
confirmation. No recovered laptop data was inspected or merged. Storage Guard
measured19.0GiB free against34GiB required; no installation, new environment,
source export, commit, branch, push or PR was created.
