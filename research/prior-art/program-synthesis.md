# Prior art: program synthesis and verification for Bitcoin spending conditions

Researcher H. Access date for every URL: **2026-12-15**.
Scope: techniques for synthesizing a Script (or Script-like) implementation from a formal spending policy, for proving that a found implementation is correct, and for telling "no construction within bounds" apart from "no construction at all".
BibTeX keys in `[brackets]` refer to `bib-h.bib` (prefix `syn-`).

## How each source was checked

Every entry carries one of these labels. Nothing below goes beyond the label.

- **Read-PDF:** I downloaded the primary PDF and read the quoted passages myself.
- **Read-page:** I fetched the primary web page, abstract page or README and read it, through a summarizing fetch tool. The full paper was not read.
- **Metadata-only:** authors, venue and year come from search results that point at publisher, DBLP-style or author pages. I did not read the paper. Technical claims taken from those snippets are marked **Unverified**.

## Guarantee vocabulary used here

This follows AGENTS.md rule 3.

- **Sound synthesis:** every returned program meets the spec, under the stated semantics.
- **Complete within bound *n*:** if any program of size or cost ≤ *n* exists in the grammar, one is returned. A "not found" result is then an exhaustive bounded negative result: *bounded verification*.
- **Unrealizability proof:** a proof that **no** program in the whole grammar, of any size, meets the spec. This is a *formal proof* or a tool-produced certificate. A bounded "not found" result is **not** one. Hu et al. prove that the gap is real: there are unrealizable problems that no finite example set can show to be unrealizable (Lemma 2 below).
- **Optimal:** minimal under a stated cost model, among programs in the stated search space.

---

## Summary table

