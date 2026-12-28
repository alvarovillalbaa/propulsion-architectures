# Rotating-section kinetic energy and Rayleigh weak form

This derivation extends the preserved [unloaded flap model](../blade-modes-v1/reference.md).
Let e_r,e_t rotate at constant Omega about e_z. For section coordinates y,z,
with y tangential and z normal to the rotor plane, a section tilted by theta
about e_t has position relative to its centroid
`y e_t+z(-sin(theta)e_r+cos(theta)e_z)`.
Differentiation gives internal velocity components
`(-Omega*y-z*theta_dot*cos(theta), -Omega*z*sin(theta), -z*theta_dot*sin(theta))`.
Symmetric-section integration eliminates yz terms. After removing the constant
base-spin term, its kinetic energy per span is
`rho*I/2 * [theta_dot²+Omega² sin²(theta)]`, with I=chord*thickness³/12.
The small-slope approximation theta=w_x therefore adds **both**
`rho*I*w_xt²/2` and `rho*I*Omega²*w_x²/2` to kinetic energy.

The latter is a coordinate-dependent kinetic term, so the Lagrangian T-U gives
a negative contribution to effective restoring stiffness. Keeping only rotary
mass misses it. The independent four-point cross-section velocity fixture checks
the kinetic identity; it is a mathematical fixture, not a material experiment.

The accessible primary [Algolfat,Wang,Albarbar2022 article](https://journals.sagepub.com/doi/10.1177/09576509221089146)
was read as HTML on2026-11-17. Its equations3,24,25 and Rayleigh specialization
confirm the rotary mass and negative spin stiffness structure. No NREL numerical
data, force/damping values or empirical conclusions are transferred. Publisher
pages for the2018 isospectral article and2013 tapered-beam article returned403;
the Polish Academy PDF returned a cache miss. Those full texts were not read.
The inherited centrifugal resultant is independently derived by the outboard
mass integral; the article's tension normalization in equation8 is not imported.

With s=x/L and dimensionless field u=w/L, define
`S(v,u)=integral_0^1 v_s*u_s ds`, `tau=I/(A L²)`.
Then the undamped weak equation is
`(M+tau*S) u_tt/omega_scale² + [Kb+kappa*(G-tau*S)] u = fvec`.
The full model uses both terms; the deliberately incomplete mass-only ablation
uses M+tau*S and Kb+kappa G. At hP the full dynamic stiffness becomes
`Kb-kappa*[h²*M-G+(h²+1)*tau*S]`.
This preserves positive bending metric for crossing-spectrum whitening, even
when the bracketed crossing metric is indefinite. Counts remain finite-basis
numerical evidence. The earlier Euler-Bernoulli continuum theorem is unchanged
and is not reused as a theorem for this new operator.

For clamped slopes, u_s(s)=integral_0^s u_ss(t)dt gives S<=Kb/2. Thus full
stiffness is coercive if1-kappa*tau/2>0, since G>=0. In this bounded source
range that guard can be checked directly from exact geometry and spin parameters.
Natural free-tip force follows the full weak form: it contains rotary dynamic
and spin terms as well as bending shear. A static zero-shear Euler-Bernoulli
condition must not be imposed separately on the Rayleigh problem.

The inherited authored mass-proportional damping is alpha*M_total, with the
same numerical alpha as the parent for every speed/model. It is not recalibrated
to each model's altered zero-spin frequency. For omega_f=h Omega,
`[Kb+kappa*(G-flag*tau*S)-lambda_f*(M+tau*S)+i*gamma*(M+tau*S)]u=fvec`.
Here flag=1 for full Rayleigh and0 for the mass-only ablation. The complex
factorization remains symmetric-transpose LDL; energy quadratics use conjugation.

Cycle-mean kinetic energy separates into
`EI/(4L)*lambda_f*(u*M*u+tau*u*S*u)`.
Effective spin potential separates into positive tension energy
`EI/(4L)*kappa*u*G*u` and negative sectional spin contribution
`-flag*EI/(4L)*kappa*tau*u*S*u`.
These are energies of the prescribed-speed reduced model, not total rotor energy.
The real/imaginary weak identities retain the inherited energy/power checks.

All field bounds start from the exact rational expansions of saved vector
coefficients. Bounds on complex Bernstein controls and sampled moduli are
outward square-rooted and physical quantities are again outward rounded to36
decimal places. There is no intermediate polynomial coefficient quantization.
This bounds the reported finite field, not continuum discretization error or
uncertain physical properties. Nominal axial/bending strain and all approximation
criteria retain their parent semantics and have no qualified material allowable.
