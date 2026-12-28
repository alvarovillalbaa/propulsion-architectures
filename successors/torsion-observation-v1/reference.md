# Adding a torsional observable without hiding its geometry dependence

[Chen and Howell2018,Eq2](https://link.springer.com/article/10.1186/s10033-018-0214-9)
gives the rectangular Saint-Venant torque/twist series. The selected equation
and nearby definitions were read;no compliant-mechanism data are imported.
[Russell's Penn State theory section](https://www.acs.psu.edu/drussell/Demos/Torsional/torsional.html)
gives the1D torsional wave speed and polar section moment,and explains omitted
warping/coupling effects. Its free-free/fixed-fixed animations and reported
frequencies are not used. [Tefft and Spinner1961](https://pmc.ncbi.nlm.nih.gov/articles/PMC5287276/),
abstract and introduction,provides experimental context for cross-section and
overtone corrections. Its steel measurements do not calibrate this source blade.
Only those sections were read,not a full measurement reanalysis.

## New forward observable

For root angle theta(0)=0 and tip torque GJ*theta_x(L)=0,the1D wave equation
has fundamental wavenumber pi/(2L). Thus
`f_t=1/(4L)*sqrt((G/rho)*J/Ip)`. It describes a separate,nonrotating,uniform
beam test within Saint-Venant assumptions. It is not a coupled spinning-blade
torsional frequency. Restrained warping and warping inertia are not resolved.

For full section widths c>=t,the primary rectangular series is
`J=ct^3/3*[1-192t/(pi^5*c)*sum_odd tanh(n*pi*c/(2t))/n^5]`.
The independent route solves the Prandtl stress-function equation through its
positive double sine expansion:
`J=256*c^3*t/pi^6*sum_odd(m,n) 1/[m^2*n^2*(m^2+n^2*(c/t)^2)]`.
Both retain truncation enclosures. Odd-tail integral comparisons and
`sum_odd 1/n^2<2` give the registered independent remainder. Directed Decimal
arithmetic and neighboring exponential results enclose finite arithmetic.
An exact rational Machin certificate encloses pi near the inherited point;
no rounded endpoint is relabeled a continuum-material uncertainty interval.

## Which ambiguity is removed

For groups `(a,c,k)=(ln(E/rho),ln(G/rho),ln(kappa_s))`,the augmented rows are
`(1/2-s2,s2,s2)`, `(1/2-s3,s3,s3)`,and `(0,1/2,0)`.
With known geometry/model factor `Q=J/(Ip*L^2)`,the third observation distinguishes
G/rho from kappa_s. Common scaling of E,G,rho remains invisible.
The three-group inverse can still have a large condition number because the
section factor remains weakly observed;target-specific error propagation is
more informative than claiming every parameter becomes well determined.

If gamma=dlnQ is unknown,its torsion derivative is1/2. The additional exact
null direction in `(lnE,lnG,lnrho,lnkappa_s,lnQ)` is `(0,1,0,-1,-1)`.
Forcing Q to be known would remove that ambiguity by assumption. Instead the
study retains zero,0.001 and0.01 authored logQ budgets and propagates all box
corners. They aggregate possible section/length/clamp/model-factor errors
without claiming a measured distribution. Parent flap geometry remains fixed;
correlated geometry-error propagation through all three observables is absent.
Isotropic nu conversion uses
`dnu=(1+nu)*(da-dc)`;it is only a local linearization.

The source geometry and partial NASA E/rho card remain exposed inputs;
three source Poisson ratios remain authored. No raw measurement,new material
identification,qualified strength,fatigue or operation follows. The experiment
compares information from hypothetical observables and preserves large-error
or confounded findings instead of silently assuming their nuisance parameters.
