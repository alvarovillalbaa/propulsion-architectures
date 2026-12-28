# Root flexibility compresses the difference between blade modes

All five modeled common root springs preserve the first-flap
frequency order of the three moment-matched blade profiles
throughout **0–3,000 rpm**. The order is the outboard-force
witness, the uniform profile, and the complement. At
1,500 rpm, the modeled 28 N·m/rad spring lowers the uniform
profile from about **36.58235 to 27.51400 Hz**. It reduces the
spread between the two complementary profiles from
**0.094520–0.094522 Hz** to **0.002029–0.002031 Hz**.
[Rigid-root comparison](blade-balanced-spin-findings.md)

| Common root stiffness (N·m/rad) | Uniform first-mode frequency at 1,500 rpm (Hz) | Complementary-profile spread at 1,500 rpm (Hz) |
| ---: | ---: | ---: |
| 28 | 27.514001–27.514002 | 0.002029–0.002031 |
| 112 | 28.769233–28.769234 | 0.006819–0.006821 |
| 448 | 31.551843–31.551844 | 0.024896–0.024898 |
| 1,792 | 34.508604–34.508605 | 0.058877–0.058879 |
| 7,168 | 35.963873–35.963874 | 0.082728–0.082730 |
| Rigid clamp | 36.582347–36.582348 | 0.094520–0.094522 |

The numbers are outward enclosures. All 45 finite-spring
point frequencies at 0, 1,500 and 3,000 rpm lie below the
corresponding clamped intervals. The speed certificate uses
30 closed intervals across the five discrete stiffnesses,
with all three pairwise orders proved on each interval.

The spring holds translation fixed and permits rotation at
the root. Under pure root rotation, mass depends on the
line density's second moment. The geometric stiffness
depends on its first and second moments. These moments
match across the three profiles, so the pure-rotation
trial gives a common value. The remaining frequency
separation depends on how spanwise bending couples to
that root rotation.
[Model and proof](../../../../successors/blade-root-spring-v1/README.md)

The first frozen run stopped at the clamped reference
lookup because the parent stored rational rpm keys as
strings. Version 1.0.1 parses those keys as exact
rationals and preserves the beam, stiffnesses, numerical
proof and speed grid. Both attempts and the initial
failure are retained. The independent audit integrates
the mass, stiffness and residual forms on each original
density span.
[Original failure](../../../../successors/blade-root-spring-v1/results/failure.json) ·
[Corrected results](../../../../successors/blade-root-spring-v1.0.1/results/study.json) ·
[Verification](blade-root-spring-verification.json)

All spring constants and density profiles are authored
model inputs. Attachment measurements, stiffness between
the tested levels and forced vibration remain open.
[Elastic beam boundary context](https://www.sciencedirect.com/science/article/pii/S0022460X1930255X)
