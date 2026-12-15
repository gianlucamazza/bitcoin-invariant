# Novelty assessment: cycle 3 (expressibility, synthesis, Lean)

Date: 2026-12-15. Reviewer: an independent agent (language model) commissioned to assess
novelty. It did not write any of the cycle-3 artefacts.
Status: **review**. No code was run. I did not re-check the proofs in `separation-results.md` or
in `formal/lean/` line by line. I classify claims as they are stated there.

Vocabulary (charter): *already established*, *equivalent to existing work*, *incremental*,
*potentially novel (unverified)*. "Unverified" means my search was limited (see §3) and a
missed source could reclassify the item.

## 1. Sources

### 1.1 Read for this assessment

Repository files:
- `research/prior-art/script-expressibility.md`, `program-synthesis.md`, `novelty-assessment.md`
  (cycles 1 and 2);
- `research/reviews/ccv-amount-review.md`;
- `research/expressibility/formal-model.md` §2.3, `synthesis.md` §2–3, `separation-results.md`
  (R1, L1–L6);
- `research/hypotheses/registry.md` (H14–H22);
- `src/bitcoin_invariant/expressibility/realize.py` and the docstring of `primitives.py`;
- `formal/lean/SPEC.md`;
- `research/bibliography.bib` (keys only).

New external sources:

- **Delving Bitcoin thread 1527, "OP_CHECKCONTRACTVERIFY and its amount semantic"** (started by
  salvatoshi = Salvatore Ingala, 2025-03-17, posts until 2025-06-13). It is already in the bib as
  `delving-ccv-amount`. I read it through a summarizing fetch tool, so the quotes below come from
  that tool's extraction. They are **not** checked byte-for-byte against the raw post. The
  Discourse JSON API returned a rate-limit error.
  - Ingala, opening post: partial withdrawals to a fixed output "would likely require a
    `CHECKSIG` or additional introspection on the exact amount going to X", which "`CCV` alone
    can't provide".
  - instagibbs (2025-03-17): an explicit amount opcode would allow "math checks on the values
    (below a certain value)" and "rate-limiting / collateral is pretty straight forward".
  - AntoineP (2025-06-13) prefers a separate assertion opcode (an `OP_CHECKAMOUNT`).
- **Rupić, Rožić, Derek, "Mechanized Formal Model of Bitcoin's Blockchain Validation
  Procedures"**, FMBC 2020, OASIcs vol. 84, art. 7, DOI 10.4230/OASIcs.FMBC.2020.7. I read the PDF
  with `pdftotext`: abstract, and theorem list §4. It is a Coq model that *includes relative and
  absolute locktime*. The theorems proved are transaction uniqueness, no double spending, and
  value bounds (Thms 8–12). None concerns schedules, windows or rate limits. **This source is not
  yet in `bibliography.bib`.**

### 1.2 Cited but not read

These are cited from metadata only. Their content is **Unverified** in this review.

- T. M. Mitchell, "Generalization as search", *Artificial Intelligence* 18(2):203–226, 1982,
  DOI 10.1016/0004-3702(82)90040-6. Metadata comes from a search-result reference list. That the
  paper treats conjunctive concepts and the most-specific boundary set *S* comes from secondary
  descriptions.
- B. Ganter, R. Wille, *Formal Concept Analysis: Mathematical Foundations* (Springer, 1999). Not
  opened. I use only the textbook definition of the derivation operators, which I restate in §2.2
  and which needs no citation to check.

### 1.3 Searches that found nothing relevant (2026-12-15)

All were web searches:
- formal expressiveness separation of CTV/CCV/TXHASH;
- "CTV CCV incomparable" formal comparison;
- synthesis of Bitcoin covenant scripts from policies or minimal opcode sets;
- a Bartoletti-group covenant-expressiveness hierarchy or separation result (2025–2026);
- mechanized Bitcoin timelock formalizations in Lean, Isabelle or Agda. The only hit was the Coq
  paper above.

The hits were the sources already covered in `script-expressibility.md`: Bartoletti 2020/2021/2024,
Tang 2026, the MIT DCI vault comparison, covenants.info, Swambo, and ColliderScript. They also
included secondary explainers (spark.money, Cointelegraph), which I did not use as evidence.

## 2. Contribution by contribution

### C1. The finite spend-context model: primitive families as vocabularies of assert-only atoms

**Closest prior work.**
- Bartoletti–Lande–Zunino 2020 (ISoLA) model covenants as script operators over the redeeming
  transaction (`rtxo`, `verscr`, `verrec`). These are abstract operators, not BIP proposals.
