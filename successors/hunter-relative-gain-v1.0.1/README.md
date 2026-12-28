# Correct fractional-speed angular constraints

The [first relative-gain study](../hunter-relative-gain-v1/README.md)
derived two exact lower bounds. Its half-rpm upper construction failed
the independent audit because diagnostic row labels used a slash both
as a separator and inside fractional speeds. Splitting the label
turned some fractional speeds into their integer numerators.
[First audit failure](../../docs/results/2026/12-03/hunter-relative-gain-v1-audit-failure.json)

Keep the first frozen result. Reconstruct the two witnesses using the
already computed squared-speed factor in each 40° constraint. Run the
same independent derivative and full shape audit. This is a versioned
correction of the selected numerical comparison.
