# Cycle 3 — independent review summary

Every original cycle-3 result went to a separate agent briefed only with the files, not with the
author's conclusions. The full reports are:

| Area (charter §11) | Report | Reviewer brief |
|---|---|---|
| Lean verification | `lean-correspondence-review.md` | adversarial correspondence and non-vacuity check, with its own Lean witnesses |
| Consensus semantics (CCV amounts) | `ccv-amount-review.md` | BIP 443 amount semantics; Bitcoin lock and capacity facts |
| Covenant prior art | `../prior-art/script-expressibility.md` | literature on the expressibility of spending conditions |
| Synthesis prior art | `../prior-art/program-synthesis.md` | CEGIS, unrealizability, Bitcoin script synthesis |
| PL theory, synthesis and counterexample discovery | `expressibility-review.md` | atom faithfulness, Lemma R1, L1–L6, engine code, recursion soundness |
| Novelty assessment | `cycle-3-novelty-assessment.md` | each candidate contribution against the literature |

## Findings and their disposition

| Finding | Severity | Disposition |
|---|---|---|
| Lean statements faithful and non-vacuous; build, axioms and kernel replay re-run | OK | — |
| C-cal prose lacked `D ≥ 2, B ≥ 1`; "single block" in T6a needs `n ≤ K`; stale status text | doc errors | fixed (`bbcc0a0`) |
| `T6b_shift` is nearly definitional | concern | stated in SPEC and here: its content is the modelling choice "locks only" |
| Python↔Lean bridge covers admissibility only, not RR/ES steps | limitation | recorded; future work |
| Uniform semantics over {2, 3} leaves recursion-unsafe programs | **major** | v2: amounts {1..4}, honest witnesses at all amounts, sampled validation over 1..6 |
| TXHASH vocabulary missed input prevout values | **major** | v2 adds `in_value` / `in1_value` atoms; L5's "not exact" withdrawn (now conjecture C-L5) |
| L4 false at `B = 0` | confirmed | statement fixed to `1 ≤ B < in`. The reviewer's bounded re-implementation supports L4 for `B ≥ 1`. |
| L1 safe+live form too general | confirmed | condition corrected to honest contexts |
| Uniform semantics applied to non-recursive policies | confirmed | v2 "primary" semantics |
| CLI used instance semantics | confirmed | CLI default is now primary semantics |
| Policy-table cache key ignored `B` for `rate_limit` | latent bug | description now includes `B` |
| CEGIS `max_iter` below universe size | concern | bound now `2·|universe| + 1` |
| Negation of hash-equality atoms; CTV 2-input templates; CCV `*` is taproot only | plausible | recorded in `formal-model.md` §3 as under- or over-approximations |
| R1 is the classical most-specific-conjunction / closure argument | novelty | presented as a known technique |
| L1, L2 established; L4/L5 established in substance (BIP 443, Delving 1527) | novelty | claims scoped to "precise statement + proof", not discovery |
| Package (matrix + certificates + pitfall + Lean) at most a workshop / SoK paper | novelty | `research/paper-outline.md` |

## Residual uncertainty

- Atom faithfulness has not been tested against an implementation, such as Bitcoin Inquisition
  or a regtest node.
- Three modelling assumptions are Unverified: TXHASHX, INTRO64 tweak, CAT+CSFS.
- Finite-model constructions are bounded evidence. EXP-025 measures how they fail outside their
  universe.
- Conjecture C-L5 is open.
