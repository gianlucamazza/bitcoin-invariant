# Novelty assessment (cycle 1, research cutoff 2026-12-14)

Written to be read by a skeptic. Each candidate contribution of the project is classified with the
charter's vocabulary: *Already established*, *Independently rediscovered*, *Equivalent to existing
work*, *Incremental improvement*, *Potentially novel*, *Unverified*, *Disproven*.
Evidence comes from the three review tracks (`bitcoin-script.md`, `covenants.md`,
`asset-protocols.md`, `capability-systems.md`, `linear-logic.md`) plus an independent spot-check
of the six most load-bearing citations (all confirmed; see the journal for 2026-12-14).

## Summary verdict

**The core thesis — per-class conservation of rights in a UTXO model, with identity bound to a
consumed outpoint, authorized issuance and downgrade-only capabilities, all checked locally — is
already established.** Bitcoin Cash CashTokens (activated 2023-05-15) does it at consensus level on a
Bitcoin-derived codebase, including a three-level capability order `none ⊑ mutable ⊑ minting`;
Elements/Liquid, Cardano (multi-asset EUTXO), Ergo, Nervos CKB and Chia do equivalent things by
different means. On **Bitcoin** itself no proposal conserves a non-BTC resource across a
transaction; the closest mechanism, BIP 443 (CCV, Draft), aggregates **satoshis only** and does so
with lower-bound output checks.

**The rate-limit results are known in substance outside Bitcoin**: the impossibility half (T4) is
an instance of Bailis et al.'s I-confluence theorem (a lower-bound threshold under decrements is not
I-confluent: PVLDB 8(3), Table 2 / Claim 13, verified in the PDF), and the constructive half (RB) is
escrow / demarcation / bounded counters. Within Bitcoin, "rate limiting is not fully possible in
multi-UTXO vaults" is stated for MCCV (Optech, 2026-06-05) and fragmentation of per-UTXO limits is
folklore in vault discussions. What we did not find stated anywhere is the precise UTXO mapping and
the time-monotonicity corollary (T6).

## Contribution-by-contribution

| # | Contribution | Classification | Closest prior art | Notes |
|---|---|---|---|---|
| C-1 | Per-domain conservation `out + burn = in + issuance`, checked per tx (V2) | **Already established** | CashTokens; Elements; Cardano UTXO_ma; Ergo | Our T1 is the standard induction; UTXO_ma has a mechanized version (Agda). |
| C-2 | Identity = tagged hash of a consumed outpoint; one-shot genesis (ADR-0003) | **Already established** | CashTokens category id; Elements asset entropy; Ergo token id; RGB single-use seals | |
| C-3 | Conserved minting baton for re-issuance | **Equivalent to existing work** | Elements reissuance tokens; CashTokens minting NFT; Cardano policies | Our baton is non-duplicable; CashTokens' minting NFT *is* duplicable by design. |
| C-4 | Double-counting lemma L1 (per-input existential checks fail; need injective assignment + summation or one global check) | **Independently rediscovered** | Cardano "double satisfaction"; BIP 443 default/deduct rules; Chia ring announcements; CVE-2018-17144 | Useful as a unifying statement; not new. |
| C-5 | Graded rights: attenuation ⇔ up-set conservation (T2); meet on merge | **Incremental improvement** (classical math, new application) | Gale/Hall supply–demand theorem; CashTokens 3-chain; macaroon/Biscuit caveat intersection | No reviewed system offers a ledger-level attenuation relation richer than CashTokens' fixed chain. The theorem itself is classical. |
| C-6 | Complexity split: chains `O(k log k)`, arbitrary posets need max-flow (T3, EXP-010 slope 2.6) | **Incremental improvement** | — | Design guidance for any future primitive: restrict qualifier posets. |
| C-7 | T4: per-epoch limit over fragmentable UTXOs needs partitioned authority or a singleton | **Equivalent to existing work** (Bailis 2014, Thm 1 + Claim 13) mapped to UTXOs | Bailis et al.; Whittaker & Hellerstein; MCCV/Optech for Bitcoin vaults | The mapping "outpoints = coordination units; input-disjoint txs commute" appears unpublished (search was limited). |
| C-8 | RB: allowance as a conserved, lazily refreshed resource (T5) | **Independently rediscovered** (escrow/bounded counter) applied to UTXOs | O'Neil 1986; Barbará & Garcia-Molina; Balegas et al. 2015 | Novel only as a Bitcoin vault design; not deployable without amount introspection and 64-bit arithmetic. |
| C-9 | T6: under Bitcoin's lower-bound-only time, real-time windows are unenforceable; only cumulative schedules; token-bucket capacity does not bound bursts | **Disproven as stated (cycle 2)**; the absolute-only part (T6a) stands — see cycle-2 section | Nakamoto 2010 (no upper time bounds); MCCV's linear timelock scaling; general "use it or lose it" discussions | The ingredients are well known; we did not find the corollary stated. Needs a deeper search before any claim. |
| C-10 | A new opcode `OP_CHECKCONSERVATIONVERIFY` | **Not justified (cycle 1)** | BIP 443, CashTokens | No documented gap yet that existing proposals + arithmetic cannot close; see below. |

