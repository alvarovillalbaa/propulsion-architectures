# Sharp midspan bending bounds

This analytic follow-up was selected after seeing the numerical
enclosures. It uses their unchanged density cap and moment arms.

At midspan the bending kernel is `max(0,x−1/2)`. Replace an allowed
profile by its average with its reflection about midspan. This
preserves the mass and the first and second moments when those
moments are fixed to their uniform values. It preserves the bending
objective because the odd part of the kernel integrates against the
fixed first centered moment. Hence an optimum can be taken symmetric.

Write t = 2|x−1/2| and let v(t) be the density fraction at that
distance. The mass condition is `integral v = 1/2`. The normalized
bending objective becomes `integral t v / 4`. Without an inertia
constraint the maximizing density is one on [1/2,1] in t and zero
elsewhere. Subtract the constant 1/2 from t to see that this selection
attains the positive-part bound at fixed mass. The exact objective is
3/32.

Fixing polar inertia adds `integral t² v = 1/6`. Use a band of
half-width h = 1/4 centered at m = √5/4. Its measure is 1/2 and
its second moment is `2 h m² + 2 h³ / 3 = 1/6`. Write a = m−h,
b = m+h. The residual `−(t−a)(t−b)/(a+b)` is positive inside
the band and negative outside. It equals t minus a linear combination
of 1 and t². Its positive-part bound is attained by the proposed band.
Thus the exact objective is √5/32. The complement attains the minimum.

Including the unchanged structural mass and comparing with the
uniform trim reference, the relative maximum rises by 1/12 without
the inertia constraint and by (√5−2)/12 with it. The lower departures
have the same magnitude. These bounds concern the mass-proportional
component of bending. The aerodynamic contribution is outside the
comparison.

[Exact symbolic values and enclosure check](results/midspan.json) ·
[Reproduction script](midspan.py)
