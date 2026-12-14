# Prior art: capability systems and delegation tokens

Researcher C. Research cutoff and access date for every URL: **2026-12-14**.
Status labels: **Verified** means bibliographic data was checked this session against a primary or publisher/indexer record (URL given). **Partially verified** means some fields were checked and others were not. **Unverified** means the details come from memory and were not checked this session. Do not cite Unverified items without checking them first.

## 0. Summary for the Bitcoin Invariant project

Capability systems answer the *authority* question: who may do what, and how authority can be delegated and **attenuated** (narrowed). Classic capabilities (Dennis & Van Horn; object-capabilities; Macaroons, SPKI, UCAN, Biscuit) are **duplicable**. Copying a capability or bearer token costs nothing, and nothing in the model conserves it. Move resources and Bitcoin UTXOs supply the other half: **linearity** (no duplication, no implicit destruction). The project's object, a *divisible, transferable, non-duplicable, attenuable right*, combines the two:

| Property | ocap / Macaroons / UCAN / Biscuit | Move resources | Bitcoin UTXO (today) | Target |
|---|---|---|---|---|
| Unforgeable | yes (crypto or kernel) | yes (type system / module privacy) | yes (signatures, consensus) | yes |
| Non-duplicable | **no** (copy freely) | yes (linear types) | yes (single-spend) | yes |
| Attenuable (monotone narrowing) | yes (core feature) | by module code only | no generic notion | yes |
| Divisible with conservation | no | yes for coin-like resources (`split`/`merge` in module) | yes for sats only | yes, per asset/right |
| Verified locally | Macaroons/Biscuit: offline, chain-local; ocap: per-invocation | per-transaction bytecode verifier | per-input script | per-transaction |
| Revocation | caretaker/forwarder pattern, or revocation lists | module logic | only via issuer spend path | open problem |

**Key transferable idea.** In every token system checked here, attenuation means *appending a restriction*, and the authorized set is the **intersection** of all caveats/checks. Attenuation therefore moves monotonically down a meet-semilattice of permissions. A verifier needs only the chain of restrictions, with no global state. This is the local-verifiability property the project needs. Rate or budget restrictions break it. A caveat like "at most X per day *in total across all copies*" is not a predicate on a single request, so no caveat-chain system enforces it without a stateful verifier. This matches the I-confluence result in `linear-logic.md` §"Coordination-free invariants and rate limits".

---

## 1. Dennis & Van Horn: capabilities (1966)

- **Original contribution:** Introduced the term and concept of the *capability* (a protected pointer/ticket naming an object plus access rights), *C-lists* (capability lists per computation "sphere of protection"), and meta-instructions for creating and passing capabilities among processes in a multiprogrammed system.
- **Date:** March 1966 (CACM). Earlier version: MIT Project MAC TR-23, 1965.
- **Authors:** Jack B. Dennis, Earl C. Van Horn.
- **Mechanism/Result:** A process can access an object only through a capability in its C-list. Capabilities can be passed to other spheres, possibly with fewer rights. This is the origin of attenuation-on-delegation.
- **Assumptions:** A trusted supervisor/kernel holds the C-lists, so capabilities are unforgeable because of kernel mediation, not cryptography.
- **Limitations:** Capabilities are copyable, there is no notion of quantity or conservation, and revocation is not addressed in a general way.
- **Relationship to Bitcoin Invariant:** A UTXO's locking script plus its value is a capability-like object (whoever can satisfy the script holds the authority). Bitcoin adds what Dennis–Van Horn capabilities lack: single use (linearity) enforced by consensus.
- **Directly applicable results:** Conceptual only. Rights can be passed with a subset of access modes, which is the earliest form of attenuation.
- **Primary references:** CACM 9(3):143–155, DOI 10.1145/365230.365252. Copy: https://cs.ucf.edu/courses/cop6614/fall2005/dennis-vanhorn.pdf; MIT TR record: https://dspace.mit.edu/handle/1721.1/149345 (accessed 2026-12-14). **Verified** (venue, volume, pages, DOI via Scilit/ACM records).