## Implications for the research program

1. **Approach D (new consensus primitive) is not currently justified.** The fungible-conservation
   primitive exists elsewhere (CashTokens) and its Bitcoin analogue would be a CCV-like deferred
   per-domain sum; whether that is *smaller* than CCV + arithmetic (H3) is the only open opcode
   question, and it is a cost comparison, not a novelty claim.
2. **Rate budgets are the most valuable track**, but the honest result is mostly negative:
   fragmentation-safe *per-claimed-epoch* limits need escrowed allowance (T4/T5) and amount
   arithmetic; *real-time* limits are impossible under Bitcoin's time model (T6) regardless of
   opcodes.
3. The most defensible outputs so far are of type **D** (expressibility/impossibility, T4–T6 with
   the UTXO↔I-confluence mapping) and **F** (a reusable framework: guarantee categories, graded
   algebra, executable oracle).

## Must-read before any external claim
- Tang, Chow, Fu, Guo, Li, *Staged Multi-step UTXO Workflows via Recursive Invariants*, arXiv
  2609.26305 (OOPSLA 2026) — closest formal competitor; only metadata/abstract read so far.
- Bartoletti, Lande, Zunino, *Computationally sound Bitcoin tokens* (arXiv 2010.01347).
- Deeper search for "escrow" / "bounded counter" / "allowance" + "UTXO" / "covenant".

---

# Cycle 2 update (2026-12-15)

Additional sources read in full this cycle: BIP 68, BIP 112, Delving #2667 (input-triggered
expiry), Nakamoto BitcoinTalk 2010, the bitcoin-dev 2021 rate-limited-address thread, Sanders 2023,
Sapio `VaultTwo`, MCCV (Delving #2539) (`transaction-expiry.md`); Le Boudec & Thiran, Sprunt et al.,
seL4 MCS, Raghavan et al., Stanojević & Shorten (`distributed-rate-limiting.md`); Tang et al.
(PACMPL OOPSLA2 2026, DOI 10.1145/3839489) and Bartoletti–Lande–Zunino (CSF 2021) in full
(`formal-utxo-competitors.md`).

| # | Contribution | Classification | Closest prior art |
|---|---|---|---|
| C-1 (revisited) | T1 for tokens | **Already established** for tokens (Bartoletti et al. Lemma 1 + Thm 6); our native-BTC, fee-aware form is the standard induction | Bartoletti–Lande–Zunino 2021 |
| C-11 | T8: serialized CSV spacing ⇒ `≤ B` per `D`-window, no accumulation | **Independently rediscovered** | ZmnSCPxj 2021-08-13 ("limits a maximum value spendable per any window of the relative timelock"); Sanders 2023; Sapio; minimum-spacing regulators (Le Boudec & Thiran Prop. 1.2.1); seL4 sporadic budgets |
| C-12 | Closure classes of Bitcoin schedules (S1–S4), T6a/T6b, Corollary C-cal; taxonomy of enforceable temporal limits | **Potentially novel as a precise statement / Unverified** — ingredients known (BIP 112 rationale; aj 2025 "can double the delay"; jumping vs moving windows) | no source found stating the classification |
| C-13 | T7/T8′: relative-age buckets / escrowed spacing across split lineages with conserved rate & cap and reset-on-merge; ceil and inherit-oldest counterexamples | **Incremental improvement** (token bucket ∘ escrow transported to UTXO forests) | Le Boudec & Thiran Prop. 1.2.3; O'Neil escrow; MCCV's deposit-reset interaction is unanalysed there |
| C-14 | Coordination trilemma (P1–P4) | **Equivalent to existing work** (Bailis Thm 1 + Claim 13; escrow) | Bailis et al. 2014; Raghavan et al. 2007 |
| C-15 | "CCV cannot cap withdrawal amounts; the gap is amount introspection" | **Already established** in substance (BIP 443 text says amounts must be fixed by signature or future introspection; BIP 346 says the same for TXHASH) — our matrix is a summary | BIP 443, BIP 346 |
| C-16 | Recursive invariants with branch-local cooldowns | not ours — Tang et al. 2026 state that the enforced gap "is branch-local" (p. 357:22), supporting T4 | Tang et al. |

**Revised overall verdict.** No contribution of cycle 2 justifies a new opcode. The
defensible output is a corrected, executable temporal semantics (C-12) plus incremental
fragmentation-safe bounds (C-13), with an honest record of the cycle-1 error. C-12 must not be
claimed as novel before a wider search (Stack Exchange, academic databases on "relative deadline"
covenant semantics).
