# Cycle 4 novelty gate: trace-level synthesis, minimal primitive sets, and the proposed repositioning

Date: 2026-12-15. Reviewer: an independent agent (language model) asked to assess novelty. It
did not write any of the artefacts it assesses.
Status: **review**. No code was run.

**Scope.** Cycle 4 has only been *registered* (`registry.md`, H23–H29). EXP-027..033 have no
results yet, since `research/results/` stops at EXP-026. Everything below is therefore about
*planned* contributions as the registry describes them. It is not about results.

Vocabulary: *already established*, *incremental*, *potentially novel (unverified)*, *novel with
evidence*. "Not found" always means "not found by the searches listed in §1". It never means
"does not exist".

## 1. Sources

### 1.1 Repository files read

- `AGENTS.md`;
- `research/prior-art/program-synthesis.md` (headings, §3; the rest skimmed);
- `research/prior-art/script-expressibility.md` (§1.9, §1.16–§2.4, §3 in full);
- `research/prior-art/cycle4-notes-L1.md` and `cycle4-notes-L2.md` (in full);
- `research/prior-art/formal-utxo-competitors.md` §1 (Tang et al. 2026);
- `research/reviews/cycle-3-novelty-assessment.md` (in full);
- `research/hypotheses/registry.md`, section "Cycle 4" (H23–H29) and the Amendments;
- `research/expressibility/synthesis.md` and `minimal-primitives.md`.

Not read: `capability-matrix.md`, `separation-results.md`, `formal-model.md`, the Lean sources,
and the experiment results.

### 1.2 Additional web searches

All were run with the WebSearch tool (US index) and accessed 2026-12-15. For each search I read
only the result titles and the tool's summary. **No page below was opened.**

| # | Query | Relevant outcome |
|---|---|---|
| W1 | `automated synthesis Bitcoin covenant protocol temporal invariant rate-limited vault minimal opcode set` (extended) | No synthesis work. Practitioner material: Möser–Eyal–Sirer 2016. A bitcoin-dev OP_VAULT/OP_FORWARD thread mentions **rate-limiting unvaulting** (metadata only, so **Unverified** in detail) |
| W2 | `minimal sensor selection supervisory control observability NP-hard existence of supervisor` | **Supervisory control of discrete-event systems (DES):** optimal sensor selection for observability, i.e. for a supervisor to exist, is NP-complete (Rohloff, Khuller, Kortsarz; DEDS, c. 2006; metadata only). Approximation hardness (van Schuppen et al.; metadata only) |
| W3 | `formal expressiveness comparison Bitcoin covenant proposals CTV CCV TXHASH CSFS separation results 2026` | Only informal comparisons: MIT DCI, a spark.money capability table, Swambo 2023, Bartoletti 2020. No formal or automated comparison |
| W4 | `synthesis UTXO transaction protocol from temporal specification timelocks Bitcoin "synthesis" 2025 OR 2026 arXiv` | SCSynt (account model), BitMLx, Bitcoin Trace-Net, 4-Swap. No UTXO protocol synthesis |
| W5 | `Schewe Finkbeiner "bounded synthesis" ATVA 2007` | "Bounded Synthesis", Schewe & Finkbeiner, ATVA 2007, LNCS 4762 pp. 474–488. STTT 2013 extension, DOI 10.1007/s10009-012-0228-z (metadata only). **The term "bounded synthesis" is established**, with a specific meaning: a bound on implementation size, giving a semi-decision procedure |
| W6 | `delvingbitcoin covenant proposals capability matrix formal model which opcodes needed per use case automated` | A spark.money matrix marks "Yes*" when a capability needs another primitive (manual). No automated tool |
| W7 | `"Bartoletti" covenants expressiveness hierarchy "separation" UTXO 2025 OR 2026` | Only the 2020–2024 papers already reviewed. No new hierarchy or separation paper |

### 1.3 Cited from general knowledge, not read this session

These are standard references. Their content as summarized here is **Unverified** for this
review.

- Ramadge & Wonham, supervisory control and the supremal controllable sublanguage (1987/1989).
- Bernet, Janin & Walukiewicz, "Permissive strategies: from parity games to safety games"
  (RAIRO-ITA 2002). The most permissive strategy in safety games.
