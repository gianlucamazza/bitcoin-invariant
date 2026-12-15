# Cycle 4 prior-art notes, lane L2: multi-transaction protocol synthesis and verification on Bitcoin and other UTXO chains

Access date for every source: **2026-12-15**. BibTeX: `cycle4-L2.bib` (prefix `syn-`). Keys that already
exist in `research/bibliography.bib` are reused, not redefined: `syn-bartoletti2018bitml`,
`sx-atzei2019bitmltool`, `sx-bartoletti2020renegotiation`, `sx-bartoletti2020unchained`,
`sx-bartoletti2024illum`.

Companion reviews (not edited here): `program-synthesis.md` (single-script synthesis and superoptimisation) and
`script-expressibility.md` (covenant calculi and primitive classification). These notes do not repeat their
content. They add the **multi-transaction / protocol level**.

**Question.** Given a temporal economic invariant (e.g. "at most L sat withdrawn in any W consecutive blocks"),
can a tool synthesize a Bitcoin protocol (scripts + transaction graph + timelocks) that enforces it, or certify
that none exists within bounds? Can it find the minimal set of consensus primitives needed?

Each source is scored for relevance to:
- **(a)** trace-level synthesis for temporal invariants on Bitcoin;
- **(b)** automated discovery of minimal primitives across BIP proposals;
- **(c)** comparing BIP proposals via synthesis.

## Check labels

- **Read-PDF:** I downloaded the PDF (through the fetch tool), extracted the text with `pdftotext` and read the
  cited passages myself.
- **Read-page:** I read an HTML abstract page, README or documentation page, either through a summarizing fetch
  tool or through `gh api`. The full paper was not read.
- **Metadata-only:** the bibliographic data comes from Crossref, Semantic Scholar or arXiv listing data. I did
  not read the content. Any technical claim is **Unverified**.

Access failures this session:
- `eprint.iacr.org` returned **HTTP 403** for `2018/122`, `2018/122.pdf` and (in earlier cycles) `2018/1125`.
- Springer `link.springer.com` redirected to an authentication endpoint.
- A `curl` download with a browser User-Agent was refused by the sandbox permission classifier and was not
  retried.

---

## Summary table

| # | Source | Year / venue | Synthesizes? | Verifies? | Target | Check |
|---|---|---|---|---|---|---|
| 1 | BitML calculus (Bartoletti, Zunino) | CCS 2018 | No (compiler) | Computational soundness of the compiler (per citing papers) | Bitcoin, presigned txs | Metadata-only |
| 2 | BitML toolchain (Atzei et al.) | ESEC/FSE 2019 | No | LTL + liquidity, Maude, finite abstraction | Bitcoin (P2PKH/P2SH) | **Read-PDF** |
| 3 | bitml-lang.github.io + bitml-compiler repo | site / GitHub | No | Liquidity + LTL (Maude) | Bitcoin | Read-page |
| 4 | Verifying liquidity of Bitcoin contracts (Bartoletti, Zunino) | POST 2019 | Unverified (see below) | Liquidity decidable (abstract) | BitML | Metadata-only (+ abstract via Semantic Scholar) |
| 5 | Verifying liquidity of recursive Bitcoin contracts (Bartoletti, Lande, Murgia, Zunino) | LMCS 18(1) 2022 | No | Sound (not complete) liquidity check | BitML + renegotiation/recursion | **Read-PDF** |
| 6 | Renegotiation and recursion in Bitcoin contracts | COORDINATION 2020 | No | – | BitML | Metadata-only here (Read-page in `script-expressibility.md` §1.7) |
| 7 | Strategic reasoning for BitML smart contracts (Bellomarini, Favorito, Galano) | SPIRIT 2024 workshop, CEUR | Strategy analysis (ATL*) | ATL* model checking on a CGS | BitML subset | Read-PDF (abstract, §1, §5 headings only) |
| 8 | BitMLx (Badaloni et al.) | CSF 2025; arXiv 2501.17733 | Compiler emits contracts + user strategy | Proved fund-preservation for honest users (abstract) | Multiple Bitcoin-style chains | Read-page (abstract) |
| 9 | formal-bitml (Melkonian), Agda | GitHub; Utrecht MSc thesis 2019 | No | Mechanized semantics | BitML | Metadata-only |
| 10 | Reactive Synthesis of Smart Contract Control Flows — SCSynt (Finkbeiner, Hofmann, Kohn, Passing) | ATVA 2023, LNCS, pp. 248–269 | **Yes**: pastTSL → state machine → Solidity | Correct by construction w.r.t. LTL approximation | **Solidity / account model** | **Read-PDF** (arXiv v5) |
| 11 | Smart Contract Design Meets State Machine Synthesis: Case Studies (Suvorov, Ulyantsev) | arXiv 1906.02906, 2019 | Yes: LTL → FSM → Solidity | – | Solidity | Read-page |
| 12 | Smart Contract Synthesis Modulo Hyperproperties (Coenen, Finkbeiner, Hofmann, Tillman) | CSF 2023 | Yes: HyperTSL | – | Account-model smart contracts | Read-page + Crossref |
| 13 | SmartSpec: Smart Contract Synthesis via Multi-modal Specifications (Chen, Chen, Xiang, Wang) | ASE 2026 | Yes: relational + temporal (safety) spec → Solidity | Integrated verification | Solidity | Read-PDF (pp. 1–2) |
| 14 | Bitcoin covenants unchained (Bartoletti, Lande, Zunino) | ISoLA 2020 | No | – | Abstract covenant model | Read-page (abs); full read in `script-expressibility.md` §1.5 |
| 15 | Sapio (sapio-lang/sapio) | GitHub, active (last push 2026-11-01) | No | No formal proofs (explicit) | CTV templates / emulator | Read-page (README, `docs/MODERNIZATION.md`) |
| 16 | Ivy for Bitcoin (Chain) | GitHub, last push 2024-03-08 | No | No | Bitcoin Script (single script) | Read-page |
| 17 | Balzac | GitHub + docs | No | "verifying their correctness" (unspecified) | Bitcoin transactions | Read-page |
| 18 | Modeling Bitcoin contracts by timed automata (Andrychowicz et al.) | arXiv 1405.1861; FORMATS 2014 | No | UPPAAL | Hand-modelled Bitcoin protocols | Read-page (abstract) |
| 19 | Modsefa | GitHub (Cardano) | Code generation from a type-level spec | Type-level consistency only | Cardano / Plutus | Read-page (README) |
| 20 | Phoenix: A Formally Verified Regenerating Vault (Kirstein et al.) | arXiv 2106.01240 | No | Code-level verification | Ethereum | Read-page (abstract) |
| 21 | "Is CSFS+CAT already a general covenant primitive?" (Delving, user AaronZhang) | 2026-06-26 | No | Hand constructions on Inquisition signet | Bitcoin proposals | Read-page |
| 22 | How To Save Fees in Bitcoin Smart Contracts (Maddaloni, Marchesin, Zunino) | arXiv 2403.09880 | No | Not stated in abstract | Bitcoin off-chain protocol | Read-page (abstract) |
| 23 | Formal Models of Bitcoin Contracts: A Survey (Bartoletti, Zunino) | Frontiers in Blockchain 2019 | – | – | Survey | Metadata-only |

