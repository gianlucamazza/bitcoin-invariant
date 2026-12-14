# Results index

Each `EXP-NNN/result.json` is deterministic (byte-identical on rerun); `provenance.json` records the
commit, Python version, platform and wall-clock time. Protocols: `research/experiments/`.

| Experiment | Version | Verdict |
|---|---|---|
| EXP-001 | 1 | H4 supported (empirical): 100,000 txs, 0 T1 violations, 0 validator/oracle disagreements |
| EXP-002 | 1 | H6(a) supported: aggregate deviation 0 |
| EXP-003 | 1 | H7 supported: 0 disagreements on 3 posets, 0 amplifications |
| EXP-004 | 1 | I8 supported: all 2,169 substitutions rejected |
| EXP-005 | 2 | H6(b) falsified for real-time windows; RB bounded per claimed epoch |
| EXP-007 | 1 | H4 supported: 0 disagreements across 7 mutation classes |
| EXP-010 | 1 | H5 supported: slopes 0.902 (n), 0.921 (s); attenuation max-flow 2.6 |
| Z3 (`formal/z3/results.json`) | — | 66/66 checks as expected |
