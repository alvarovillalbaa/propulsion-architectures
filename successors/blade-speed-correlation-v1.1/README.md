# Resolve the 1 mHz reading boundary at a 1 rpm mismatch

The [first correlation study](../blade-speed-correlation-v1/README.md)
leaves three of the five rotating cases undecided at a 1 mHz additive
halfwidth with a 100 rpm absolute band and 1 rpm pairwise mismatch.
Refine only the cases whose first signed interval straddles the threshold.
Use closer external secants and more speed cells. Keep the same fixed
elastic triples, speed band, calibrated gain conventions and continuous
beam model. The first intervals and all other cases remain frozen.

The result records the common bound across all five rotating cases,
including the two cases already decided. An independent verifier
reconstructs the new modal integrals and continuous bounds and checks the
combination with the pinned first outcome.