## 2. Object-capability model: Mark S. Miller, *Robust Composition* (2006) and E

- **Original contribution:** Unified access control and concurrency control under the object-capability (ocap) discipline. A reference *is* the authority. Authority can be acquired only by (i) initial conditions, (ii) parenthood (creating an object), (iii) endowment (giving to a created object), or (iv) introduction (passing a reference in a message), so "only connectivity begets connectivity". The thesis presents the E language (distributed, persistent, promise-pipelined, eventual-send concurrency) and patterns such as the **caretaker** (revocable forwarder), **membrane**, and **sealer/unsealer** pairs. It also includes a money/"mint and purse" example that implements conserved, transferable currency *on top of* ocaps.
- **Date:** May 2006 (PhD thesis, Johns Hopkins University; advisor Jonathan S. Shapiro).
- **Authors:** Mark Samuel Miller.
- **Mechanism/Result:** POLA (principle of least authority) through reference passing. Attenuation is implemented by wrapping a powerful object in a facet/forwarder that exposes fewer methods or checks arguments. Revocation is implemented by a caretaker the grantor can disable.
- **Assumptions:** Memory-safe language with no ambient authority and no forging of references. A trusted runtime (or crypto-protected references, as in CapTP) is required.
- **Limitations:** References are duplicable. Quantity and conservation (e.g., money) are *not* primitive and must be programmed in a trusted "mint" object that maintains balances, i.e. a **stateful, centralized ledger object**. Attenuation through forwarders is arbitrary code, so there is no algebraic guarantee unless the forwarder is verified.
- **Relationship to Bitcoin Invariant:** The mint/purse pattern is the ocap analogue of an account-based token, with a central balance table and deposit that moves amounts between purses. Bitcoin's UTXO model inverts this: the "purse" contents are themselves the linear objects, and no mint object mediates transfers. The ocap taxonomy for how authority propagates (parenthood, endowment, introduction) maps directly onto output creation (endowment) and transfer by spending to a new script (introduction).
- **Directly applicable results:** The connectivity rule ("only connectivity begets connectivity") is a *non-amplification* safety property. The project's analogue is "a transaction's outputs carry no authority beyond the union of its inputs' authority plus authorized issuance", i.e. the capability-side version of sum(out) ≤ sum(in) + issuance.
- **Primary references:** Thesis landing page http://www.erights.org/talks/thesis/index.html; full text mirror https://papers.agoric.com/papers/robust-composition/full-text (accessed 2026-12-14). **Verified** (title, author, institution, year, May 2006). The specific claims about mint/purse appearing in the thesis come from memory of the thesis and E documentation and are **Unverified** this session.
- **Companion:** M. S. Miller, K.-P. Yee, J. Shapiro, "Capability Myths Demolished", Tech. Rep. SRL2003-02, Johns Hopkins Systems Research Laboratory, 2003. It refutes the "equivalence", "confinement" and "irrevocability" myths and distinguishes ocap from "capabilities as rows of the access matrix". https://srl.cs.jhu.edu/pubs/index.html, https://papers.agoric.com/papers/capability-myths-demolished/abstract/ (accessed 2026-12-14). **Verified** (authors, year, report number).

## 3. Capability operating systems

### 3a. KeyKOS
- **Contribution:** Commercial capability OS (Tymshare GNOSIS, later Key Logic). Features persistent single-level store, *keys* (capabilities), meters (resource-quantity capabilities for CPU time), and *factories* for confinement.
- **Date/Authors:** In production from 1983 per Bomberger et al. The usual architecture citation is N. Hardy, "KeyKOS Architecture", ACM SIGOPS Operating Systems Review 19(4), 1985. **Unverified:** this exact citation was not confirmed this session. Confirmed alternative: A. C. Bomberger, N. Hardy, C. R. Landau, J. S. Shapiro, et al., "The KeyKOS Nanokernel Architecture" (USENIX Workshop on Micro-kernels and Other Kernel Architectures, 1992; venue and year from memory, **Unverified**). Text: https://pdos.csail.mit.edu/6.828/2009/readings/keykos.pdf (accessed 2026-12-14).
- **Relevance:** KeyKOS **meters** are the clearest OS precedent for a *quantity-bearing capability*. A meter holds a CPU-time budget, sub-meters can be created (hierarchical budget delegation), and consumption is charged up the chain. This is *hierarchical* budget enforcement with a **central kernel serializing** all decrements. It works only because the kernel is a single serialization point, the same trade-off as the "single state UTXO" option in the project conjecture. (The details of meter semantics come from memory and are **Unverified**.)

