# Forced flap response derivation and scope

The parent [modal derivation](../blade-modes-v1/reference.md) owns the
straight uniform unloaded beam and centrifugal prestress. This successor adds
an explicitly authored load and viscous damping. The
[NPTEL phasor lecture](https://archive.nptel.ac.in/content/storage2/courses/112101096/Mod%2011/Lect2/11.2_3.html)
was read as HTML on2026-11-17 for phase/damping interpretation; embedded equation
images were not inspected. All equations below are derived explicitly here.
No damping value or operating recommendation is taken from that lecture.

Write s=x/L, w=L Re[u(s) exp(i omega_f t)]. With K=Kb+kappa G,
lambda_f=h² kappa, mass damping C=alpha M_phys, and
alpha=2 zeta_ref omega1(0), the dimensionless weak equation is

`[Kb+kappa G-lambda_f M+i gamma M]u=(F L²/EI) ell`,

where `gamma=alpha*omega_f/omega_scale²=2 zeta_ref sqrt(lambda0 lambda_f)`.
Here `omega_scale²=EI/(mu L⁴)` and ell_j=integral H_j f ds.
The canonical lambda0 is the pinned parent polynomial24 zero-spin first
eigenvalue. Holding alpha fixed as spin varies means the effective modal
damping ratio is zeta_ref*omega1(0)/omega_n(Omega), not constant at spin.
The same reference alpha is used for all discretizations.

Uniform f=1 and outward triangular f=2s both integrate to one. F is the
amplitude of the total distributed force, not force per length. The base has
no transverse mean load. The50N alternative is a linear rescaling of the1N
solve; no nonlinear prediction or additional independent evidence is created.

For Hermitian quadratic forms qb=u*Kb u, qg=u*G u, qm=u*M u, cycle means are
Ub=EI/(4L) qb, Ug=EI/(4L) kappa qg, T=EI/(4L) lambda_f qm.
Ug is incremental geometric potential of this prescribed-prestress model,
not full rotor energy. For real forcing fvec, average input power is
`-EI/(2L)*omega_f*fvec^T Im(u)`; dissipation is
`EI/(2L)*omega_f*gamma*qm`. The imaginary part of `u* A u=u* fvec`
equates these powers. The real part gives
`qb+kappa qg-lambda_f qm=Re(u* fvec)`.
Complex symmetric LDL uses a transpose; conjugation belongs in energy forms.

At an exact simple undamped pole, projection onto its null mode requires
zero generalized force for a finite periodic solution. The inherited nonzero
load overlaps violate that compatibility condition. Positive authored damping
makes a finite steady phasor possible. Neither statement estimates transient
growth or authorizes a physical speed crossing.

Field bounds use the exact rational values of serialized decimal polynomial
coefficients. Complex modulus is convex on the Bernstein control hull, so the
largest control modulus bounds the entire interval. Sampled quarter points give
lower bounds on each supremum. Integer-square-root enclosures have36 decimal
places, directed outward. Differentiation includes each element span length.
For strain, the upper bound adds maximum centrifugal DC axial strain to
`t/(2L)*sup|u_ss|`; the lower uses bending alone. This is conservative because
the maximum over phase and the two surfaces is axial_DC+|bending|. Full-field
upper bounds are not certified continuum-response or material uncertainty bounds.

All normal strains are nominal isotropic linear-model values. The material
card has no qualified allowable. WITHIN_AUTHORED_LINEAR_REGIME describes only
the recorded approximation limits; it is not a safety or strength verdict.