- Swambo's thesis (2023) Table 4.6 classifies mechanisms by "the class of possible covenants",
  given as constraints on committable transaction fields. It is informal.
- Rubin's "Calculus of Covenants" (2022) treats a primitive as a family of intent sets plus
  assumptions. It gives no semantics.
- Miniscript (BIP 379) already treats leaves as conjunctions of `sig`/`after`/`older` atoms.

**Assessment.**
- Modelling an opcode as a predicate over transaction fields, and a taptree as a disjunction of
  conjunctions, is standard. Swambo's field-subset view and Miniscript's policy fragments are the
  same idea in informal and in deployed form.
- What I did not find elsewhere is the *specific artefact*: one model that gives the concrete
  proposals a common atom semantics, including CCV's residual semantics and CTV's input-count
  commitment.
- Its faithfulness rests on hand-written atoms with two **Unverified** modelling assumptions
  (TXHASHX field comparability; the INTRO64 key tweak), and on the modelling of CAT+CSFS as
  introspection. That limits what any downstream result transfers to.

**Classification: incremental.** The modelling idea is established. The particular common model
of BIP 119/346/443 + Elements-style introspection is a new artefact (potentially novel as an
artefact, unverified), not a new technique.

### C2. Lemma R1 (observational closure) and the decision procedure

**Skeptical check.** It is what I suspected. R1 is the standard closure fact for conjunctive
(negation-free) concept classes, applied to a finite structure. Restated in Galois-connection
terms:

- Let `T(c)` be the set of atoms true at context `c`, and `Ext(A)` the set of contexts satisfying
  every atom in `A`.
- The pair (`T`, `Ext`) is the derivation-operator Galois connection of formal concept analysis.
  `Ext(T(c))` is the closure of `{c}`, the smallest conjunctively definable set containing `c`.
- Then "some conjunction `ℓ` with `c ∈ Acc(ℓ) ⊆ P` exists" iff `Ext(T(c)) ⊆ P`. Equivalently,
  `T(c)` is the most specific conjunctive hypothesis covering the positive example `c` (Find-S /
  the *S* boundary of version spaces, Mitchell 1982), and it is consistent with the negatives
  `¬P`.
- Exact realizability by a set of leaves is the classical fact that `P` is a union of closed sets
  iff `P` is upward closed in the preorder `c ≤ c′ ⇔ T(c) ⊆ T(c′)`. Equivalently, `P`'s indicator
  is a monotone function of the atom valuation, and every monotone Boolean function has a
  negation-free DNF (folklore; I verified it only by the elementary argument, not a source).
- The non-realizability certificate, "target `c` ∈ P and `c′ ∉ P` with `T(c′) ⊇ T(c)`", is exactly
  a witness that `P` is not upward closed in that preorder. It is the same kind of object as a
  finite-example unrealizability witness in SyGuS (Hu et al. 2019, Lemma 1, read in
  `program-synthesis.md`) and as TRANSIT-style indistinguishability (Udupa et al. 2013).

**Additions specific to this work.** Both are small.
1. **The "≤ 1 exclusive (CCV) atom per leaf" constraint.** It breaks pure closure: the set of
   admissible leaves is no longer closed under union. R1 handles it by checking one variant per
   exclusive atom true at `c`. This is a direct case split, not a new idea.
2. **The outer × inner product factorization**, used for speed. It is engineering.

`separation-results.md` already says R1 is "the classical one … as in version spaces and formal
concept analysis". **That acknowledgement is correct and must be kept in any write-up.** It should
cite Mitchell 1982 and a formal concept analysis (FCA) text explicitly, not just "see the novelty
assessment".

**Classification: application of a known technique (equivalent to existing work as mathematics;
incremental as an application).** No novelty claim should be made for R1 itself. The complete
decision procedure and certificates are correct *consequences* of a textbook fact. Their value is
that they make negative cells in the matrix checkable. They do not make them novel.

### C3. Instance vs uniform semantics; recursion unsoundness of instance-synthesized programs

**Closest prior work.**
- `ccv-amount-review.md` §A.9 (internal, cycle 2) already notes that "CTV templates commit to
  outputs, not input amounts, so the template must be built for a known vault amount". That is
  the instance view.
- BIP 119's hash-cycle argument, and Bartoletti 2020's `verrec` (the successor script must be
  *syntactically equal* to the redeemed script), make the same structural point: a
  self-reproducing covenant runs the same code on a successor, so the code cannot depend on
  data that differs between steps unless that data is carried as state.
