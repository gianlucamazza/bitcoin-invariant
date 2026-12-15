# Prior art: classifying Bitcoin spending policies by the consensus primitives they need

Review date and access date for every URL: **2026-12-15**. BibTeX keys use the prefix `sx-`.

**Question.** Has anyone built a formal framework that takes an economic invariant or policy and
asks which minimal set of consensus primitives enforces it? The candidate primitives are CTV, CCV,
TXHASH, CAT, CSFS, APO, OP_VAULT, Simplicity and presigned trees.

**Method.** Primary sources came first. arXiv PDFs were downloaded and read with `pdftotext`; BIP
text was read from `raw.githubusercontent.com`; Delving threads were read through the Discourse
JSON API; bibliographic metadata was checked against `api.crossref.org`. Quotations are verbatim
from those extractions. If I saw only metadata (Crossref, an abstract page) or a secondary
description, the entry says so and marks the content claims **Unverified**. Existing project files
already cover the BIP texts (`covenants.md`, `bitcoin-script.md`), Cardano EUTXO
(`asset-protocols.md` §9), and Tang et al. 2026 and Bartoletti–Lande–Zunino 2021
(`formal-utxo-competitors.md`, read in full). This file cross-references those rather than
repeating them.

Result labels follow AGENTS.md rule 3: *formal proof*, *proof sketch*, *bounded verification*,
*empirical observation*, *conjecture*. Here "informal claim" means a statement with no argument
given.

---

## 1. Academic formal models of covenants and UTXO scripting

### 1.1 Möser, Eyal, Sirer — "Bitcoin Covenants" (FC 2016 Bitcoin Workshop) [sx-moser2016covenants]

- **Venue.** Financial Cryptography and Data Security (FC 2016 Workshops), LNCS, pp. 126–141,
  Springer 2016, DOI 10.1007/978-3-662-53357-4_9 (Crossref).
- **URL.** https://maltemoeser.de/paper/covenants.pdf (PDF read in full).
- **Contribution.** Proposes the opcode `CheckOutputVerify(index, value, pattern)` (Algorithm 1).
  It "verifies that the output at the given index exists, that it carries the required amount and
  that its script matches a given pattern" (§3.1). Recursion comes from a `Pattern` placeholder:
  "we use the interpreter to replace a dedicated keyword with the pattern itself" (§3.2).
- **Expressibility claim.** "Covenants expand the set of financial instruments expressible in
  Bitcoin" (abstract). The paper gives two constructions, vaults and poison transactions.
- **Formal model.** None. Opcode pseudocode plus examples.
- **Relation to the question.** This is the origin of the recursive / non-recursive distinction
  and of output-amount-equality checks. It does not classify policies.

### 1.2 O'Connor, Piekarska — "Enhancing Bitcoin Transactions with Covenants" (FC 2017 Workshops) [sx-oconnor2017enhancing]

- **Venue.** FC 2017 Workshops, LNCS, pp. 191–198, Springer 2017, DOI
  10.1007/978-3-319-70278-0_12 (Crossref).
- **URL.** https://fc17.ifca.ai/bitcoin/papers/bitcoin17-final28.pdf. **Not read**: the host
  timed out twice.
- **Content as described by others** (all **Unverified** against the primary text):
  - Bartoletti et al. 2020 [sx-bartoletti2020unchained, §5]: "[35] implements covenants without
    introducing operators to explicitly access the redeeming transaction. Instead, they exploit
    the current implementation of versig ... to define a new operator CheckSigFromStack." Also:
    "As noted by [35], recursive covenants would allow to implement Bitcoin contracts that execute
    state machines".
  - Liu et al. 2026 [sx-liu2026ctvwithoutctv, §1]: "O'Connor and Piekarska demonstrated this
    same-signature covenant technique in Elements Alpha".
- **Relation to the question.** This is the first known statement of the "CSFS (+CAT) ⇒
  introspection ⇒ covenants" route, i.e. a primitive-set implication. As far as I can tell it is
  a construction, not a classification.

### 1.3 Atzei, Bartoletti, Cimoli, Lande, Zunino — "SoK: Unraveling Bitcoin Smart Contracts" (POST 2018) [sx-atzei2018sok]

- **Venue.** Principles of Security and Trust (POST 2018), LNCS, pp. 217–242, DOI
  10.1007/978-3-319-89722-6_9 (Crossref).
- **Content.** **Not read** (the ePrint URL I tried was the wrong paper). Any claim about its
  taxonomy is **Unverified**. The paper is cited by later work from the same group as the survey
  of pure-Bitcoin contract use cases.
- **Relation.** It surveys what pure Bitcoin can express. It is not known to classify by
  primitive set.

### 1.4 Atzei, Bartoletti, Lande, Zunino — "A Formal Model of Bitcoin Transactions" (FC 2018) [sx-atzei2018formal]

- **Venue.** FC 2018, LNCS, pp. 541–560, DOI 10.1007/978-3-662-58387-6_29 (Crossref). This is
  already in `linear-logic.md` §5.1.
- **Relation.** It is the base transaction model that Bartoletti et al. later extend with covenant
  operators (§1.5, §1.6). It covers pure Bitcoin only.

