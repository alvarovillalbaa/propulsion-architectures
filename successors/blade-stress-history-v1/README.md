# Fixed material-point signed stress history

This additive producer turns an explicitly authored nonnegative flap-load-scale block into nominal signed normal stress at one fixed interface side and one material surface. It executes the exact pinned spanwise model bytes, preserving its archived source/results. Geometry, material, temperature, RPM, body acceleration, section side and surface stay fixed. Only the scalar flap scale varies linearly between knots.

The channel is `sigma(t)=N/A+z*M(t)*h/(2I)`, with fixed `z=-1` or`+1`. Both limits at a section step remain separate physical choices. Surface transverse shear is zero under the source rectangular parabolic-shear approximation. The exporter retains the full base load shape, resolved rho/E, provenance, dimensions, every evaluated knot and reproducible request/source hashes. The fixed configuration excludes the varying aerodynamic load scale. It never follows a moving peak or unsigned von Mises envelope.

The histories are **assumed quasi-static**, not solutions of rotating-beam dynamics or observed loads. Timing does not validate neglected vibration, resonance, centrifugal stiffening, torsion, retention or notch effects. Constant RPM and constant prescribed load produce constant stress, which does not establish a fatigue cycle. Partial NASA6061 rho/E supplies no qualified strength or fatigue curve. [Source mechanics and limitations](../spanwise-blade-v1/README.md) remain controlling.

The six [registered authored inputs](matrix.json) ask one equal-peak exposure question; none is a new measurement. `simple` and`nested` have the same extrema,40s period and20scale-second integral. Nested reversal structure can add exposure without changing peak stress. The [AE05 consumer](../../../propulsion-durability/successors/closed-blade-cycles-v1/README.md) counts only explicitly closed blocks; no damage or life is inferred.

From this repository:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=successors/blade-stress-history-v1:successors/blade-stress-history-v1/src python3.12 -m unittest discover -s successors/blade-stress-history-v1/tests
PYTHONDONTWRITEBYTECODE=1 python3.12 successors/blade-stress-history-v1/study.py freeze
PYTHONDONTWRITEBYTECODE=1 python3.12 successors/blade-stress-history-v1/study.py record
PYTHONDONTWRITEBYTECODE=1 python3.12 successors/blade-stress-history-v1/study.py check
```

`freeze` records a bounded exact source/input hash inventory without copying source. `record` exclusively creates the first handoff directory, retains each error/refusal and supplies raw-byte pins plus exact matrix JSON pointers. `check` recomputes every slot against immutable first bytes. Freeze/capture commands are one-time actions, not setup steps needed to use `produce(request)` or `write_exclusive(path,history)`. A receiver must obtain the expected raw pin from the registered handoff; hashes do not authenticate provenance declarations.

No source export, dependency environment, hardware or physical fatigue validation is implied. The retained [development failure](development-checks.json) corrects an authored zero-crossing test assumption before freezing; no original source or outcome was changed.