### 3b. EROS
- **Contribution:** "EROS: a fast capability system". Third implementation of the GNOSIS/KeyKOS architecture. Shows that capability IPC and single-level persistence can match conventional kernel performance. Includes later formal work on confinement.
- **Date/Authors:** SOSP 1999 (also OSR 34(5):170–185). Jonathan S. Shapiro, Jonathan M. Smith, David J. Farber.
- **Relevance:** A verified capability kernel is *one trusted serializer*. That gives a useful contrast with Bitcoin, where no trusted kernel exists and consensus orders only conflicting spends.
- **References:** https://courses.cs.washington.edu/courses/cse551/19wi/readings/eros-sosp99.pdf (accessed 2026-12-14). **Verified** (title, venue, authors).

### 3c. seL4
- **Contribution:** First general-purpose OS kernel with a machine-checked (Isabelle/HOL) functional-correctness proof from abstract spec to C implementation. Authority is mediated by capabilities in CNodes, with derivation trees for revocation. Later work proved integrity and authority-confinement properties over the capability distribution.
- **Date/Authors:** SOSP 2009, pp. 207–220. Gerwin Klein, Kevin Elphinstone, Gernot Heiser, June Andronick, David Cock, Philip Derrin, Dhammika Elkaduwe, Kai Engelhardt, Rafal Kolanski, Michael Norrish, Thomas Sewell, Harvey Tuch, Simon Winwood. (Full author list from memory, **Unverified**. "Klein et al." is verified.)
- **Mechanism:** Capability Derivation Tree (CDT). `Mint` creates a derived capability with reduced rights (attenuation). `Revoke` deletes all descendants. Untyped memory capabilities are split by `Retype`, and a region cannot be retyped twice while children exist. This gives a **conservation-like rule for memory**: an untyped region is divided into non-overlapping children.
- **Relevance:** seL4 untyped-memory retyping is a formally verified *divisible, non-duplicable resource capability*. A region is split into disjoint sub-regions, and authority over the parent's bytes is never duplicated. It is a strong precedent for "divisible right with a conservation law, verified locally per operation". It relies on a central kernel holding the CDT.
- **References:** DOI 10.1145/1629575.1629596; https://cgi.cse.unsw.edu.au/~kleing/papers/sosp09.html (accessed 2026-12-14). **Verified** (venue, pages, DOI). The CDT and untyped details come from memory and are **Unverified** in this session.

### 3d. Capsicum
- **Contribution:** Hybrid capability model for UNIX. Adds *capability mode* (no global namespaces) and capabilities as file descriptors with fine-grained rights masks. Shipped in FreeBSD 9.0.
- **Date/Authors:** USENIX Security 2010 (Best Student Paper). Robert N. M. Watson, Jonathan Anderson, Ben Laurie, Kris Kennaway.
- **Mechanism:** Rights on an fd can be reduced (`cap_rights_limit`) but never increased, which is attenuation by bitmask intersection.
- **Relevance:** A clean example of attenuation as intersection in a finite Boolean lattice of rights (2^R, ⊆). It has no quantities.
- **References:** https://www.usenix.org/conference/usenixsecurity10/capsicum-practical-capabilities-unix (accessed 2026-12-14). **Verified.**

## 4. Macaroons (Birgisson et al., NDSS 2014)