---

## 1. BitML family

### 1.1 BitML: A Calculus for Bitcoin Smart Contracts — CCS 2018 [syn-bartoletti2018bitml]
- **URL:** https://eprint.iacr.org/2018/122 (HTTP 403 again, both abstract and PDF). DOI 10.1145/3243734.3243795.
  Crossref (accessed through `api.crossref.org`): Massimo Bartoletti, Roberto Zunino, *Proceedings of the 2018
  ACM SIGSAC Conference on Computer and Communications Security*, pp. 83–100.
- **Check:** Metadata-only. I searched for an arXiv version and found none.
- **What is known from papers that I did read (#2, #5):**
  - BitML is a process-algebraic DSL.
  - Its compiler "translates contracts into sets of standard Bitcoin transactions" and "enjoys a computational
    soundness property" (LMCS 2022 §1, describing [BZ18a]).
  - These statements are second-hand. The CCS theorem itself was **not read**.

### 1.2 Developing secure Bitcoin contracts with BitML — ESEC/FSE 2019 [sx-atzei2019bitmltool]
- **URL:** https://arxiv.org/abs/1905.07639 (v2, 2 Aug 2019). PDF read. DOI 10.1145/3338906.3341173, pp. 1124–1128
  (Crossref).
- **Check:** **Read-PDF** (whole paper, 5 pp.).
- **What the compiler produces:**
  - Two phases: BitML → Balzac → "standard Bitcoin transactions"; "Balzac outputs serialized raw transactions"
    (§4).
  - Output scripts are P2PKH or P2SH. The compiler checks the 520-byte push limit and adds fees.
  - The whole transaction set is produced at stipulation. Limitation (i) in §6: "all the transactions obtained by
    the compiler must be signed before stipulation by all the involved participants (only the signatures for
    authorizations can be provided at run-time)".
  - (ii) Only SIGHASH_ALL: "partial signatures (e.g. those obtained through SIGHASH_ANYONECANPAY and SIGHASH_SINGLE)
    are not used".
  - (iii) "off-chain interactions are limited to revealing secrets and providing authorizations".
- **Model checker:**
  - "A security analyzer which can check arbitrary LTL properties of BitML contracts. In particular, the analysis
    can decide liquidity" (§1).
  - It is implemented on Maude and its LTL model checker.
  - The infinite state space is reduced to a finite one by the abstraction of [BZ19]. That abstraction:
    - "quotients time in a finite number of time intervals";
    - "disables the advertisement of new contracts";
    - "limits the off-contract operations" (§3).
  - The paper claims "a strict correspondence" with the concrete semantics (§3), and "a sound and complete
    verification technique" for the original, non-recursive BitML (§5).
  - LTL state predicates range over participants' funds, authorizations and revealed secrets. Example:
    `[](a revealed => <>A has-deposit>= 100000000 satoshi)` (§3).
  - User-supplied *strategies* constrain the honest participant. By default the tool checks against all behaviours
    of every participant.
- **Synthesis or compile/verify only?** **Compile and verify only.**
  - The user writes the contract and, optionally, strategies.
  - The tool neither generates the contract nor generates strategies.
  - Strategies are inputs (`check-liquid (strategy "A" (do-reveal a))`).
- **Restrictions / expressiveness:**
  - "contracts with a dynamically-defined set of players (e.g., crowdfunding), or an unbounded number of iterations
    (e.g., micro-payment channels), are not expressible in BitML" (§5).
  - "BitML is not Bitcoin-complete" (§6).
  - "participants are non-cooperative, i.e. at any moment after stipulation they can stop interacting" (§5).
  - No covenants are used: compiled contracts run "on the Bitcoin main network, without requiring any extensions"
    (§1).
- **Capability list for primitives** (§5; *informal claims*, no proofs). The text pairs Bitcoin extensions with
  contract classes:
  - "covenants [Möser et al.; O'Connor–Piekarska] would allow for implementing arbitrary finite-state machines";
  - "Controlled input malleability" → tournaments in multi-player lotteries;
  - an opcode that "checks the validity of key pairs" → contingent payments without ZK;
  - "A new opcode which checks signatures for arbitrary messages" (a CSFS-like operation) → general fair
    multiparty computation.
- **Benchmark numbers (Table 1):**
  - The 2-party mutual timed commitment compiles to 15 transactions; liquidity is verified in 83 ms.
  - The 5-party version: 164 tx, 13 s.
  - Lottery (0 collateral, 4 players): **587 tx, 67 h**.
  - The authors report 138 transactions for a non-standard version of the 4-player lottery. They needed 587 to
    stay within the 520-byte limit.
- **Relevance:**
  - **(a)** High as *nearest neighbour, negative*. The tool verifies LTL properties of a hand-written,
    multi-transaction Bitcoin protocol, but synthesizes nothing. Its finite abstraction quotients time into
    intervals. That suits "before/after deadline" properties. It is **Unverified** whether it can express a sliding
    window "Σ withdrawals in any W blocks ≤ L": LTL predicates exist only on deposits, authorizations and secrets,
    and no example uses windowed sums.
  - **(b)** Medium. §5 is a hand-written precedent for "extension X ⇒ contract class Y". It is informal.
  - **(c)** Low. Nothing compares proposals.

### 1.3 bitml-lang.github.io and the bitml-compiler repository
- **URLs:**
  - https://bitml-lang.github.io/ (Read-page);
  - https://github.com/bitml-lang/bitml-compiler (README read via `gh api`; last push 2022-03-10). The org also
    hosts `bitml-maude`, `bitml-doc` and `bitcoin-contracts`.
- **Findings:**
  - The site describes three components: an IDE ("integrated in the DrRacket IDE"), a compiler ("translates BitML
    contracts into standard Bitcoin transaction"), and a Maude-based model checker that verifies liquidity and
    custom LTL properties.
  - It says BitML is "intended for research purposes only".
  - The site states no restrictions; those come from #2.
  - The repository has had no activity since 2022.
- **Relevance:** as #2.

### 1.4 Verifying liquidity of Bitcoin contracts — POST 2019 [syn-bartoletti2019liquidity]
- **URLs:**
  - https://eprint.iacr.org/2018/1125 (not fetched; ePrint returns 403 to this client);
  - Semantic Scholar API record for DOI 10.1007/978-3-030-17138-4_10.
- **Metadata (Crossref):** Bartoletti, Zunino, *Principles of Security and Trust* (LNCS), pp. 222–247, 2019. The
  volume number LNCS 11426 comes from the citing paper's reference list (#2 ref [14]) and was not checked against
  Crossref.
- **Check:** Metadata-only. The abstract was seen only as a fetch-tool summary.
- **Findings (abstract-level, Unverified in detail):**
  - Liquidity is decidable in all the proposed variants.
  - The method builds a finite-state abstraction of BitML and model-checks it.
  - A web-search snippet also said the method "can also synthesize a liquid strategy when one exists". I did
    **not** see that in any text I read: **Unverified**. If true, it would be the only *synthesis* component in
    the BitML line, and it synthesizes participant strategies, not contracts.
- **Relevance:**
  - **(a)** Medium: decidability for a non-recursive Bitcoin-contract DSL.
  - (b, c) none.

### 1.5 Verifying liquidity of recursive Bitcoin contracts — LMCS 18(1), 2022 [syn-bartoletti2022recursive]
- **URLs:**
  - https://arxiv.org/abs/2011.14165 (v1 was titled "Verification of recursive Bitcoin contracts", per search
    metadata; not opened);
  - PDF from https://arxiv.org/pdf/2011.14165, which is the LMCS layout;
  - BibTeX from https://lmcs.episciences.org/9031/bibtex.
- **Metadata:** Bartoletti, Lande, Murgia, Zunino. LMCS vol. 18, issue 1, article 22, pp. 22:1–22:33. DOI
  10.46298/lmcs-18(1:22)2022. Submitted 1 Dec 2020, published 1 Feb 2022.
- **Check:** **Read-PDF** (abstract, §1, §7, §8, §9).
- **Findings:**
  - It adds the renegotiation primitive `∗ : rngt X⟨E⟩`. "all the participants involved in the current contract
    must accept" (§1.1). It "allows for unbounded recursion, still admitting compilation to Bitcoin" (§1.4).
  - The verification is **sound only**: "if the abstracted contract is liquid, then also the concrete one is such"
    (abstract). Theorem 5.7 states it.
  - §9: "If we assume that integers are unbounded, and that participants always accept renegotiations, the
    extension of BitML ... can simulate a counter machine, so making BitML Turing-complete. Hence, any verification
    technique for BitML cannot be sound and complete."
  - **§8 "Non-consensual renegotiation"** proposes a primitive `call X` (recursion without unanimous consent).
    "Implementing the call primitive on top of Bitcoin seems unfeasible". The reason: "Recursion can make this set
    infinite ... hence impossible to compile and sign statically". The text then lists the Bitcoin extensions that
    would suffice:
    1. "malleable signatures which only cover the part of the transaction not affected by the parameter";
    2. signatures that "must not cover the in fields";
    3. an opcode that lets the output script "access the parameter in the redeeming transaction";
    4. an opcode that "could provide the value of the new output";
    5. alternatively, "covenants [MES16, OP17, BLZ20]".

    All of this is *informal*.
  - §7 names "Quantitative liquidity" (v-liquid) and "Liquidity under a strategy". These are amount-aware
    properties, but they bound *frozen* funds, not *rate of outflow*.
- **Relevance:**
  - **(a)** High as a structural precedent. Unbounded-horizon behaviour on pure Bitcoin needs unanimous
    renegotiation (an interactive / off-chain-convention assumption). A rate limit over an unbounded horizon
    enforced without co-signers is therefore outside BitML's compilable fragment (*informal inference*). The
    Turing-completeness remark also blocks any complete decision procedure once recursion and unbounded integers
    are allowed. The project's bounded formulation is what avoids that.
  - **(b)** Medium. The §8 list is a hand derivation of "which primitive would be needed for feature F". It
    resembles minimal-primitive discovery, but is informal and not automated.
  - **(c)** Low.

### 1.6 Renegotiation and recursion in Bitcoin contracts — COORDINATION 2020 [sx-bartoletti2020renegotiation]
- **Metadata:** Crossref: Bartoletti, Murgia, Zunino, LNCS, pp. 261–278, DOI 10.1007/978-3-030-50029-0_17.
- **Check:** Metadata-only this session. Already Read-page in `script-expressibility.md` §1.7. Superseded for our
  purposes by #5.

### 1.7 Strategic Reasoning for BitML Smart Contracts — SPIRIT 2024 (CEUR) [syn-bellomarini2024strategic]
- **URL:** https://ceur-ws.org/Vol-3883/paper3_SPIRIT_Bellomarini.pdf.
- **Check:** Read-PDF (abstract, §1, section headings of §5).
- **Metadata from the PDF:**
  - Authors: Luigi Bellomarini, Marco Favorito, Giuseppe Galano (Bank of Italy).
  - The footer reads "AI4CC-IPS-RCRA-SPIRIT 2024 ... SPIRIT Workshop on Strategies, Prediction, Interaction, and
    Reasoning in Italy. November 25-28th, 2024, Bolzano, Italy". CEUR-WS, ISSN 1613-0073.
  - The volume number 3883 is taken from the URL.
- **Findings:**
  - "we study the problem of Atl* model checking for Bitcoin smart contracts when formalized in the BitML ... we
    show how to construct a concurrent game structure (CGS)".
  - "For a significant subset of BitML ... we can retain decidability by reducing our problem to model checking on
    a CGS with only public actions" (abstract).
  - Applications include liquidity.
  - This is strategic **verification** (ATL*), not contract synthesis. It is unclear whether strategies are
    extracted as witnesses (**Unverified**; that section was not read).
- **Relevance:**
  - **(a)** Medium. ATL* (⟨⟨A⟩⟩ψ, "agents in A can enforce ψ") is the right logic for "the owner cannot exceed L
    per W whatever the adversary does". It is applied only to verification of given contracts.
  - (b, c) none.

### 1.8 BitMLx — CSF 2025 [syn-badaloni2025bitmlx]
- **URLs:** https://arxiv.org/abs/2501.17733 (v1, 29 Jan 2025).
- **Metadata (Crossref):** Badaloni, Holler, Oikonomou, Moreno-Sanchez, Schneidewind. *2025 IEEE 38th Computer
  Security Foundations Symposium (CSF)*, pp. 316–330, DOI 10.1109/csf64896.2025.00017.
- **Check:** Read-page (abstract only).
- **Findings:**
  - It is a cross-chain DSL.
  - The compiler emits one contract per chain **plus a user strategy** that synchronizes execution.
  - The authors prove that an honest user following the strategy ends with at least as many funds as in the BitMLx
    execution (abstract).
  - Compilation is fixed-scheme. There is no specification-driven synthesis.
- **Relevance:**
  - (a) low–medium. It shows the "contract + accompanying strategy" output shape that a protocol synthesizer
    would also need.
  - (b, c) none.

### 1.9 formal-bitml (Agda), Melkonian
- **URLs:**
  - https://github.com/omelkonian/formal-bitml ("Formalization of the Bitcoin Modelling Language (BitML)", last
    push 2024-11-14, via `gh api`);
  - Utrecht MSc thesis "Formalizing Extended UTxO and BitML Calculus in Agda",
    https://studenttheses.uu.nl/handle/20.500.12932/32981.