### 1.5 Bartoletti, Lande, Zunino — "Bitcoin covenants unchained" (ISoLA 2020) [sx-bartoletti2020unchained]

- **Venue.** ISoLA 2020, *Leveraging Applications of Formal Methods, Verification and
  Validation: Applications*, LNCS, pp. 25–42, DOI 10.1007/978-3-030-61467-6_3 (Crossref).
  arXiv:2006.03918v2 (26 Jul 2020), read in full.
- **Formal model.** It extends the Atzei et al. script/transaction semantics (Fig. 1) with an
  output field `arg` and the operators `ctxo(e).f`, `rtxo(e).f`, `outidx`, `inidx`,
  `verscr(e,e)` ("covenant") and `verrec(e)` ("recursive covenant") (Fig. 2–3). "The recursive
  covenant verrec(k) checks that the k-th output of the redeeming transaction is syntactically
  equal to the redeemed output script."
- **Expressibility claims.**
  - The use cases (crowdfunding, vaults, recursive vault, NFTs, ...) are those "which, at the best
    of our knowledge, cannot be expressed in Bitcoin" (§4). This is an *empirical observation*;
    no impossibility proof is given.
  - A gap is stated as a limitation: "covenants can only constrain the scripts of the redeeming
    transaction. While this is enough to express non-fungible tokens ..., fungible ones seem to
    require more powerful mechanisms, because of the join operation" (§7). Status: *conjecture*.
    It is resolved constructively, not proved impossible, in the 2021 neighbourhood-covenant
    paper (§1.6).
  - "Recursive covenants make this task [verification] harder ... since they can encode
    infinite-state transition systems" (§7).
  - Implementation: `verscr`/`verrec` "can be implemented through an opcode similar to
    CheckOutputVerify" (§5).
- **Relation.** This is the closest academic "abstract covenant calculus". It is defined over
  *abstract* operators, not the concrete BIP proposals, and it does not rank operator subsets.

### 1.6 Bartoletti, Lande, Zunino — "Computationally sound Bitcoin tokens" (CSF 2021)

Read in full and reviewed in `formal-utxo-competitors.md` §2 (key `bartoletti2021tokens` in the
main bibliography). Points relevant here:
- **Theorem 2** (*formal proof*, unbounded integers assumed): "Neighbourhood covenants can
  simulate any UTXO-counter machine. Hence, they are Turing-complete."
- **Primitive-set increment.** The paper adds sibling (`stxo`) and parent (`ptxo`) access to the
  2020 operator set so that fungible-token *join* becomes expressible. It is a positive result for
  a larger set. It does not prove that the smaller set cannot express join.

### 1.7 Bartoletti, Zunino — BitML (CCS 2018); Bartoletti, Murgia, Zunino — "Renegotiation and recursion in Bitcoin contracts" (COORDINATION 2020); Atzei et al. — BitML toolchain (ESEC/FSE 2019)

- BitML: ACM CCS 2018, pp. 83–100, DOI 10.1145/3243734.3243795 (Crossref) [sx-bartoletti2018bitml].
  The CCS paper itself was **not read**.
- Renegotiation: COORDINATION 2020, LNCS, pp. 261–278, DOI 10.1007/978-3-030-50029-0_17
  (Crossref); arXiv:2003.00296v2 (21 Apr 2020), abstract and introduction read
  [sx-bartoletti2020renegotiation].
- Toolchain: ESEC/FSE 2019, pp. 1124–1128, DOI 10.1145/3338906.3341173 (Crossref);
  arXiv:1905.07639, §5–6 read [sx-atzei2019bitmltool].
- **Expressibility claims, verbatim:**
  - "BitML is not Bitcoin-complete, i.e. some contracts executable in Bitcoin are not expressible
    in BitML" (toolchain §6).
  - "contracts with a dynamically-defined set of players (e.g., crowdfunding), or an unbounded
    number of iterations (e.g., micro-payment channels), are not expressible in BitML"
    (toolchain §5).
  - "covenants [34, 36] would allow for implementing arbitrary finite-state machines" (toolchain
    §5). Here [34] and [36] are Möser et al. and O'Connor–Piekarska. *Informal claim.*
  - The renegotiation primitive "can be used to write recursive contracts, which was not possible
    in the original BitML. We show that, despite the increased expressiveness, it is still
    possible to execute BitML on standard Bitcoin" (abstract). The price is that all participants
    must cooperate. Bartoletti 2020 §6 restates this: "BitML cannot specify recursive contracts
    (just as pure Bitcoin cannot), unless all participants agree to perform the recursive call".
- **Relation.** This line of work holds the clearest separation-style statements for *pure
  Bitcoin*: recursion requires unanimous presigning or renegotiation, i.e. an interactive
  off-chain assumption, not consensus. The statements are about the BitML compilation scheme, not
  proofs that no Bitcoin script could do better.

### 1.8 Bartoletti, Marchesin, Zunino — "Secure compilation of rich smart contracts on poor UTXO blockchains" (EuroS&P 2024) [sx-bartoletti2024illum]

- **Venue.** IEEE EuroS&P 2024, pp. 235–267, DOI 10.1109/EuroSP60621.2024.00021 (Crossref).
  arXiv:2305.09545v3 (22 Apr 2024); abstract and §1–2 read.
