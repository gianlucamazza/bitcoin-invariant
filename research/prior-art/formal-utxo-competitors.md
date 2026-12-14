# Formal UTXO competitors: Tang et al. (OOPSLA 2026) and Bartoletti–Lande–Zunino (CSF 2021)

Reviewer note, 2026-12-14. Both papers were read in full from the arXiv PDFs
(arXiv:2609.26305v2, 25 pp.; arXiv:2010.01347v2, 20 pp.), extracted with `pdftotext`.
Quotations are verbatim from that extraction; math symbols may have lost some
typesetting (e.g. the modalities, rendered below as `⊡i` predecessor and `⊠i` successor).
Anything not read directly is marked **Unverified**.

---

## 1. Tang, Chow, Fu, Guo, Li: "Staged Multi-step UTXO Workflows via Recursive Invariants"

### 1.1 Bibliographic verification

| Field | Value | Source |
|---|---|---|
| Authors / affiliations | Shuyang Tang (Shanghai Jiao Tong University); Sherman S. M. Chow (The Chinese University of Hong Kong); Hongfei Fu, corresponding author (Shanghai University of Finance and Economics); Zihan Guo (Sun Yat-sen University); Guoqiang Li (Shanghai Jiao Tong University) | PDF p. 357:1; matches Crossref |
| arXiv | 2609.26305, cs.CR; v1 22 Sep 2026, v2 23 Sep 2026; comment "To appear in OOPSLA 2026" | arXiv abs page |
| Venue status | **Published**: Proc. ACM Program. Lang. (PACMPL) Vol. 10, No. OOPSLA2, Article 357, October 2026, 25 pp. | PDF footer + ACM reference format, p. 357:1 |
| DOI | 10.1145/3839489. Resolves (HTTP 302) to dl.acm.org/doi/10.1145/3839489. Crossref: container "Proceedings of the ACM on Programming Languages", vol. 10, issue OOPSLA2, pages 1192–1216, published 2026-10-01 | doi.org + api.crossref.org, checked 2026-12-14 |
| Dates | "Received 2026-03-17; accepted 2026-06-10" | p. 357:25 |
| Artifact | Zenodo doi:10.5281/zenodo.21702929; code github.com/htftsy/CTVPlus; Coq file `CoqVrf/innerLogic.v` | pp. 357:17, 357:24. **Unverified** (not opened) |
| Full version (Appendices A.2, B.1, B.2, C, D) | Cited as [34] "Full version"; not in the arXiv PDF | **Unverified** (not read) |

The arXiv comment "To appear" is out of date. The paper is published in PACMPL with a DOI.
I did not view the dl.acm.org landing page itself: the DOI resolves there and Crossref holds the metadata.

### 1.2 Problem

Multi-step UTXO protocols have to thread state through outputs explicitly. A prepared
successor transaction can go stale when a competing spend confirms first. The authors propose
transaction-level "recursive invariants" (RIs) to carry workflow rules forward.
> "a prepared next-step transaction may become stale when another valid spend confirms first. Explicit state threading therefore shifts consistency maintenance, off-chain tracking, and transaction rebuilding onto the protocol boundary" (Abstract, p. 357:1)

> "We call this transaction/validation model and RI interface CTV+. Rather than commit to a specific successor transaction, an RI constrains whichever transaction later realizes a referenced successor position." (§1.1, p. 357:2)

### 1.3 Formal model of UTXO / transactions (§3.1)