- **Check:** Metadata-only. Search snippets say it contains "a sketch toward a certified compiler" (**Unverified**).
- **Relevance:** low. It is mechanized semantics with no synthesis.

### 1.10 BitML for Lightning
- **Searches:**
  - "BitML Lightning Network channels formal ..." returned only non-BitML Lightning verification work: Why3
    (arXiv 2503.07200), TLA+ (arXiv 2307.02342, 2505.15568) and Spin (arXiv 2405.02147). None of these was opened.
  - "BitML extension covenants OR lightning OR recursive" also found no BitML-for-Lightning paper.
- **Status:** **No BitML-for-Lightning paper found.** The toolchain paper itself says micro-payment channels are
  not expressible in BitML (§5).

### 1.11 Formal Models of Bitcoin Contracts: A Survey [syn-bartoletti2019survey]
- **Metadata (Crossref):** Bartoletti, Zunino, *Frontiers in Blockchain*, 2019, article 8, DOI
  10.3389/fbloc.2019.00008.
- **Check:** Metadata-only. Not read; it may contain relevant classification material.

---

## 2. Reactive synthesis of contract control flows (account model)

### 2.1 Reactive Synthesis of Smart Contract Control Flows — ATVA 2023 [syn-finkbeiner2023reactive]
- **URLs:**
  - CISPA page https://cispa.de/en/research/publications/76054-reactive-synthesis-of-smart-contract-control-flows
    (Read-page);
  - https://arxiv.org/abs/2205.06039 (v1 12 May 2022 … v5 27 Jul 2023);
  - PDF v5 read.