- **Claims.** ILLUM is Turing-complete (by encoding a counter machine). It compiles "to a
  bare-bone UTXO blockchain with loop-free scripts. Our compilation target only requires minimal
  extensions to Bitcoin Script: in particular, we exploit covenants, a mechanism for preserving
  scripts along chains of transactions." The compiler is proved secure: "any attack targeting the
  compiled contract is also observable at the ILLUM level" (abstract).
- **Formal model.** The same `verscr`/`verrec`/`rtxo`/`ctxo` covenant model as §1.5.
- **Relation.** This is the strongest positive result: one fixed abstract covenant set suffices
  for *any* ILLUM contract. It is a sufficiency result for one target, not a minimality result. I
  did not check whether the paper argues that the target extensions are minimal (**Unverified**).

### 1.9 Tang, Chow, Fu, Guo, Li — "Staged Multi-step UTXO Workflows via Recursive Invariants" (OOPSLA 2026)

Read in full; see `formal-utxo-competitors.md` §1. Relevant here: Theorem 1 says "CTV+ simulates
any UTXO counter machine ... CTV+ is Turing-complete". CTV+ is a *new* consensus interface (RI
formulas plus a K3 evaluator), not BIP 119. The paper says global properties "require carried
summaries, commitments, or authenticated witnesses". It does not compare CTV+ with the concrete
proposals.

### 1.10 Chepurnoy, Kharin, Meshkov — "Self-Reproducing Coins as Universal Turing Machine" (CBT 2018) [sx-chepurnoy2018selfreproducing]

- **Venue.** DPM/CBT 2018, LNCS, pp. 57–64, DOI 10.1007/978-3-030-00305-0_4 (Crossref);
  arXiv:1806.10116v1, read.
- **Claim.** "Turing-completeness of a blockchain system can be achieved through unwinding the
  recursive calls between multiple transactions and blocks ... We prove it by constructing a
  simple universal Turing machine using a small set of language features in the unspent
  transaction output (UTXO) model, with explicitly given relations between input and output
  transaction states" (abstract). The construction is Rule 110 in Ergo's ΣState language.
  Status: *formal construction* (proof by simulation).
- **Relation.** This is an early "self-reproducing output + introspection ⇒ Turing-complete"
  result, on Ergo rather than Bitcoin.

### 1.11 Chakravarty et al. — "The Extended UTXO Model" (FC 2020 Workshops) and UTXO_ma / native tokens (ISoLA 2020)

- EUTXO: FC 2020 Workshops, LNCS, pp. 525–539, DOI 10.1007/978-3-030-54455-3_37 (Crossref)
  [sx-chakravarty2020eutxo]. Abstract read on the IOG page: EUTXO "supports a substantially more
  expressive form of validation scripts, including scripts that implement general state machines
  and enforce invariants across entire transaction chains". The paper also introduces Constraint
  Emitting Machines: "We formalise CEMs, show how to compile them to EUTXO, and show a weak
  bisimulation between the two systems" (Agda). The full text was not re-read in this session.
- "Native Custom Tokens in the Extended UTXO Model": ISoLA 2020, LNCS, pp. 89–111, DOI
  10.1007/978-3-030-61467-6_7 (Crossref); its content is in `asset-protocols.md` §9.
- **Relation.** This gives a sufficiency result (CEM ⊆ EUTXO, *formal proof* in Agda) for a
  ledger where validators see the whole transaction plus a datum. It is not a lattice of Bitcoin
  primitives.

### 1.12 Simplicity — O'Connor 2017 [sx-oconnor2017simplicity]

- arXiv:1711.03028v2 (13 Dec 2017), read §1–2 and §4. The PLAS 2017 venue is **Unverified**
  (not on the arXiv PDF).
- **Claim.** "Theorem 2.1 (Finitary Completeness) Let A and B be Simplicity types. Let f : A → B
  be any function between these types. Then there exists some core Simplicity expression t : A ⊢
  B such that ⟦t⟧ = f. We have verified this theorem with Coq." Status: *formal proof*
  (Coq-checked). Transaction data enters through primitives such as `sighash : SigHashType ⊢ 2^256`
  (§4.1).
- **Isabelle work.** None found. **Unverified**.
- **Relation.** Within one transaction, Simplicity with full introspection primitives can compute
  any finitary predicate. That makes it the top element of any "single-transaction predicate"
  ordering. Cross-transaction recursion still needs an output-script constraint
  (covenant-style), which Simplicity gets through introspection jets (`covenants.md` §K).

### 1.13 Klomp & Bracciali — "On Symbolic Verification of Bitcoin's SCRIPT Language" (CBT 2018) [sx-klomp2018symbolic]

- DPM/CBT 2018, LNCS, pp. 38–56, DOI 10.1007/978-3-030-00305-0_3 (Crossref). Author preprint read
  (abstract and §1–2):
  https://storre.stir.ac.uk/bitstream/1893/27845/1/symbolic-verification-bitcoins.pdf
- **Contribution.** "a formalisation of (a fragment of) the language" and "a novel symbolic
  approach to SCRIPT verification" for open scripts ("under which general conditions can Bitcoins
  be redeemed?").