- Ledger is "a canonical, append-only sequence of validated transactions, abstracting away consensus and reorgs" (p. 357:6).
- Definition 1 (Transaction): `tx ∈ Z × G × (G)+ × (Z)+ × (G)+ × ((Z)+)^3 × bexpr × (Z)*`. The fields are id, proposer key, signatures, integer fields `x`, group fields `y`, inputs `in` with amounts `im` and output indexers `oi`, one RI formula `ri`, and continuation markers `λ`. Outputs are **not** fields of the transaction: "Output-spender identifiers and output amounts are not immutable components of tx. Instead, they are ledger-derived metadata determined by later spending transactions" (p. 357:6). The amount of output `j` (`om_j`) is fixed by whichever later input realizes it.
- "The model has no implicit per-output owner" (p. 357:6).
- Ledger-relative balance: `bal_Δ(q) := Σ_i q.im_i − Σ_{j∈OutPos_Δ(q)} q.om_j` (p. 357:7).
- Acceptance Accept(Γ, tx) has six conditions: (o1) fresh, gap-free output positions; (o2) non-negative amounts; "(o3) Balance consistency: for the proposed transaction and every affected parent, bal_{Γ+}(q) ≥ 0 for every q ∈ {tx} ∪ {Γ[p] : p ∈ P}"; (o4) unique id; (o5) the transaction's own RI is admissible; (o6) every parent's RI is re-checked (p. 357:7).
- Definition 2 (Valid Ledger): reachable from Γ0 by accepted extensions; "By construction, every valid ledger has ... non-negative realized amounts, and balance consistency." (p. 357:7)
- Coinbase is a sentinel `base`; issuance is delegated to a host-specific `coinBaseEval` (p. 357:12).

### 1.4 Logic and semantics (§3.2, §4.1)

