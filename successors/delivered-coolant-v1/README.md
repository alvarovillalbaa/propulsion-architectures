# AE-03 delivered-power coolant v1

Fixed original hardware, exposed18source configurations, two ambient histories.
This successor enforces both stored inventories and buffer power before computing
actual delivered shaft power, unmet service and coolant temperatures under its
authored policy. See [equations and proof limits](reference.md) and the
[frozen registration](protocol.json). No new holdout or physical evidence.

Use existing Python3.11/3.12, standard library only, with bytecode disabled:

```sh
python -B -m unittest discover -s successors/delivered-coolant-v1/tests/unit
python -B successors/delivered-coolant-v1/study.py seal
python -B successors/delivered-coolant-v1/study.py capture --freeze-sha256 HASH
python -B successors/delivered-coolant-v1/study.py crosscheck --freeze-sha256 HASH --study-sha256 HASH
python -B successors/delivered-coolant-v1/study.py replay --freeze-sha256 HASH --study-sha256 HASH
python -B successors/delivered-coolant-v1/study.py crosscheck-replay --freeze-sha256 HASH --study-sha256 HASH --crosscheck-sha256 HASH
```

Freeze and first outcomes are exclusive writes. Every failure stays recorded;
corrections after freezing require a successor version. Source bindings must
match before and after capture/replay. The cross-check shares the new recurrence
and inverse; its different arithmetic/thermal implementation is a limited check.
Source export, fresh install, full aircraft validity and operating authority
are not established by local capture or replay.
