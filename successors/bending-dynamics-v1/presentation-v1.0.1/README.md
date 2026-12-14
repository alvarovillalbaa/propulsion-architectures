# Outward frequency display correction

Version `ae03/bending-dynamics/presentation/1.0.1` corrects only the six-decimal
upper-frequency display in the original operator CSVand analysis operator view.
The source reader found that the first formatter floored this field. Its
rational root bracket, all model matrices, eigenvalue intervals, decisions,
source comparisons and other six tables were unchanged and remain immutable.

Use [protocol.json](protocol.json) and the new `results/correction.json` plus
`bending-dynamics-operators-v1.0.1.csv` as the canonical operator presentation.
The first CSV,analysis,source tool and FNDartifacts remain to reproduce the
defect. This successor binds those originals before correction;replay checks
the new table exactly. Discovery occurred after capture and is not independent
physical evidence or model tuning. No measurement or operating authority follows.
