# Rotating twisted blade benchmark from NASA TN D-6064

The two CSVs transcribe Tables 1 and 2 of Hunter's 1970 NASA report,
printed pages 59 and 60. Table 1 supplies mass per unit length, two
principal bending rigidities and twist measured relative to the spin
plane. The SI columns define the primary model. The printed U.S.
customary values give a unit-conversion and rounding control.
Table 2 contains 23 measured bending frequencies and two computed
zero-speed controls. Hunter attributes the evacuated-chamber tests
to Carpenter and Sullivan, WADC TR 56-298. The transcription was
checked against the table extraction and the report's linear text.
[NASA record](https://ntrs.nasa.gov/citations/19710003548) ·
[Table 1](https://ntrs.nasa.gov/api/citations/19710003548/downloads/19710003548.pdf?attachment=true#page=61) ·
[Table 2](https://ntrs.nasa.gov/api/citations/19710003548/downloads/19710003548.pdf?attachment=true#page=62)

The model has two transverse Euler–Bernoulli displacements in
disk coordinates. Piecewise linear section profiles define the
local principal stiffnesses and angle. The beam is clamped at
0.1524 m from the spin axis and ends at 0.6096 m. The outer span
gives the centrifugal tension at any cross section. The rotating
frame term subtracts the tangential translational mass form times
the square of spin speed. The comparator retains the same
centrifugal tension and omits that term. Under this omission, adding
a uniform pitch angle rotates the complete transverse eigenproblem,
so its frequencies remain invariant.

The primary calculation uses Hermite beam elements, banded LDL
inertia counts and mesh refinement. An independent global Ritz
basis and dense spectral solve test the lowest two modes. A
stationary uniform beam checks the numerical pipeline against the
classical cantilever roots. The published frequency values were
reserved for comparison. The protocol does not tune any stiffness
or root parameters to match them. Discrepancies apply to this
archived configuration and its two measured bending branches.
