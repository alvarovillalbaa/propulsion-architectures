# Published advancing propeller sweeps

The [protocol](protocol.json) freezes six metadata-selected, already source-exposed
UIUC tables before local acquisition and full processing. All signed rows and
terminal source outcomes remain. See [requests](requests.json),
[source review](source-review.json) and [derivation](reference.md).

The study calculates shaft-to-propulsive efficiency, conditional printed-digit
consistency, an ideal actuator-disk power comparison and complete maxima of
declared affine CT/CP interpolants. The independent audit uses a separate parser,
quadratic extrema and another pi construction. These arithmetic bounds do not
enclose physical uncertainty or establish a real propeller optimum, specimen
identity, material property or aircraft performance.

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION
python3.11 -B audit.py capture --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION --study-sha256 STUDY --audit-sha256 AUDIT
```

Acquisition is a separate explicit external curl operation recorded by
`acquire.py`; neither scientific phase uses networking. Outputs are exclusive:
first reports cannot be overwritten. Any scientific correction requires a new
version and deviation. Source export and fresh installation remain storage-gated.
