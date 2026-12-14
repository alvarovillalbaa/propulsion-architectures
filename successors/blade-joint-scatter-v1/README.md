# Root-joint stiffness scatter with shared and differential blade rigidity

Use the [shared-rigidity model](../blade-shared-rigidity-v1/README.md)
with three moment-matched mass profiles, five nominal rotational springs,
and continuous common bending rigidity factor `A` from 0.9 to 1.1.
Compare independent pointwise bending-rigidity bands of ±0%, ±0.1%, and
±0.2%. At each of these, enclose the independent spring-stiffness band
that preserves the first flap ordering over 0–3,000 rpm.

Use the minimum principle to maximize the slower profile's rigidity
and spring and minimize both for the faster profile. At fixed joint
scatter the two springs at those corners are constant through each
rectangle in `A` and squared speed. For that rectangle the faster
profile's stationary reference form uses its smallest bending rigidity
and its own corner spring. The reference still bounds the second inverse
eigenvalue by form ordering. The inherited convex residual correction
then bounds each full rectangle from its four vertices, using the ratio
of actual to reference rigidity to bound the dual norm. Strict reversal
is established by exchanging the roles at a single admissible point.
[Temple–Kato form inequality](https://arxiv.org/abs/math/0511408)

Search stationary points first for an upper witness. Try a continuous
cover just below it and move farther away when needed. Reuse the inherited
trial families and subdivide the region until every retained cell passes.
The reported interval is between a continuous certificate and an attained
reversal, with any unresolved interval retained. Spring and material
variations are authored sensitivities of the linear continuum model.

Run `python3.12 -B run_joint.py seal`, followed by `capture
--freeze-sha256 PIN` once. Use `replay --freeze-sha256 PIN --study-sha256
HASH` and `audit_joint.py` with both pins for cross-runtime verification.
