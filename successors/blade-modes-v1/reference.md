# Straight rotating-beam modal reference

Last updated: 2026-11-17

The frozen [static predecessor](../centrifugal-stiffening-v1/README.md) supplies
the geometry, partial NASA6061 density/modulus and centrifugal axial force.
Its50N dead transverse load is omitted here. We solve infinitesimal free flap
vibration about the straight centrifugally prestressed state; these are not
modes of its loaded/deformed50N cases. New scientific scope is a successor,
with the entire predecessor preserved.

For displacement normal to the rotation plane, kinetic energy is
`T=1/2 integral(mu*w_dot^2 dx)` and incremental potential is
`U=1/2 integral(EI*w_xx^2+N*w_x^2 dx)`.
`N=mu*Omega^2*(L-x)*(2*r0+L+x)/2`, `mu=rho*A` and
`I=chord*thickness^3/12`. Hamilton's principle gives
`mu*w_tt+EI*w_xxxx-(N*w_x)_x=0` with clamped root and free-tip moment/generalized
shear. This uncoupled specialization is our derivation from the predecessor's
energy plus translational inertia. It excludes shear and section rotary inertia,
lag/torsion, precone, Coriolis coupling, forcing and damping.

[NASA CR-2379, Appendices A/C](https://ntrs.nasa.gov/api/citations/19740009497/downloads/19740009497.pdf)
treats rotating-blade flap/torsion dynamics and mass/stiffness formulations.
Its text/OCR was inspected; PDF screenshots failed with cache-miss errors, so
no visual equation audit or new coefficient transcription is claimed. The full
coupled report is not asserted to be this simpler model. The predecessor's
bounded material source and isotropic interpolation assumptions remain in force.

With `s=x/L`, `eta=r0/L` and `kappa=mu*Omega^2*L^4/EI`, seek harmonic shapes:

```
integral(phi''*psi''+kappa*[eta*(1-s)+(1-s*s)/2]*phi'*psi') ds
    = lambda*integral(phi*psi) ds
lambda=omega_n^2*mu*L^4/EI
f_Hz=sqrt(lambda)*sqrt(EI/(mu*L^4))/(2*pi)
```

The primary uses cubic Hermite elements and consistent mass, with root degrees
of freedom eliminated. Signed LDL inertia brackets finite-matrix eigenvalues;
shifted inverse iteration gives shapes. The independent route uses global
`s^2*P_i(2s-1)` polynomials, rational integrals, mass Cholesky whitening and
Jacobi diagonalization. Full positive spectra determine its discrete first
three modes. Both are conforming Ritz approximations. Increasing nested basis
size cannot increase their ordered eigenvalues; increasing Omega² adds positive
geometric stiffness and cannot lower them. These min-max statements do not
supply a rigorous continuum-error interval for either finite basis.

At zero speed, the clamped-free characteristic equation is
`cosh(beta)*cos(beta)+1=0` and `lambda_n=beta_n^4`.
The boundary conditions, shape and frequency equations are also documented by
[TU Graz's cantilever teaching reference](https://lampz.tugraz.at/~hadley/memm/mechanics/cbeam.php).
We independently solve the three known root intervals with Decimal cosine/exp;
extra digits describe arithmetic, not material or experimental precision.

Modes have `integral_0^1 phi^2 ds=1` and positive free-tip shape. Their amplitude
is arbitrary: normalized curvature/slope is not operating strain or stress.
Only slenderness and centrifugal axial-strain assumptions are checked against
the parent's authored model-regime criteria. No strength allowable is admitted.
All physical frequencies remain conditional on the source's partial properties.

Reference harmonics1P/2P/3P are `k*rpm/60`, with no asserted excitation strength.
Adjacent sign changes locate intervals in each finite-basis frequency model,
not exact crossing speeds or certified continuum/physical resonance. Agreement
between FE and polynomial models is numerical evidence only. Real damping,
aerodynamic coupling, forced response, fatigue, assembly and empirical modal
measurements are required before an operating decision.