- **Relation.** It computes the spending conditions a script admits, i.e. a script → policy
  direction. It has no covenants or cross-transaction reasoning.

### 1.14 Arenas, Reisenegger, Reutter, Vrgoč — "Is it Possible to Verify if a Transaction is Spendable?" (Frontiers in Blockchain 2021) [sx-arenas2021spendable]

- Frontiers in Blockchain vol. 4, published 14 Dec 2021, DOI 10.3389/fbloc.2021.770503
  (Crossref). PDF read.
- **Results** (*formal proofs*): "Theorem 4.2. The problem Evaluation of Script is in Ptime." and
  "Theorem 4.7. The problem Unlockability of Script is NP-hard" (reduction from 3SAT).
- **Relation.** These are decision-complexity results for pure Script. They bound how cheaply any
  automated "does this script admit a spend satisfying policy P?" classifier can work, even before
  covenants are added.

### 1.15 Swambo et al. — "Custody Protocols Using Bitcoin Vaults" (2020), "Bitcoin Covenants: Three Ways to Control the Future" (2020), and Swambo's PhD thesis "Evolving Bitcoin Custody" (2023)

- arXiv:2005.11776v1 (24 May 2020) [sx-swambo2020custody]; arXiv:2006.16714v1 (30 Jun 2020)
  [sx-swambo2020threeways]; arXiv:2310.11911v1 (18 Oct 2023, "PhD thesis") [sx-swambo2023thesis].
  All read in the relevant sections. Authors: Jacob Swambo, Spencer Hommel, Bob McElrath, Bryan
  Bishop for the 2020 papers; Swambo alone for the thesis.
- **Classification claims.**
  - Three-ways §3.6: "the class of possible covenants is predominantly restricted by the
    parameters of a transaction template".
  - Thesis Definition 8 (recursive covenant): "Each covenant transaction that follows creates a
    covenant-bound output that commits to the same subset of transaction data."
  - **Thesis Table 4.6, "Comparison of the class of possible covenants for several covenant
    mechanisms":**
    - Deleted-key: "Constraints on choice of signature message type".
    - APOAS: "Constraints on choice of modified signature message types".
    - CTV: "Constraints on default transaction template (initial version), subset templates (later versions)".
    - INSPECT X: "Constraint on field X".
  - Thesis §4.7: "CTV and APOAS are very similar to each other and to deleted-key covenants in the
    class of possible covenants they enable. There are minor differences in what subsets of
    transaction data can be committed to." And: "The property that is lacking with CTV and APOAS
    is granularity."
  - Three-ways §3.5 and thesis: with deleted keys "an infinitely recursive covenant transaction is
    not possible".
  - Assumption categories: deleted-key covenants rest on secure key deletion (a trusted-setup
    assumption); the soft-fork mechanisms are non-interactive.
- **Status.** Informal classification by "which transaction fields a mechanism can commit to".
  No formal semantics and no theorems.
- **Relation.** This is the closest published academic attempt to *classify mechanisms by the
  class of covenants they enable*. It is field-subset based, it is not tied to economic
  invariants, and it covers neither CAT, CCV nor Simplicity.

### 1.16 Liu, Zhang, Lan, Ding — "CTV Without CTV: Verified Template Checks and Reusable State Authorization with CSFS+CAT" (arXiv, Nov 2026) [sx-liu2026ctvwithoutctv]

- arXiv:2611.38616v1, 28 Nov 2026, cs.CE/cs.CR, no venue listed. Read in full.
- **Result.** "Theorem 1 (Bounded CTV-template emulation). ... Except with negligible probability,
  EL accepts a witness only if T ∈ D_L and H = D(T, 0). Conversely, for every T ∈ D_L with H =
  D(T, 0), an accepting auxiliary witness can be constructed publicly." Theorem 2 covers
  substitution into a CTV+CSFS state-replacement protocol. Status: *formal proof* (paper proof,
  not mechanised) for a restricted family (single input, fixed output-script lengths). Regtest
  and Signet experiments are *empirical observation*. Measured cost: 496 vB per update versus
  241 vB with native CTV+CSFS.
- **Stated scope.** "Its domain describes the construction evaluated here, not a maximal
  expressiveness result for CSFS+CAT."
- **Relation.** This is the only *proved* inter-proposal simulation result I found between
  concrete Bitcoin proposals: CAT+CSFS ⊒ CTV on a bounded transaction family. It is exactly the
  kind of edge a primitive lattice would contain.

### 1.17 Bithoven (arXiv 2601.01436, Jan 2026) [sx-cho2026bithoven]

- Hyunhum Cho, Ik Rae Jeong. arXiv:2601.01436v1 (4 Jan 2026); abstract read. A typed high-level
  language compiling to *current* Bitcoin Script with static safety analyses. No covenant
  classification. Listed only to record that it is not the framework in question.

---

## 2. Practitioner taxonomies and capability comparisons

### 2.1 Rubin — "A Calculus of Covenants" (bitcoin-dev, 12 Apr 2022) [sx-rubin2022calculus]

- Read on mirror.b10c.me:
  http://mirror.b10c.me/lists/bitcoindev/CAD5xwhjBkKVuiPaRJZrsq+GcvSeht+SHvmmiH2MjnU2k1m_4gw@mail.gmail.com/
  BIP 119 also lists it under references.
