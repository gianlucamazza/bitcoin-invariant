# Prior art (milestone M1)

Research cutoff: **2026-12-14**. Every source was read by a review track on that date unless marked
*Unverified*. BibTeX: [`../bibliography.bib`](../bibliography.bib).

| File | Scope | Track |
|---|---|---|
| [bitcoin-script.md](bitcoin-script.md) | Deployed primitives: P2SH, timelocks, Taproot/Tapscript, sighash, Miniscript, presigned/deleted-key covenants | A |
| [covenants.md](covenants.md) | CTV, APO, CCV, OP_VAULT, TXHASH, CAT, CSFS, GSR, Simplicity, BitVM, Ark, CoinPools, LN-Symmetry; rate-limit discussions | A |
| [asset-protocols.md](asset-protocols.md) | Colored Coins … RGB, Taproot Assets, Elements, CashTokens, Cardano, Ergo, CKB, Chia, Zcash, Move/Sui | B |
| [capability-systems.md](capability-systems.md) | Object capabilities, KeyKOS/EROS/seL4/Capsicum, macaroons, SPKI, UCAN, Biscuit, Move, ERC-4337 | C |
| [linear-logic.md](linear-logic.md) | Linear/affine logic, separation logic, resource algebras, Petri nets, UTXO formalizations, I-confluence/escrow/bounded counters | C |
| [related-work.md](related-work.md) | Narrative synthesis for the paper | integration |
| [comparison-matrix.md](comparison-matrix.md) | One-table comparison | integration |
| [novelty-assessment.md](novelty-assessment.md) | Classification of every candidate contribution | integration |

## Method
Three independent review tracks with primary-source-only instructions; then an independent
spot-check of the six most load-bearing claims (BIP 443 text and status, BIP README statuses,
arXiv 2609.26305 metadata, Bailis et al. Claim 13 in the PDF, CashTokens README rules,
CVE-2018-17144 notice) — all confirmed, with one wording nuance (a CashTokens mutable NFT "may
create one NFT", recorded as "at most one" in our model since burning is also allowed).

## Known gaps in this review
Items each track marked *Unverified* are listed at the end of its file. Not yet read in full:
Tang et al. 2026 (arXiv 2609.26305), Bartoletti–Lande–Zunino tokens paper, the 2026 vault
comparison report, Taproot Assets docs (lightninglabs URL returned 404; a fork of the BIP text
was used).

## Cycle 3 additions (2026-12-15)
- `script-expressibility.md`: formal and informal work on what Bitcoin spending conditions can
  express, and on covenant expressiveness. Verdict: no existing work classifies the concrete
  proposals in one semantics with minimal primitive sets (BibTeX prefix `sx-`).
- `program-synthesis.md`: synthesis, CEGIS and unrealizability. Bounded "not found" is not
  unrealizability (prefix `syn-`).
