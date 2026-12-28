# Blade root-spring point-key correction

The [first capture](../blade-root-spring-v1/results/failure.json)
stopped at the zero-rpm clamped reference lookup. The published
steady-spin study stores exact rational rpm values as JSON
strings. This version normalizes those coordinates before
calling the preserved solver and audit. It pins the failed
freeze, attempt marker and failure record before capture.

The [original derivation](../blade-root-spring-v1/README.md)
defines all five springs, the speed range and the exact
continuous-beam certificates. This correction uses that
physical study and preserves the initial failed outcome.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_corrected.py replay --freeze-sha256 <pin>
python3.12 -B run_corrected.py audit --freeze-sha256 <pin> --study-sha256 <pin>
```