- **Framework.** A covenant primitive is (1) "A set of sets of transaction intents (a family),
  potentially recursive or co-recursive", (2) a verifier generator, (3) a prover generator,
  (4) "A set of proofs that the Prover, Verifier, and a set of intents are 'impedance matched'",
  and (5) "A set of assumptions under which the covenant is verified".
- **Instances.** CTV (verifier "The transaction has the hash of the intent", assumption
  "sha256"); 2-of-3 multisig; 3-of-3 presigned plus deleted keys ("at least one party deletes
  their key after signing"); TLUV payment pool (intent set only).
- **Claims.** "Obviously, one recursive primitive makes all primitives recursive" (*informal
  claim*). "CTV is, e.g., unrollable." Composition is "outside the model". The post explicitly
  leaves open how to compare intent sets by size and containment.
- **Relation.** This is the closest *conceptual* precursor to the question. It has an
  assumption-labelled primitive, an intent set, and composition and cardinality questions. It
  gives no formal semantics, no invariant language and no results. The open questions it lists
  (containment of intent sets, composition) are the core of a minimal-primitive classification.
- The claim that it is "the model I use in Sapio" comes from a republished copy (drss.io).
  **Unverified**: Sapio documentation was not read.

### 2.2 covenants.info (Steven Roose et al.) — "Summary Table" [sx-covenantsinfo]

- Source: GitHub repo `stevenroose/covenants.info`, file `content/overview/summary.md` (last
  commit to that file 2025-02-24; last repo commit 2025-11-04, via `gh api`). BIP 119 links it as
  the "covenant informational site".
- **Content.** A use-case × proposal matrix. Rows: Lightning Symmetry, Vaults, Payment Pools,
  Ark, Fraud Proofs, Statechains, Spacechains, Congestion Control. Columns: apo, ctv, txhash,
  tluv, intro, vault, matt. Cell values are yes / no / half / ? / `tap*` / `csfs*` / `~ctv`.
  Example rows: "Fraud Proofs | no | no | no | no | no | no | yes";
  "Vaults | no | yes | tap* | yes | tap* | yes | yes". The glossary defines `csfs*` as "yes if
  combined with OP_CHECKSIGFROMSTACK" and `tap*` as "yes if combined with something that allows
  turning a script into a Taproot, plus often also OP_CAT".
- **Status.** Expert judgement with no justification per cell (*informal claim*). It has no CCV,
  CAT, Simplicity or presigned columns, and its rows are applications rather than invariants.
- **Relation.** This is the nearest existing artefact to a "policy → sufficient primitive set"
  table. The `csfs*` and `tap*` entries are informal statements about *sets* of primitives.

### 2.3 Bitcoin Wiki — "Covenants support" [sx-bitcoinwiki-covenantsupport]

- https://en.bitcoin.it/wiki/Covenants_support, last edited 4 Dec 2026. A developer and economic
  actor stance survey (Evaluating / No / Deficient / Weak / Wanting / Acceptable / Prefer) over
  CCV, CAT, CTV, CSFS, PAIRCOMMIT, INTERNALKEY, VAULT, TXHASH and APO. It records opinions, not
  capabilities. One note says CCV and VAULT "enable nearly identical constructions".

### 2.4 Wang (MIT DCI) — "A Comparison of Bitcoin Covenant Proposals for Vaults" (2026) [sx-wang2026vaultcomparison]

- https://www.dci.mit.edu/posts/bitcoin-vault-comparison; cross-posted to Delving thread 2877,
  "Comparing Bitcoin Covenant Proposals for Vaults", created 2026-09-04 by lillianwang.
- **Dimensions.** Partial withdrawal; latest withdrawal-address commitment (setup or trigger);
  in-transaction fee management; conceptual and operational complexity ("subjective"); on-chain
  cost; Taproot-only.
- **Conclusions (verbatim).** "CTV is suited to simple vaults with precomputed outputs", "CCV best
  supports vaults requiring partial withdrawals or trigger-time selection of a withdrawal
  address", "TXHASH enables greater commitment flexibility but places more responsibility on the
  vault designer", "Presigned transactions remain the most practical way to implement vaults under
  Bitcoin's current consensus rules".
- **Self-assessment.** "We hope this report can be a step towards more rigorous and comprehensive
  discussions on covenant proposals." It is one policy family (vaults) with no formal model.

### 2.5 Delving / bitcoin-dev capability discussions

- **reardencode, "Combined CTV/APO into minimal TXHASH+CSFS"** (Delving 60, 2023-08-23)
  [sx-reardencode2023minimal]. The linked proposal says: "For transaction hash covenants, recursion
  is only possible through deleted key signatures." A later post (2023-08-27) says: "Any
  covenant-capable hash/template proposal that lets the hash (or the signature on a hash) only
  appear in the unlock script enables some form of deleted key recursion." *Informal claims*:
  this is a recursion-separation statement that depends on the trusted-setup assumption.
- **stevenroose, "CTV+CSFS: Can we reach consensus on a first step towards covenants?"** (Delving
  1509, 2025-03-10) [sx-roose2025ctvcsfs]. The OP: "Since CTV+CSFS functions as an equivalent for
  SIGHASH_ANYPREVOUT (APO)". ajtowns replies: "CTV+CSFS isn't equivalent to APO, it's somewhat
  more costly" and it "can only emulate APO|ALL and not the other APO flags". This is an
  equivalence claim and its rebuttal, both *informal*.
- **Poinsot & Sanders, "What's a good stopping point? Making the case for the capabilities
  enabled by CTV+CSFS"** (bitcoindev, 2025-06-23; Google Groups thread `-qJc1EWQzY0`)
  [sx-poinsot2025stoppingpoint]. It proposes two capabilities: "commit to the transaction spending
  this output" and "verify a BIP340 signature for an arbitrary message". It explicitly
  *excludes* vaults: they "do not (reasonably) help for vaults and we do not claim it as a use
  case". This is a capability-set argument by enumerated use case.
- **AaronZhang, "Taproot-native prevout binding via sighash preimage decomposition"** (Delving
  2483, created 2026-05-06; reply dated 2026-07-13) [sx-zhang2026preimage]. Frames every proposal
  as acting on `m = f(tx)`: "CTV isn't a new capability. It's a specialization of f"; "APO is
  another specialization. TXHASH is another."; "CSFS+CAT is the general form being optimized."
  The author qualifies this: "The latter two hold in terms of expressiveness; the exact semantic
  boundaries are worth discussing." This is a *conjecture-level* embedding claim. The CTV half
  appears to be what Liu et al. (§1.16, same co-author Aaron Zhang) later prove for a bounded
  family.
- A Delving search (Discourse API, 2026-12-15) for "covenant taxonomy", "expressiveness
  covenants", "covenant comparison", "minimal covenant" and "covenant capabilities" found **no**
  thread that presents a formal capability lattice. The hits were the threads above, 1517
  ("Question about OP_CTV and Non-Recursive Covenants", Q&A), 98 ("Covenant tools softfork", not
  read) and 125 ("CATT", not read).

### 2.6 BIP texts (already read in `covenants.md`; key extra quotations)

- **BIP 119 (CTV)** [sx-bip0119]. This is the only BIP with a recursion-separation *argument*:
  "This expansion is inherently finite, as re-creating an output with a script containing the
  hash `<H>` from a transaction spending an output with the hash `<H>` creates a hash cycle. ...
  the path height is strictly decreasing." Status: *proof sketch* (it relies on hash
  collision-resistance; not a formal proof).
  It also states composition effects. "OP_CHECKSIGFROMSTACKVERIFY along with OP_CAT may also be
  used to emulate CHECKTEMPLATEVERIFY". And: CTV+CSFS without the ratchet "enables a form of
  self-reproducing automata address with a one-time-trusted-setup ... In comparison,
  SIGHASH_ANYPREVOUT enables a more powerful self-reproducing automata (colloquially called
  SpookChains), that uses a variety of combinations of SIGHASH flags to be able to restrict state
  transitions based on amount." On APOAS it says: "SIGHASH_ANYPREVOUTANYSCRIPT capabilities above
  are similar to what CHECKTEMPLATEVERIFY offers" (with the listed differences). All *informal
  claims*.
