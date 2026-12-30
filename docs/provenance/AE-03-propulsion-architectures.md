# AE-03 — Aircraft propulsion architectures across energy carriers

**Proposed repository:** `propulsion-architectures`  
**Status:** Proposed comparative research, 2026-10-28; no performance results or hardware readiness claims.  
**Intent source:** [eng-research, Aerospace → Alternative propulsion](https://app.notion.com/p/402a1ee8bd068049accae3dcf68095ae), asking how motor design changes between regular, hydrogen, and bio propulsion.

## 1. Correct the comparison before building the experiment

The source mixes an energy carrier with an energy-conversion architecture. Hydrogen may feed a fuel cell that drives an electric motor, or a combustion engine. A compatible bio-derived aviation fuel may use an existing combustion architecture. “Hydrogen motor” and “bio motor” therefore do not define comparable engineering categories. The thesis must compare complete propulsion chains, with every converter and storage subsystem visible.

Use five explicitly named study branches: battery → inverter → motor → propulsor; conventional aviation fuel → combustion engine → propulsor; compatible bio-derived/SAF blend → combustion engine → propulsor; hydrogen → fuel cell and buffer battery → inverter/motor → propulsor; and hydrogen → combustion engine → propulsor. The final branch is a bounded conceptual comparator, not a design-for-build program. Preserve the portfolio's electric-propulsion preference as the main design direction while permitting non-electric reference branches to answer the source question.

[ICAO's SAF guide](https://www.icao.int/sites/default/files/sp-files/environmental-protection/Documents/Sustainable-Aviation-Fuels-Guide_100519.pdf) explains the compatible drop-in blend concept [AER-S04]. This motivates a fuel-property and compatibility study rather than an assumption that every bio-derived fuel requires a new engine. Specific blend approvals and current fuel standards must be checked when a fuel is selected; no blanket compatibility claim is made here.

## 2. Research questions and standalone product

RQ1: which subsystem changes dominate installed mass, volume, cooling burden, and mission energy when the carrier changes? RQ2: under what mission duration and power profile does each architecture become infeasible or noncompetitive? RQ3: how do conclusions change after accounting for buffer sizing, reserves, degradation, thermal management, and storage integration?

H1: architecture rankings change when installed storage and cooling are included instead of comparing fuel or cell energy density alone. H2: mission-dependent buffer sizing alters the hydrogen fuel-cell system's mass–efficiency frontier. H3: within a documented compatible fuel specification, a SAF comparison requires fewer fundamental powertrain changes than switching from combustion to a hydrogen fuel-cell electric chain. A hypothesis that is unsupported or dependent on unavailable data must remain so in the final report.

The independent deliverable is a propulsion-chain model library, component-card schema, mission solver, and comparison report generator. A researcher can supply their own component maps and obtain architecture break-even plots. It is a useful engineering tool even if it finds no viable alternative for the reference aircraft. A potential commercial product is traceable feasibility analysis; financial viability is not established.

## 3. System boundary, model fidelity, and interfaces

The first five-way comparison covers shaft-driven propeller/rotor architectures. Proposed reference studies use one light fixed-wing mission and one shaft-driven regional-aircraft conceptual mission. A jet-propulsion extension requires a separate thrust/true-airspeed/mass-flow adapter and a declared propulsive boundary; the shaft-power interface does not cover arbitrary engines. Their actual payload/range/power requirements must be frozen from chosen public reference cases; avoid inventing a single aircraft to represent all aviation. A separate eVTOL demand profile can be imported, but conclusions from cruise-dominated aircraft must not be transferred to hover-dominated missions without rerunning the analysis.

Model storage, converter, power electronics, mechanical transmission if present, propulsor, cooling, pumps/compressors, wiring, controls, and reserves. Separate usable stored energy from gross chemical or electrical energy. State lower versus higher heating value for fuel energy, total versus usable fuel mass, tank and insulation mass, and the selected reference conditions. Include auxiliary loads and parasitic power consistently.

| Input or output | Required semantics |
|---|---|
| Demand profile | Time in s; shaft/electrical power in W with boundary declared; rotational speed in rad/s; altitude in m; ambient temperature in K |
| Component card | Mass in kg; envelope volume in m³; efficiency map domain; maximum continuous/transient rating; provenance; uncertainty |
| Energy carrier | Density in kg/m³ at declared conditions, usable fraction, energy basis in J/kg, storage losses, compatibility evidence |
| System result | Installed mass/volume, time-series energy and heat, unmet demand, active constraints, reserve consumption, degradation assumptions |
| Comparison | Equal-mission normalization, architecture version, sensitivity, evidence class, unsupported regimes, excluded lifecycle stages |

No model may extrapolate beyond a component map without an explicit, versioned extrapolation policy and uncertainty treatment. Missing tank mass or cooling data makes a system comparison incomplete, not exceptionally efficient. [NASA's fuel-cell aircraft modeling study](https://ntrs.nasa.gov/citations/20240008078) is a primary reference for treating hydrogen-electric propulsion as an integrated system [AER-S05]. [OpenConcept](https://mdolab-openconcept.readthedocs-hosted.com/en/latest/) is a candidate computational adapter [AER-S02], not evidence that all five branches are already implemented.

## 4. Experimental program

First implement a transparent spreadsheet-equivalent analytic baseline and verify energy conservation across a constant-demand case. Next implement a dynamic mission model with efficiency maps and thermal constraints. Compare architectures at equal aircraft task, installed-system boundary, reserve policy, and component maturity assumptions. Report both a common-technology baseline and any speculative future scenario with separate labels.

Run a structured sweep over mission duration, peak-to-average power, ambient temperature, storage specific energy, tank gravimetric efficiency, component power density, converter efficiency, and thermal-system penalty. Use consistent correlated uncertainty where components share assumptions. Do not treat low mass, high efficiency, and low cooling burden as independent best cases if they come from the same trade-off.

Perform ablations removing storage containment, thermal mass, auxiliaries, and buffer transients one at a time. These intentionally simplified runs demonstrate how boundary omissions change conclusions; they are not candidate performance claims. For hydrogen-electric systems compare fixed and optimized buffer policies; for compatible SAF compare documented fuel-property variation while holding the compatible engine architecture fixed unless evidence supports a change.

Report Pareto fronts, infeasible regions, primary sensitivity contributors, and break-even intervals. Evaluate held-out mission profiles and extreme-but-in-domain conditions. Keep a separate section for embodied/lifecycle emissions if data supports it; vehicle energy consumption and zero onboard CO₂ are not equivalent to lifecycle climate benefit. Cost comparisons require dated price scenarios and must not be presented as forecasts.

## 5. Evidence acquisition and uncertainty

Use public manufacturer curves only with source date, operating conditions, and redistribution rights. Prefer published experimental maps and primary research with reproducible methods. Candidate curves inferred from figures require digitization uncertainty. Synthetic maps are useful test fixtures but must never be labeled commercial component data.

Calibrate one subsystem at a time and reserve independent conditions for validation. Use mission-level paired comparisons and uncertainty propagation; high-resolution time samples are not independent experimental replicates. Where public data is insufficient, report a threshold analysis: what installed tank mass or converter performance would be required for viability? This is a defensible thesis result without pretending that a component meeting the threshold exists.

The [EASA electric/hybrid propulsion material](https://www.easa.europa.eu/en/document-library/product-certification-consultations/electrichybrid-propulsion-system) is a source for future applicability mapping [AER-S06]. This project does not establish compliance or specify an experimental hydrogen installation.

## 6. Acceptance criteria

Numerical tolerances are proposed implementation assumptions that must be preregistered:

- **AE-03-R1:** Every branch has a complete boundary ledger. Electricity-to-shaft, chemical-to-shaft, and propulsive efficiency are separately named and never compared as if identical.
- **AE-03-R2:** Constant-demand analytic fixtures close energy within 0.1%; transient residuals meet a justified tolerance under step refinement, with a provisional 1% integrated-energy threshold.
- **AE-03-R3:** All five architecture branches are analyzed or explicitly classified as data-limited. Missing evidence cannot be replaced with silently favorable defaults.
- **AE-03-R4:** The same reference missions receive base, uncertainty, and omitted-subsystem ablation runs. Unmet demand is reported rather than filled by an unmodeled energy source.
- **AE-03-R5:** Component maps include provenance, validity domains, and held-out checks. Break-even conclusions identify dominant assumptions and confidence limitations.
- **AE-03-R6:** The thesis reaches supported, inconclusive, or negative conclusions for each hypothesis and exports reusable component/system cards. A positive alternative-fuel performance gain is not required.

## 7. Dependencies, repository plan, and next work

Require only FND-01 `research-contracts` for portfolio artifact compatibility. Optional EN-02 `storage-density` pack envelopes constrain electrical storage; EN-04 `thermal-efficiency` may contribute generic heat-exchanger model artifacts only after aviation applicability is checked. AE-08 `propellant-management` can provide storage/feed uncertainty envelopes. Publish powertrain cards to AE-01 `sensing-aircraft`, AE-02 `civilian-air-taxi`, and AE-05 `propulsion-durability`. These are versioned exchanges, not mandatory runtime imports.

AI-03 `data-feedback` can curate component curves, AI-02 `factuality-uncertainty` can check claim provenance, and AI-01 `evaluation-lab` can compare surrogate/model-selection methods. FND-02 `decision-runtime` is optional for an engineering-assistant experiment, with numerical solvers remaining the source of calculated outputs.

Proposed structure: `src/carriers/`, `src/converters/`, `src/thermal/`, `src/mission/`, `component_cards/`, `reference_missions/`, `experiments/`, `validation/`, and `thesis/`.

1. **AE-03-T1:** Freeze taxonomy, aircraft reference cases, system boundary, and maturity scenarios.
2. **AE-03-T2:** Create evidence-bearing component cards and analytic balance fixtures.
3. **AE-03-T3:** Implement mission sizing and architecture adapters, with explicit unsupported states.
4. **AE-03-T4:** Run matched comparisons, ablations, uncertainty, and break-even analyses.
5. **AE-03-T5:** Publish reusable models and a thesis that separates available evidence from required technology thresholds.

Any physical electrical, combustion, or hydrogen tests require a separately designed facility program and responsible engineering review. The present scope ends with computational analysis and a specified evidence plan.
