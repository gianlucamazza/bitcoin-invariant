# Prior art: linear logic, resource algebra, Petri nets, UTXO formalizations, coordination-free invariants

Researcher C. Research cutoff and access date for every URL: **2026-12-14**.
Status labels: **Verified** means bibliographic data (and quoted text where marked) was checked this session against a primary or publisher/indexer record. **Partially verified** means only some fields were checked. **Unverified** means the details come from memory. "Our analysis" marks reasoning by this project, not a published result.

---

## 0. Executive summary

1. **The conservation law is a Petri-net P-(sub)invariant and a linear-logic sequent.** A UTXO ledger with typed values is a (coloured) Petri net. Each transaction is a transition, and sum(out) ≤ sum(in) + authorized_issuance is a weighted token-sum (sub-)invariant yᵀC ≤ 0, checkable *per transition* by linear algebra. Reachability itself is Ackermann-complete, so local per-transition checks are the only tractable enforcement.
2. **Resource algebras (Iris) give the right algebra for "divisible + attenuable + non-duplicable".** An element splits as a = a₁·a₂, and a step a ⇝ b is allowed iff it is a *frame-preserving update*. That is the precise algebraic form of "validated locally, sound whatever other UTXOs exist". The *authoritative* RA (●a · ◯b valid iff b ≼ a) is the algebraic form of escrow.
3. **The rate-limit fragmentation conjecture is a known result in another guise.** Bailis et al. (PVLDB 2014) prove that coordination-free execution with convergence preserves invariant I **iff** the transactions are **I-confluent** (Theorem 1). Their Claim 13 shows **counter decrements are not I-confluent with respect to greater-than (lower-bound) constraints**. O'Neil's escrow method (1986), Barbará & Garcia-Molina's demarcation protocol (1992/1994), Balegas et al.'s Bounded Counter (SRDS 2015) and Whittaker & Hellerstein's *segmented invariant confluence* (PVLDB 2018) give the standard remedy: **partition the slack of the invariant into locally owned, transferable rights**. Bitcoin's input-local script validation is a coordination-free execution model in exactly Bailis's sense (Definition 5). The project's dichotomy, "(a) partition the rate as a conserved quantity, or (b) serialize through a single state UTXO", is therefore the UTXO instance of "(a) escrow/bounded counter, or (b) coordination". §7 gives the mapping and a UTXO-specific proposition. The proposition is our analysis, but each step reduces to the cited results.
4. **Bitcoin-specific consequence (our analysis):** Bitcoin timelocks are *monotone* ("not before" only). An allowance token can therefore never expire by script alone, so a strict per-period "use it or lose it" limit is not input-locally enforceable either. What is enforceable is a cumulative envelope: spent([0,T]) ≤ Σ allowance issued for periods ≤ T. Expiry needs an issuer-side sweep, which is coordination.

---

## 1. Linear logic and substructural type systems

### 1.1 Girard, "Linear logic" (1987)
- **Contribution:** Introduces linear logic. It drops the structural rules of weakening and contraction for general formulas and reintroduces them in controlled form through the exponentials `!` and `?`. Resources are consumed exactly once. Connectives: multiplicatives ⊗, ⅋, ⊸; additives &, ⊕; exponentials. Also proof nets and coherence-space semantics.
- **Date/Authors:** Theoretical Computer Science 50(1):1–102, 1987. Jean-Yves Girard.
- **Mechanism/Result:** A ⊸ B consumes A to produce B. A ⊗ A is not A. Without `!`, a hypothesis cannot be duplicated or discarded.
- **Relationship:** A transaction is a linear implication ⊗inputs ⊸ ⊗outputs. Single-spend is the absence of contraction, and no-burn-without-rule is the absence of weakening. Bitcoin actually permits burning (fees, OP_RETURN, value < inputs), so the *value* logic is **affine** (weakening allowed, contraction not) unless a rule requires exact equality.
- **Directly applicable:** Cut-elimination and phase semantics are not needed. The relevant fact is that ⊗ forms a commutative monoid on formulas (up to provable equivalence), so multisets of resources = ⊗-products. This is the bridge to Petri nets (§3).
- **Reference:** DOI 10.1016/0304-3975(87)90045-4 (accessed 2026-12-14). **Verified.**

### 1.2 Affine logic
- Linear logic plus unrestricted weakening (resources may be discarded, not duplicated). Usually presented as a fragment or variant of Girard's system rather than in a single founding paper. **No single primary source was verified this session.** For the project: affine = "sum(out) ≤ sum(in)", linear = "sum(out) = sum(in)".

### 1.3 Wadler, "Linear types can change the world!" (1990)
- **Contribution:** Linear type system derived from linear logic for functional programming. Values of linear type are used exactly once, which permits safe in-place update of arrays and other world-state. A `let!` construct allows temporary read-only access.
- **Date/Authors:** In M. Broy, C. B. Jones (eds.), *Programming Concepts and Methods* (IFIP TC2 WG 2.2/2.3 Working Conference, Sea of Galilee, April 1990), North-Holland, 1990. Philip Wadler.
- **Relationship:** The first programming-language use of linearity for *state that must not be duplicated*. It leads to Move resources, Rust ownership, and Cardano's Plutus thinking about UTXO as linear state.
- **Reference:** https://researchr.org/publication/Wadler90-0; PDF copy https://homepage.cs.uiowa.edu/~jgmorrs/eecs762f19/papers/wadler-linear.pdf (accessed 2026-12-14). **Verified** (venue/editors). Page numbers **Unverified**.

### 1.4 Move resources (formal): see `capability-systems.md` §6
Blackshear et al., arXiv 2004.05106 (2020): proves **resource safety** (conservation) for a bytecode language with linear resource types. This is the closest published *formal conservation theorem for a smart-contract language*.

---

## 2. Separation logic and resource algebras