- **BIP 346 (TXHASH)**: "strictly generalizes BIP-119's OP_CHECKTEMPLATEVERIFY". This holds by
  construction of the spec. On amounts: "Neither of these alternatives can be used to enforce
  small value differences without the availability of 64-bit arithmetic in Script"
  (`covenants.md` §E).
- **BIP 345 → BIP 443.** O'Beirne: "CCV is basically a more general version of the VAULT design"
  (`covenants.md` §B). This is a subsumption claim by the author (*informal*).
- **BIP 446 (TEMPLATEHASH)** deliberately omits `sha_amounts` (`covenants.md` §H). This is a
  design choice that removes one amount-binding capability.

### 2.7 CAT + Schnorr tricks; purrfect vault; BCH introspection

- **Poelstra, "CAT and Schnorr Tricks I"** (20 Jan 2021) and **"... II"** (10 Feb 2021)
  [sx-poelstra2021cat1, sx-poelstra2021cat2], read on wpsoftware.net.
  - Part I: "abuse the math of Schnorr signatures to emulate the functionality of
    CHECKSIGFROMSTACK", with grinding (~256 tries).
  - Part II: recursive covenants, i.e. "use covenant logic to require that coins being spent from
    a covenant only go to the same (or similar) covenant". The limitation: "we are limited to
    sending coins only to the same destination from which they came from" because Script cannot
    compute a Taproot commitment.
  - Status: *construction* (an existence argument by example). Part I itself doubted recursion;
    Part II gives a restricted form.
- **purrfect_vault** (`taproot-wizards/purrfect_vault`, GitHub README read) [sx-purrfectvault]: a
  working CAT vault. Its amount limitation: multiple inputs or outputs would "open[s] yourself up
  to attacks where an adversary can spend vault inputs to fees", and safe amount handling needs
  64-bit arithmetic or 32-bit amounts. *Empirical observation* (demo code).
