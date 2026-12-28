# A rotation-only correction leaves gaps between the UIUC advancing sweeps

For all three propeller pairs, scaling the higher-RPM run's rotation
by any factor from 0.9 to 1.1 cannot bring both coefficient channels
into agreement within the published rounding widths. This holds even
when each advance-ratio reading can move anywhere inside its original
display interval. Each pair uses a fixed comparison strip common to
both runs throughout the rotation sweep.
[UIUC Volume 1](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html) · [Brandt and Selig](https://m-selig.ae.illinois.edu/pubs/BrandtSelig-2011-AIAA-2011-1255-LRN-Propellers.pdf)

| Published propeller label | Fixed advance-ratio strip, rounded | Required width factor at printed J and rotation | Certified range for the smallest width factor | Rotation change in the upper-bound witness |
| --- | ---: | ---: | ---: | ---: |
| APC Thin Electric 10×5 | 0.40722–0.62773 | 87.510 | 13.766–15.005 | +4.148% |
| APC Thin Electric 10×7 | 0.14450–0.39955 | 80.694 | 21.322–22.587 | +2.741% |
| APC Slow Flyer 10×7 | 0.45389–0.87136 | 158.771 | 21.708–23.466 | +5.189% |

The width factor multiplies the half-last-decimal margins for
both thrust and power coefficients. The lower bound excludes the
entire gain interval at that factor, using an envelope that contains
every interpolation allowed by the J display boxes. An explicit common
thrust and power curve at printed J gives the upper bound. One
rotation multiplier applies to both channels.
[Frozen method](../../../../successors/uiuc-rotation-compatibility-v1/README.md)

All six source tables and their 106 signed rows were retained. Shaft
power follows torque and rotation, so a change in rotation scales both
coefficients by the same reciprocal square while shifting J. This is a
post-reduction check at fixed thrust, torque, velocity, density and
diameter. The physical source of the differences, including a possible
Reynolds-number effect, remains unresolved.
[Reduction dependencies](../../../../successors/measurement-dependencies-v1/reference.md)

An independent audit rebuilt the movable-J bands from the segment
quadrilaterals, verified 662 excluded gain intervals across the six
lower-bound certificates and checked 404 upper-bound knots. The
outcome replayed byte for byte in a read-only, network-denied Gitless
export.
[Exact results](../../../../successors/uiuc-rotation-compatibility-v1/results/study.json) · [Verification](uiuc-rotation-compatibility-verification.json)