- **Original contribution:** Bearer credentials with **contextual caveats** built from **chained HMACs**. Any holder can attenuate a macaroon offline by appending a caveat. **Third-party caveats** require a discharge macaroon from another service. This gives decentralized delegation without public-key crypto.
- **Date:** February 2014 (NDSS, San Diego).
- **Authors:** Arnar Birgisson, Joe Gibbs Politz, Úlfar Erlingsson, Ankur Taly, Michael Vrable, Mark Lentczner.
- **Mechanism:** sig₀ = HMAC(k_root, id), sig_{i+1} = HMAC(sig_i, caveat_i). The verifier, who knows k_root, recomputes the chain and checks every first-party caveat predicate against the request context. A holder can extend the chain because sig_i is the key for the next step, but cannot remove a caveat because HMAC is not invertible.
- **Assumptions:** The verifier shares the root key (symmetric), HMAC is a PRF, and caveat predicates are evaluated against request context.
- **Complexity:** O(n) HMACs to verify n caveats. Offline attenuation costs a single HMAC.
- **Limitations:** Macaroons are bearer tokens, so they are **duplicable**. The verifier needs the root secret, so verification is not public. Revocation needs state (e.g., a caveat referencing a revocable third party). A caveat is a predicate on a *single request*, so aggregate limits ("≤ N uses total") need a stateful service, typically a third-party discharge, which reintroduces coordination.
- **Relationship to Bitcoin Invariant:** The caveat-chain algebra is the right *attenuation* model: authorized(m) = ⋂_i ⟦caveat_i⟧, and appending a caveat is monotone narrowing. Bitcoin would need *public* verifiability (signature chains, as in Biscuit/UCAN, rather than HMAC) and *linearity* (the UTXO provides it). Rate limits fall outside the caveat model, which is a negative result consistent with I-confluence.
- **Directly applicable results (informal security claim in the paper):** No party without the root key can produce a valid macaroon with *fewer* caveats than one it holds, because removing a caveat requires inverting HMAC. So the set of derivable tokens is closed under "add caveat" only.
- **Primary references:** DOI 10.14722/ndss.2014.23212; https://www.ndss-symposium.org/ndss2014/programme/macaroons-cookies-contextual-caveats-decentralized-authorization-cloud/; https://research.google/pubs/pub41892/ (accessed 2026-12-14). **Verified** (authors, venue, DOI). The HMAC-chain formula is standard for macaroons and was not re-read from the PDF this session.

## 5. SPKI/SDSI, UCAN, Biscuit: public-key delegation chains

### 5a. SPKI Certificate Theory (RFC 2693, 1999)
- **Authors/Date:** C. Ellison, B. Frantz, B. Lampson, R. Rivest, B. Thomas, T. Ylonen. September 1999, Experimental.
- **Contribution:** Authorization certificates bind keys to authorizations directly (no global names). Delegation is a boolean propagate flag. **5-tuple reduction**: certificate chains ⟨issuer, subject, delegate, tag, validity⟩ reduce by *intersecting* tags (authorization sets) and validity intervals. The tag algebra (`*set`, `*range`, `*prefix`) defines a lattice whose intersection operation is the attenuation step.
- **Relevance:** Tuple reduction is a formal, *local* chain-verification calculus with attenuation by intersection, and the closest classical match to "verify per transaction from attached proofs". SPKI also discusses online tests (CRLs, revalidations) as the stateful escape hatch, the same split as Macaroons third-party caveats.
- **Reference:** https://www.rfc-editor.org/info/rfc2693 (accessed 2026-12-14). **Verified** (authors, date, category). The tuple-reduction details come from memory of the RFC and were not re-read this session (**Partially verified**).