- Poelstra's "CAT and Schnorr Tricks II" restriction ("sending coins only to the same
  destination") is a related observation.
- In synthesis and verification generally, a correct one-step instance is not an inductive
  invariant. Tang et al. 2026's recursive-invariant framing is the closest formal analogue.

**Assessment.**
- The distinction is a sound and useful methodological point. The project found it by catching
  its own bug, and it is honestly recorded in `formal-model.md` §2.3.
- I found no source that states it as "a synthesizer evaluated per amount will accept recursive
  programs that pin the SELF amount and are wrong at the next step". But the underlying fact,
  that recursive covenants must be uniform in the carried amount, is implicit in every
  recursive-covenant design.

**Classification: incremental (methodological).** It is worth stating as a pitfall for anyone
building covenant synthesizers or capability tables. It is not a research result in its own
right.

### C4. Separation lemmas L1, L2, L4, L5, L6

| Lemma | Closest prior work (read) | Classification |
|---|---|---|
| **L1** deployed tapscript is output-blind ⇒ no covenant policy | `cycle1-script-and-covenants.md` N1 / `program-synthesis.md` §3 (internal, cycle 1). Universally known: "Script has no access to the spending transaction" (Bartoletti 2020 §1). BIP 443/119 motivations. | **Already established.** The noninterference-style proof is the standard argument. |
| **L2** non-EXPIRY atoms are upward closed in height ⇒ no expiry | Nakamoto 2010 (no upper time bounds; read in cycle 2, `transaction-expiry.md`); BIP 112 rationale; Delving #2667 (input-triggered expiry). | **Already established** (the design fact). The monotonicity phrasing is a one-line restatement. |
| **L4** CCV alone cannot enforce an absolute per-spend cap; an accepted honest withdrawal implies an accepted full drain | BIP 443 text: "the ''deduct'' semantic does not allow to check the exact amount of its output … amounts should be constrained either with a signature, or with future introspection opcodes … In lack of that, amounts would be malleable". Ingala, Delving 1527: partial withdrawal to X needs "a CHECKSIG or additional introspection on the exact amount", which "CCV alone can't provide". Internal: `ccv-amount-review.md` A.2-7 (cycle-2 proof sketch with the "release anything ⇒ release everything" transformation); `novelty-assessment.md` C-15 already classified it as established in substance. | **Already established in substance** (BIP author, informal). The "full drain" strengthening and the case analysis over BIP 443 orderings are **incremental**: a precise statement and proof of a limitation the BIP author states informally. |
| **L5** CCV + one exact-amount check (TXHASH) realizes the cap safe+live uniformly, not exactly | Ingala's "additional introspection on the exact amount" and instagibbs's "rate-limiting … straight forward" with amount checks (Delving 1527). Internal: `ccv-amount-review.md` A.9 rows D/E (cycle 2: "the enumeration can have size 1"; "no 64-bit arithmetic needed"). | **Positive half: equivalent to existing work** (suggested informally by practitioners, already sketched internally in cycle 2). **"Not exact" half** (an attacker-funded extra input makes the exact policy unrealizable, since outflow is not attributable): **incremental**. It is a direct instance of the cycle-2 "CCV cannot authenticate input amounts" lemma and of L3/L4 in the review. |
| **L6** CTV and CCV are incomparable | CTV commits to the input count (BIP 119 template definition, by spec). CTV cannot express SELF recursion (BIP 119 hash-cycle *proof sketch*). CCV is designed for recursion (BIP 443). No source I read states "incomparable" explicitly; the MIT DCI comparison and covenants.info compare them only by use case. | **Incremental.** Each direction follows from spec facts already stated by the BIP authors. Writing it as a formal incomparability statement is new as a statement (potentially novel as a statement, unverified). **Caveat:** its CTV half depends on L3, which is only a *proof sketch* under a cryptographic assumption, so "formal proof" is too strong for L6 as a whole. `separation-results.md` does flag this, and the label should read "formal proof relative to the model, using L3 (sketch)". |

**Faithfulness caveat across C4.** Every "formal proof" here is *relative to the modelled atom
semantics*. In particular:
- L4 enumerates CCV programs with ≤ 2 checks over 2 outputs;
- L4/L5 assume no CHECKSIG by a non-adversarial key;
- L5 depends on the **Unverified** TXHASH selector for "only output k's value".

Externally the results should be stated as properties of the BIP texts, with these restrictions
given explicitly.