### 2.1 Reynolds, "Separation logic: a logic for shared mutable data structures" (LICS 2002)
- **Contribution:** Extends Hoare logic with separating conjunction P ∗ Q (disjoint heap portions) and separating implication P −∗ Q. The **frame rule** {P} C {Q} ⊢ {P ∗ R} C {Q ∗ R} (when C does not modify R's free variables) gives *local reasoning*.
- **Date/Authors:** 17th IEEE LICS, Copenhagen, July 2002, pp. 55–74. John C. Reynolds (developed with P. O'Hearn and others).
- **Relationship (our analysis):** Bitcoin validation is *footprint-local*. A transaction's validity depends only on the outputs it spends (its footprint) plus monotone chain context. This is the frame property: if tx is valid on its inputs, it stays valid whatever else (the frame R) exists in the UTXO set. The frame rule is exactly why transactions with disjoint inputs commute, and it is also why **invariants whose footprint is "all UTXOs of type X" cannot be framed**, so they cannot be checked locally.
- **Reference:** https://www.lfcs.inf.ed.ac.uk/events/lics/2002/Reynolds-ALogicforSharedMuta.html (accessed 2026-12-14). **Verified** (venue/pages). DOI 10.1109/LICS.2002.1029817 was **not** seen in a result this session, so it is **Unverified**.
- **Related, Unverified this session:** P. O'Hearn, J. Reynolds, H. Yang, "Local reasoning about programs that alter data structures", CSL 2001. J. Boyland, "Checking interference with fractional permissions", SAS 2003 (fractional permissions: a permission can be split into fractions summing to 1, with write access requiring the full 1).

### 2.2 Iris resource algebras (Jung et al., JFP 2018)
- **Contribution:** Iris is a higher-order concurrent separation logic whose ghost state is drawn from user-defined **resource algebras (RAs)** / cameras. Generalizing partial commutative monoids (PCMs), they unify fractional permissions, authoritative state, and protocols.
- **Date/Authors:** Journal of Functional Programming 28, e20, 2018 (online 22 Nov 2018). Ralf Jung, Robbert Krebbers, Jacques-Henri Jourdan, Aleš Bizjak, Lars Birkedal, Derek Dreyer.
- **Mechanism (definitions as standardly given in Iris; the exact wording was not re-read this session, so treat as Partially verified):**
  - RA = (M, ·, V, |−|): commutative semigroup (M, ·), validity predicate V ⊆ M closed under prefixes (V(a·b) ⇒ V(a)), and a partial *core* |−| for duplicable parts. Extension order a ≼ b ⇔ ∃c. b = a·c.
  - **Frame-preserving update** a ⇝ b ⇔ ∀c_f. V(a·c_f) ⇒ V(b·c_f), and in the set-valued form a ⇝ B ⇔ ∀c_f. V(a·c_f) ⇒ ∃b∈B. V(b·c_f).
  - **Authoritative RA** Auth(M): elements ●a (authoritative, exclusive) and ◯b (fragment). ●a · ◯b is valid iff b ≼ a and V(a). Fragments compose: ◯b₁ · ◯b₂ = ◯(b₁·b₂).
- **Relationship (our analysis):**
  - A **divisible, non-duplicable right** is an element of an RA with trivial core (no duplicable part). *Divisible* means a = a₁·a₂ is defined, *non-duplicable* means |a| is undefined/unit, and *transferable* means ownership of a fragment moves.
  - A **locally verifiable transaction rule** is exactly a frame-preserving update on the combined value of the inputs: the step must be valid for *every* frame c_f (every possible rest-of-UTXO-set). Conservation sum(out) ≤ sum(in) is frame-preserving in (ℕ^D, +) with V = "everything", because the frame is untouched. An *aggregate* budget is not a property of the inputs, so it is not frame-preserving.
  - **Escrow = authoritative RA.** ●L (total allowance held by the issuer/ledger) with fragments ◯aᵢ distributed to UTXOs. Validity ●L · ◯a₁ · … · ◯aₙ requires Σaᵢ ≤ L. Each holder can spend its own fragment (◯aᵢ ⇝ ◯aᵢ' with aᵢ' ≤ aᵢ, frame-preserving) without touching ●L. *Increasing* a fragment requires the authority, i.e. issuance, i.e. coordination with the issuer.
  - **Attenuation** for non-quantity permissions: in an RA built from a meet-semilattice of permissions (e.g. a product with a fraction RA), attenuation p ⇝ p' with p' ≤ p is frame-preserving whenever validity is downward closed.
- **Reference:** DOI 10.1017/S0956796818000151; author PDF https://cs.au.dk/~birke/papers/iris-journal.pdf (accessed 2026-12-14). **Verified** (metadata). RA definitions **Partially verified** (from knowledge of Iris, not re-read).

### 2.3 Ordered commutative monoids; the free commutative monoid ℕ^D
- **Standard algebra (no single primary source needed):** The free commutative monoid on a set D is ℕ^(D) (finitely supported functions D → ℕ, pointwise +), i.e. *multisets over D*. Its algebraic preorder a ≤ b ⇔ ∃c. a + c = b coincides with the pointwise order, because ℕ^(D) is cancellative and has no non-trivial inverses. ℤ^(D) is its Grothendieck group.
- **Project law (our formulation):** For a transaction with input values vᵢ, output values wⱼ ∈ ℕ^(D), and authorized mint m ∈ ℕ^(D):
  Σwⱼ ≤ Σvᵢ + m ⇔ ∃ burn b ∈ ℕ^(D). Σwⱼ + b = Σvᵢ + m.
  Per asset d this is a single linear inequality, so it is checkable in O(|inputs|+|outputs|) per asset touched.
- **Permission lattices:** Capabilities without quantity live in a meet-semilattice (P, ∧) (e.g. 2^Rights with ∩, SPKI tag intersection, caveat conjunction). A combined "quantity + permission" right can be modelled as pairs (q, p) ∈ ℕ^(D) × P. Splitting is (q₁+q₂, p) → (q₁, p₁), (q₂, p₂) with pᵢ ≤ p, and merging two rights requires p₁ = p₂ (or yields p₁ ∧ p₂). Merge-by-meet is safe, but merge-by-join would amplify authority and is forbidden. (Our analysis.)
- **Existing UTXO instance:** EUTXO_ma (§5.3) uses finitely supported maps for multi-asset values. This is the free commutative monoid design.

---

## 3. Petri nets, P-invariants, vector addition systems

### 3.1 Murata survey (Proc. IEEE 1989)
- **Contribution:** Standard tutorial on behavioural and structural properties, analysis methods (coverability tree, **matrix equations / invariants**, reduction), and subclasses.
- **Date/Authors:** Proceedings of the IEEE 77(4):541–580, April 1989. Tadao Murata.
- **Standard results (textbook-level; stated as usually given; check the section numbers in Murata):**
  - Incidence matrix C (places × transitions), C[p,t] = post(t)(p) − pre(t)(p). State equation: if M′ is reachable from M by firing sequence σ with Parikh vector x, then M′ = M + C·x. The converse fails, so this is only a *necessary* condition for reachability.
  - **P-invariant:** y ∈ ℤ^P with yᵀC = 0. **Theorem:** if yᵀC = 0 then yᵀM = yᵀM₀ for every M reachable from M₀. Proof: yᵀM = yᵀM₀ + yᵀCx.
  - **Conservative net:** ∃ y > 0 (all components positive) with yᵀC = 0, i.e. the weighted token sum is constant.
  - **Sub-invariant / structural boundedness:** ∃ y > 0 with yᵀC ≤ 0. Then yᵀM ≤ yᵀM₀ for all reachable M, so the net is bounded from every initial marking.
  - Computing P-invariants is linear algebra over ℚ/ℤ (Farkas-type algorithms for semi-positive invariants), which is polynomial for checking a given y.
- **Relationship:** Treat each (asset, script-class) as a place and each transaction as a transition. "sum(out) ≤ sum(in) + issuance" is the statement that the amount-weighted sum is a sub-invariant of every non-issuance transition and that issuance transitions are the only ones with yᵀC(t) > 0. Two caveats:
  - Bitcoin transitions are not drawn from a fixed finite set. Each transaction is a fresh transition with arbitrary arity. The right model is a **coloured / high-level net** in which the conservation law is a *guard on every transition*, not a structural property derived from a fixed C. The project enforces "yᵀC(t) ≤ 0" *as a validity rule per transition*, which is strictly simpler than analysing a given net.
  - A transition guard can only see its own pre-/post-set. That is the Petri-net form of input-locality, and P-invariants are exactly the global properties derivable from local guards (yᵀC(t) ≤ 0 ∀t ⇒ yᵀM ≤ yᵀM₀). Invariants that are *not* linear in the marking (e.g. "Σ spending in the current period ≤ L" when "period" is not a place) are not obtained this way.
- **Reference:** DOI 10.1109/5.24143; https://www.informatik.uni-hamburg.de/TGI/pnbib/m/murata_tadao12.html (accessed 2026-12-14). **Verified** (metadata). Theorem statements are standard Petri-net theory and are **Partially verified** (not re-read in Murata this session).

### 3.2 Lautenbach (1973): place invariants
- K. Lautenbach, *Exakte Bedingungen der Lebendigkeit für eine Klasse von Petri-Netzen*, Berichte der GMD Nr. 82, Gesellschaft für Mathematik und Datenverarbeitung, Bonn/St. Augustin, 1973. Commonly credited with introducing place invariants (S-invariants). **Bibliographic data Verified** via reference lists (https://www.informatik.uni-hamburg.de/TGI/pnbib/l/lautenbach_k21.html, accessed 2026-12-14). **Content, and the attribution of P-invariants to this specific report, is Unverified.** Some sources attribute invariants to Lautenbach & Schmid 1974 or to related GMD internal reports.

### 3.3 Vector addition systems and reachability complexity
- VAS (Karp & Miller 1969, *Parallel program schemata*, JCSS 3, **Unverified** this session) are equivalent to Petri nets.
- **Reachability is Ackermann-complete:** W. Czerwiński, Ł. Orlikowski, "Reachability in Vector Addition Systems is Ackermann-complete", FOCS 2021 (arXiv 2104.13866). J. Leroux, "The Reachability Problem for Petri Nets is Not Primitive Recursive", FOCS 2021 (arXiv 2104.12695). The upper bound is Leroux & Schmitz 2019 (**Unverified** details). The earlier non-elementary lower bound is Czerwiński, Lasota, Lazić, Leroux, Mazowiecki, STOC 2019 (**Unverified** details).
- **Relationship:** Deciding global properties of an arbitrary UTXO "program" by reachability analysis is infeasible in general. Per-transition (local) invariant enforcement is the only scalable route, which is the design principle of Bitcoin Invariant.
- **References:** https://arxiv.org/abs/2104.13866, https://arxiv.org/abs/2104.12695 (accessed 2026-12-14). **Verified** (titles, claims from arXiv abstracts). The FOCS 2021 venue is per search results. The conference was held Feb 2022.

### 3.4 Linear logic ↔ Petri nets
- **Martí-Oliet & Meseguer**, "From Petri nets to linear logic", *Mathematical Structures in Computer Science* 1(1):69–101, 1991, DOI 10.1017/S0960129500000062. Conference version in LNCS 389 (CTCS 1989), pp. 313–340. Establishes a systematic correspondence between Petri nets, linear-logic theories, and linear categories.
- **Engberg & Winskel**, "Petri nets as models of linear logic", CAAP '90, LNCS 431, pp. 147–161, 1990 (DOI 10.1007/3-540-52590-4_46 per doi.org link in search results). Appraises linear logic as a specification language for nets, with quantale semantics.
- **Core correspondence (standard form, check the precise statement in M-O&M):** A marking M is a ⊗-product of place atoms. A transition t with pre-set •t and post-set t• is the axiom (•t ⊸ t•), used as many times as wanted, i.e. under `!`. Then M′ is reachable from M iff M, !T ⊢ M′ is provable in the ⊗,⊸,! fragment (intuitionistic linear logic with the transitions as reusable axioms).
- **Relationship:** This gives a *proof-theoretic* reading of a Bitcoin Invariant transaction as an instance of a reusable linear axiom ("asset rule"). Conservation of an asset is the statement that every axiom is balanced in that atom.
- **References:** https://www.cambridge.org/core/journals/mathematical-structures-in-computer-science/article/from-petri-nets-to-linear-logic/AA81DDFAA733B6F8D7B6DC7B47E4E4F0; https://link.springer.com/chapter/10.1007/BFb0018359; Engberg & Winskel full text https://tidsskrift.dk/daimipb/article/download/6682/5800/22284 (accessed 2026-12-14). **Verified** (metadata). Exact theorem statement **Partially verified**.

---

## 4. Conservation laws in state-transition systems (general)

The common pattern across §1–3, in our formulation: let Φ: States → (G, ≤) be additive over a decomposition of the state into independently owned parts (Φ(s₁ ⊎ s₂) = Φ(s₁) + Φ(s₂)). If every transition t, which replaces part a by part b, satisfies Φ(b) ≤ Φ(a) + issue(t), then for every reachable state Φ(s) ≤ Φ(s₀) + Σ issue. This is a one-line induction, and it is **local**: each step needs only its own footprint. Petri P-sub-invariants, Move resource safety, separation-logic frame-preserving updates, and the UTXO value rule are all instances. **Global properties that are not additive over parts** (max, thresholds on aggregates of *flows* within a time window, uniqueness) do not reduce this way, and §7 shows that some of them *provably* cannot be enforced locally.

---

## 5. UTXO formalizations

### 5.1 Atzei, Bartoletti, Lande, Zunino: "A formal model of Bitcoin transactions" (FC 2018)
- **Contribution:** Formal model of Bitcoin transactions, abstract enough for formal reasoning but faithful to Bitcoin (scripts, signatures with sighash modifiers, timelocks, segwit). Proves well-formedness properties of the blockchain, e.g. that each output is spent at most once and value is not created. Includes a compiler from the model to standard Bitcoin transactions.
- **Date/Authors:** ePrint 2017/1124 (received 2017-11-24, last revision 2018-12-26). FC 2018, LNCS 10957. Nicola Atzei, Massimo Bartoletti, Stefano Lande, Roberto Zunino.
- **Relationship:** The natural base semantics on which to state the project's invariants as theorems about *Bitcoin* (rather than EUTXO).
- **Reference:** https://eprint.iacr.org/2017/1124 (accessed 2026-12-14). **Verified** (authors, venue claim from ePrint). The Springer DOI 10.1007/978-3-662-58387-6_29 appeared only as a URL in search results, so it is **Partially verified**. The exact theorem list is **Unverified** (abstract only).

### 5.2 Zahnentferner (2018): abstract UTxO models
- "Chimeric Ledgers: Translating and Unifying UTXO-based and Account-based Cryptocurrencies", ePrint 2018/262, and "An Abstract Model of UTxO-based Cryptocurrencies with Scripts", ePrint 2018/469 (addendum to 2018/262; adds validator/redeemer scripts). Joachim Zahnentferner (IOHK). Later: "Multi-Currency Ledgers", ePrint 2020/895.
- **Relationship:** Gives translations between UTXO and account models. Useful for stating *exactly* what is lost when an account-based limit (ERC-4337 wallet) is moved to UTXO.
- **References:** https://eprint.iacr.org/2018/262, https://eprint.iacr.org/2018/469, https://eprint.iacr.org/2020/895 (accessed 2026-12-14). **Verified** (titles, relationship). Author name for 2020/895 is per search summary.

### 5.3 Chakravarty et al.: EUTXO (2020) and UTXO_ma (2020)
- **"The Extended UTXO Model"**, FC 2020 workshops (WTSC), LNCS 12063, pp. 525–539, DOI 10.1007/978-3-030-54455-3_37. Manuel M. T. Chakravarty, James Chapman, Kenneth MacKenzie, Orestis Melkonian, Michael Peyton Jones, Philip Wadler. Adds datums, redeemers, and validators that see the whole spending transaction, which enables state machines threaded through a UTXO. (From memory, **Unverified** this session: the paper relates EUTXO to *Constraint Emitting Machines* via a weak bisimulation, establishing that state machines can be faithfully encoded.)
- **"UTXO_ma: UTXO with Multi-Asset Support"**, ISoLA 2020, LNCS 12478, pp. 112–130, DOI 10.1007/978-3-030-61467-6_8. Chakravarty, Chapman, MacKenzie, Melkonian, Müller, Peyton Jones, Vinogradova, Wadler, Zahnentferner. Native multi-asset values with *forging policies* (scripts controlling mint/burn). Per the abstract, the design avoids any global state such as an asset registry. The model and script semantics are formalized in Agda.
- **Directly applicable (value preservation rule, from memory, check the paper):** a transaction is valid only if Σ value(inputs) + forge = Σ value(outputs) + fee, with values in finitely-supported maps (asset → ℤ/ℕ), and every non-zero forge entry is authorized by its asset's policy script. This is precisely sum(out) ≤ sum(in) + authorized_issuance with Bitcoin-like fees.
- **Relationship:** UTXO_ma is the closest existing **formalized** instance of the project's conservation law for fungible amounts. What it lacks for the project: attenuable *capabilities*, and Bitcoin-compatible script constraints (EUTXO validators see the whole transaction, which Bitcoin Script cannot do without covenant opcodes).
- **References:** https://doi.org/10.1007/978-3-030-54455-3_37; https://iohk.io/en/research/library/papers/the-extended-utxo-model; https://www.iog.io/papers/utxomautxo-with-multi-asset-support (accessed 2026-12-14). **Verified** (metadata). The value-rule formula is **Partially verified**.

### 5.4 Brünjes & Gabbay, "UTxO- vs account-based smart contract blockchain programming paradigms" (ISoLA 2020)
- **Authors/Date:** Lars Brünjes, Murdoch J. Gabbay. ISoLA 2020, LNCS 12478, DOI 10.1007/978-3-030-61467-6_6. arXiv 2003.14271.
- **Contribution:** Implements a fungible tradable token in Solidity and in Plutus. Introduces **Idealised EUTxO**, a mathematical abstraction. Argues that the Ethereum version is "arguably buggy" in a way that flows from the account paradigm.
- **Relationship:** A direct precedent for a formal comparison of the same token under the two paradigms. Useful for arguing why per-transaction local invariants are more robust.
- **Reference:** https://arxiv.org/abs/2003.14271; https://link.springer.com/chapter/10.1007/978-3-030-61467-6_6 (accessed 2026-12-14). **Verified.**

### 5.5 Gabbay, "Algebras of UTxO blockchains" (MSCS 2021)
- Murdoch J. Gabbay, *Mathematical Structures in Computer Science* 31(9):1034–1089, 2021 (online Jan 2022), DOI 10.1017/S0960129521000438. arXiv 2007.12404. Gives type equations for UTxO blockchains and an algebraic framework with an adjoint pair of functors. A candidate algebraic home for "abstract UTXO" proofs of the project's invariants.
- https://arxiv.org/abs/2007.12404 (accessed 2026-12-14). **Verified** (metadata). Content beyond the abstract **Unverified**.

### 5.6 Vinogradova & Sorokin, "Properties of UTxO Ledgers and Programs Implemented on Them" (2025)
- EPTCS 421 (LSFA 2024), pp. 1–20, DOI 10.4204/EPTCS.421.1. arXiv 2506.05832. Trace-based analysis of UTxO ledgers: a category of graphs whose infinite paths form an ultrametric space, with programs as non-expanding maps from valid-trace graphs. Proves results about safety properties of valid traces.
- **Relationship:** A possible framework for stating "per-period" (trace/time-window) properties, which are *trace* properties, not state invariants.
- https://arxiv.org/abs/2506.05832 (accessed 2026-12-14). **Verified** (metadata, abstract).

### 5.7 Bartoletti, Lande, Zunino, "Computationally sound Bitcoin tokens" (2020/2021)
- arXiv 2010.01347 (v1 3 Oct 2020, v2 9 Feb 2021). Fungible tokens on Bitcoin via a **small extension of Bitcoin Script** that lets spending conditions depend on neighbouring transactions. Proves computational soundness: adversaries can make tokens diverge from the ideal functionality only with negligible probability.
- **Relationship:** **Highly relevant direct prior art** for "fungible amounts with conservation on Bitcoin-like UTXO with a minimal script extension". The venue (CSF 2021?) is **Unverified**.
- https://arxiv.org/abs/2010.01347 (accessed 2026-12-14). **Verified** (metadata, abstract).

### 5.8 Bitcoin Script and ledger mechanizations
- **Setzer, "Modelling Bitcoin in Agda"**, arXiv 1804.06398 (Apr 2018). Two Agda models of the blockchain, account-like and ledger/transaction-based. Follow-up: Setzer & Lazar, "Modelling Smart Contracts of Bitcoin in Agda" (TYPES 2021 abstract). https://arxiv.org/abs/1804.06398 (accessed 2026-12-14). **Verified.**
- **Simplicity (O'Connor, PLAS 2017):** see §6.
- Coq/Lean/Isabelle formalizations of Bitcoin Script were requested in scope, but **no specific item was verified this session** beyond Simplicity's Coq semantics and the Agda work above. Follow-up needed (e.g. search for "Bitcoin Script" + Coq/Isabelle/Lean, and the BitML line by Bartoletti & Zunino, ePrint 2018/122, which was seen in results but not examined).

---

## 6. Simplicity (O'Connor 2017)
- **Contribution:** Typed, combinator-based, first-order functional language with no loops or recursion, intended for blockchains. Denotational semantics in **Coq**. Operational semantics via the **Bit Machine** with static bounds on time/space. It cannot express all computations but can express any finitary function.
- **Date/Authors:** PLAS 2017 (ACM), DOI 10.1145/3139337.3139340. arXiv 1711.03028. Russell O'Connor.
- **Relationship:** The most plausible Bitcoin-family substrate for *formally verified* per-transaction invariant checks (deployed on Liquid; not on Bitcoin mainnet as of cutoff, per general knowledge, **Unverified**). Static cost bounds matter because the project's validation must be bounded per transaction.
- **Reference:** https://arxiv.org/abs/1711.03028 (accessed 2026-12-14). **Verified.**

---

## 7. Coordination-free invariants and rate limits

**This is the most important section for the project's rate-limit conjecture.**

### 7.1 Bailis, Fekete, Franklin, Ghodsi, Hellerstein, Stoica: "Coordination Avoidance in Database Systems" (PVLDB 8(3), 2014)
- **Authors/Date:** Peter Bailis, Alan Fekete, Michael J. Franklin, Ali Ghodsi, Joseph M. Hellerstein, Ion Stoica. PVLDB 8(3):185–196, 2014 (page range from the citation in Whittaker & Hellerstein). Extended version arXiv 1402.2237 (v4, 30 Oct 2014).
- **Definitions (verbatim from arXiv extended version, read this session):**
  - *Def. 1.* "A replica state R ∈ D is I-valid iff I(R) = true."
  - *Def. 2 (transactional availability).* "whenever a client executing a transaction T can access servers containing one or more versions of each item in T, then T eventually commits or aborts itself either due to an abort operation in T or if committing the transaction would violate a declared invariant over T's replica state."
  - *Def. 3 (convergence).* "for each pair of servers, in the absence of new writes to the servers and in the absence of indefinite communication delays between the servers, the servers eventually contain the same versions for any item they both store."
  - *Def. 5 (coordination-free).* "A system provides coordination-free execution for a set of transactions T iff the progress of executing each t ∈ T is only dependent on the versions of the items t reads (i.e., t's replica state)."
  - *Def. 6 (I-confluence).* "A set of transactions T is I-confluent with respect to invariant I if, for all I-T-reachable states Dᵢ, Dⱼ with a common ancestor state, Dᵢ ⊔ Dⱼ is I-valid." (⊔ is the merge, set union of versions in their model.)
- **Theorem 1 (verbatim):** "A globally I-valid system can execute a set of transactions T with coordination-freedom, transactional availability, convergence if and only if T is I-confluent with respect to I." The forward direction uses a partitioning argument.
- **Counter results (Appendix C; values val(c,D) = #inc − #dec):**
  - Claim 11: increments **are** I-confluent w.r.t. greater-than (lower-bound) constraints.
  - Claim 12: increments are **not** I-confluent w.r.t. less-than constraints. Counterexample: I = {val(c) < 2}, two concurrent inc's each yield val = 1, merge yields 2.
  - **Claim 13: decrements are not I-confluent w.r.t. greater-than constraints** (I = {val(c) > −2}, symmetric counterexample).
  - Claim 14: decrements **are** I-confluent w.r.t. less-than constraints.
  - (Note: the arXiv text of Claim 11 contains an apparent typo, writing the "greater-than" constraint as val(c,D) < k, and Claim 13 says "similar to the proof of Claim 14" where Claim 12 is meant. The intended statements are those in Table 2 of the paper.)
- **Other Table 2 results:** per-record (in)equality constraints, foreign-key insertion, and cascading deletes are I-confluent. Uniqueness under arbitrary insertion is **not**, but it becomes I-confluent if each replica assigns IDs from a disjoint namespace (Claim 4). That is a *partitioning* remedy, the same shape as escrow.
- **Escrow (verbatim, §8 "Amortizing coordination"):** "the Escrow transaction method [O'Neil 1986] reduces coordination by allocating a 'share' of non-I-confluent operations between multiple processes. For example, in a bank application, a balance of $100 might be divided between five servers, such that each server can dispense $20 without requiring coordination to enforce a non-negative balance invariant (servers can coordinate to 'refresh' supply)." The paper calls adapting escrow "a promising area for future work".
- **Assumptions/limitations:** The system model assumes replicas, a merge operator (set union of versions), pair-wise convergence, and transactional availability under partitions. There is **no global total order**, unlike a blockchain. Invariants are predicates on a single database state, not on traces.
- **Reference:** https://arxiv.org/abs/1402.2237 (accessed 2026-12-14). **Verified** (definitions, theorem, and claims read from the arXiv PDF text).

### 7.2 Whittaker & Hellerstein, "Interactive Checks for Coordination Avoidance" (PVLDB 12(1), 2018)
- **Authors/Date:** Michael Whittaker, Joseph M. Hellerstein. PVLDB 12(1):14–27, 2018, DOI 10.14778/3275536.3275538. Journal version in The VLDB Journal, DOI 10.1007/s00778-020-00628-3 (seen in search, not examined).
- **Results (verbatim/near-verbatim from the PVLDB PDF read this session):**
  - "determining the invariant confluence of an object is undecidable in general."
  - **I-closed:** "for every state s₁, s₂ ∈ S, if I(s₁) and I(s₂), then I(s₁ ⊔ s₂)." *Theorem 1:* I(s₀) ∧ I-closed ⇒ (s₀,T,I)-confluent (sufficient, not necessary).
  - *Theorem 2:* if I ⊆ reachable states, then (I(s₀) ∧ I-closed) ⇔ (s₀,T,I)-confluent.
  - *Theorem 4 (sufficient condition for merge-reducibility, hence confluence):* (1) O is a join-semilattice; (2) every t ∈ T is of the form t(s) = s ⊔ s_t; (3) ∀t₁,t₂, ∀s: I(s) ∧ I(t₁(s)) ∧ I(t₂(s)) ⇒ I(t₁(s) ⊔ t₂(s)); (4) I(s₀).
  - **Segmented invariant confluence:** a segmentation Σ = (I₁,T₁),…,(Iₙ,Tₙ) with I = ⋃Iᵢ such that O is (s,Tᵢ,Iᵢ)-confluent for every s ∈ Iᵢ. Servers run coordination-free inside a segment and "need only coordinate when transitioning from one segment to another."
  - **Escrow as a segmentation (Example 9):** for a replicated PN-counter, the segment {pᵢ ≥ k ∧ nᵢ ≤ k ∀i} "allows for concurrent increments and decrements… every server has escrowed a value of k. They can decrement freely, so long as they don't exceed their escrow budget of k." A second segment prohibits concurrent decrements.
- **Relationship:** This is the formal generalization of the project's option (a)+(b) hybrid. Run coordination-free while each UTXO stays within its allowance (segment), and coordinate (co-spend, or go through the state UTXO) only to rebalance or refresh.
- **Reference:** https://mwhittaker.github.io/publications/iconfluence_VLDB19.pdf (accessed 2026-12-14). **Verified.**

### 7.3 O'Neil, "The Escrow Transactional Method" (ACM TODS 1986)
- **Authors/Date:** Patrick E. O'Neil. ACM TODS 11(4):405–430, December 1986, DOI 10.1145/7239.7265.
- **Contribution:** Non-blocking concurrent updates to "hot spot" aggregate quantity fields (increments/decrements) by long-lived transactions. A transaction *escrows* the amount it needs. The system tracks worst-case bounds over uncommitted escrows and grants a request only if the constraint (e.g. quantity ≥ 0) holds in the worst case. (Mechanism detail beyond the abstract is from memory, **Partially verified**.)
- **Assumptions:** Single database site (it targets concurrency, not distribution). Operations commute except for the bound check.
- **Relationship:** The origin of "reserve a share of the slack, then act locally". In UTXO terms, an escrow grant = **materializing allowance into a separately owned output**.
- **References:** https://www.cs.umb.edu/~poneil/EscrowTM.pdf; DOI per Scilit (accessed 2026-12-14). **Verified** (metadata).

### 7.4 Barbará & Garcia-Molina: the Demarcation Protocol (EDBT 1992; VLDB J. 1994)
- **Authors/Date:** Daniel Barbará(-Millá), Hector Garcia-Molina. "The Demarcation Protocol: A Technique for Maintaining Constraints in Distributed Database Systems", *VLDB Journal* 3(3):325–353, 1994 (DOI 10.1007/BF01232643, per Springer link in results). Earlier: "…Maintaining Linear Arithmetic Constraints…", EDBT 1992 (DOI 10.1007/BFb0032443 per Crossref link, **Partially verified**). Princeton TR-320-91 (1991).
- **Contribution:** Maintains linear arithmetic (and existential, key, approximate-copy) constraints *across sites* without 2PC. Each site holds a local **limit** ("lines drawn in the sand") such that local updates within the limit cannot violate the global constraint. Limits can be renegotiated dynamically while the constraint holds at all times. (From memory, **Unverified**: for a constraint like x + y ≥ c with x at A and y at B, limits l_A + l_B ≥ c. To move slack, the site that *tightens* its limit acts first and the other then relaxes, so the constraint is never at risk.)
- **Relationship:** The *distributed* form of escrow and the direct ancestor of "partition the rate as a conserved quantity". A UTXO allowance amount is a demarcation limit, and a transaction that co-spends two allowance UTXOs and re-splits them is a limit-change step, made atomic by the ledger instead of by an ordered two-message protocol.
- **References:** https://www.vldb.org/journal/VLDBJ3/P325.pdf; https://link.springer.com/article/10.1007/BF01232643 (accessed 2026-12-14). **Verified** (metadata, abstract).

### 7.5 Balegas et al.: Bounded Counter (SRDS 2015) and Indigo/Explicit Consistency (EuroSys 2015)
- **Bounded Counter:** "Extending Eventually Consistent Cloud Databases for Enforcing Numeric Invariants", SRDS 2015. arXiv 1503.09052. Valter Balegas, Diogo Serra, Sérgio Duarte, Carla Ferreira, Rodrigo Rodrigues, Nuno Preguiça, Marc Shapiro, Mahsa Najafzadeh.
  - **Mechanism (from the paper via ar5iv, read this session):** state = n×n matrix R (R[i][i] = increments at i, which create rights; R[i][j] = rights transferred i→j) and vector U (U[i] = decrements at i). value = K + ΣR[i][i] − ΣU[i]. localRights(i) = R[i][i] + Σ_{j≠i}R[j][i] − Σ_{j≠i}R[i][j] − U[i]. `decrement(n)` and `transfer(n,to)` require localRights ≥ n. Merge = pointwise max, which is a state-based CRDT (join semilattice). Invariant: value ≥ K always. "line i of R and U is only updated by operations executed at replica r_i." Correctness is argued informally plus TLA model checking. There is no full formal proof in the paper.
  - **Availability:** a replica without rights cannot decrement locally and must obtain a transfer. Under a partition, "the rights owned by the unreachable DC become temporarily unavailable."
- **Indigo / Explicit Consistency:** "Putting consistency back into eventual consistency", EuroSys 2015, 6:1–6:16, DOI 10.1145/2741948.2741972. Same group. Application invariants are enforced by *reservations*: multi-level locks for generic invariants, **escrow** for numeric ones.
- **Relationship:** The Bounded Counter **is** the project's option (a), modulo representation. Its rights are a conserved, transferable, per-replica quantity, and a replica's ability to act depends only on rights it owns. In UTXO, the "rights matrix" collapses to **allowance amounts carried by outputs**. Transfers are transactions moving allowance between outputs, and linearity of outputs replaces the CRDT bookkeeping, because the ledger already prevents double-spending a right.
- **References:** https://arxiv.org/abs/1503.09052; https://www.dpss.inesc-id.pt/~rodrigo/indigo_eurosys15.pdf; https://dblp.org/rec/conf/eurosys/BalegasDFRPNS15 (accessed 2026-12-14). **Verified** (Bounded Counter mechanism, metadata). The SRDS DOI was not seen and is omitted.

### 7.6 Gotsman, Yang, Ferreira, Najafzadeh, Shapiro: "'Cause I'm Strong Enough" (POPL 2016)
- POPL 2016, pp. 371–384. Modular proof rule (automated with SMT) for checking that a choice of per-operation consistency guarantees preserves an integrity invariant. Bank example: **only withdrawals need strong consistency; deposits can be causal.** (From memory, **Unverified**: consistency choices are expressed as *tokens* with a conflict relation, and operations acquiring conflicting tokens cannot be concurrent.)
- **Relationship:** In UTXO, the "token with self-conflict" is an **outpoint**. Two transactions spending the same outpoint conflict and consensus totally orders them. "Withdrawals must conflict pairwise" ⇔ "every allowance-consuming transaction spends the shared state UTXO", which is option (b).
- **Reference:** https://popl16.sigplan.org/details/POPL-2016-papers/36/-Cause-I-m-Strong-Enough-Reasoning-about-Consistency-Choices-in-Distributed-Systems (accessed 2026-12-14). **Verified** (metadata, abstract-level claims).

### 7.7 CRDTs (Shapiro et al., SSS 2011)
- "Conflict-Free Replicated Data Types", SSS 2011, LNCS 6976, pp. 386–400, DOI 10.1007/978-3-642-24550-3_29. Marc Shapiro, Nuno Preguiça, Carlos Baquero, Marek Zawirski. State-based CRDTs (join-semilattice states, inflationary updates, merge = join) converge (strong eventual consistency).
- **Relationship:** A plain counter CRDT cannot enforce lower bounds (Bailis Claim 13). The Bounded Counter adds escrowed rights. A UTXO set under input-disjoint transactions behaves like a 2P-set of outpoints (created/spent are grow-only), i.e. a CRDT-like structure. That is why the I-confluence frame applies (our analysis, §7.10).
- **Reference:** https://link.springer.com/doi/10.1007/978-3-642-24550-3_29 (accessed 2026-12-14). **Verified.**

### 7.8 Raghavan, Vishwanath, Ramabhadran, Yocum, Snoeren: "Cloud Control with Distributed Rate Limiting" (SIGCOMM 2007)
- **Date/Venue:** SIGCOMM 2007, Kyoto, pp. 337–348 (Best Student Paper).
- **Contribution:** Enforce an *aggregate* bandwidth limit across many sites. Two algorithms: **Global Random Drop (GRD)** and **Flow Proportional Share (FPS)**. Limiters exchange demand estimates by gossip at a modest communication budget (abstract: 50 Mbps aggregate enforced across up to 490 limiters at about 23 Kbps per limiter) so that the ensemble behaves like a single central token bucket.
- **Assumptions:** Continuous (approximate) communication among limiters. The enforcement is approximate and statistical, not a hard bound.
- **Limitations relevant here:** It is a *coordination* solution (periodic gossip), not coordination-free. Without communication it degenerates to a static per-limiter allocation. (That the paper explicitly discusses the static L/n split as the naive baseline is from memory, **Unverified**.)
- **Relationship:** This is the networking literature's version of the project's dilemma. DRL *dynamically re-partitions* the global rate among limiters using demand estimates, which is "transfer of rights" in Bounded Counter terms, and it accepts approximation. A blockchain cannot accept approximate over-spend, so the hard-bound analogue is escrow/bounded counter.
- **Reference:** https://raghavan.usc.edu/papers/drl-sigcomm07.pdf; https://www.microsoft.com/en-us/research/publication/cloud-control-with-distributed-rate-limiting/ (accessed 2026-12-14). **Verified** (metadata, abstract). DOI not seen.

### 7.9 Token / leaky bucket
- **Leaky bucket:** commonly credited to J. S. Turner, "New directions in communications (or which way to the information age?)", *IEEE Communications Magazine* 24(10):8–15, Oct 1986, DOI 10.1109/MCOM.1986.1092946. **Metadata Verified** via Scilit/ISC index. That the leaky bucket is described *in this paper* is **Unverified** (attribution via secondary sources only).
- **Token bucket (standard definition):** a bucket of capacity b refilled at rate r. A request of size x is admitted iff tokens ≥ x, which then decrements the tokens. Admitted traffic over any window of length τ is ≤ b + rτ (arrival curve). The standard formal spec in IETF is e.g. RFC 2697 (single-rate three-colour marker), **not checked this session**.
- **Relationship (our analysis):** the token bucket is a *single counter with lower bound 0 under decrements*. Per Bailis Claim 13 it is not I-confluent, so a single bucket shared by independently spendable UTXOs needs coordination. Note also that **refill + cap is non-monotone**: overflow discards tokens. As §7.11 shows, the discard is not script-enforceable in Bitcoin.

### 7.10 Mapping I-confluence to UTXOs (our analysis; builds on §7.1–7.5)

**Model.** A ledger state U is a finite set of outputs (outpoint ↦ (amount-vector, script, data)). A transaction t has inputs In(t) (outpoints) and outputs Out(t), and applying it gives U′ = (U ∖ In(t)) ∪ Out(t). Validity is **input-local**: Valid(t, U) = In(t) ⊆ U ∧ V(t, U|In(t), ctx), where V depends only on t, the spent outputs, and chain context ctx (height, median-time-past). This holds for Bitcoin Script today and for proposed introspection covenants (CTV, CSFS, CAT, TXHASH-style): they inspect the *spending transaction* and its prevouts, never other UTXOs.

**Lemma A (independence; "merge" exists).** If In(t₁) ∩ In(t₂) = ∅ and both are valid at U, then t₂ is valid at t₁(U), t₁ is valid at t₂(U), and t₁(t₂(U)) = t₂(t₁(U)).
*Proof.* t₁ does not remove In(t₂) from U, and V reads only In(t₂) and t₂. Bitcoin's timelock conditions are *not-before* conditions (nLockTime, CLTV, CSV), so validity is upward-closed in ctx and later inclusion cannot invalidate. The resulting sets are equal by set algebra. ∎
So the ledger has a canonical merge of input-disjoint histories from a common ancestor: U₁ ⊔ U₂ := (U₀ ∖ (Spent₁ ∪ Spent₂)) ∪ Created₁ ∪ Created₂. Consensus serializes only *conflicting* (input-overlapping) transactions. **Input-local validation is coordination-free execution in the sense of Bailis Def. 5** (progress depends only on the items t reads), and the outpoint is the unit of coordination.

**Proposition B (UTXO analogue of Bailis Thm 1, ⇒ direction).** Let I be a predicate on ledger states that the protocol is supposed to guarantee using input-local validity rules only. Suppose some reachable U₀ admits two input-disjoint, individually I-preserving histories (each valid under the rules) leading to U₁ and U₂ with ¬I(U₁ ⊔ U₂). Then no input-local rule set accepting both histories maintains I.
*Proof.* By Lemma A, both histories confirm in sequence, and the result is U₁ ⊔ U₂. ∎
Equivalently, the transaction set the rules allow must be **I-confluent with respect to ⊔**.

**Corollary C (aggregate budget is not locally enforceable).** Let S be any set of outputs that are independently spendable (pairwise no shared inputs needed), each able to authorize spending from the same budget. Let I = "Σ amount authorized from the budget in period P ≤ L". Take two spends, one from each of two distinct outputs in S, each of amount x with L − x < x ≤ L. Each preserves I alone, and their merge violates it. This is Bailis Claim 13 (decrements vs. lower bound on the remaining allowance L − spent ≥ 0) instantiated on UTXOs. ∎

**Proposition D (the two escapes are exhaustive in this model).** For an input-local rule set to maintain "spent ≤ L", either
(a) **Escrow/partition:** the remaining allowance is *materialized* as a non-negative quantity a(o) carried by outputs. The rules enforce, per transaction, Δspent(t) + Σ_{o∈Out(t)} a(o) ≤ Σ_{o∈In(t)} a(o) (plus authorized allowance issuance). Then J := [spent + Σ_{o∈U} a(o) ≤ L] ∧ [∀o. a(o) ≥ 0] is preserved by every valid transaction. J is additive over disjoint parts, so it is I-closed under ⊔ (Whittaker–Hellerstein Thm 1), and J ⇒ I. Or:
(b) **Serialization:** every pair of budget-consuming transactions shares an input (in practice a single state UTXO threaded through all of them). Then Lemma A never applies to two budget consumers, consensus totally orders them, and the state UTXO can carry the counter.
*Argument (sketch; not a published theorem).* If (b) fails, two budget-consuming transactions t₁, t₂ with disjoint inputs exist. By Lemma A both commit, so for I to hold in all such situations, each tᵢ's admissible consumption must be bounded by a quantity determined by In(tᵢ) alone, and these bounds must sum to ≤ the remaining allowance across *any* family of pairwise input-disjoint consumers. Defining a(o) as that per-output bound yields (a). Hybrid schemes (rebalancing by a transaction that co-spends several allowance outputs, or periodic refresh from an issuer UTXO) are exactly Whittaker–Hellerstein **segmented** I-confluence: coordination-free within a segment, coordination at segment changes. ∎

**Is the conjecture already known?** Yes, in substance. The impossibility half is Bailis et al. Theorem 1 + Claim 13 (2014). The constructive half is escrow (O'Neil 1986), demarcation (Barbará & Garcia-Molina 1992/94), bounded counters (Balegas et al. 2015), and segmented I-confluence (Whittaker & Hellerstein 2018). What is new for the project is (i) the observation (Lemma A) that **Bitcoin's input-local validation is an instance of Bailis's coordination-free model, with outpoints as the coordination unit**, and (ii) the per-period/time aspect (§7.11). We found no paper that states this mapping for UTXO ledgers. One search ("invariant confluence" blockchain UTXO escrow) turned up only the two related works below. Absence of evidence is not proof, so a deeper search ("escrow UTXO", "bounded counter UTXO", "allowance covenant") is recommended before claiming novelty.

**Related work found in the novelty search:**
- **OrderlessChain** (Pezhman Nasirifard, Ruben Mayer, Hans-Arno Jacobsen). arXiv 2210.01477 (v1 Oct 2022, v3 Oct 2023), related DOI 10.1145/3590140.3629111 (the venue is not named on arXiv; plausibly ACM Middleware 2023, **Unverified**). A coordination-free *permissioned, account/CRDT-style* blockchain that executes only I-confluent applications under Byzantine faults. It applies I-confluence to blockchains, but not to UTXO and not to escrow. https://arxiv.org/abs/2210.01477 (accessed 2026-12-14). **Verified** (metadata/abstract).
- **Tang, Chow, Fu, Guo, Li, "Staged Multi-step UTXO Workflows via Recursive Invariants"**. arXiv 2609.26305 (Sept 2026), "To appear in OOPSLA 2026". A transaction-level logic whose rules are predicates over a transaction's inputs and indexed successor outputs, with each step re-checking its predecessor's invariant. It uses three-valued (Kleene) semantics for obligations not decidable at validation time. It formalizes UTXO validation and proves the deduction system sound. **Very close in spirit to Bitcoin Invariant's "invariants verified locally per transaction"** and recent (inside the cutoff). It must be read in full, because it is the nearest formal competitor found. It does not appear (per abstract) to address conservation of quantities or aggregate limits. https://arxiv.org/abs/2609.26305 (accessed 2026-12-14). **Verified** (metadata/abstract only).

Differences from Bailis's model that must be acknowledged:
- Bitcoin *has* a global total order (consensus). "Coordination" is therefore not impossible, just costly: one state UTXO means at most one spend per (state-UTXO, block) unless unconfirmed chains are used, plus contention and pinning. The trade-off is throughput, latency, and liveness under contention, not CAP availability.
- Bailis's invariants are over states. "Per period" limits are **trace** properties (Vinogradova–Sorokin-style trace analysis, §5.6, is a candidate formal home).
- In Bitcoin, the "merge" is always available: there are no partitions in the DB sense, but a mempool or miner may accept any input-disjoint transactions.

### 7.11 Time windows and monotone timelocks (our analysis)
- Bitcoin script can require "now ≥ T" (CLTV/CSV, nLockTime) but never "now < T". This monotonicity is *what makes Lemma A hold under ctx growth*, and it is also why **allowance cannot expire by script**. An output carrying "period-k allowance" remains spendable in every later period unless some *other* transaction (an issuer sweep using a timelocked clawback path) spends it first. The sweep races the holder, which is coordination through the conflict on that outpoint.
- Consequences: (i) a strict "≤ L per period, unused allowance lost" rule (token bucket with capacity cap) is **not** input-locally enforceable, because overflow discard is non-monotone. (ii) What *is* enforceable locally is the **cumulative envelope** spent([0,T]) ≤ Σ_{k: start_k ≤ T} Lₖ, where allowance tranche k carries a CLTV of start_k. This is a token bucket with unbounded capacity, i.e. an arrival curve without burst cap. (iii) A burst cap b can be approximated only by bounding how much allowance can be *aggregated*, e.g. by forbidding allowance outputs from being merged above b. Merging, though, is an input-local operation, so a cap on aggregation can be enforced per transaction (Σ a(Out) per output ≤ b), but the holder can still keep many unmerged outputs. The per-output cap does not bound the sum. **A burst cap over all holdings is again an aggregate, not I-confluent** (Claim 12 analogue: increments vs. upper bound).

---

## 8. Directly applicable results: summary table

| # | Result | Source | Status | Use in project |
|---|---|---|---|---|
| R1 | Coordination-free + available + convergent preserves I ⇔ T is I-confluent | Bailis et al. 2014, Thm 1 | Verified | Impossibility frame for aggregate limits |
| R2 | Decrements not I-confluent w.r.t. lower bounds; increments not w.r.t. upper bounds; the converse pairs are I-confluent | Bailis et al. 2014, Claims 11–14 | Verified | Budget = lower-bounded counter ⇒ needs escrow or serialization |
| R3 | Disjoint-namespace ID assignment restores I-confluence for uniqueness | Bailis Claim 4 | Verified | Analogue: outpoints are unique by construction |
| R4 | I-closed ∧ I(s₀) ⇒ I-confluent; equivalence if I ⊆ reachable; undecidable in general | Whittaker & Hellerstein 2018, Thms 1–2 | Verified | Additive allowance invariant J is I-closed |
| R5 | Segmented I-confluence; escrow as a segmentation | Whittaker & Hellerstein 2018, §6, Ex. 9 | Verified | Hybrid: local within allowance, coordinate to rebalance |
| R6 | Bounded Counter: rights matrix, local decrement iff localRights ≥ n, transfer of rights, value ≥ K preserved | Balegas et al. 2015 | Verified (informal proof + TLA) | Allowance-carrying UTXOs |
| R7 | Escrow and demarcation limits | O'Neil 1986; Barbará & Garcia-Molina 1994 | Verified (metadata) | Historical origin of option (a) |
| R8 | yᵀC = 0 ⇒ yᵀM invariant; yᵀC ≤ 0, y > 0 ⇒ bounded | Petri-net theory (Murata 1989) | Partially verified | Conservation law as per-transition sub-invariant |
| R9 | Petri reachability Ackermann-complete | Czerwiński & Orlikowski; Leroux (FOCS 2021) | Verified (abstracts) | Justifies local-only enforcement |
| R10 | Move resource safety (conservation for linear resources) | Blackshear et al. 2020 | Verified (abstract) | Type-theoretic analogue of the project's law |
| R11 | UTXO_ma value preservation with forging policies, Agda formalization | Chakravarty et al. 2020 | Partially verified | Closest formalized multi-asset conservation law |
| R12 | Computationally sound fungible tokens on Bitcoin via a small Script extension | Bartoletti, Lande, Zunino 2020/21 | Verified (abstract) | Closest Bitcoin-specific prior art |
| R13 | Frame-preserving updates; authoritative RA (●a·◯b valid iff b ≼ a) | Iris, Jung et al. 2018 | Partially verified | Algebra of escrowed, divisible rights |

---

## 9. Unverified / follow-up list
- Reynolds LICS 2002 DOI (10.1109/LICS.2002.1029817 not seen); O'Hearn–Reynolds–Yang CSL 2001; Boyland SAS 2003.
- Iris RA definitions (not re-read; standard).
- Murata section numbers / theorem phrasing; Lautenbach 1973 content and P-invariant attribution.
- Karp & Miller 1969; Leroux & Schmitz 2019; Czerwiński et al. STOC 2019 details.
- Exact Martí-Oliet & Meseguer theorem statement.
- EUTXO CEM bisimulation claim; UTXO_ma exact value-preservation formula.
- Atzei et al. Springer DOI (seen only as URL); exact theorem list.
- Bartoletti–Lande–Zunino venue.
- Coq/Lean/Isabelle Bitcoin Script formalizations (not found/verified this session); BitML (ePrint 2018/122) not examined.
- Demarcation limit-change ordering rule (from memory); O'Neil mechanism details.
- DRL static-partition baseline (from memory); DRL DOI.
- Turner 1986 as leaky-bucket origin (secondary attribution); RFC 2697.
- Gotsman et al. token/conflict-relation formulation (from memory).
- Simplicity deployment status (Liquid vs Bitcoin mainnet).
- Novelty check: no search was done for prior work that explicitly maps I-confluence/escrow onto UTXO ledgers.