| # | Work | Year, venue | Technique | Guarantee | Check level |
|---|---|---|---|---|---|
| 1 | SyGuS (Alur et al.) | 2013, FMCAD | Spec + grammar, solved by CEGIS instantiations | Framework. Depends on the solver | Metadata-only |
| 2 | Sketch (Solar-Lezama et al.) | 2006, ASPLOS; thesis 2008 | Holes in a partial program, SAT-based combinatorial search (CEGIS in later presentations) | Complete for finite programs (per the abstract snippet) | Metadata-only |
| 3 | Brahma (Gulwani et al.) | 2011, PLDI | Component-based ∃∀ SMT encoding, CEGIS | Sound. Each component used at most once | Metadata-only |
| 4 | TRANSIT (Udupa et al.) | 2013, PLDI | Enumerate by increasing size, prune by indistinguishability on concrete examples, SMT check against symbolic examples | Sound after the SMT check. Finds an expression consistent with the examples | Read-PDF |
| 5 | Escher (Albarghouthi et al.) | 2013, CAV | Bottom-up enumeration from I/O examples, goal graph for conditionals | Consistent with the examples only | Metadata-only |
| 6 | Massalin superoptimizer | 1987, ASPLOS II | Exhaustive enumeration of the shortest program, probabilistic test filter | Final equivalence check was **manual** (per secondary source) | Metadata-only, plus secondary |
| 7 | STOKE (Schkufza et al.) | 2013, ASPLOS | MCMC stochastic search | Gives up completeness by design | Metadata-only |
| 8 | Souper (Sasnauskas et al.) | arXiv 2017/2018 | Synthesis plus SMT equivalence checking for LLVM IR | Sound modulo the verifier | Metadata-only |
| 9 | BMC (Biere et al.) | 1999, TACAS | Unroll *k* steps, SAT | Bounded: finds counterexamples of length ≤ *k* | Metadata-only |
| 10 | Symbolic execution (King) | 1976, CACM | Symbolic inputs, path conditions | Exhaustive only when the paths are finite and covered | Metadata-only |
| 11 | Nope (Hu et al.) | 2019, CAV | Grammar becomes a nondeterministic program; unrealizability on example set E becomes unreachability; CEGIS over E | **Sound, incomplete** unrealizability proofs | Read-PDF |
| 12 | Nay (Hu et al.) | 2020, PLDI | Equations that overapproximate the outputs of all grammar terms on E | Sound. Exact (decidable) for LIA/CLIA over finite E | Read-page |
| 13 | Unrealizability Logic (Kim et al.) | 2023, POPL | Hoare-style proof system for unrealizability | Checkable proofs | Metadata-only |
| 14 | Miniscript compiler (Wuille, Poelstra, Kanjalkar; rust-miniscript) | 2019 onward; BIP 379 | Policy to Miniscript, cost-directed search with heuristics | Output is valid when produced. **No optimality, no completeness** (rust-miniscript docs) | Read-page |
| 15 | scriptmin (`codenlighten`) | undated | Byte-level Script minimizer, exhaustive table plus A* | Symbolic equivalence on modelled regions. **BSV rules, not BTC** | Read-page (README) |
| 16 | BitGuard / ePrint 2024/1768 | 2024, ePrint | CEGIS *lifting* of Bitcoin Script snippets to a DSL, then SMT verification | Verification, not generation | Read-page (blog). ePrint returned 403 |
| 17 | Klomp & Bracciali | 2018, DPM/CBT (LNCS 11025) | Symbolic execution of open Script, constraint stores | Fragment of Script only | Read-PDF |
| 18 | Simplicity (O'Connor) | 2017, PLAS | Typed combinators, Coq denotational semantics, static resource bounds | Formal semantics. Not a synthesizer | Read-page (abstract) |
| 19 | BitML (Bartoletti & Zunino) | 2018, CCS | DSL compiled to Bitcoin transactions | Compiler proven computationally sound (per abstract snippet) | Metadata-only (ePrint returned 403) |
| 20 | ebso (Nagele & Schett) | 2019, LOPSTR preproc. | SMT superoptimization of EVM basic blocks: basic mode and unbounded mode | Basic mode is optimal when it finishes; unbounded mode may stop non-optimal | Read-page (ar5iv HTML) |
| 21 | SYRUP (Albert et al.) | 2020, CAV | Max-SMT synthesis of EVM stack code from a stack spec | Optimal per encoding (**Unverified**) | Metadata-only |
| 22 | GASOL (Albert et al.) | 2020, TACAS | Gas analysis plus storage-access rewrite | Not a superoptimizer | Read-page (ar5iv) |
| 23 | SuperStack (Albert et al.) | 2024, PLDI (PACMPL 8) | Greedy, constraint-based and SAT search over stack bytecode | Bound refinement on optimal length (**Unverified** detail) | Metadata-only |
| 24 | Mi-Cho-Coq (Bernardo et al.) | FM 2019 workshops, LNCS 2020 | Coq interpreter plus weakest-precondition calculus for Michelson | Formal proof per contract | Metadata-only, plus OpenAlex |
| 25 | VeriSolid (Mavridou et al.) | 2019, FC | Verified transition systems, then generated Solidity | Correct-by-design generation | Metadata-only |
| 26 | SmartPulse (Stephens et al.) | 2021, IEEE S&P | Temporal (safety and liveness) property checking | Verification and attack generation | Metadata-only |

**Searched for and not found (2026-12-15):** a peer-reviewed "Bitcoin Script superoptimizer", a paper titled "A Verified Optimizer for Bitcoin Script", any tool named "Ebsilon", and a Script superoptimizer by Rusty Russell. These have no evidence. Do not cite them. The only Script-level superoptimizer I found is scriptmin (#15), which targets BSV.

---

## 1. Foundations

### 1.1 SyGuS: syntax-guided synthesis [syn-alur2013sygus]
- **Authors:** Alur, Bodík, Juniwal, Martin, Raghothaman, Seshia, Singh, Solar-Lezama, Torlak, Udupa.
- **Venue:** FMCAD 2013, pp. 1–17. DOI 10.1109/FMCAD.2013.6679385.
- **URLs:** https://www.cis.upenn.edu/~alur/SyGuS13.pdf ; https://dspace.mit.edu/handle/1721.1/90876
- **Technique:** A problem is (background theory, logical spec, grammar of candidates). The paper gives three CEGIS-style solver instantiations: enumerative, symbolic and stochastic. The three-solver detail is **Unverified**: the snippet says "three instantiations".
- **Guarantee:** SyGuS is a problem format, not an algorithm. The guarantees come from the solver used.
- **Relevance:** A spending policy plus an abstract opcode grammar fits the SyGuS shape. The grammar restriction is what keeps the search finite.
- **Check level:** Metadata-only.

### 1.2 Sketch and CEGIS [syn-solarlezama2006sketch], [syn-solarlezama2008thesis]
- **Authors and venue:** Solar-Lezama, Tancau, Bodík, Seshia, Saraswat, "Combinatorial sketching for finite programs", ASPLOS 2006, pp. 404–415, DOI 10.1145/1168857.1168907. Thesis: Solar-Lezama, "Program Synthesis by Sketching", UC Berkeley, Tech. Rep. UCB/EECS-2008-177, 2008.
- **URLs:** https://people.eecs.berkeley.edu/~sseshia/pubs/b2hd-solar-asplos06.html ; https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-177.html
- **Technique:** The user writes a partial program with holes. The holes are filled by SAT-based combinatorial search. CEGIS alternates between an inductive synthesizer working on a finite input set and a verifier that returns counterexamples.
- **Guarantee:** The 2006 abstract, as quoted in search results, says the synthesizer "is complete for the class of finite programs". Whether the 2006 paper itself uses the term "CEGIS" is **Unverified**. The term is documented in Solar-Lezama's 2013 STTT article "Program sketching".
- **Relevance:** A natural template: "fill the holes of a Tapscript leaf skeleton". CEGIS is the standard loop for any ∃program ∀witness problem.

### 1.3 Component-based synthesis of loop-free programs (Brahma) [syn-gulwani2011loopfree]
- **Authors and venue:** Gulwani, Jha, Tiwari, Venkatesan, PLDI 2011, pp. 62–73, DOI 10.1145/1993498.1993506.
- **URL:** https://www.csl.sri.com/~tiwari/papers/pldi2011-bitvector.pdf
- **Technique:** Library components are given as I/O relations. Synthesis is encoded as an ∃∀ SMT formula, quadratic in the number of components, and solved by counterexample-guided iteration.
- **Guarantee:** Sound with respect to the component specs. Each component is used at most once, so the library must over-approximate the multiset of components needed.
- **Relevance:** Loop-free Script is exactly this setting: straight-line code with IF trees. Souper builds on this algorithm.
- **Check level:** Metadata-only.

### 1.4 Enumeration with observational equivalence: TRANSIT and Escher [syn-udupa2013transit], [syn-albarghouthi2013escher]
- **TRANSIT:** Udupa, Raghavan, Deshmukh, Mador-Haim, Martin, Alur, PLDI 2013, pp. 287–296. URL https://www.cis.upenn.edu/~alur/Pldi13.pdf. **Read-PDF.**
  - The paper says its implementation "enumerates expressions of increasing sizes, where the space of expressions is pruned significantly by considering two expressions equivalent if they evaluate to the same values for the given concrete examples". The candidate is then checked against symbolic (concolic) examples with an SMT solver, and failures become new concrete examples.
  - It defines expressions *e*, *e′* as *indistinguishable* w.r.t. ConcreteExs iff Sig(e, ConcreteExs) = Sig(e′, ConcreteExs).
  - **Guarantee:** The result is sound after the SMT check. Pruning is relative to the **current** example set, so equivalence classes can merge programs that differ on unseen inputs. CEGIS repairs this for *finding* a solution. It does **not** make a "not found" result exhaustive unless the example set covers the whole input domain.
- **Escher:** Albarghouthi, Gulwani, Kincaid, "Recursive Program Synthesis", CAV 2013, LNCS 8044, pp. 934–950. URL https://www.cs.princeton.edu/~zkincaid/pub/cav13a.pdf. Forward bottom-up search over a domain component set from I/O examples, with a goal graph for conditional inference. The use of observational-equivalence pruning in Escher is **Unverified**: metadata-only.
- **Relevance:** Observational-equivalence pruning is the main scaling trick for enumerative search over abstract opcodes. For **negative** results it is only safe when the example set covers the abstract input domain completely, or when equivalence is decided semantically. See the design in §4.

### 1.5 Superoptimization: Massalin, STOKE, Souper [syn-massalin1987superopt], [syn-schkufza2013stoke], [syn-sasnauskas2017souper]
- **Massalin 1987:** "Superoptimizer: a look at the smallest program", ASPLOS II, pp. 122–126. URL https://courses.cs.washington.edu/courses/cse501/15sp/papers/massalin.pdf (not read).
  - Exhaustive search for the shortest equivalent instruction sequence, with a fast probabilistic test filter.
  - A secondary source (Cornell CS6120 blog, https://www.cs.cornell.edu/courses/cs6120/2022sp/blog/superoptimizer) states that "it is the responsibility of the operator of the Superoptimizer to manually ensure that the proposed program is equivalent". The primary text was not read, so this is **Unverified**.
  - The figure of 12-instruction programs taking hours comes from search snippets only.
- **STOKE:** Schkufza, Sharma, Aiken, "Stochastic superoptimization", ASPLOS 2013, pp. 305–316. arXiv 1211.0557. URL https://arxiv.org/abs/1211.0557. MCMC search over loop-free x86-64 with a combined correctness and performance cost. The authors explicitly give up completeness. Its validator details are **Unverified**.
- **Souper:** Sasnauskas, Chen, Collingbourne, Ketema, Lup, Taneja, Regehr, arXiv 1711.04422 (v2 April 2018). URL https://arxiv.org/abs/1711.04422. Search plus cost function plus SMT equivalence verifier on LLVM IR. It extends Gulwani et al.'s synthesis. Author order differs between sources, so the order used here is **Unverified**.
- **Relevance:** Massalin-style exhaustive enumeration is the only one of these three whose search is complete, and so the only one whose negative result is meaningful. STOKE gives no exhaustive negatives.

### 1.6 Bounded model checking [syn-biere1999bmc]
- **Authors and venue:** Biere, Cimatti, Clarke, Zhu, "Symbolic Model Checking without BDDs", TACAS 1999, LNCS 1579, pp. 193–207, DOI 10.1007/3-540-49059-0_14. Metadata-only.
- **Technique:** Unroll the transition relation *k* steps and solve with SAT.
- **Guarantee:** Finds every counterexample of length ≤ *k*. Proves nothing about lengths above *k* without a completeness threshold or induction.
- **Relevance:** The repo's Z3 "bounded" checks (H11) are in this category. A synthesis search capped at size *n* is the program-space analogue: exhaustive below *n*, silent above it.

### 1.7 Symbolic execution [syn-king1976symbolic]
- **Authors and venue:** J. C. King, "Symbolic execution and program testing", CACM 19(7):385–394, 1976. Metadata-only.
- **Relevance:** Script is loop-free, so symbolic execution over every IF path is exhaustive for a single script. That is exactly what Klomp & Bracciali do (§2.4). It is the right verifier inside a CEGIS loop.

### 1.8 Unrealizability: Nope, Nay, Unrealizability Logic [syn-hu2019nope], [syn-hu2020nay], [syn-kim2023unrealizability]
- **Hu, Breck, Cyphert, D'Antoni, Reps, "Proving Unrealizability for Syntax-Guided Synthesis", CAV 2019.** Springer DOI 10.1007/978-3-030-25540-4_18. arXiv 1905.05800. **Read-PDF.**
  - The SyGuS problem restricted to a finite example set *E* is encoded as a nondeterministic recursive program P[G, E]. If an assertion in it always holds, the problem is unrealizable.
  - The tool, nope, uses ESolver and SeaHorn.
  - **Lemma 1 (soundness):** "If sy_E is unrealizable then sy is unrealizable."
  - **Lemma 2 (incompleteness):** "There exists an unrealizable SyGuS problem sy such that for every finite set of examples E the problem sy_E is realizable."
  - The paper says: "Modulo bugs in its constituent components, nope is sound for both realizability and unrealizability, but … is not complete for unrealizability."
  - The method can also prove optimality under a syntactic cost (abstract).
  - Benchmark counts differ between versions: 59/132 in the CAV listing and 59/134 in arXiv v3.
- **Hu, Cyphert, D'Antoni, Reps, "Exact and Approximate Methods for Proving Unrealizability of Syntax-Guided Synthesis Problems", PLDI 2020.** arXiv 2004.00878. **Read-page.**
  - Builds equations that overapproximate the outputs of every grammar term on *E*.
  - The algorithm is exact for LIA and CLIA over finitely many examples, which makes those fragments decidable over finite *E*.
  - The tool, Nay, proves 70/132.
- **Kim, D'Antoni, Reps, "Unrealizability Logic", POPL 2023** (PACMPL 7, POPL, Art. 23). arXiv 2211.07117. Metadata-only.
  - A Hoare-style proof system whose unrealizability proofs can be checked.
  - Automated in follow-up work, arXiv 2401.13244 (Nagy, Kim, Reps, D'Antoni). Metadata-only.
- **Relevance (central):** This is the precise line between "no construction ≤ *n*" (bounded) and "unrealizable" (formal). An unrealizability proof needs an argument over **all** programs, such as an overapproximation or an invariant preserved by every grammar production. Running out of enumeration budget is not that argument.

---

## 2. Bitcoin and blockchain specific

### 2.1 Miniscript and its policy compiler [syn-miniscript-site], [syn-rustminiscript-compiler], [syn-bip379]
- **Authors:** The site credits Pieter Wuille, Andrew Poelstra and Sanket Kanjalkar (Blockstream Research). BIP 379 lists those three plus Antoine Poinsot and Ava Chow (search snippet). The BIP 379 status differs between sources: a search snippet says Draft, while `bitcoin-script.md` records "Deployed" from the BIP README. I did not re-check it here, so it is **Unverified** in this file.
- **URLs:** https://bitcoin.sipa.be/miniscript/ (Read-page) ; https://docs.rs/crate/miniscript/latest/source/doc/compiler.md (Read-page) ; https://github.com/bitcoin/bips/blob/master/bip-0379.md (not fetched)
- **What the site states:**
  - Miniscript is a structured subset of Script with types B/V/K/W and modifiers z/o/n/d/u, plus non-malleability properties s/f/e.
  - Its stated goals include "Given a combination of spending conditions, finding the most economical script to implement it."
  - The demo P2WSH compiler accepts `or()` branch weights `N@` and "assume[s] a Segwit-specific cost model".
  - Claimed properties of Miniscript (not of the compiler):
    - *consensus and standardness complete*, given resource limits and no timelock mixing;
    - *consensus sound*;
    - designed for non-malleable signing.
  - Resource limits listed: 10,000-byte scripts, 520-byte P2SH, 201 non-push opcodes, 3,600-byte P2WSH standardness, 100 witness elements standardness, 1,000 stack elements.
- **What the rust-miniscript compiler documentation states:**
  - "The compiler algorithm is essentially a brute force based algorithm with some heuristics to reduce the search space."
  - It minimizes scriptPubKey cost plus **expected** witness cost, using satisfaction and dissatisfaction probabilities.
  - "The compiler does not guarantee that the Miniscript it produces is the most efficient Miniscript."
  - It "does not guarantee that it will be able to produce a Miniscript even if there exists some Miniscript".
  - It does not optimize 1-of-n ORs or split thresh.
  - "The compiler outputs are not stable."
- **Guarantee type:** Any output is valid, and spendable under standardness. There is **no** optimality and **no** completeness. A compiler failure is therefore not evidence that no script exists.
- **Relevance:** The closest deployed policy-to-script synthesizer. It is the obvious baseline to differentially test any bounded synthesizer against, on the fragment both cover. It stops at keys, hashes and timelocks: it has no covenant or amount primitives (see `bitcoin-script.md` §7).

### 2.2 Script superoptimization [syn-scriptmin]
- **scriptmin** (GitHub `codenlighten/scriptmin`, MIT, undated, single maintainer, 0 stars on the access date). Read-page (README).
  - Byte-size minimizer: an exhaustive table of stack-op sequences ≤ 5 bytes (6 at high effort) plus A* for windows with constants or the alt stack.
  - Equivalence check: a symbolic proof on modelled regions plus 100 randomized interpreter runs.
  - **It targets BSV rules ("current BSV consensus (post-Genesis, post-Chronicle)"), not BTC.**
  - Not peer-reviewed, and no independent review found. Its "proven-equivalent" claim covers modelled regions only, and barriers are excluded.
- **Relevance:** A proof of concept that the Massalin approach works for short Script stack windows. It is not evidence for BTC Tapscript.
- Nothing else found: see the "not found" list above.

### 2.3 BitGuard / ePrint 2024/1768: CEGIS lifting of Bitcoin Script [syn-bitguard2024]
- The ePrint page and PDF returned **HTTP 403** on the access date. Title and authors are **Unverified**.
- **What the sources say:**
  - Search snippets of the ePrint and the IACR news item (30 Oct 2024): the "first formal verification tool for BitVM implementations". It uses CEGIS to lift low-level Bitcoin Script into a higher-level DSL. 98 benchmarks from BitVM's SNARK verifier, 94 % verified "within seconds".
  - A blog post (https://paragraph.com/@ithmz.eth/introducing-bitguard-a-formal-verification-tool-for-bitvm-implementations, dated 2024-11-22, Read-page) names the tool **BitGuard**. It describes a register-based DSL and Houdini-style loop-invariant inference with SMT checking. The post reports 78 benchmarks and 83 %, which conflicts with the ePrint snippet, and a previously unknown bug: an incorrect positivity check.
- **Guarantee:** Verification of given scripts against user specs. It does not generate scripts from policy.
- **Relevance:** The only Bitcoin-Script work found that uses program synthesis (CEGIS) in its pipeline.

**Cycle-4 update (2026-12-15, `cycle4-notes-L1.md`, Read-PDF via opencryptology mirror).** The
uncertainty above is resolved:
- **Titles.** The 2024 versions are titled *Push-Button Verification for BitVM Implementations*
  [syn-liu2024pushbutton]. The current version (dated 2025-07-22) is *Programmable Bitcoin
  Verification via Synthesis-Aided Lifting* [syn-liu2025programmable].
- **Authors.** 12 in the current version, 11 in the 2024 versions.
- **Status.** Preprint, no venue.
- **Figures, by version:**

  | Version | Benchmarks | Result | Mean time |
  |---|---|---|---|
  | 2024 | 98 | 92 solved (94 %) | 1.36 s |
  | current | 104 | 91 solved (88 %): 86 proven safe, 5 proven unsafe | 23.57 s |
  | blog [syn-ithmz2024bitguardblog] | 78 | 83 % | 12.55 s |

  The blog's figures match no version that was read. ePrint lists 4 revisions; 3 were read.
- **Direction.** It lifts existing Script into a DSL, using CEGIS to keep each lifted fragment
  equivalent, then verifies with SMT. It does **not** generate Script from a policy.
- **Guarantee.** Soundness is conditional on the equivalence checker, with a proof sketch only.
- **Modelling.** No CHECKSIG / CLTV / CSV modelling was found.

### 2.4 Klomp & Bracciali, symbolic verification of Script [syn-klomp2018symbolic]
- **Venue:** DPM 2018 / CBT 2018, LNCS 11025, pp. 38–56, DOI 10.1007/978-3-030-00305-0_3.
- **URL:** https://storre.stir.ac.uk/bitstream/1893/27845/1/symbolic-verification-bitcoins.pdf (**Read-PDF**, accepted version).
- **Technique:**
  - Symbolic execution of *open* output scripts, meaning arbitrary inputs. A symbolic stack is "infinite (in both directions)": missing items become fresh variables, so a witness is never fixed in advance.
  - Each successful path yields a constraint store.
  - Contributions: "a formalisation of (a fragment of) the language" and the SCRIPT ANALYSER tool.
- **Guarantee:** Exhaustive path enumeration for the formalised fragment. Signature checks are abstracted to symbolic predicates.
- **Relevance:** This is the verifier the synthesis engine needs. It answers "for which witnesses does this script succeed?" universally over witnesses, not by sampling.

### 2.5 Simplicity [syn-oconnor2017simplicity]
- **Author and venue:** R. O'Connor, PLAS 2017. arXiv 1711.03028. **Read-page** (abstract).
- **What it is:**
  - A typed, combinator-based language with no loops or recursion.
  - Its denotational semantics are defined in Coq. The Bit Machine operational semantics gives static upper bounds on resources.
  - A search snippet says the denotational and operational semantics are proven equivalent in Coq. That claim is **Unverified** in the primary text.
- **Guarantee:** Formal semantics and resource analysis. It is not a synthesizer.
- **Relevance:** Shows the value of a formally specified target language. If the synthesizer's abstract ISA had a Coq or Lean semantics, positive results could be lifted to *formal proof*.

### 2.6 BitML [syn-bartoletti2018bitml]
- **Authors and venue:** Bartoletti & Zunino, ACM CCS 2018. ePrint 2018/122 returned 403. Metadata-only.
- **Technique:** A process-calculus DSL compiled to standard Bitcoin transactions.
- **Guarantee:** Per the abstract snippet, the compiler is proven correct in the sense that computational attacks on compiled contracts are observable in the symbolic model (computational soundness).
- **Relevance:** A *verified compiler* rather than a search-based synthesizer. Its correctness is proved once for all contracts, not per output. Its target is presigned transaction graphs, so its trust category is `[SETUP]` plus `[SCRIPT]`.

### 2.7 EVM superoptimizers: ebso, SYRUP, GASOL, SuperStack
- **ebso** [syn-nagele2019ebso]: Nagele & Schett, "Blockchain Superoptimizer", LOPSTR 2019 preproceedings pp. 166–180. arXiv 2005.05912. **Read-page** (ar5iv HTML).
  - Works on EVM basic blocks. Instruction semantics are encoded in SMT.
  - *Basic* mode enumerates by increasing cost and returns only when finished.
  - *Unbounded* mode "can stop with a correct, but possibly non-optimal solution".
  - Word size is reduced to *k* bits for tractability, then **translation validation** at 256 bits. The paper's example: a 2-bit optimization that is invalid at 256 bits gets rejected.
  - Memory is unsupported, and some control flow is not encoded.
  - **Lesson:** small-width search followed by full-width validation is a sound pattern. A result found at small width needs full-width validation before it counts as positive.
- **SYRUP** [syn-albert2020syrup]: Albert, Gordillo, Rubio, Schett, "Synthesis of Super-Optimized Smart Contracts Using Max-SMT", CAV 2020, DOI 10.1007/978-3-030-53288-8_10. Metadata-only.
  - Treats optimization as synthesis from an input-to-output stack spec, with gas as soft constraints.
  - Optimality relative to its encoding is **Unverified**.
  - TOSEM 2022 extension "Super-optimization of Smart Contracts" (metadata-only).
- **GASOL** [syn-albert2020gasol]: Albert, Correas, Gordillo, Román-Díez, Rubio, TACAS 2020, LNCS 12079, pp. 118–125. arXiv 1912.11929. **Read-page.**
  - Resource analysis plus a storage-caching source rewrite.
  - Explicitly **not** a superoptimizer, and it makes no optimality claim.
  - Note: the TACAS 2022 paper "A Max-SMT Superoptimizer for EVM handling Memory and Storage" (Albert, Gordillo, Hernández-Cerezo, Rubio, DOI 10.1007/978-3-030-99524-9_11) is a different work. Calling it "GASOL v2" is a search-summary label and **Unverified**.
- **SuperStack** [syn-albert2024superstack]: Albert, Garcia de la Banda, Hernández-Cerezo, Ignatiev, Rubio, Stuckey. PACMPL 8 (PLDI 2024), Art. 205, pp. 1437–1462. Metadata-only.
  - Greedy bound refinement on optimal length plus constraint and SAT search for stack bytecode (Wasm, EVM).
  - The author list differs between sources.
- **Relevance:** EVM, like Script, is a stack machine. These works show that exact optimization of stack code is feasible for basic blocks. In ebso's basic mode, a negative result ("no cheaper block") is an exhaustive bounded result relative to the encoded semantics.

### 2.8 Michelson / Tezos: Mi-Cho-Coq [syn-bernardo2019michocoq]
- **Authors and venue:** Bernardo, Cauderlier, Hu, Pesin, Tesson. FM 2019 International Workshops (Porto), Revised Selected Papers Part I, LNCS 2020, pp. 368–379, DOI 10.1007/978-3-030-54994-7_28 (OpenAlex). arXiv 1909.08671. The repo tag points to FMBC 2019.
- **Technique:** A Coq interpreter for Michelson plus a weakest-precondition calculus. Case study: a multisig contract.
- **Guarantee:** Formal proof of functional correctness, per contract.
- **Relevance:** A model for the *formal-proof* tier: a mechanized semantics of a stack language with per-program proofs.

### 2.9 Smart-contract generation and verification from specs
- **VeriSolid** [syn-mavridou2019verisolid]: Mavridou, Laszka, Stachtiari, Dubey, FC 2019. arXiv 1901.01292. Metadata-only. Contracts are specified as transition systems, verified, then Solidity is generated. Correct-by-design *generation*, but not search-based.
- **SmartPulse** [syn-stephens2021smartpulse]: Stephens, Ferles, Mariano, Lahiri, Dillig, IEEE S&P 2021, pp. 555–571. Metadata-only. Checks temporal safety and liveness properties and generates attacks. Verification only.
- **Reactive / TSL synthesis of contract control flow:** arXiv 2205.06039 and 1906.02906, and Coenen et al. arXiv 2208.07180 on hyperproperties. Found via search only and not read: **Unverified**. These target account-model contracts, not Script.
- **Relevance:** Spec-to-code generation exists for account-model contracts. I found no published synthesizer from formal policy to **Bitcoin Script** beyond the Miniscript compiler.

### 2.10 B'SST, Bitcoin-like Script Symbolic Tracer [syn-petukhov2023bsst] (cycle 4)
Read-page plus source code, `cycle4-notes-L1.md`.
- **Basics.** Dmitry Petukhov; AGPL-3.0-or-later; Python ≥ 3.10; optional Z3. v0.1.4, last
  commit 2024-09-09 (`150e603`).
- **Modelling.**
  - Tapscript is the default mode.
  - CHECKSIG is an uninterpreted function; sighash is not modelled.
  - There is no CTV. CAT and CSFS have Elements semantics only.
- **CSV.** Two deviations from Bitcoin Core were found by code reading:
  1. Version ≥ 2 is required even when the operand's disable bit is set.
  2. The input's own nSequence disable bit is not checked.
- **Use here.** EXP-032 records B'SST's constraint output for the lowered leaves, without Z3.
  With Z3 it did not finish within 300 s per leaf on this machine. It is a recorded cross-check,
  not an oracle.

### 2.11 SCSynt: reactive synthesis of smart-contract control flows [syn-finkbeiner2023reactive] (cycle 4)
Read-PDF of arXiv 2205.06039 v5, `cycle4-notes-L2.md`.
- **Bibliography.** Finkbeiner, Hofmann, Kohn, Passing, ATVA 2023.
- **What it does.** Synthesizes a Solidity state machine from past-time TSL safety specs.
- **Limits.**
  - Realizability is undecidable (its Theorem 1), so it uses an LTL approximation.
  - Amounts are uninterpreted, so "funds do not increase" cannot be stated.
  - Account model, not UTXO.
- **Relevance.** It is the closest synthesis-side precedent for *temporal* contract specs.
  Sliding-window limits are past-time safety properties of exactly this kind, but SCSynt cannot
  count satoshis.
- **Related work.** arXiv 1906.02906 is a different paper: Suvorov & Ulyantsev 2019, LTL to an FSM
  to Solidity [syn-suvorov2019fsm].

### 2.12 BitML toolchain and extensions (cycle 4 update to §2.6)
`cycle4-notes-L2.md`.
- **Toolchain paper** (ESEC/FSE 2019, Read-PDF of arXiv 1905.07639). It compiles and verifies,
  it does not synthesize:
  - LTL and liquidity checks via Maude over a finite abstraction;
  - all transactions presigned, no covenants;
  - unbounded iteration is not expressible.
- **Recursive BitML** (LMCS 2022, Read-PDF) [syn-bartoletti2022recursive]. Recursion needs
  every participant to agree to renegotiate. Its liquidity check is sound but incomplete.
- **Liquidity, POST 2019** [syn-bartoletti2019liquidity]. A claim that it "synthesizes a liquid
  strategy" is **Unverified** (search snippet only). This bears directly on any trace-synthesis
  novelty claim.
- **The CCS 2018 paper** is still unread (403).

---

## 3. "No construction within bounds" vs "unrealizability proof"

| Outcome | What was established | Label (AGENTS.md) | What it does NOT establish |
|---|---|---|---|
| Program found, checked by sampled tests | Accepts the tested witnesses | *empirical observation* | Correctness on all witnesses |
| Program found, checked by exhaustive symbolic execution over the abstract ISA | Correct for **all** witnesses and contexts, under the abstract semantics | *bounded verification* (exact w.r.t. the abstraction) | Correct on real Script: that needs an abstraction-soundness argument plus differential testing against an interpreter |
| Same, plus a mechanized semantics proof | As above, machine-checked | *formal proof* | Faithfulness of the semantics to Bitcoin Core |
| Complete enumeration up to size/cost *n* finds nothing | No program of size ≤ *n* in grammar G exists, under the abstraction | *bounded verification* | Anything about size > *n*, or about other grammars or opcodes |
| Incomplete search (heuristic, MCMC, timeout, Miniscript compiler failure, OE pruning on partial examples) finds nothing | Nothing | none: report as "search inconclusive" | Nonexistence, even within bounds |
| Unrealizability certificate (Nope/Nay-style overapproximation, or an invariant preserved by every production) | No program in the **whole** grammar G exists | *formal proof* (if hand- or machine-proved); certificate is tool-sound modulo bugs | Anything about a richer grammar (e.g. after adding an opcode) |

Two facts from the primary sources make this table sharp:
- Hu et al. Lemma 2: example-based CEGIS cannot prove every unrealizable instance. Some unrealizability needs reasoning over infinitely many inputs or the full grammar.
- The repo's existing H1 argument is already an unrealizability proof of the invariant kind: no deployed opcode reads output amounts or scripts, so every program in the grammar is blind to them (`cycle1-script-and-covenants.md`, N1). A bounded search would add nothing to it. A bounded search is useful for policies where no such invariant is obvious.

---

## 4. Recommended design: a small bounded synthesis engine for spending policies

The goal is to produce *positive* constructions with exact abstract verification, and *bounded negative* results that are honestly labelled. Where an invariant exists, the engine also produces unrealizability proofs. It should be stdlib-only Python, per ADR-0005, under `src/bitcoin_invariant/` or `formal/`. All costs are `int`.

### 4.1 Specification language
- **Policy** *P*: a Boolean formula over atoms.
  - `sig(k)`: a valid signature for key *k* is provided.
  - `pre(h)`: a preimage of *h* is provided.
  - `older(d)` and `after(t)`: abstract timelock lattice points.
  - Optional covenant atoms `out_amount ≤ B` and `out_script = self`. These are only available if the ISA contains an instruction that can observe them.
- **Semantics to synthesize:** for every context *c* (a timelock valuation from a finite lattice) and every witness *w*, `accepts(S, c, w) ⇔ ∃ facts F(w) ⊨ P(c)`. Split this into two requirements:
  - **Soundness:** no accepting witness unless *P* holds. This is ∀w.
  - **Completeness:** for every satisfying assignment, a canonical witness exists. This is ∃w.
- **Optional requirements:**
  - Non-malleability, in Miniscript's sense of s/f/e.
  - Resource limits (stack ≤ 1000, ops ≤ 201 for legacy and P2WSH).
  - Integer cost: script bytes plus Σ (branch weight × witness bytes). Weights are integers, never floats. Miniscript uses probabilities; scale them to integers.

### 4.2 Abstract instruction set
- A finite opcode alphabet with **provisional names**, mirroring the relevant Tapscript subset:
  - `PUSHKEY_i`, `PUSHHASH_j`, `PUSHNUM_n` (small *n*)
  - `CHECKSIG`, `CHECKSIGVERIFY`, `CHECKSIGADD`
  - `HASHEQUALVERIFY`, `CSV_d`, `CLTV_t`
  - `IF` / `NOTIF` / `ELSE` / `ENDIF`, `VERIFY`
  - `DUP`, `SWAP`, `DROP`, `SIZE`
  - `BOOLAND`, `BOOLOR`, `ADD`, `NUMEQUAL`, `GREATERTHANOREQUAL`
  - Optionally, covenant pseudo-ops from BIP 443-style CCV, flagged as **not deployed**.
- **Abstract values:**
  - A finite symbolic domain {valid-sig(k), invalid-sig, preimage(j), wrong-bytes, 0, 1, small ints, empty}.
  - Treating signature validity as an oracle bit is a **cryptographic assumption** (EUF-CMA), stated per run.
- **Concrete Script quirks** (minimal encoding, `CScriptNum` 4-byte bounds, MINIMALIF, NULLFAIL) are **not** modelled in the abstract layer. The concrete layer handles them (§4.5).

### 4.3 Search
- **Enumeration:** bottom-up or top-down, in strictly increasing integer cost (Massalin-style, as in ebso basic mode). The first verified hit is then cost-optimal within the ISA and bound.
- **Pruning (two kinds, kept separate):**
  - **(a) Sound-for-negatives pruning:** keep only one representative per class of programs that are semantically equivalent over the full abstract input domain. This is decidable here because, for a fixed maximum witness depth, the abstract domain and the contexts are finite. Add stack-effect typing, as in Miniscript's B/V/K/W, to discard ill-typed fragments early.
  - **(b) Speed-only pruning:** TRANSIT-style indistinguishability on a partial example set, refined by CEGIS. If (b) is used, a negative result is **inconclusive**. The engine must record which pruning mode was active in every result file.
- **Loop:** CEGIS. The inductive step works on the current (context, witness) set. The verifier is §4.4. Counterexamples are added to the set.

### 4.4 Verifier
- Klomp–Bracciali-style **symbolic execution** of the loop-free candidate:
  - A symbolic stack draws fresh witness variables on underflow.
  - Every IF path is enumerated, and the path condition is computed over the abstract atoms.
- **Pass condition:** the disjunction of accepting path conditions equals *P* over the finite context lattice, checked by truth-table enumeration with no external solver. That keeps it stdlib-only. Z3 is optional in `formal/z3/` as an independent cross-check.
- **Bounds:** the bound on witness depth is explicit and recorded. Script's real limits (1000 stack items, 100 standard P2WSH witness items) are larger, so state the bound in every result.

### 4.5 Concretization and independent checks
- Emit concrete Tapscript bytes. Then run differential tests against an independent interpreter model.
  - The oracle-independence rule in AGENTS.md applies by analogy: the concrete checker must not share code with the synthesizer.
  - The result is labelled *empirical observation* until a mechanized proof of abstraction soundness exists.
- Cross-check against the Miniscript compiler on the shared fragment:
  - Disagreement in cost is expected, because Miniscript is not optimal.
  - Disagreement in *accepted witness sets* is a bug in one of the two.

### 4.6 Negative results and unrealizability
- **Bounded negative result:** "no program of cost ≤ *n* over ISA I with witness depth ≤ *m*". Label: *bounded verification*. It is valid only with pruning mode (a).
- **Unrealizability:** attempt it separately with one of two methods:
  - **(i) Invariant method:** find a predicate preserved by every opcode's abstract transfer function and violated by *P*. Example: "the stack never contains a value depending on output amounts". Prove it by induction on program length. Label: *formal proof*, or *proof sketch* until mechanized in `formal/lean`.
  - **(ii) Nay-style overapproximation:** compute an overapproximation of {outputs of all programs in G} on a finite example set *E*. If the spec outputs are outside it, *P* is unrealizable (Hu et al. Lemma 1). Incompleteness (Lemma 2) means failure of (ii) is inconclusive.
- **Pre-registration (AGENTS.md rule 7):** before any run, record the ISA, the bounds *n* and *m*, the pruning mode, the cost model, and the accept/falsify criteria.

### 4.7 Expected scale
- Massalin's reported hours for 12 instructions (snippet, **Unverified**) and ebso's frequent timeouts suggest that exhaustive search over roughly 20–30 opcodes will reach only about 8–12 instructions without strong typing and equivalence pruning.
- Policies of Miniscript size (a few keys, one timelock) should fit. Covenant policies probably will not without fragment-level templates (sketches).

---

## 5. Unresolved uncertainties

1. ~~ePrint 2024/1768 (BitGuard)~~: **resolved in cycle 4** (§2.3 update). One revision of four is unread.
2. ~~BIP 379 status~~: **resolved in cycle 4**. The BIP header reads "Deployed" (`cycle4-notes-L1.md`).
3. **Miniscript cost model:** the site does not define the exact objective. The rust-miniscript docs say scriptPubKey cost plus expected witness cost, while the C++ compiler's objective is **Unverified**.
4. **Massalin's verification procedure:** "manual" is from a secondary source. The primary paper was not read.
5. **Observational-equivalence pruning in Escher:** not confirmed from primary text. TRANSIT's is confirmed.
6. **SYRUP and SuperStack optimality claims:** metadata-only. No guarantee statements were read.
7. **BitML theorem statement:** ePrint returned 403. Only the abstract-level claim is known.
8. **Abstraction soundness:** treating signatures as oracle bits ignores sighash flags, the key-path/script-path split, and malleability vectors. `CScriptNum` 4-byte arithmetic and minimal-encoding rules are not in the abstract layer. Every positive result inherits these gaps until the concrete differential layer exists.
9. **No Bitcoin Script superoptimizer, peer-reviewed or otherwise for BTC, was found.** This is an absence-of-evidence statement from a limited search, not a proof of absence.
10. **Unrealizability for covenant ISAs:** no published work applies Nope/Nay or Unrealizability Logic to Script or covenant opcode sets. Whether the invariant method scales beyond the "cannot observe amounts" kind of argument is open.

## 6. Owner analysis (2026-12-15), checked against this repository

The project owner supplied an external capability comparison: Miniscript, BitGuard, ScriptMin,
BitML and the planned "EXP-023". Corrections after checking it against the sources and the repo:

| Capability | Miniscript | BitGuard | ScriptMin | BitML | This repo (status) |
|---|---|---|---|---|---|
| Generation from a policy | yes, for timelocks and keys | no (it lifts Script to a DSL) | no | compiles a contract to presigned transactions | per-spend programs over modelled atoms (cycle 3); byte-level lowering only for sig / CLTV / CSV (cycle 4, EXP-032) |
| CEGIS | no | yes, for lifting | no | no | yes, cycle 3 (EXP-023) |
| Exhaustive opcode search | no | no | yes (BSV only) | no | no: the search is over atom conjunctions, not opcodes |
| Temporal properties | timelocks only | no | no | LTL and liquidity, checked, not synthesized | trace-level windows and calendars (cycle 4, EXP-027..031) |
| Multi-transaction synthesis | no | no | no | no | single-coin lineage only (cycle 4); not transaction graphs |
| Minimal primitive sets | no | no | no | no | selection from 8 modelled families (cycle 3 EXP-022, cycle 4 EXP-031) |
| Bounded non-existence certificates | no | no | no | no | yes, relative to the vocabulary and the bounds |

"EXP-023 planned" in the owner's table described capabilities that already existed in cycle 3. The
owner's BitGuard figures (104 / 88 % / 23.57 s) are correct for the current ePrint version, but
88 % counts both safe and unsafe verdicts. Novelty assessment: `research/reviews/cycle-4-novelty-gate.md`.