- Monotone-predicate minimal-set enumeration: MUS/MCS enumeration (e.g. MARCO, Liffiton et al.)
  and Fredman–Khachiyan dualization of monotone Boolean functions.
- Felleisen, "On the expressive power of programming languages" (1991), as the general notion
  of relative expressiveness.
- Instruction-set-extension identification from the ASIP/compiler literature. No specific paper
  is cited, because I did not search for one.

## 2. Assessments

### (a) Trace-level (multi-transaction) synthesis of temporal economic invariants, with a bounded-complete decision and lifting to mechanized theorems

**Closest prior work.**

- **Bitcoin side:**
  - The BitML toolchain (Atzei et al. 2019) does LTL and liquidity *verification* of
    hand-written multi-transaction contracts, with time quotiented into intervals. It does no
    contract synthesis.
  - Bartoletti–Zunino POST 2019 reportedly synthesizes a *liquid participant strategy*.
    **Unverified**: snippet only, `cycle4-notes-L2.md` §1.4.
  - Bellomarini et al. SPIRIT 2024 does ATL* model checking of BitML.
  - Andrychowicz et al. FORMATS 2014 uses timed automata for verification.
  - Tang et al. OOPSLA 2026 proposes a new interface (CTV+), not BIP 119. It is not synthesis.
- **Synthesis side:**
  - SCSynt (Finkbeiner et al., ATVA 2023): pastTSL safety → Solidity state machine. Amounts are
    uninterpreted, and pastTSL realizability is undecidable.
  - HyperTSL (CSF 2023), SmartSpec (ASE 2026), Suvorov–Ulyantsev 2019.
  - Bounded synthesis (Schewe–Finkbeiner 2007/2013, W5).
- **Technique:** "Trace safety is downward closed in the accepted step set, so safe+live
  realizability holds iff some choice of maximal leaves for the honest steps is trace-safe".
  This is the safety-game / supervisory-control fact that a *most permissive* controller
  exists for safety objectives. Here it is restricted to the observation classes R1 allows
  (supremal controllable sublanguage; Bernet et al. 2002; §1.3, not read). Cycle 3 already
  showed that R1 itself is version-space / FCA closure.
- **Target invariant:** sliding-window rate limits on Bitcoin vaults are practitioner folklore
  (OP_VAULT-era discussion, W1, **Unverified**). The construction they need (relative lock + a
  per-step cap) is T8, which cycle 2 already classified as *independently rediscovered*
  (ZmnSCPxj 2021, Sanders 2023).

**Assessment.**

1. **No search found** a tool or paper that synthesizes multi-transaction *UTXO/Bitcoin*
   protocols from a temporal *numeric* invariant and that also returns a bounded
   non-realizability answer. This holds over L2's 12 queries, L1's 6, and W1/W4 here.
   Account-model reactive synthesis exists, and is the methodological precedent.
2. The decision procedure is a **known technique applied to a new target**. Its correctness is
   expected rather than surprising. The registry already states that H24's positive cells are
   designed to *rediscover* T8. A synthesizer that rediscovers T8 is validation of the tool. It
   is not a new finding about Bitcoin.
3. **Important restrictions**, from the registry:
   - Liveness is checked against **one fixed honest trace**, not against a class of honest
     behaviours. So "realizable" means "realizable for that trace".
   - The program class is *leaf sets for a single self-reproducing covenant coin family*. It
     is not a general transaction graph, so presigned trees, multi-party graphs and off-chain
     components are not in the search space.
   - The atoms are hand-written, with the cycle-3 **Unverified** TXHASHX/INTRO64/CAT+CSFS
     assumptions.
   - The model has no negation. H25(b) itself predicts that "none within bounds" for the split
     model is an artefact of the vocabulary.
4. **"Bounded-complete decision" is accurate only in this form:** complete *for the finite
   model* (H, k, amount range, vocabulary). "None within bounds" is *bounded verification* in
   the AGENTS.md sense. It is not a universal proof.
