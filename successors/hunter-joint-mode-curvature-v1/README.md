# Joint curvature of the first two Hunter frequencies

With a fixed mass form and boundary conditions, a symmetric
stiffness form affine in squared rotor speed gives concavity of
the smallest squared natural frequency. The sum of the smallest
two squared frequencies is also concave by Ky Fan's variational
principle. It is the minimum trace of the mass-normalized
stiffness on a two-dimensional orthonormal subspace. This test
uses the measured bending modes as the two smallest in that
displacement space.
[Hunter's NASA technical note](https://ntrs.nasa.gov/citations/19710003548) ·
[Ky Fan's variational result](https://pmc.ncbi.nlm.nih.gov/articles/PMC1063101/?page=0)

The two modes were usually read at different rotational speeds.
This analysis retains the original printed speeds and introduces
latent mode ordinates only at the union of those speeds. At each
pitch it constrains both the first ordinate and the sum to have
nonincreasing secant slope. The second ordinate must remain at
least as high as the first. Linear interpolation preserves all
three constraints between nodes.

If the frequency reading can vary by `d` around `f`, normalize
the squared ordinates by `(1+e)^2` for worst relative discrepancy
`e`. The observed ordinate then lies between
`q*(f-d)^2` and `(f+d)^2`, with `q=((1-e)/(1+e))^2`. Maximizing
`q` under the linear shape constraints gives the exact threshold.
A feasible sequence of squared modes supplies the upper witness
in frequency discrepancy. Nonnegative linear constraint weights
certify the matching lower bound. The audit checks both directly
at the original measured speeds and preserves the earlier
[first-mode result](../hunter-first-mode-curvature-v1/README.md).

The shape constraints hold for any fixed geometry, mass and
elastic support within the stated class. A feasible shape witness
leaves construction of an actual mechanical model open. These
are display allowances on one archived vacuum-test blade.
