# Independent displacement and section rotation

Let u=w/L and psi be the small rotation of a cross section about the tangential
axis. They are independent. Engineering mean shear strain is u_s-psi;nominal
bending normal strain is y*psi_s/L. The root fixes u and psi,while u_s may be
nonzero. Imposing u_s=0 as well would overconstrain this shear-deformable model.

Using the inherited [rotating-section derivation](../blade-rayleigh-v1/reference.md),
the dimensionless elastic,spin and mass forms for test fields(v,chi) are

`K0=integral psi_s*chi_s+sigma*(u_s-psi)*(v_s-chi) ds`,
`Geff=integral q(s)*u_s*v_s-tau*psi*chi ds`,
`M=integral u*v+tau*psi*chi ds`.

Here tau=I/(A L²),sigma=kappa_s*G*A*L²/EI and G=E/[2(1+nu)]. The same
centrifugal outboard-mass resultant q and the same source E,rho,geometry,
temperature and fixed decimal pi are retained. Nu0.25/1/3/0.4 and kappa_s=5/6
are explicitly authored sensitivities;they do not identify actual6061 shear
properties. No shear modulus or allowable is newly measured or qualified.

Search extracts of the [TU Delft course](https://teachbooks.tudelft.nl/computational-modelling/structural_linear/Tutorials/Gridap_timoshenko.html)
identified its shear-locking topic. Direct requests to both course URLs timed
out;the course full text was not read or used as a numerical reference. The accessible
[Algolfat,Wang,Albarbar2022 article](https://journals.sagepub.com/doi/10.1177/09576509221089146)
discusses Timoshenko shear corrections and rotary effects. Its numerical wind
turbine data and reduced single-field equation are not used here. Our coupled
rotating weak form follows the explicit energy above,not an empirical fit.

The matrix equation at drive frequency h*Omega is
`[K0+kappa*Geff-h²*kappa*M+i*gamma*M]x=fvec`,
with the same parent numerical alpha in C=alpha*M. Transverse force enters only
the displacement equations;there is no applied section moment. All loads have
zero transverse mean. At a crossing,positive critical parameters of
`K0-kappa*(h²*M-Geff)` are counted in each finite space using inertia or a
complete elastic-whitened spectrum. K0 is positive under the two clamp conditions.
Earlier EB continuum-count results do not transfer to this new operator.

The FE displacement space is piecewise cubic C1 Hermite;the rotation space is
piecewise quadratic C0 with independent midpoint rotations. Derivative(u) lies
in the rotation space. Before boundary constraints there are4n+3 unknowns;
removing only root u and psi leaves4n+1. Enforcing zero shear then gives the
2n-dimensional clamped Rayleigh space. Thus the thin-beam limit retains all
Rayleigh finite-element bending fields rather than collapsing to a rigid field.
This algebraic compatibility and static analytic fixtures are checked;no broad
inf-sup theorem or universal error bound is claimed. All forms use full analytic
polynomial integration,without reduced quadrature.

The independent basis uses two s*shifted-Legendre expansions with exact rational
integrals. Their root values vanish while displacement slope remains free.
Dense real-block elimination differs from primary complex banded LDL. Complete
elastic whitening differs from primary signed-inertia crossing localization.

For zero spin and a total uniform distributed force amplitude F,the static tip
is `F L³/(8EI)+F L/(2 kappa_s G A)`. For outward triangular2s loading it is
`22/15*F L³/(8EI)+2F L/(3 kappa_s G A)`. These are derived by integrating
shear force and bending moment. Root displacement slope is F/(kappa_s G A),
whereas root section rotation is zero. Distinct development cards exercise both
expressions and the high-shear-stiffness Rayleigh limit.

Cycle-average energy separates bending,shear,centrifugal tension,negative
section-spin potential,translational kinetic and rotary kinetic terms,all with
factor EI/(4L). The imaginary/real weak identities give dissipation/input-power
and dynamic-energy checks. These are energies of a prescribed-speed reduced
model,not total rotor energy or empirical validation.

Bounds refer to exact polynomial expansions of serialized finite vectors.
Five authored approximation checks bound displacement/span,displacement slope,
section rotation,mean shear strain and DC-plus-bending nominal normal strain.
The latter uses psi_s. Additional section/shear limits are0.1/0.005;they are
approximation criteria,not material allowables or resolved peak shear stresses.
Formal out-of-regime results are retained and do not predict nonlinear amplitudes.