5. **"Lifting to mechanized theorems" is not a mechanism in the registry.** Impossibility is
   claimed "via an independent theorem" (C-cal/T6b, T8 in Lean). Lifting is therefore a manual,
   per-result pairing of a bounded verdict with a separately proved theorem. Calling it
   "lifting" suggests automation, or a general transfer theorem, which does not exist. It should
   be described as *cross-validation of bounded verdicts against mechanized theorems*.

**Classification: potentially novel (unverified) as an application and an artefact.**
- The technique is *already established*: bounded synthesis, most-permissive safety
  controllers, version-space closure.
- The expected positive findings are *already established*: T8 is rediscovered.
- It cannot be "novel with evidence": there are no results yet, and the search did not cover
  the venues listed in §4.

### (b) Automated minimal primitive-set discovery across Bitcoin opcode proposals in a finite model

**Closest prior work.**

- **Internal:** cycle 3 (EXP-022, `minimal-primitives.md`) already computed inclusion-minimal
  sets for single-spend policies. The cycle-3 novelty assessment rated it **artefact
  potentially novel (unverified), science incremental**. Cycle 4 (H27) extends the same search
  to the trace invariant.
- **Bitcoin, informal:**
  - BitML toolchain §5 and LMCS 2022 §8 give hand-derived "extension ⇒ contract class" lists.
  - Rubin 2022 poses containment and composition questions.
  - covenants.info marks cells `csfs*`/`tap*`; the spark.money matrix marks "Yes*" (W6). These
    are manual statements about *sets* of primitives.
  - The reardencode "minimal TXHASH+CSFS" thread.
- **General formal methods:**
  - **Minimal sensor selection for supervisor existence in DES** (Rohloff et al., W2,
    NP-complete). This is the same problem shape: choose a minimal set of observation
    capabilities so that a controller enforcing a specification exists. The project's atoms
    *are* observation capabilities, and R1's indistinguishability certificate is a
    non-observability witness.
  - Minimal-set enumeration under a monotone predicate (MUS/MCS, dualization; §1.3).

**Assessment.**

1. **The method is established.** Monotonicity plus enumeration of minimal true points is
   textbook. The DES sensor-selection literature is a direct conceptual precedent that none of
   the repository's prior-art files cite. A paper that omitted it would be open to a reviewer's
   "this is sensor selection".
2. **"Discovery" overstates what the search does.** It *selects* from a fixed catalog of 8
   hand-modelled families. It cannot propose a primitive outside the catalog. The project's own
   conclusion so far is that "no new opcode is justified", so the tool has not discovered any
   primitive.
3. What has not been found elsewhere (search-bounded) is the *instantiation*: computed minimal
   sets over BIP 119/346/443 + Elements-style introspection, with certificates, for economic
   invariants. Cycle 4 adds a temporal invariant (H27), including the absolute-lock + EXPIRY
   alternatives. **The scientific weight of a minimal set is bounded by the vocabulary.** Every
   minimal set is minimal *relative to the modelled atoms*.

**Classification: incremental** (over cycle 3, and as an application of known minimal-set and
sensor-selection ideas). The Bitcoin-specific computed artefact remains **potentially novel
(unverified)**.

### (c) Comparing the expressive power of BIP proposals by synthesis (computed separations, capability matrix)

**Closest prior work.**
- Manual matrices: covenants.info, MIT DCI (Wang 2026), Swambo 2023 Table 4.6, the spark.money
  table (W3/W6).
- Delving 2026-06, "Is CSFS+CAT already a general covenant primitive?": demos plus reasoning.
- Liu et al. 2026: a proved CAT+CSFS ⊒ CTV on a bounded family.
- Bartoletti et al. 2020/2021/2024 and Tang 2026: sufficiency and Turing-completeness of
  *abstract* operators.
- Felleisen-style relative expressiveness as the general notion.
- Cycle-3 L4–L6.

**Assessment.**
1. A matrix computed by a complete finite-model procedure, with a certificate per negative
   cell, has not been found elsewhere (cycle-3 search + W3/W6/W7).