### C5. Capability matrix, minimal primitive sets, CEGIS agreement, cross-universe validation

**Closest prior work.**
- covenants.info Summary Table: use-case × proposal, expert judgement, no justification per
  cell, predates BIP 443.
- MIT DCI vault comparison (Wang 2026): one policy family, no formal model.
- Swambo Table 4.6.
- Rubin 2022, which explicitly *poses* containment and composition questions and leaves them
  open.
- Liu et al. 2026: a proved CAT+CSFS ⊒ CTV result on a bounded family.
- `script-expressibility.md` §3.1 already concluded that no source "computes minimal sufficient
  primitive sets with separating examples".

**Assessment.**
- A matrix computed by a complete procedure, with checkable non-realizability certificates per
  negative cell and inclusion-minimal sets, is something I did not find. My search (§1.3) adds no
  counter-evidence.
- The *scientific content* of each cell is bounded by C1's hand-written vocabulary and by the
  finite universe. Negative cells are "none in model", not impossibility, unless backed by L1–L6.
- **CEGIS agreement** with the complete procedure is an engineering validation, not a
  contribution. It is expected, since CEGIS here is R1 driven by counterexamples.
- **Cross-universe validation** against an independent oracle is good practice, the same kind
  of thing as the oracle-independence rule. It is not novel.
- I did not read `capability-matrix.md` or the EXP-021..025 results. I cannot vouch for the
  individual cells.

**Classification: potentially novel (unverified) as an artefact**: the first *computed*,
certificate-backed capability table over concrete Bitcoin proposals that I know of. **Incremental**
as science: its non-trivial entries are L4–L6, assessed above, and the other cells restate spec
facts. The minimal-set results (e.g. {SIG, CCV, TXHASH} for exact or safe+live `spend_limit`) are
only as good as the vocabulary.

### C6. Lean 4 mechanization of the temporal results

**Closest prior work.**
- Rupić–Rožić–Derek (FMBC 2020, Coq, read): mechanizes locktime *validity*, but proves only
  uniqueness, no-double-spend and value-supply theorems. Nothing about schedules or windows.
- The underlying results were classified in cycle 2:
  - T8: *independently rediscovered* (ZmnSCPxj 2021; Sanders 2023; Le Boudec & Thiran minimum
    spacing);
  - T7/T8′: *incremental* (token bucket ∘ escrow);
  - T6a/T6b/C-cal (C-12): *potentially novel as a precise statement, unverified*;
  - the coordination trilemma: Bailis-equivalent.

**Assessment.**
- Mechanization raises the evidence level from paper proof to *formal proof* for the exact Lean
  statements, under the modelling assumptions listed in `SPEC.md` §1 and §4. Those include
  "expressibility is not mechanized" and "the transfer to unbounded executions is on paper".
- I found no prior mechanization of window/rate bounds for Bitcoin timelocks, but my search was
  short (§1.3).
- Mechanization does not change the novelty of the underlying statements:
  - T8 stays rediscovered even when mechanized;
  - T7 renewal capacity is a standard token-bucket bound;
  - the counterexamples (ceil rounding, inherit-oldest) are useful negative artefacts.
- I did not re-check the Lean code. `research/reviews/lean-correspondence-review.md` is the
  relevant review.

**Classification:**
- **Incremental** overall: a first mechanization (as far as found) of known or incremental
  results.
- T6a (logical vs physical packing) and C-cal stay **potentially novel (unverified) as
  statements**, as in cycle 2, now with a mechanized proof.
- T8/T8-MTP: **rediscovered**, mechanized.
- T7: **incremental**, mechanized.

## 3. Search limitations

- Web search only (US index), on one day. I did no issue-by-issue enumeration of FMBC, WTSC,
  ISoLA or Tokenomics 2022–2026, and no direct Delving full-text search, because the API was
  rate-limited during this review.
- Delving 1527 was read through a summarizing tool. Quotations should be re-checked against the
  raw post before external use.
- Mitchell 1982 and Ganter–Wille were not opened. R1's classification does not depend on them:
  the equivalence in §C2 is elementary and is restated here in full.
- Not read: `capability-matrix.md`, the EXP-019..026 results, Bitcoin Inquisition's CCV
  implementation, and Ingala's MATT mailing-list posts. A statement of L4-like or L6-like results
  in any of the latter would move L4/L6 further toward "already established".

## 4. Summary table