### 5b. UCAN (User-Controlled Authorization Networks), spec v1.0.0
- **Authors/Editor:** Editor Brooklyn Zelenka. Authors Irakli Gozalishvili, Daniel Holmgren, Philipp Krüger, Brooklyn Zelenka.
- **Mechanism:** DID-identified principals sign delegations that form a proof chain to the resource owner. Verbatim: *"Each direct delegation MUST either directly restate or attenuate (diminish) its capabilities."* and *"Every unique delegated capability MUST have equal or narrower capabilities from their delegator."* The validity window is the intersection along the chain. Revocation is optional and irreversible, and invalidates derivatives.
- **Limitations:** Explicitly does **not** enforce confinement: delegates can sub-delegate without the delegator knowing. Tokens are duplicable, and there is no quantity semantics.
- **Relevance:** Public-key, offline-verifiable attenuation chain, structurally closest to what a Bitcoin script could verify (signature chain plus monotone narrowing). It has nothing for conservation.
- **Reference:** https://github.com/ucan-wg/spec (accessed 2026-12-14). **Verified** (quoted text and authors from the spec page).

### 5c. Biscuit
- **Mechanism:** Token = authority block + appended blocks of Datalog **checks**. Each block is signed with an ephemeral key chained from the root public key. Holders attenuate offline by appending blocks. Verbatim from the spec: a holder *"can at any time create a new token by adding a block with more checks, thus restricting the rights of the new token"*. The design must *"ensure the token cannot increase its rights with later blocks"*, which is enforced by scoping: later blocks cannot inject trusted facts. A *sealed* token cannot be attenuated further.
- **Relevance:** Shows that attenuation can carry a **logic** (Datalog) and still be monotone, because checks are conjunctive and block facts are scoped. Datalog is monotone, the same structural reason CALM-style results give coordination-freedom. Duplicable, no quantities.
- **Reference:** https://doc.biscuitsec.org/reference/specifications; source https://github.com/eclipse-biscuit/biscuit (accessed 2026-12-14). **Verified** (quotes). Individual authors are not named on the spec page.

## 6. Move resources (Blackshear et al. 2019; formal paper 2020)

### 6a. "Move: A Language With Programmable Resources" (2019)
- **Contribution:** Language for the Libra (later Diem) blockchain with first-class **resource** types. A resource value can never be copied or implicitly discarded, only *moved*, and only its declaring module can create, destroy, or inspect it. Coins, for example, are resources whose `split`/`join` functions in the module preserve total value.
- **Date/Authors:** 2019, Libra Association white paper. Sam Blackshear, Evan Cheng, David L. Dill, and others. **Partially verified:** the first three authors were seen in secondary copies. The full author list and an official URL (formerly `developers.libra.org/docs/assets/papers/libra-move-a-language-with-programmable-resources.pdf`) could **not** be confirmed this session because the original host is defunct.
- **Relevance:** The canonical "programmable money as linear resources" design. Module encapsulation means *conservation is the module author's obligation*. The type system only guarantees no-dup/no-drop.

### 6b. "Resources: A Safe Language Abstraction for Money" (arXiv 2004.05106, 2020)
- **Authors:** Sam Blackshear, David L. Dill, Shaz Qadeer, Clark W. Barrett, John C. Mitchell, Oded Padon, Yoni Zohar. v1 10 Apr 2020, v2 23 Jul 2020.
- **Result:** Formalizes an executable bytecode language with resources and **proves resource safety**: values are conserved, "much like mass in the physical world". Resource types are linear (a moved resource cannot remain in its old location), and only the declaring module can create or destroy them.
- **Assumptions:** Bytecode verifier checks (type, linearity/reference safety) pass, and module encapsulation holds.
- **Limitations:** "Conservation" means no duplication or loss of resource *values* by non-owning code. Arithmetic conservation of the `value` field inside a coin depends on the module's own code (which Move Prover can check). Move has a global account-based storage, so shared state is serialized by the chain.
- **Relationship to Bitcoin Invariant:** Move resource safety is the type-theoretic version of the UTXO single-spend rule. The project's "authorized_issuance" term corresponds to Move's "only the declaring module may pack/unpack" rule. In the UTXO world the module boundary becomes "only transactions satisfying the asset's issuance script may increase the supply".
- **Directly applicable theorem (paraphrased from the abstract, check the precise statement in the paper):** For any well-typed (verifier-accepted) program execution, every resource value present in the initial state is, in the final state, either still present exactly once or was explicitly destroyed by code of its declaring module. No resource value is duplicated, and no resource is created except by its declaring module.
- **Reference:** https://arxiv.org/abs/2004.05106 (accessed 2026-12-14). **Verified** (metadata and abstract). Venue: no journal-ref on arXiv. A CAV/other venue is sometimes cited but is **Unverified**.