2. **"Computed separations" are not separations of the proposals.**
   - A negative cell in the finite model is *bounded verification* relative to the atom
     vocabulary.
   - It becomes a separation of proposals only when a parametric proof (L1–L6 style) backs it.
     L6 already depends on L3, which is only a proof sketch.
   - Every separation must also be relative to a cost bound and a guarantee category, because
     of ColliderScript and deleted-key constructions (`script-expressibility.md` §3.3). The
     matrix encodes neither of these explicitly.
3. The non-trivial scientific content is the small set of proved separations, which cycle 3
   classified as incremental or already established in substance. The matrix itself is
   mostly a restatement of spec facts.

**Classification: incremental as science.** The certificate-backed computed matrix is
**potentially novel (unverified) as an artefact**, unchanged from cycle 3 C5. Cycle 4 adds the
temporal columns.

### Summary table

| Item | Classification | Closest prior work |
|---|---|---|
| (a) Trace-level synthesis for temporal invariants | **Potentially novel (unverified)** as an application. Technique already established. Positive results expected to rediscover T8 | BitML toolchain (verification), SCSynt / HyperTSL / SmartSpec (account-model synthesis), bounded synthesis (Schewe–Finkbeiner), most-permissive safety strategies / supremal controllable sublanguage, Tang 2026 |
| (b) Minimal primitive-set search | **Incremental** (over cycle 3; known method). Computed Bitcoin artefact potentially novel (unverified) | Cycle-3 EXP-022; DES minimal sensor selection (Rohloff et al.); MUS/dualization; BitML §5 / LMCS §8 lists; covenants.info `csfs*` |
| (c) Proposal comparison by synthesis | **Incremental** as science; artefact potentially novel (unverified) | covenants.info, MIT DCI 2026, spark.money, Swambo 2023, Liu 2026, Delving CSFS+CAT 2026, Rubin 2022 |

**Nothing qualifies as "novel with evidence".** Cycle 4 has produced no results, and the
literature search has the known gaps in §4.

## 3. The proposed repositioning

**Proposed title:** "Automated Synthesis and Minimal Primitive Discovery for Bitcoin Script".

**Proposed question:** "Given a formal specification of an economic invariant, can we
automatically discover a minimal Bitcoin transaction protocol that enforces it, or establish
that no such protocol exists within a precisely defined computational model?"

**Is the question defensible?** Mostly yes, as a research *question*. The clause "within a
precisely defined computational model" is what saves it, and it must stay in every rendering.
The parts that do not match what the engine does are listed below.

| Phrase | Problem | Safer wording |
|---|---|---|
| "Bitcoin Script" (title) | The engine works over abstract atoms. No byte-level Script is synthesized or executed. Only H28 lowers deployed-opcode leaves to tapscript. Most primitives (CTV, CCV, TXHASH, INTRO64, EXPIRY) are proposals, and some are hypothetical | "Bitcoin spending policies" / "Bitcoin covenant primitives" |
| "Discovery" of primitives | It selects among 8 hand-modelled families. It never invents one | "Minimal primitive *selection*" / "minimal sufficient primitive sets" |
| "Minimal" protocol | Programs are *irredundant* (greedy), not minimum. Leaf counts and costs are upper bounds (`synthesis.md` §2). Only *primitive sets* are inclusion-minimal, and only within the catalog | "irredundant program; inclusion-minimal primitive set (relative to the catalog)" |
| "Transaction protocol" | The search space is leaf sets for one self-reproducing covenant coin, with a fixed honest trace. It is not transaction graphs, presigned trees or multi-party protocols | "covenant program for a single-coin lineage" |
| "establish that no such protocol exists" | Holds only in the finite model with that vocabulary. Universal claims need an independent proof | "certify that none exists in the finite model; impossibility only where a separate proof exists" |
| "Automated" with mechanized theorems | The bounded-to-universal step is manual and per result | "cross-validated against mechanized theorems" |
| "formal specification of an economic invariant" | The specs are a few hand-coded families (Window, Calendar; cycle-3 policies). There is no general spec language for temporal invariants | "for a family of windowed and periodic outflow invariants" |

