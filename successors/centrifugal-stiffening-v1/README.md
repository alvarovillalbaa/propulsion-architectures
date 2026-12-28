# Centrifugal stiffening of a straight blade

This additive AE03 study introduces the geometric stiffness omitted from the
frozen [spanwise beam](../spanwise-blade-v1/README.md). It considers static flap
deflection normal to the plane of rotation, on one uniform straight radial
rectangular beam. The same prescribed 50 N load is compared at zero, parent
1500 RPM and twice-parent 3000 RPM for uniform and outward-triangular loading.

The [reference](reference.md) derives equilibrium, energy and comparison limits.
[Inputs](card.json), [matrix](matrix.json), [source contract](source-contract.json)
and [protocol](protocol.json) remain distinct. Source-backed partial NASA density
and modulus retain their ancestry and uncertainty limits. Qualified strength,
fatigue, aerodynamic loading, full rotor behavior and flight remain unknown.

The primary method is cubic Hermite finite elements with analytically integrated
polynomial stiffness/load terms. An independent exact-rational polynomial
solution of the reduced slope equation supplies bounded continuum references.
Neither imports the old solver. Ten scientific files must be sealed before the
first six-case, eighteen-solve capture. Authored development checks are not new
measurements or a blind confirmation of the source worlds.

From this repository, using existing Python 3.11 or 3.12 without installation:

```sh
PYTHONDONTWRITEBYTECODE=1 python3.12 -B -m unittest discover -s successors/centrifugal-stiffening-v1/tests
PYTHONDONTWRITEBYTECODE=1 python3.12 -B successors/centrifugal-stiffening-v1/study.py --help
PYTHONDONTWRITEBYTECODE=1 python3.12 -B successors/centrifugal-stiffening-v1/independent_check.py --help
```

Capture requires an external raw freeze digest and an atomic first-attempt
claim. Old studies and first outputs are immutable. Keep every registered case,
mesh, failure and outside-domain outcome; changes after capture require a new
version. No physical control, aircraft qualification or source export is implied.