- **Metadata:**
  - Authors (from the PDF and the CISPA page): Bernd Finkbeiner, Jana Hofmann, Florian Kohn, Noemi Passing. The
    PDF gives the affiliations as CISPA, plus Microsoft Azure Research for Hofmann.
  - Venue (CISPA page and Crossref): ATVA 2023, *Automated Technology for Verification and Analysis*, LNCS,
    Springer, pp. 248–269, DOI 10.1007/978-3-031-45329-8_12.
  - The LNCS volume number was not verified.
- **Check:** **Read-PDF** (abstract, §1, §3 "On Safety Properties", §6 limitations, §7.1).
- **Findings:**
  - **Logic.** Parameterized **past-time TSL** (Temporal Stream Logic: "TSL extends linear-time temporal logic
    (LTL) with data cells and uninterpreted functions and predicates"). The parameters are universally quantified
    over infinite domains, e.g. callers.
  - **Safety only:** "we restrict ourselves to safety properties, which we express in the past-time fragment".
  - **Decidability.** "Theorem 1. The pastTSL realizability problem is undecidable." Synthesis therefore goes
    through an LTL approximation that is "sound but not complete ... ψ might be realizable even if ψLTL is not";
    the authors "never encountered spurious unrealizability".
  - **Algorithm.** BDD-based symbolic safety synthesis (attractor fixpoint), then Hopcroft minimisation, then
    splitting into a hierarchy of state machines.
  - **Output:** "Solidity code that realizes the specified control flow".
  - **Tool:** SCSynt (~3000 lines of Python plus TSLtools).
  - **Benchmarks (Table 1):** the largest, an NFT auction, gives 12 states in ~12.19 s. Most finish in under 2 s.
  - **Data abstraction.** Amounts and predicates such as `suffFunds(m,a)` are *uninterpreted*. The arithmetic
    effect `funds(m) ↢ funds(m) − arg@amount` is a cell update, not reasoned about numerically. The authors admit
    they cannot specify "that the funds field does not spuriously increase, which would require existential
    quantifiers" (§6).
  - **Target:** the account model (Solidity). Neither the CISPA page nor the paper mentions Bitcoin or UTXO
    (keyword check on the page; the PDF grep found no "Bitcoin"/"UTXO" in the body).
- **arXiv ids noted in earlier cycles:**
  - **2205.06039** = this paper (the arXiv version of the ATVA 2023 paper).
  - **1906.02906** = a *different* paper, Suvorov & Ulyantsev 2019 (§2.2). SCSynt cites it as its closest related
    work, ref. [45].
- **Relevance:**
  - **(a)** High as *methodological* precedent. It is reactive synthesis of a contract's state machine from a
    temporal safety spec, with an unrealizability answer from the game solver. It does not transfer directly:
    - the target is a single stateful account contract, not a UTXO transaction graph with timelocks;
    - the numeric invariants this project needs (sliding-window sums of satoshis) would be uninterpreted;
    - realizability of the full logic is undecidable, so they approximate.

    The positive lesson: restricting to *safety* and *past-time* operators gives monitor-shaped specifications,
    and a rate limit "Σ over last W blocks ≤ L" is exactly a past-time safety property.
  - **(b)** None. The target language is fixed; no primitive sets are varied.
  - **(c)** None.

### 2.2 Smart Contract Design Meets State Machine Synthesis: Case Studies [syn-suvorov2019fsm]
- **URL:** https://arxiv.org/abs/1906.02906 (v1 only, 7 Jun 2019; no journal-ref listed).
- **Check:** Read-page (abstract).
- **Findings:**
  - Authors: Dmitrii Suvorov, Vladimir Ulyantsev.
  - Three case studies (crowdfunding, blinded auction, license contract) are specified in **LTL**.
  - FSMs are synthesized and then used to generate **Solidity**.
  - No UTXO target.
- **Relevance:** (a) low–medium, as an early precedent. (b, c) none.

### 2.3 Smart Contract Synthesis Modulo Hyperproperties — CSF 2023 [syn-coenen2023hyper]
- **URLs:** https://arxiv.org/abs/2208.07180 (v1 15 Aug 2022, v2 10 Jul 2023).
- **Metadata (Crossref):** Coenen, Finkbeiner, Hofmann, Tillman. *2023 IEEE 36th Computer Security Foundations
  Symposium (CSF)*, pp. 276–291, DOI 10.1109/csf57540.2023.00006.
- **Check:** Read-page (abstract).
- **Findings:**
  - It introduces HyperTSL synthesis for smart contracts, covering symmetry, determinism and information flow.
  - A preprocessing step reduces some hyperproperties to trace properties.
  - The target is the account model (implied by the examples: wallets, tokens, auctions, elections). Bitcoin is
    not mentioned in the abstract.
- **Relevance:** (a) low. (b, c) none.

### 2.4 SmartSpec: Smart Contract Synthesis via Multi-modal Specifications — ASE 2026 [syn-chen2026smartspec]
- **URL:** https://faculty.sist.shanghaitech.edu.cn/hxchen/papers/2026-ase-smart-contract-synthesis.pdf. DOI
  10.1145/3832783.3837430 (from the PDF).
- **Check:** Read-PDF (pp. 1–2 and a grep).
- **Metadata (from the PDF):** Tanglin Chen, Haoxian Chen, Huilin Xiang, Yuepeng Wang. ASE '26, October 12–16,
  2026, Munich.
- **Findings:**
  - Specifications combine first-order relational logic with temporal-logic safety ("We follow the standard linear
    temporal logic syntax in VerX").
  - It uses deductive + inductive synthesis with "maximally permissive synthesis".
  - Output: a "subset of Solidity".
  - Evaluation: "On 27 contracts ... 23 match references".
- **Relevance:**
  - (a) low–medium. Maximal permissiveness is a useful notion for vaults (allow every withdrawal that respects
    the limit), but the target is the account model.
  - (b, c) none.

---

## 3. Covenant models and Bitcoin contract languages

### 3.1 Bitcoin covenants unchained — ISoLA 2020 [sx-bartoletti2020unchained]
- **URL:** https://arxiv.org/abs/2006.03918 (v1 6 Jun 2020, v2 26 Jul 2020).
- **Check:** Read-page (abstract) this session. The full read and venue metadata are in
  `script-expressibility.md` §1.5.
- **Findings:**
  - Formal covenant model "implemented with minor modifications to Bitcoin".
  - The model is used to specify contracts and to "design high-level language primitives for Bitcoin contracts".
  - **No synthesis and no tool-supported verification** is mentioned in the abstract.
  - Related covenant-calculus works are already reviewed in `script-expressibility.md`: CSF 2021 tokens, ILLUM
    EuroS&P 2024 [sx-bartoletti2024illum], and Tang et al. OOPSLA 2026. No additional "covenant calculus"
    expressiveness paper was found this session.
- **Relevance:**
  - (b) medium. It is a formal operator vocabulary that a primitive-search could range over.
  - (a, c) low.

### 3.2 Sapio (Jeremy Rubin; sapio-lang/sapio) [syn-sapio-repo]
- **URLs:**
  - https://github.com/sapio-lang/sapio (README, `docs/MODERNIZATION.md`, `docs/learn-sapio/src/SUMMARY.md`, read
    via `gh api`; last push 2026-11-01);
  - `learn.sapio-lang.org` did not resolve (DNS ENOTFOUND).
- **Check:** Read-page.
- **Findings:**
  - "Sapio is a Rust framework for describing Bitcoin contracts as graphs of transactions. Contracts compile into
    spending conditions, transaction templates, and metadata; the tooling can bind those templates to UTXOs and
    produce PSBTs."
  - "Native CTV compilation is a **research target**. A generated address does not establish that the target chain
    enforces CTV. Signer emulation has separate trust and availability assumptions."
  - The README lists `ctv_emulators` ("Covenant emulation, WASM evaluation ...").
  - The scope statement in MODERNIZATION.md: "They do not deliver a new standalone language, formal correctness
    proofs, ...".
  - Its roadmap §5 proposes "a catalog that pairs each covenant construction with intent sets, verifier, prover,
    assumptions, composition limits, and executable positive/negative cases" and "Record the limits of multi-coin
    and recursive constructions". This is planned, not delivered.
  - It explicitly adopts Rubin's "A Calculus of Covenants" as its organising model.
- **Answer to the task question:**
  - **Sapio does no automated synthesis** and **no formal verification**. The programmer writes the transaction
    graph in Rust.
  - It does check structural, amount and fee validity at compile time (MODERNIZATION.md table: e.g. "reject
    underfunded children").
  - It records enforcement assumptions (CTV vs. signer emulation) per predicate. This is close in spirit to this
    project's guarantee categories.
- **Relevance:**
  - (a) low. It is a compile target and a vocabulary for transaction graphs.
  - (b) low–medium. Its per-predicate enforcement-assumption records resemble this project's guarantee categories.
  - (c) none.

### 3.3 Ivy for Bitcoin [syn-ivy-repo]
- **URLs:** https://github.com/ivy-lang/ivy-bitcoin (README via `gh api`; last push 2024-03-08);
  https://docs.ivylang.org/bitcoin/ (Read-page).
- **Integrity note:** **https://ivy-lang.org/bitcoin** (hyphenated domain) now serves an unrelated
  online-casino page. Do not cite it. The canonical domain in the README is `ivylang.org`.
- **Findings:**
  - "Ivy is a higher-level language ... can compile to ... Bitcoin Script, and can be used to create
    SegWit-compatible Bitcoin addresses. Ivy was developed at Chain."
  - "Ivy is prototype software and is intended for educational purposes only".
  - The docs page: the compiler is "relatively untested".
  - Single-script scope. No verification, no synthesis, no covenants. Multi-transaction protocols are not mentioned.
- **Relevance:** none for (a)–(c).

### 3.4 Balzac [syn-balzac-repo]
- **URLs:** https://github.com/balzac-lang/balzac (Read-page); https://docs.balzac-lang.xyz/ (Read-page).
- **Findings:**
  - "Balzac is a domain-specific language to write Bitcoin transactions", "based on the paper" *A formal model of
    Bitcoin transactions* (FC 2018).
  - The docs describe a "high-level language for writing transactions" and say it can be used for "verifying their
    correctness"; the mechanism is not described.
  - It is "intended for research purposes only".
  - It is the BitML compiler's back end (#2 §4). It does no synthesis.
- **Relevance:** low. It is the compilation layer, at the level of individual transactions.

### 3.5 Modeling Bitcoin contracts by timed automata [syn-andrychowicz2014timed]
- **URL:** https://arxiv.org/abs/1405.1861 (v1 8 May 2014, v2 27 Jun 2014).
- **Venue:** FORMATS 2014 (LNCS 8711, pp. 7–22, DOI 10.1007/978-3-319-10512-3_2). The venue data comes from the
  reference list of #2, **not** checked against Crossref.
- **Check:** Read-page (abstract).
- **Findings:** Hand-built UPPAAL timed-automata models of existing Bitcoin protocols. Verification found errors.
  No synthesis.
- **Relevance:**
  - (a) low–medium. Timed automata are a natural model for timelocks. Timed-game synthesis (e.g. UPPAAL-TIGA)
    applied to Bitcoin protocols was **not found** in any source.

---

## 4. Targeted web searches (WebSearch, standard mode, 2026-12-15)

| Query | Outcome |
|---|---|
| `protocol synthesis Bitcoin transactions temporal specification automatic` | Only account-model synthesis (2205.06039, 1906.02906, 2208.07180), the Bitcoin process-calculus SoK (Atzei et al. POST 2018), timed automata (1405.1861) and patents. **No Bitcoin protocol synthesizer.** |
| `covenant synthesis Bitcoin` | ColliderScript, Poelstra CAT/Schnorr, Optech topic page, Rusty Russell "covenant taxonomy" (2023-07-09, not opened), news pieces. **No "covenant synthesis" concept or tool.** |
| `synthesis UTXO smart contracts from specification` | ILLUM (compilation), Finkbeiner group papers, SmartSpec ASE 2026 (Solidity). **No UTXO synthesis.** |
| `Cardano Plutus validator synthesis from specification` | Modsefa (type-level spec → validators + tx builders; Read-page README); FMBC 2025 spec/validator equivalence in Agda (manual, not opened); IOG Lean 4 "Blaster" verification (not opened); Utrecht translation certification. **No validator synthesis from temporal specs.** |
| `expressiveness comparison covenant opcodes formal CTV CSFS CAT TXHASH` | Vendor comparison pages (spark.money; not used), MIT DCI vault comparison (already in `script-expressibility.md` §2.4), Delving 2026-06 "Is CSFS+CAT already a general covenant primitive?" (§5 below). **No automated or formal comparison.** |
| `minimal opcode set covenant Bitcoin` | Cointelegraph, ColliderScript, a gist by bigspider (not opened), Optech topic. The search summary mentions an Optech 2023 item on "minimal opcodes for output script introspection" (**Unverified**, not opened). **No formal minimal-set result.** |
| `rate limit vault Bitcoin formal verification` | Phoenix (Ethereum, verified vault; §5), Swambo thesis (already reviewed), patents. **No formally verified Bitcoin rate-limit vault.** |
| `"Verifying liquidity of recursive Bitcoin contracts" ...` | Found LMCS 2022 / arXiv 2011.14165 (§1.5). |
| `BitML extension covenants OR lightning OR "recursive" arXiv Bartoletti` | Renegotiation, LMCS, covenants unchained, tokens. No BitML+Lightning. |
| `BitML Lightning Network channels formal ...` | Only non-BitML LN verification (Why3, TLA+, Spin). |
| `BitML Agda formalization Melkonian OR "BitMLx" ...` | formal-bitml, Utrecht thesis, BitMLx. |
| `automatic synthesis Bitcoin contracts game strategy transactions timelocks "synthesis"` | Bellomarini et al. SPIRIT 2024 (ATL*), POST 2019 (strategy-synthesis snippet, **Unverified**), IST Austria arXiv 1801.03367 (game-based analysis of smart contracts, not Bitcoin; not opened), BitMLx. |

---

## 5. Other items found

- **Delving Bitcoin, "Is CSFS+CAT already a general covenant primitive? ..."** [syn-delving2026csfscat]
  - URL: https://delvingbitcoin.org/t/is-csfs-cat-already-a-general-covenant-primitive-three-on-chain-demonstrations-and-an-observation-for-discussion/2659.
    Read-page. Posted by forum user "AaronZhang", 2026-06-26.
  - Claim: CSFS+CAT "seems, in practice, to behave like a *general* covenant primitive". CTV, TXHASH, OP_VAULT,
    TEMPLATEHASH and PAIRCOMMIT appear "largely reachable".
  - Evidence: three hand-built demos on Inquisition signet. Others are "reasoned, not experiments". "This is
    **capability, not efficiency**." "It covers **signer-participating spends only**".
  - No formal proof, no tool. The fetched page showed no replies.
  - Label: *empirical observation* (demos) plus *informal claim*.
  - Relevance: (c) medium as a manual instance of exactly the comparison the project wants to automate. (a, b)
    low.
- **Phoenix: A Formally Verified Regenerating Vault** [syn-kirstein2021phoenix]
  - arXiv 2106.01240 (2 Jun 2021). Read-page (abstract).
  - Authors: Kirstein, Grossman, Mirkin, Wilcox, Eyal, Sagiv.
  - An Ethereum vault with delayed operations. Formal verification of the low-level code found a bug. The abstract
    does not state a withdrawal *rate limit*.
  - Relevance: (a) low; account model, verification not synthesis.
- **Modsefa** [syn-modsefa-repo]
  - https://github.com/Modsefa/modsefa. Read-page (README; created 2025-11-02, last push 2026-02-13).
  - "type-level DSL for Cardano that generates on-chain validators and off-chain transaction builders from a
    single, unified specification".
  - The guarantee is on/off-chain *consistency*, not temporal-property satisfaction.
  - Relevance: (a) low. It is the only UTXO-side "spec → validator + tx builder" generator found, but its spec is
    a state/action schema, not a temporal invariant.
- **Maddaloni, Marchesin, Zunino, "How To Save Fees in Bitcoin Smart Contracts: a Simple Optimistic Off-chain
  Protocol"** [syn-maddaloni2024fees]
  - arXiv 2403.09880 (v1 14 Mar 2024, v4 3 Jun 2025). Read-page (abstract).
  - A protocol design. The abstract mentions no automated synthesis or verification.
  - Relevance: low.

---

## 6. Synthesis of findings (labels per AGENTS.md rule 3)

1. **No tool was found that synthesizes multi-transaction Bitcoin/UTXO protocols from a temporal specification.**
   That covers scripts + transaction graph + timelocks, and equally the certification that none exists within
   bounds. *Empirical observation* (search-bounded: the queries listed in §4, plus the sources read).
   - The BitML line compiles and verifies (LTL, liquidity, ATL*) contracts that a human wrote.
   - Sapio, Ivy and Balzac are authoring and compilation tools.
   - Reactive synthesis of contract state machines (SCSynt; Suvorov–Ulyantsev; HyperTSL; SmartSpec) targets
     **Solidity / the account model**. It treats amounts as uninterpreted or relational data, not as bounded
     integer sums over block windows.
2. **No work was found that automatically compares the expressiveness of Bitcoin opcode proposals, or searches for
   minimal primitive sets.** *Empirical observation*.
   - Existing comparisons are manual: BitML toolchain §5 and LMCS 2022 §8 (informal "extension ⇒ contract class"
     lists), MIT DCI, covenants.info, Delving 2026-06 CSFS+CAT demos.
   - This agrees with and extends the verdict of `script-expressibility.md` §3.1.
3. **Transferable technical facts:**
   - Pure-Bitcoin compilation in BitML presigns a finite transaction set at stipulation. Unbounded iteration
     requires unanimous renegotiation (*informal claim*, BitML toolchain §5; LMCS §1.4).
   - With unbounded integers and recursion, BitML is Turing-complete, so verification cannot be both sound and
     complete. The authors give a proof sketch (counter-machine simulation; LMCS §9). The project's *bounded*
     setting is what makes a complete search possible.
   - pastTSL realizability is undecidable (*formal proof*, Theorem 1 in SCSynt, not re-checked). Its past-time LTL
     approximation is decidable and sound but incomplete.
   - A sliding-window rate limit is a past-time safety property, the fragment SCSynt restricts to. Their numeric
     data is uninterpreted, so a bounded-integer encoding (e.g. bounded model checking or SMT over windows) would
     be the project's own contribution.
4. **Unverified / not read:**
   - BitML CCS 2018 text (ePrint 403).
   - POST 2019 full text, including the "synthesize a liquid strategy" claim.
   - The SPIRIT 2024 body beyond the abstract and §1.
   - The Melkonian thesis.
   - The Optech "minimal opcodes for output script introspection" 2023 item.
   - Rusty Russell's "covenant taxonomy" post.
   - IST Austria arXiv 1801.03367.
   - The FMBC 2025 Cardano spec/validator paper.
   - The ATVA 2023 LNCS volume number.
