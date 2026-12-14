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
| EXP-015 | 1 | H11 supported: every 144-block window <= 100 after idles up to 100,000 blocks; 2,000 random schedules; exhaustive B=2,D=3; proportional delay reaches 150 |
| EXP-016 | 1 | H12 supported for exact/reset (0 excess, 11,689 withdrawals); ceil (+1,052) and inherit-oldest (+84,372) unsafe; floor 0 |
| EXP-017 | 1 | H13 supported: static partition 0 excess / 0 joint txs; pooled 33,197 conflicts; reference-read +9,579 |
| Z3 (`formal/z3/results.json`) | — | cycle-1 66 checks + cycle-2 temporal family, all as expected |