- **Bitcoin Cash CHIP-2021-02 Native Introspection** (owners Jason Dreyzehner and Jonathan
  Silverblood; "Deployed (May 15th, 2022)"; raw markdown read from GitLab) [sx-bchchip2021introspection].
  - It records the deployed analogue of the CSFS trick: "the same signature is checked by both
    OP_CHECKSIG and OP_CHECKDATASIG ... the contract can trust that the preimage provided to
    OP_CHECKDATASIG is the genuine signing serialization of the current transaction".
  - Its "Operation Set Completeness" rationale argues that a *complete* introspection set should
    be activated at once, "rather than by piecemeal activation".
  - Amount gap: "the maximum results of OP_UTXOVALUE and OP_OUTPUTVALUE which can be used in
    practical contracts is 2147483647 satoshis", hence the companion Bigger Script Integers CHIP.
  - This is a field-level argument for "complete introspection + 64-bit arithmetic" as a
    capability baseline.

### 2.8 Covenants without consensus change (cost-sensitive separations)

- **ColliderScript** (Heilman, Kolobov, Levy, Poelstra; IACR ePrint 2024/1802) [sx-heilman2024colliderscript].
  Neither the PDF nor the abstract page could be fetched (HTTP 403 / HTML). From search
  summaries only (**Unverified**): covenants on current Bitcoin via 160-bit hash collisions, at
  about 2^86 hash queries per spend.
- **Bitcoin PIPEs v2** (IACR ePrint 2026/186): covenants through witness encryption, per search
  snippets only. **Unverified** (403).
- **Relation.** If these hold, "which primitives are *necessary*" is not an absolute question on
  Bitcoin. Current Script plus (enormous cost) or (cryptographic or trusted-setup assumptions)
  already reaches covenants. Any separation theorem has to be stated relative to a cost bound or
  an assumption category.

### 2.9 Other items searched with no qualifying result

- **MATT / CCV academic writeup.** No arXiv or IACR paper by Ingala on MATT was found. The sources
  are the bitcoin-dev thread of 2022-11-08 and BIP 443 (`covenants.md` §A). The claim that MATT
  can verify arbitrary computation through fraud proofs (covenants.info row "Fraud Proofs ... matt
  yes") is not formally proved in any source I read. **Unverified** as a theorem.
- **Miniscript formal analysis.** No peer-reviewed paper by Poelstra, Wuille or Kanjalkar on
  Miniscript semantics was found. The type and malleability system is specified in BIP 379
  (`bitcoin-script.md` §7). Miniscript covers the deployed primitives only, with no covenant
  fragments.
- **Ivy, Sapio, Balzac.** Not read in this session. **Unverified**.
- **Optech "covenants" topic** (https://bitcoinops.org/en/topics/covenants/) [sx-optech-covenants]:
  a definition plus a list of proposals and applications. "The page names none" for taxonomy or
  comparison resources; its primary reference is O'Connor–Piekarska.

---

## 3. Synthesis

### 3.1 Verdict: is "a formal framework classifying Bitcoin policies by minimal primitive sets" established?

**Partially established; the core question is open.** What exists falls into three groups.

1. **Formal models of abstract covenant operators, with sufficiency and Turing-completeness
   results.** These are Bartoletti et al. 2020/2021/2024, Tang et al. 2026, Chepurnoy et al. 2018
   and EUTXO 2020. Each shows that *one* chosen extension suffices for a large class (counter
   machines, CEMs, ILLUM contracts). None of them:
   (a) models the concrete Bitcoin proposals (CTV, CCV, TXHASH, CAT+CSFS, APO, OP_VAULT) in a
       common semantics;
   (b) proves that a smaller set *cannot* express a given policy, i.e. a separation or
       minimality result;
   (c) takes economic invariants (value conservation, rate limits, per-epoch caps) as the
       objects being classified.
2. **Informal classification frameworks.** These are Rubin's "Calculus of Covenants" (an
   intent-set and assumption schema), Swambo's Table 4.6 (the class of covenants per mechanism
   given by committable field subsets), the covenants.info use-case × proposal matrix, the MIT DCI
   vault comparison, and the `m = f(tx)` embedding framing on Delving. They are organised by
   mechanism or by application. None has a formal semantics or proofs. Rubin's post *poses* the
   containment and composition questions and leaves them open.
3. **Isolated pairwise emulation results.** One is proved: CAT+CSFS emulates CTV on a bounded
   family (Liu et al. 2026, formal, restricted domain). The others are informal or by
   construction: TXHASH ⊒ CTV (by spec), CCV ⊒ OP_VAULT (author claim), APOAS ≈ CTV (BIP 119;
   Swambo), CTV+CSFS ≈ APO|ALL only (ajtowns), and CAT+Schnorr ⇒ CSFS-like introspection
   (Poelstra).

No source found defines an invariant or policy language over transactions, assigns each Bitcoin
proposal a formal semantics in the same model, and computes minimal sufficient primitive sets
with separating examples. Each guarantee category would also need tracking (consensus /
script-enforced / trusted-setup, e.g. deleted-key recursion). Nothing found does that either. To
the extent of this search, **that framework is open**.

### 3.2 Sub-results already known (with labels)