| # | Contribution | Classification | Closest prior work |
|---|---|---|---|
| C1 | Finite spend-context model; primitives as assert-only atom vocabularies; programs = sets of conjunctive leaves | **Incremental** (artefact potentially novel, unverified) | Bartoletti–Lande–Zunino 2020 covenant operators; Swambo 2023 Table 4.6; Rubin 2022; Miniscript |
| C2 | Lemma R1 observational closure, complete decision procedure, indistinguishability certificates | **Application of a known technique** (math equivalent to existing work) | Version spaces / most-specific conjunction (Mitchell 1982, not read); FCA closure (Ganter–Wille, not read); monotone ⇔ negation-free DNF; Hu et al. 2019 example-based unrealizability; TRANSIT indistinguishability |
| C3 | Instance vs uniform semantics; instance-synthesized recursive programs unsound | **Incremental** (methodological) | `ccv-amount-review.md` A.9 (CTV needs known amount); BIP 119 hash cycle; Bartoletti 2020 `verrec`; Tang et al. 2026 recursive invariants |
| C4-L1 | Deployed tapscript output-blind ⇒ no covenant policy | **Already established** | Cycle-1 N1; Bartoletti 2020 §1; BIP motivations |
| C4-L2 | Upward closure in height ⇒ no expiry | **Already established** | Nakamoto 2010; BIP 112; Delving #2667 |
| C4-L4 | CCV alone: no absolute per-spend cap; honest withdrawal ⇒ full drain | **Already established in substance**; precise statement and proof **incremental** | BIP 443 deduct note; Ingala, Delving 1527; internal `ccv-amount-review.md` A.2-7 |
| C4-L5 | CCV + one exact-amount check: cap safe+live uniformly, not exactly | Positive half **equivalent to existing work**; "not exact" half **incremental** | Ingala and instagibbs, Delving 1527; internal `ccv-amount-review.md` A.9 D/E |
| C4-L6 | CTV ⊥ CCV (input count vs value-preserving recursion) | **Incremental** (explicit statement potentially novel, unverified); label overstated (depends on L3 sketch) | BIP 119 (input-count commitment, hash cycle); BIP 443; MIT DCI comparison; covenants.info |
| C5 | Computed capability matrix, minimal primitive sets, CEGIS agreement, cross-validation | Artefact **potentially novel (unverified)**; science **incremental**; CEGIS and cross-validation are engineering | covenants.info; MIT DCI 2026; Swambo 2023; Rubin 2022 (open question); Liu et al. 2026 |
| C6 | Lean 4 mechanization of T6a/T6b/C-cal/T7/T8/T8′ | **Incremental** (mechanization). T6a/C-cal remain potentially novel as statements (unverified); T8 rediscovered | Rupić–Rožić–Derek FMBC 2020 (Coq locktime model, no window theorems); ZmnSCPxj 2021; Le Boudec & Thiran; Bailis 2014 |

## 5. What, if anything, is publishable

**No single cycle-3 result is a new theorem of independent interest.**
- R1 is a textbook closure argument.
- L1 and L2 are well-known design facts.
- L4 is the BIP 443 author's own stated limitation, here made precise.
- L5's positive half was suggested on Delving.
- The Lean work mechanizes results that cycle 2 already classified as rediscovered or
  incremental.

**What could be defensible is the package, as a short workshop or SoK-style paper** (e.g. at a
formal-methods-for-blockchain venue). Its contents would be:
1. A common, explicitly assumption-labelled semantics for BIP 119/346/443 plus introspection.
2. A capability table computed by a complete procedure, with a checkable certificate for every
   negative cell. This partly answers the containment question Rubin's 2022 post left open, and
   it replaces the judgement-based covenants.info cells.
3. Precise statements and proofs of the folklore separations (L4 "full drain", L5 "safe+live but
   not exact", L6 incomparability).
4. The instance/uniform pitfall.
5. Mechanized temporal bounds, the first we found beyond Rupić et al.'s validity model.

**Such a paper must:**
- present R1 as an application of version-space / FCA closure;
- credit BIP 443 and Delving 1527 for L4 and L5;
- label every separation as relative to the modelled atom semantics;
- state the **Unverified** TXHASHX/INTRO64/CAT+CSFS modelling assumptions.

**Before any novelty claim, at minimum:**
- re-read Delving 1527 raw;
- search Ingala's MATT posts and the Inquisition CCV discussion for an L4/L6-style statement;
- read `capability-matrix.md` against the BIP texts;
- enumerate FMBC/WTSC 2023–2026 proceedings for computed covenant-capability tables.

None of this justifies a new opcode. The positive result (L5) uses proposals that already exist.
