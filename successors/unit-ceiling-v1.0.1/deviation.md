# Versioned correction for a closed polynomial contact

The [original v1 freeze](../unit-ceiling-v1/freeze.json), code and
[first execution failure](../unit-ceiling-v1/results/first-failure-primary-capture.json)
remain unchanged. The first matrix stopped at apce_10x5:LIPSCHITZ:LOW,
L=1, epsilon=0, with ArithmeticError: unresolved cubic sign. No complete v1
study or audit was issued. Its original 30 controls and current native checks
remain evidence of their stated scope, not of a passing full new study.

The inherited gate oracle encloses cubic stationary points with rational
intervals. At the closed zero-load limit, exact zero contact can make interval
Horner evaluation inconclusive. Version 1.0.1 retains that oracle and adds an
exact fallback only when it raises ArithmeticError. The fallback checks power
nonnegativity and the conservative gate cubic at both endpoints and every
interior derivative root. Quadratic surds are compared exactly using rational
squares; exact contact is accepted only when nonnegativity is proved.

No source, anchor, class, ideal-load coefficient bound, error budget, acceptance
tolerance or prior outcome changes. The separate audit retains Bernstein
subdivision and imports neither primary constructor nor new sign arithmetic.
Ten additional contact/sign controls supplement the original 30. The new
freeze precedes its complete matrix, but the partial original execution has
been seen. This is a mathematical successor on exposed inputs, not a new
empirical confirmation or untouched holdout.