**Wording that would overclaim** (do not use):
- "first synthesizer for Bitcoin Script";
- "discovers new opcodes";
- "proves CTV/CCV cannot …" (without "in the model" or a parametric proof);
- "optimal" or "minimum programs";
- "complete synthesis" without "for the finite model";
- "decides realizability for Bitcoin";
- "novel" without the search caveats.

"First" claims of any kind are unsupported until the checks in §4 are done.

**A defensible framing** (suggested):

> *Bounded synthesis and minimal primitive-set selection for Bitcoin covenant policies: given an
> outflow invariant over a finite transaction model, compute an irredundant covenant program
> over a catalog of deployed and proposed primitives, or a certificate that none exists in the
> model, and cross-check against mechanized theorems.*

If the "bounded synthesis" term is used, cite Schewe–Finkbeiner and say how the meaning differs.
Here the bound is on the transaction model (H, k, amounts), not on implementation size.

## 4. Minimum literature checks before a paper claims novelty

1. **Supervisory control / games.**
   - Read Rohloff–Khuller–Kortsarz (sensor selection) and one Yin–Lafortune-style
     observability/sensor-activation paper.
   - Read Bernet et al. 2002 (permissive strategies) or the Ramadge–Wonham supremal
     controllable sublanguage.
   - Position R1-on-traces and the minimal-set search explicitly against them.
2. **Bounded synthesis** (Schewe–Finkbeiner 2007/2013) and **minimal-set enumeration** (MUS,
   dualization). Credit the method.
3. **Unread items already flagged in the cycle-4 notes:**
   - BitML CCS 2018;
   - POST 2019 (the "synthesize a liquid strategy" claim, which bears directly on (a));
   - SPIRIT 2024 body (strategy extraction?);
   - the Bartoletti–Zunino 2019 survey;
   - IST Austria arXiv 1801.03367;
   - the Optech 2023 "minimal opcodes for output script introspection" item;
   - Rusty Russell's "covenant taxonomy" post;
   - the bigspider gist.
4. **Rate-limited vault prior art.**
   - The OP_VAULT / OP_FORWARD bitcoin-dev threads (W1) and BIP 345, for any rate-limit
     construction.
   - Ingala's MATT posts and Delving 1527 raw (already requested by the cycle-3 assessment).
5. **Venue enumeration, issue by issue:** FMBC, WTSC, FC workshops, ISoLA, Tokenomics, plus
   CAV/TACAS/ATVA/SYNT 2022–2026, for "UTXO" / "Bitcoin" + "synthesis" / "realizability".
6. **Cardano/Ergo** validator synthesis from temporal specs. Only the Modsefa README was seen.
7. **ASIP / instruction-set-extension identification by synthesis.** This is needed only if the
   paper uses "primitive discovery" language.

Items 1, 3 (POST 2019) and 5 are the ones most likely to reclassify (a) or (b).

## 5. Recommendation

**Adopt with qualification. Do not adopt the title as worded now.**

- The research question is legitimate, and the bounded-model clause makes it honest. The
  surveyed literature shows a real gap at the UTXO/Bitcoin, numeric-temporal-invariant,
  synthesis-with-bounded-unrealizability intersection. But the gap is search-bounded, and the
  techniques are established.
- The current title overclaims on three words:
  - "Script": no Script is synthesized;
  - "Discovery": the search only selects from a fixed catalog;
  - "minimal": programs are irredundant, not minimum.
- **Adopt internally now, under a qualified title**, for example *"Bounded Synthesis and Minimal
  Primitive-Set Selection for Bitcoin Covenant Policies"*. Keep "within a finite model" in the
  question.
- **Defer any external novelty claim** until:
  - (i) EXP-027..033 produce results, including the H24/H27 cells and the H29 SMT
    cross-check;
  - (ii) the §4 checks 1, 3 and 5 are done;
  - (iii) the write-up credits version-space/FCA closure, safety-game permissiveness and DES
    sensor selection as the underlying methods.
- Even after that, the expected claim strength is "first application/artefact of its kind found"
  (potentially novel, unverified), **not** a new technique. The expected positive findings
  rediscover T8 and confirm the cycle-3 conclusion that no new opcode is justified. A paper on
  this framing is a tools/SoK-style contribution. It is not a theory contribution.