| Sub-result | Source | Label |
|---|---|---|
| CTV alone cannot recurse ("path height strictly decreasing", hash cycle) | BIP 119 | *proof sketch* (assumes collision resistance) |
| CTV+CSFS gives self-reproducing automata only with a one-time trusted setup; APO flag combinations give amount-restricted "SpookChains" | BIP 119 | *informal claim* |
| Hash/template covenants recurse only via deleted-key signatures | reardencode 2023 (Delving 60) | *informal claim* |
| Deleted-key (presigned) covenants cannot be infinitely recursive | Swambo 2020, 2023 | *informal claim* |
| CAT + Schnorr (CHECKSIG with fixed R, P = G) ⇒ CSFS-style introspection ⇒ covenants, restricted recursion (same destination) | Poelstra 2021 I–II; purrfect_vault | *construction*; *empirical observation* (demo) |
| CHECKSIG + CHECKDATASIG (CSFS analogue) ⇒ full sighash-preimage introspection | BCH CHIP-2021-02 (deployed 2022) | *empirical observation* (deployed practice) |
| CAT + CSFS emulates the full BIP-119 template predicate for single-input, fixed-script-length Taproot transactions | Liu et al. 2026, Thm 1–2 | *formal proof* (paper, restricted domain) |
| CTV+CSFS emulates APO only for SIGHASH_ALL-style use | ajtowns, reardencode, Delving 1509 | *informal claim* |
| TXHASH strictly generalizes CTV | BIP 346 | holds by spec construction |
| CCV generalizes OP_VAULT | O'Beirne, Delving 2025 | *informal claim* |
| APOAS and CTV enable similar covenant classes, differing in committable fields; both lack "granularity" | Swambo 2023 Table 4.6; BIP 119 | *informal claim* |
| Script-preserving covenants (verscr/verrec) suffice for NFTs; fungible-token join "seem[s] to require more powerful mechanisms" | Bartoletti 2020 §7 | *conjecture* (no impossibility proof) |
| Neighbourhood covenants (sibling + parent access) are Turing-complete and support fungible tokens | Bartoletti 2021 Thm 2 | *formal proof* (unbounded integers) |
| Covenant-extended UTXO (ILLUM target) compiles any Turing-complete ILLUM contract securely | Bartoletti 2024 | *formal proof* |
| Recursive-invariant interface CTV+ is Turing-complete | Tang 2026 Thm 1 | *formal proof* (unbounded integers) |
| UTXO with self-reproducing outputs + I/O relations is Turing-complete (Rule 110) | Chepurnoy 2018 | *formal construction* |
| EUTXO ⊇ Constraint Emitting Machines (weak bisimulation) | Chakravarty 2020 | *formal proof* (Agda; proof not re-read) |
| BitML (pure Bitcoin) is not Bitcoin-complete; no unbounded recursion without unanimous renegotiation | Atzei 2019; Bartoletti–Murgia–Zunino 2020 | *informal claim* / compiler-scheme limitation |
| Simplicity expresses every finitary function | O'Connor 2017 Thm 2.1 | *formal proof* (Coq) |
| Script evaluation is in PTIME; unlockability is NP-hard | Arenas 2021 Thm 4.2, 4.7 | *formal proof* |
| **Amount-comparison gap:** 32-bit Script arithmetic blocks inequality checks on 64-bit amounts; TXHASH gives equality only; CAT vaults are limited to single in/out or 32-bit amounts; BCH needed bigger integers | BIP 346; purrfect_vault; BCH CHIP; `covenants.md` §G | spec observation / *empirical observation* |
| Covenants are reachable on current Bitcoin at extreme cost (~2^86 per spend) | ColliderScript 2024 | **Unverified** (abstract not opened) |

### 3.3 Unresolved uncertainties

- **Unread primary texts.** O'Connor–Piekarska 2017 (host unreachable), Atzei et al. SoK 2018,
  the BitML CCS 2018 paper, ColliderScript and PIPEs v2 (403), the Sapio/Ivy/Balzac docs, Delving
  threads 98 ("Covenant tools softfork") and 125 ("CATT"), and Rubin's later posts. Any of them
  may contain classification material I did not see.
- **Search coverage.** The searches used web search, the Delving API, Crossref and arXiv. Venues
  such as FMBC, WTSC, Tokenomics and ISoLA 2022–2026 were not enumerated issue by issue. A formal
  "covenant expressiveness" paper in one of those workshops could have been missed.
- **Liu et al. 2026** is a v1 arXiv preprint, not peer-reviewed. Its domain restriction
  (single input, fixed script lengths) means "CAT+CSFS ⊒ CTV" is proved only on that family.
- **ILLUM's target.** I did not confirm whether Bartoletti et al. 2024 argue *minimality* of
  their covenant extension or only sufficiency.
- **EUTXO bisimulation.** The Agda proof was not re-read; the claim rests on the abstract.
- **Simplicity in Isabelle.** No such work was found. I cannot say whether it exists.
- **covenants.info** cells have no per-cell justification. Its last edit to the summary was
  2025-02-24, so it predates CCV/BIP 443 and TEMPLATEHASH.
- **Separations on Bitcoin must be relative.** Because of ColliderScript-style and deleted-key
  constructions, an "X cannot enforce P" statement must be relative to a cost bound and to a
  guarantee category (`docs/assumptions.md`). No source states separations in that form.
