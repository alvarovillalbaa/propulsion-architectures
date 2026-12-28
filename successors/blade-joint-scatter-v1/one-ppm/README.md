# One-part-per-million check for the 28 N·m/rad spring

At ±0.2% differential bending rigidity, the original joint-scatter
search backs off in steps of at least four parts per million. Check the
unresolved one-part-per-million spring allowance using the existing
shared-rigidity cover, with its 146 trial rectangles and frozen order
pairs. The proof holds for common rigidity factors 0.9–1.1 and the
full speed interval of 0–3,000 rpm. This targeted calculation was
selected after inspecting the stationary reversal and running a
read-only trial check. The sealed joint-scatter search remains the
record of its original budget and outcomes.

Run `python3.12 -B check_one_ppm.py` to regenerate the proof from pinned
inputs. Compare its stdout byte for byte with `result.json`. The
checker verifies all local form integrals, strict gaps and full
rectangular coverage. The model inputs and proof apply to the
linear first-flap continuum comparison.
