# Published evidence for blade root compliance

The model's matched profiles have the same total mass and first radial
mass moment. At a given angular speed $\Omega$, their centrifugal root
force is therefore the same, $F_c=\Omega^2\int r\,\mathrm{d}m$. The spanwise
tension inside the blade can still differ. A root stiffness that depends
on this force would introduce a shared speed-dependent stiffness curve
alongside the blade-to-blade variation studied here.
[Fixed-moment model](../../../../successors/blade-balanced-mass-v1/README.md) ·
[Joint-scatter model](blade-joint-scatter-findings.md)

| Primary source | Observations | Applicability |
| --- | --- | --- |
| NASA, *Large-Scale Advanced Prop-Fan*, section 12, figures 12.2–12.4 | Strain-gauge spectra measured the in-plane and out-of-plane stub frequencies versus speed in a hub and retention test. The measured speed ceiling was 1,599 rpm. Retention stiffness versus centrifugal load was inferred by matching the frequencies to analytical curves. The 1,698 rpm design point appears in the extrapolation. | The native curves can guide a separate load-dependent root model. The stubs and hub belong to that test rig, and the inferred stiffness values include its combined hub and retention response. [NASA report](https://ntrs.nasa.gov/api/citations/19880010922/downloads/19880010922.pdf) |
| Gundlach and Govers, 2019, sections 2–4 | The campaign studied a series of four 20 m wind-turbine blades. Six suspended tests covered two manufacturing stages. One blade also had a clamped test. Inter-blade deviations in modal frequencies and damping were similar in scale to changes associated with finishing. | The tests show the need to retain manufacturing state and boundary condition when assigning variability. Modal differences also include mass, damping and coupled mode shapes. [DLR paper](https://elib.dlr.de/134023/) |

The sources address separate parts of the calibration problem. A
quantitative transfer to the present beam would require traceable
load-dependent rotational stiffness in the modeled flap direction,
spanwise mass and rigidity, and modal data over speed for the same
assembly. The phase of manufacturing and the centrifugal load range are
part of that evidence. The reported order guarantees already hold
pointwise for a load-dependent stiffness curve lying inside the
certified joint band at every speed. A curve that leaves that band
requires a new bound.