## 7. Ethereum account abstraction (ERC-4337) as contrast

- **Contribution:** Smart-contract accounts validated by a singleton `EntryPoint` through `validateUserOp`. UserOperations travel through an alt-mempool, bundlers batch them into `handleOps`, and paymasters sponsor gas.
- **Date/Authors:** Created 2021-09-29, status Final. Vitalik Buterin, Yoav Weiss, Dror Tirosh, Shahaf Nacson, Alex Forshtat, Kristof Gazso, Tjaden Hess.
- **Spending limits and session keys:** **Not part of ERC-4337 itself.** The spec only defines the validation hook. Spending limits and session keys are wallet-contract logic, implemented as **stateful counters in the account's storage**. Every spend by any session key reads and writes the same account storage slot, which Ethereum's total order serializes.
- **Validation restrictions:** Bundlers simulate validation and restrict storage/opcode access (rules in a separate spec, ERC-7562, **not checked this session**). UserOps that access another sender's storage are excluded. These restrictions exist to keep validation *local*, which is the same locality pressure as in Bitcoin.
- **Relationship to Bitcoin Invariant:** The contrast is clean. Account-based per-period spending limits are trivial *because* the account is a single serialized state object, which is option (b) of the project's conjecture. Bitcoin can emulate this only by forcing all spends through one state UTXO (a covenant chain), which serializes spends at the rate of one per block per chain, unless mempool chaining is used.
- **Reference:** https://eips.ethereum.org/EIPS/eip-4337 (accessed 2026-12-14). **Verified.**

---

## 8. Synthesis: what capability theory gives the project

1. **Attenuation is a monotone map in a permission order.** Every system here (Capsicum masks, SPKI tag intersection, Macaroon caveats, UCAN "equal or narrower", Biscuit checks) models permissions as a (meet-)semilattice P and attenuation as moving to p' ≤ p. For a UTXO-carried right, the local rule is: **output permission ≤ input permission** (in P), and when quantities exist, **Σ out-quantities ≤ Σ in-quantities + authorized issuance** (in an ordered commutative monoid; see `linear-logic.md`).
2. **The quantity/linearity half is missing from all ocap/token systems.** Ocap systems implement money with a *stateful mint* (Miller), and OS capabilities implement budgets with a *kernel* (KeyKOS meters, seL4 untyped). Only Move and UTXO make linearity primitive.
3. **Aggregate limits (rates, total-use counts) always fall outside the stateless-attenuation model.** Macaroons push them to third-party discharges, SPKI to online tests, ERC-4337 wallets to account storage, and KeyKOS to the kernel meter. That is consistent with the I-confluence analysis: such invariants are *not* I-confluent under decrements, so they need either (i) a serialization point or (ii) pre-partitioning of the quantity (escrow). No surveyed capability system escapes this.
4. **Revocation needs state.** Caretakers, CDT revoke, UCAN revocation records, and CRLs all need it. In Bitcoin, revocation of a transferred right is possible only if the issuer retains a spend path, e.g. a key-path or timelocked clawback leaf. A pure bearer UTXO right is irrevocable, which matches the "Irrevocability Myth" discussion (ocap revocation is by interposition, which in UTXO terms means the issuer must be a co-signer or covenant party).

## 9. Unverified / to check
- Hardy 1985 OSR "KeyKOS Architecture" citation details; KeyKOS meter semantics.
- seL4 full author list; CDT/untyped retype semantics (from memory).
- Move 2019 white paper full author list and an archival URL.
- Miller thesis: exact location of mint/purse example (thesis vs. E documentation, *Financial Cryptography in 7 Layers*, etc.).
- ERC-7562 validation-rule details.
- N. Hardy, "The Confused Deputy", OSR 22(4), 1988: relevant (ambient authority vs. capabilities) but **not verified this session**.
