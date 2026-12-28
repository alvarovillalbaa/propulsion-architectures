# Section loads with fixed blade mass and balance

Use the straight rectangular beam from the pinned spanwise fixture.
Keep its load-bearing material and cross section. Add an authored
nonstructural mass equal to one fifth of the structural mass. The
nominal reference distributes it uniformly. An admissible distribution
can use at most twice that nominal line density at any station.
[Spanwise fixture](../spanwise-blade-v1/README.md) ·
[Centrifugal equilibrium reference](https://ntrs.nasa.gov/citations/19930081038)

Let x run from zero at the root to one at the tip. Write the added
line density as its cap times a measurable fraction w(x) in [0,1].
Fix its mass and first radial moment to their values at w=1/2.
The second arm also fixes the second radial moment and therefore
polar inertia about the rotation axis. These constraints are
`integral x^j w dx = 1/[2(j+1)]`, for j from zero to one or two.
The complementary distribution 1−w has the same moments.

At a station s, the centrifugal-force coefficient N/ω² integrates
outboard mass times radius. The bending-moment coefficient M/a
integrates outboard mass times distance from the station for a
uniform transverse acceleration a. With span L and root radius r₀,
divide both kernels by L. They become
`(r₀/L+x) * 1[x≥s]` and `max(0,x−s)`.
The root kernels are affine, so total mass and balance fix both
root coefficients. Interior kernels can distinguish the outboard
mass even when all three global moments agree.

For each nontrivial station, solve the exact linear program with
w constant on twelve cells. For a polynomial p of degree at most
the highest constrained moment, every admissible continuous
profile obeys

```
integral c w <= integral p/2 + integral max(0,c-p).
```

The discrete dual uses the same bound with the positive part taken
after each cell integration. At half fill its objective equals half
the integral of c plus half the sum of the absolute cell residuals.
The moment columns have full rank, so the dual tends to infinity
as the polynomial coefficients grow. An optimal vertex is found by
enumerating independent sets of zero cell residuals. A primal profile
at the cap where residuals are positive and at zero where negative
attains the discrete bound when the zero-residual cells close the
moment constraints.

Integrate the continuous upper bound by isolating sign changes of the
quadratic residual on monotone pieces. Refine the attainable profile
up to four times using the residual roots snapped to a fixed radial
grid, together with the load break and quartiles. Keep the best
attained value and smallest continuous upper bound. The complement
gives the lower extremum brackets. The independent audit checks
the discrete primal and dual identity, uses discriminant-based root
enclosures, and integrates SI loads directly from the radius.

These are stationary equilibrium coefficients for one rectangular
blade and an authored density cap. Rotor dynamics, load-dependent
deflection, attachments, fatigue, composite layup and physical
allowables remain open.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --freeze-sha256 <pin>
python3.12 -B audit.py <pin>
```

[Findings](../../docs/results/2026/11-27/blade-balanced-mass-findings.md) ·
[Verification](../../docs/results/2026/11-27/blade-balanced-mass-verification.json)