- The DSL has arithmetic, group and Boolean expressions with modalities `⊡i` (input i's transaction) and `⊠i` (the transaction realizing successor position i). Other primitives: block height `Λ`, exogenous randomness `Rnd`, unknown `Ω`, `Ver`/`SVer`, `HasIn(i)`, and RI-matching `⊡i/⊠i RI(a1,...)` with continuation markers `λ` (p. 357:8).
- **Three-valued: yes, Kleene strong K3.** "our statically typed DSL uses Kleene's strong three-valued semantics: such a clause is unknown until realized and then re-checked" (§1.1, p. 357:3). "The evaluator bEval_{Γ,tx} : bexpr → {⊥, U, ⊤}" (Def. 6, p. 357:15).
- Admissibility (Def. 7, p. 357:16): "Γ, tx |= p iff tx ≠ ⊥tx, FieldWF_{Γ,tx}(p), and bEval_{Γ,tx}(p) ∈ {U, ⊤}." "Thus, |= denotes validation admissibility, not classical truth: ⊤ and U are designated, while ⊥ rejects".
- Purity (Def. 3) and the evaluable fragment (Defs. 4–5) rule out "output-of-output reasoning and future-sensitive ancestor-output dependencies" (p. 357:9).
- The deduction system N (Fig. 1, p. 357:17) has propositional rules plus modal distribution rules K, ∨D and ∧D. "we claim soundness, not completeness."

### 1.5 Main results (stated)

- **Lemma 1 (Parent-local stability)**, p. 357:10: "Let Γ+ = Γ · tx be an accepted extension of a valid ledger and P = {tx.in_k : k ∈ [|tx.in|]}. If q ∈ Γ carries an evaluable RI formula and q.id ∉ P, then bEval_{Γ+,q}(q.ri) = bEval_{Γ,q}(q.ri). Hence only direct parents need RI re-checking."
- **Theorem 1**, p. 357:14: "CTV+ simulates any UTXO counter machine. Since UTXO counter machines are Turing-complete, CTV+ is Turing-complete." The construction follows Bartoletti et al. [2] and assumes unbounded integers and chains (§3.4).
- **Theorem 2 (Soundness)**, p. 357:17: "For any valid ledger Γ, transaction tx, and p ∈ bexpr, if there is a field-well-formed derivation of Γ, tx ⊢ p, then Γ, tx |= p." It is proved against the label-abstracted semantics; the checker-side RI-instance labels are "not part of the denotational relation proved sound here."
- Informal refinement claim (§3.3, p. 357:12): "checker acceptance refines the formal model; the converse need not hold". This is not a numbered theorem.
- There is **no** theorem about value conservation, supply, or aggregate or rate bounds.

### 1.6 Coverage checklist

| Topic | Handled? | Evidence |
|---|---|---|
| Numeric sums across inputs/outputs | **Per-transaction only.** (o3) is an inequality, inputs ≥ realized outputs (the fee slack is allowed), and is imposed as an acceptance rule. Asset-level sums appear only in case-study RIs, e.g. split `⊠1x2 + ⊠2x2 = x2`, merge `⊡1x2 + ⊡2x2 = x2` (p. 357:21). No global conservation theorem. | pp. 357:7, 357:12 ("Checks balance consistency"), 357:21 |
| Aggregate / rate limits | **Per-transaction caps and per-branch cooldown only.** Example `om2 < 100` "bounds position 2 if realized" (p. 357:5). The cooldown is explicitly *branch-local* (p. 357:22). No cumulative budget across UTXOs. | pp. 357:5, 357:10, 357:21–22 |
| Global properties | Out of scope by design: "has no native ledger-wide scan or quantification over unrelated UTXOs; such properties require carried summaries, commitments, or authenticated witnesses." | §1.2, p. 357:3 |
| Time / timelocks | **Only through block height Λ** from the inclusion context. There are no nLockTime/nSequence fields. A relative-gap constraint is expressed as `x1 − ⊡1Λ > minGap` (parent-to-child inclusion gap) and an absolute one as `Λ < exTime`, `x1 ≤ Λ`. "Both neighborhood covenants and CTV+ can encode timelocks" (p. 357:4). | pp. 357:4, 357:8, 357:21–22 |
| Splitting / merging | Yes, in the "Fungible Layer-Two Assets" case (modes transfer/split/merge/genesis). Merging distinct RI instances is blocked by checker-side labels: "If its inputs induce conflicting labels for the same RI formula, the checker rejects the transaction." | pp. 357:11, 357:21 |
| Target chain | "Bitcoin-like" UTXO. Needs **consensus changes**: "Transactions must carry an RI formula and continuation markers, validators must invoke the RI interpreter, and nodes must maintain or reconstruct ledger-derived output metadata." Compared with EUTXO/Cardano, but does not target it. | §3.3, pp. 357:13–14 |
| Safety vs liveness | "RI safety does not imply liveness or recovery" | §1.2, p. 357:3 |

### 1.7 Implementation and evaluation (§5)

- "a Python 3.13.2 RI interpreter and cost estimator for the six reported benchmark traces" (p. 357:22). There are six case studies: NFTs; a guessing game with a beacon; fungible layer-two assets (split/merge); collective payments; a transfer-tax token; and a branch-local cooldown.
- Baseline: Solidity 0.8.27 on Remix VM. The proxy is "normalized by Ethereum Virtual Machine (EVM) opcode gas weights; the proxy is not EVM gas" (p. 357:22).
- Results: "approximately linear" cumulative proxy growth. Endpoint proxy-to-gas ratios are "3.6%–23.7% (unweighted mean 10.8%)" on the five trace-aligned cases, and the cooldown ratio is 11.7%. "These proxy-to-gas ratios do not measure runtime speedups or deployable fee reductions" (p. 357:22).
- Benchmark/spec drift: "Some final camera-ready specification refinements are not reflected in those benchmark encodings" (p. 357:22).

### 1.8 Stated limitations (verbatim)

- "no native ledger-wide scan or quantification over unrelated UTXOs" (p. 357:3).
- "It does not imply constant time for arbitrary RI size, nesting depth, or operand cost." (p. 357:3)
- "The formal semantics uses mathematical domains, whereas the benchmark implementation uses finite 256-bit representations." (p. 357:3)
- "RI safety does not imply liveness or recovery ... an evaluable RI formula may admit no continuation" (p. 357:3).
- "The concrete checker stores at most one RI formula and one checker-side instance label per transaction" (p. 357:3).
- Requires consensus-critical changes plus "RI-aware parsing, relay, mempool policy, wallets, and tooling" (p. 357:14).
- The cooldown is "branch-local; successor ownership also requires key binding" (p. 357:22). The taxed-transfer case says "Realization of those positions, binding om1 to total input, and transfer-ownership preservation require additional clauses." (p. 357:21)
- Appendix C of the full version "discusses additional limitations" (p. 357:3). **Unverified** (not read).

### 1.9 Comparison with project results

**T1 (per-tx balance ⇒ global conservation). Verdict: not contained.** Tang et al. impose per-transaction balance as an acceptance rule, (o3) `bal ≥ 0`, and note that valid ledgers have "balance consistency" "by construction" (p. 357:7). They never state or prove a global supply or conservation theorem, for native value or for RI-tracked assets. Their asset cases enforce local sums (`⊡1x2 + ⊡2x2 = x2`, p. 357:21) without lifting them to a ledger-wide invariant. The closest earlier statement of the T1 shape is Bartoletti et al., Lemma 1 / Theorem 6 (§2.9 below), which Tang cite as [2].

**T2 (attenuation as up-set conservation over a qualifier poset). Verdict: not addressed.** The paper has no capability, qualifier or poset notion, and no attenuation. Continuation markers `λ` carry step-local state; nothing is ordered or monotonically restricted.

**T4 (per-epoch limits over fragmentable UTXOs need partitioned authority or a singleton; I-confluence). Verdict: not contained, but the paper gives concrete supporting evidence and the same motivating application.**
- Their only rate-like case is explicitly local per branch: "Because they may branch, the enforced gap is branch-local" (§5.1, p. 357:22). This is the failure mode T4 formalises. Under fragmentation (branching successor positions 1 and 2, both propagating the RI), each branch enforces its own limit, so the aggregate is not bounded.
- Table 1 (p. 357:19) anchors this case to the T4 application: "Smart-account wallets use spending-cap and allowance modules (e.g., Safe) [30, 31]." → "RI-encoded per-branch cooldown with a parent-to-child inclusion-gap threshold until expiry."
- Global properties are excluded by design: "no native ledger-wide scan or quantification over unrelated UTXOs; such properties require carried summaries, commitments, or authenticated witnesses" (p. 357:3).
- The checker-side instance labels, which reject merging inputs of distinct RI instances (p. 357:11), are an implementation-level partition discipline. They are not a theorem about authority partitioning.
- The paper has no impossibility result and does not cite Bailis et al. / I-confluence. **T4 should cite this paper** as a recent formal system whose rate-limit encoding is branch-local, which T4 explains and makes sharp.

**T5 (allowance as a conserved, lazily refreshed resource). Verdict: not addressed.** No allowance or budget is conserved across splits, and nothing is refreshed. The per-transaction cap `om2 < 100` (p. 357:5) is stateless per step. Continuation markers could in principle carry a counter (e.g. `⊠1 RI(λ1 + 1)`, p. 357:9), but no such allowance construction or conservation argument appears.

**Time (sliding-window limits via relative timelocks). Verdict: partial overlap in mechanism, not in result.** The cooldown constraint `x1 − ⊡1Λ > minGap ∧ x1 ≤ Λ` (p. 357:22) is a parent-to-child height-gap rule, the RI analogue of a relative timelock (BIP 68/112). It enforces minimum spacing per branch, not a sliding-window budget, and it uses the abstract `Λ` rather than Bitcoin's `nSequence`/`OP_CHECKSEQUENCEVERIFY`. "Both neighborhood covenants and CTV+ can encode timelocks" (p. 357:4). **Cite as related**: the project's sliding-window construction differs because it bounds cumulative spend per window and uses deployed Bitcoin relative timelocks.

**Overall:** Tang et al. is a validation-interface paper: a K3 logic, a soundness proof for a deduction system, locality and Turing-completeness results. It does not subsume T1, T2, T4, T5 or the time result. Its branch-local cooldown is useful independent evidence for T4's premise. It must appear in related work as the most recent formal UTXO-workflow system, because it targets the same spending-cap/allowance use case.

---

## 2. Bartoletti, Lande, Zunino: "Computationally sound Bitcoin tokens"

### 2.1 Bibliographic verification

| Field | Value | Source |
|---|---|---|
| Authors / affiliations | Massimo Bartoletti (Università degli Studi di Cagliari); Stefano Lande (Università degli Studi di Cagliari); Roberto Zunino (Università degli Studi di Trento) | arXiv PDF p. 1. Crossref lists Zunino's affiliation as Cagliari, which differs from the PDF. |
| arXiv | 2010.01347v2 [cs.CR], 9 Feb 2021 | PDF margin |
| Venue | **Published**: 2021 IEEE 34th Computer Security Foundations Symposium (CSF), Dubrovnik, Croatia, 21–25 June 2021; IEEE; pp. 1–15 | Crossref |
| DOI | 10.1109/CSF51468.2021.00022. Resolves (302) to ieeexplore.ieee.org/document/9505235 | doi.org, Crossref, checked 2026-12-14 |

The IEEE version was not read. It is 15 pp. while the arXiv version is 20 pp., so text and numbering may differ: **Unverified**. Page numbers below are arXiv PDF pages.

### 2.2 Problem

The goal is secure fungible tokens on Bitcoin. Existing covenants "can check that the token units are preserved upon split actions, but they cannot ensure this property upon join actions" (§I, p. 1). The paper proposes "neighbourhood covenants, which can inspect not only the redeeming transaction, but also the siblings and the parent of the spent one" (§I, p. 1).

### 2.3 Models

- **Symbolic model (§III, p. 5).** Deposits `⟨A, v : τ⟩_x` with actions gen, burn, split, join, xchg and give (Fig. 5). Configurations form a commutative monoid under `|`.
- **Bitcoin model (§IV).** Following Atzei et al. [16], transactions are records `in`, `wit`, `out = {scr, val}`. Valid extension requires, among other conditions, that "the sum of the amounts of the inputs of T is greater or equal to the sum of the amount of its outputs." Time is omitted: "Bitcoin transactions can also impose time constraints ... Since time constraints are immaterial for our technical development, we omit them." (footnote 1, p. 6)
- **Neighbourhood covenants (§V).** Adds an output field `arg` and operators `rtxo(e)`, `stxo(e)` (sibling) and `ptxo(e)` (parent), plus `verscr`, `verrec`, `inlen`, `outlen`, `txid`, `inidx` and `outidx` (Fig. 9). Parent access goes only one level: "an operator which can go up the transaction graph only one level, i.e. up to the parent of the current transaction" (§II, p. 4).
- **Computational model (§VI–VII).** Runs are bitstrings: broadcasts plus appended transactions. Users follow PPTIME strategies, and there is a single adversary Adv.
- Logic: classical. Script evaluation may be undefined (⊥, strict operators). It is **not** a three-valued logic in Tang et al.'s sense.

### 2.4 Main results (stated)

- **Lemma 1** (§III, p. 5): "Let S be a finite symbolic run. For all τ ≠ B: bal_τ(S) = minted_τ(S) − burnt_τ(S)". Proof: "By induction on S, and by case analysis on each step. Inspecting each symbolic semantics rule, we can see that each step preserves the amount of token units, except for minting ([GEN]) and burning ([BURN])".
- **Theorem 2** (§V, p. 8): "Neighbourhood covenants can simulate any UTXO-counter machine. Hence, they are Turing-complete." The construction relies on "the use of unbounded integers in our model, while Bitcoin only supports 32-bit integers".
- **Lemma 3 / Lemma 4** (§VII): unspent symbolic deposits have spendable computational outputs. Forged token outputs are unspendable: "If (T, i).tkid does not correspond to any tx output in B_C, then (T, i) is unspendable."
- **Theorem 5 (computational soundness)** (§VII, p. 12): for honest strategies Σ^c_A = ℵ(Σ^s_A) and any adversary strategy, the experiment of generating C with |C| ≤ η^k and checking for a conforming symbolic S with S ∼ C "returns 1 with overwhelming probability w.r.t. the security parameter η." It assumes collision-resistant hashes and unforgeable signatures.
- **Theorem 6** (§VII, p. 13): "Let S ∼ C. If gen(x, v) is fired in S, generating a fresh token τ, then: bal_τ(S) = bal_{txout(x)}(C)". This lifts Lemma 1 (value preservation) to the computational model.

### 2.5 Coverage checklist

| Topic | Handled? | Evidence |
|---|---|---|
| Numeric conservation across inputs/outputs | **Yes, per token.** Per action, split `rtxo(1).tkval + rtxo(2).tkval = ctxo.tkval` and join `rtxo(1).tkval = stxo(1).tkval + stxo(2).tkval` (Fig. 10). Globally, Lemma 1 and Theorem 6. | §III, §VI, §VII |
| Aggregate / rate limits | No | not discussed |
| Time / timelocks | **Omitted** (footnote 1). The conclusion lists "omitting time constraints" as a simplification. | pp. 6, 13 |
| Splitting / merging | Yes, the core of the paper. It covers the join attack (Fig. 2) and its fix through the token id `tkid = txid(ptxo(1))` (Fig. 3). Restricted to two deposits. | §II, §VI |
| Target | Bitcoin, extended with new opcodes (a soft-fork-class extension). Cardano/EUTXO native tokens appear as related work only. | §V, §VIII |

### 2.6 Implementation / evaluation

There is no prototype or benchmark. The paper gives the script `e_TOK` (Fig. 10, p. 14) and a cost estimate: "The most expensive token action is xchg, which, having two inputs, needs to verify 2 signatures and execute at most 10 covenants operations, which overall require to compute at most 6 script hashes." On deployability: the script would fit standard P2SH only "if it did not exceed the 520-bytes limit". Taproot would apply that limit per branch (p. 11).

### 2.7 Stated limitations (verbatim)

- "To keep the presentation simple, we have slightly limited the functionality of tokens, making split/join/exchange actions operate on just two deposits, and omitting time constraints." (§VIII, p. 13)
- Turing completeness relies on "unbounded integers in our model, while Bitcoin only supports 32-bit integers" (p. 8).
- Nodes must keep parents of UTXOs: "the UTXO data structure must be extended to record the parents of unspent outputs" (§V).
- Forgery cannot be prevented, only made harmless: "although forging tokens is unavoidable, the script e_TOK ensures that forged tokens are unspendable" (§II).

### 2.8 Comparison with project results

**T1. Verdict: contains a token-level instance, so cite as prior art.** Lemma 1 is the per-step-preservation ⇒ global-balance argument (balance = minted − burnt), in a symbolic model. Theorem 6 lifts it to the Bitcoin-level computational model under a soundness relation. T1's novelty cannot rest on the implication itself. The project should position T1 relative to this lemma: T1 covers native value with per-transaction balance and fees, while Lemma 1 covers symbolic token deposits under fixed actions. Bartoletti et al. do **not** prove the native-BTC version. For bitcoin, valid extension uses the input ≥ output inequality only (§IV).

**T2. Verdict: not addressed.** The paper has no qualifiers, posets or attenuation. Token ids are flat equality classes (`tkid`).

**T4. Verdict: not addressed.** There are no limits or epochs. The join attack (Fig. 2) shows that merging across lineages must be guarded, through `tkid` equality. That is a partition-by-identity discipline, but not a rate-limit result.

**T5. Verdict: not addressed.**

**Time. Verdict: explicitly out of scope** (footnote 1; §VIII).

---

## 3. Summary verdict table

| Project result | Tang et al. 2026 (PACMPL OOPSLA2) | Bartoletti–Lande–Zunino 2021 (CSF) |
|---|---|---|
| T1 per-tx balance ⇒ global conservation | Not contained. Per-tx `bal ≥ 0` is an acceptance rule only, with no global theorem. | **Contained for tokens** (Lemma 1; Theorem 6 computational lift). Not proved for native BTC. Must cite. |
| T2 attenuation = up-set conservation on qualifier poset | Not addressed | Not addressed |
| T4 per-epoch limit needs partition/singleton (I-confluence) | Not contained. Branch-local cooldown and the "no ledger-wide quantification" scope note are supporting evidence, with the same Safe spending-limit motivation. Must cite. | Not addressed |
| T5 allowance as conserved lazily refreshed resource | Not addressed | Not addressed |
| Time: sliding window via relative timelocks | Partial mechanism overlap: parent-to-child height gap `x1 − ⊡1Λ > minGap`, per branch, a minimum gap rather than a windowed budget, using abstract Λ. Cite. | Out of scope (time omitted) |
