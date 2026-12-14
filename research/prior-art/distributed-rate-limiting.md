# Prior art: rate limiters, arrival curves, budget servers, distributed rate limiting

Research cutoff and access date for all URLs: **2026-12-14**.
Status labels: **Verified** (read in the primary source this session), **Partially verified** (metadata or abstract only, or part of the claim from memory), **Unverified** (from memory or secondary sources only).

This file **extends** `linear-logic.md` §7 ("Coordination-free invariants and rate limits"). It does not repeat what that section already has: Bailis et al. I-confluence, Whittaker & Hellerstein segmented I-confluence, O'Neil escrow, demarcation, Bounded Counter/Indigo, Gotsman et al., CRDTs, the DRL abstract, the token/leaky-bucket stub (§7.9), Lemma A / Prop. B–D (§7.10), and the monotone-timelock discussion (§7.11). The cross-reference for KeyKOS meters and seL4 untyped memory is `capability-systems.md` §3.

---

## 0. Executive summary

1. **Sliding-window limits are arrival curves, and minimum spacing enforces them.** Le Boudec & Thiran, *Network Calculus*, Def. 1.2.1, defines an arrival curve as `R(t) − R(s) ≤ α(t − s)` for **all** `s ≤ t`. That makes it shift-invariant (a sliding window) by definition. Prop. 1.2.1 proves that, for fixed-size packets, the spacing condition `t_{m+n} − t_m ≥ nT − τ` is equivalent to the stair arrival curve `k·v_{T,τ}`. Prop. 1.2.4 proves the same for GCRA(T,τ) conformance, and Prop. 1.2.3 shows a leaky bucket (r,b) enforces `γ_{r,b}(t) = rt + b`. Thm 1.2.1 says any arrival curve may be replaced by its sub-additive closure. (All **Verified**.)
2. **Calendar windows allow 2× bursts.** Berger, Eckberg, Hou & Lucantoni (GLOBECOM 1990) define the *jumping window* (counter reset at fixed window ends) and distinguish it from the *moving window* (windows overlapping by W−1 slots). The real-time literature names the same flaw for budgets with fixed replenishment instants. Kökten, Parmer & Brandenburg (SPR, 2025) state that deferrable servers, which "replenish at fixed times irrespective of actual budget use", allow a "'double hit' of 2 × b_i contiguous consumption". Sprunt, Sha & Lehoczky (1989) designed the sporadic server to fix exactly that. The networking "fixed-window 2× limit" statement appears in a 2026 arXiv preprint (Guan) and, qualitatively, in a Cloudflare engineering post. A short proof is in §1.4. (**Verified** in those texts. No peer-reviewed networking paper stating the exact 2× bound was found.)
3. **Sporadic-server replenishment prevents accumulation, and it maps onto BIP68.** In the sporadic server, consumed budget is returned **only** one period after it was used, and only in the amount consumed (SEI TR-89-11 §3.1, **Verified**). seL4 MCS: "during any time interval not exceeding the period, no more than C can be consumed. This stops a thread from saving budget until near the end of its period" (Lyons et al., EuroSys 2018, §3.4.1, **Verified**). The Bitcoin analogue, which is our analysis in §7, is a refill output created by each spend that carries the consumed allowance and is locked by a relative timelock `CSV T`. BIP68 measures the lock from the block that mined the refill output, which is the spend's own block. Allowance conservation plus relative re-maturation gives "≤ C spent in any T consecutive blocks". It needs no expiry, no "now < T", and no coordination between independently spendable outputs.
4. **Static partition versus work-conserving sharing.** In distributed rate limiting the claim is **informal**. Raghavan et al. (SIGCOMM 2007) write: "A distributed limiter cannot be simultaneously perfectly accurate and responsive; the communication latency between limiters bounds how quickly one limiter can adapt to changing demand at another." (**Verified**, stated without proof.) Stanojević & Shorten (SIGMETRICS 2008) start from the "1/N rule" (`C_i(0) = C/N`) and *re-partition* by neighbour exchange. No published theorem of the form "work-conserving hard global limit ⇒ communication" was found. The formal home of the claim is Bailis et al. Thm 1 + Claim 13 (`linear-logic.md` §7.1). A simple indistinguishability argument is given in §6.

---

## 1. Traffic regulators (token bucket, leaky bucket, GCRA, windows)

### 1.1 RFC 2475: "An Architecture for Differentiated Services"
- **Date / authors:** December 1998. S. Blake, D. Black, M. Carlson, E. Davies, Z. Wang, W. Weiss. Informational.
- **Definitions (Sec. 1.2, verbatim):** *Traffic profile:* "a description of the temporal properties of a traffic stream such as rate and burst size." *Shaping:* "the process of delaying packets within a traffic stream to cause it to conform to some defined traffic profile." *Policing:* "the process of discarding packets (by a dropper) within a traffic stream…" (continues: in accordance with the state of a meter enforcing a profile). Sec. 2.3.2 gives a token-bucket profile ("a profile based on a token bucket may look like…") as an example.
- **Assumptions:** a per-hop, single-device meter.
- **Relationship:** this is the vocabulary. In Bitcoin Invariant, **policing** = consensus rejects a non-conformant spend. **Shaping** = the wallet delays a spend until it conforms (e.g. waits for CSV maturity).
- **Reference:** https://www.rfc-editor.org/rfc/rfc2475.txt (accessed 2026-12-14). **Verified.**

### 1.2 RFC 2697 (srTCM) and RFC 2698 (trTCM)
- **Date / authors:** both September 1999. J. Heinanen (Telia Finland), R. Guerin (Univ. of Pennsylvania). Informational.
- **RFC 2697 (single rate three colour marker), verbatim/near-verbatim:** two buckets C and E share the rate CIR, have maximum sizes CBS and EBS, and both start full. "the token counts Tc and Te are updated CIR times per second as follows": if Tc < CBS, Tc += 1. Else if Te < EBS, Te += 1. Else neither. Colour-blind metering of a packet of B bytes at t: "If Tc(t)-B >= 0, the packet is green and Tc is decremented by B down to the minimum value of 0, else" if Te(t) − B ≥ 0, the packet is yellow and Te −= B; else red and no decrement.
- **RFC 2698 (two rate three colour marker), verbatim:** "The token buckets P and C are initially (at time 0) full". "the token count Tp is incremented by one PIR times per second up to PBS" and "the token count Tc is incremented by one CIR times per second up to CBS." Colour-blind: "If Tp(t)-B < 0, the packet is red, else" "if Tc(t)-B < 0, the packet is yellow and Tp is decremented by B, else" "the packet is green and both Tp and Tc are decremented by B."
- **Precise guarantee (our derivation from the rules + Le Boudec Prop. 1.2.3):** the token count is the complement of a leaky-bucket fill, `Tc(t) = CBS − x(t)`. So green traffic has arrival curve `γ_{CIR,CBS}`, i.e. green bytes in any interval ]s,t] ≤ CBS + CIR·(t − s). In trTCM, non-red traffic is bounded by `γ_{PIR,PBS}` and green traffic by `min(γ_{PIR,PBS}, γ_{CIR,CBS})`. This is the "family of leaky buckets in parallel" result in Le Boudec (§2.2 below).
- **Key point for the project:** the refill rule "increment … *up to* CBS" is the **overflow discard** that `linear-logic.md` §7.11 identified as non-monotone and not script-enforceable. §7 below shows how the sporadic-server form avoids it.
- **References:** https://www.rfc-editor.org/rfc/rfc2697.txt ; https://www.rfc-editor.org/rfc/rfc2698.txt (accessed 2026-12-14). **Verified.**

### 1.3 Cruz, "A calculus for network delay, Part I: Network elements in isolation" (1991)
- **Date / venue:** IEEE Trans. Information Theory 37(1):114–131, January 1991, DOI 10.1109/18.61109. Part II ("Network analysis") is pp. 132–141 of the same issue.
- **Author:** Rene L. Cruz.
- **Contribution:** a deterministic calculus that bounds delay and buffering. Traffic entering the network is described by burstiness constraints, not probabilistically. A (σ, ρ) regulator shapes traffic to satisfy them (per the indexed abstract).
- **Precise definition (from memory, Partially verified):** a stream with cumulative amount R is (σ, ρ)-constrained iff `R(t) − R(s) ≤ σ + ρ (t − s)` for all `s ≤ t`. This is exactly Le Boudec's `γ_{ρ,σ}` arrival curve (§2.1), which **is** verified, so the mathematical content is secure. Only the exact wording and notation in Cruz are unchecked.
- **Relationship:** the origin of "bound over every interval". The guarantee is shift-invariant by construction, which is the formal content of "sliding window".
- **References:** IEEE DOI 10.1109/18.61109 (metadata via Scilit: https://scilit.net/publications/cd572c7e165889c93bfb6ccdb87a19b4) (accessed 2026-12-14). **Partially verified** (metadata, abstract; full text paywalled and not read).

### 1.4 Window-based policers and the boundary burst
- **Berger, Eckberg, Hou, Lucantoni, "Performance Characterizations of Traffic Monitoring, and Associated Control, Mechanisms for Broadband 'Packet' Networks"** (AT&T Bell Labs; IEEE GLOBECOM 1990 per the hosting URL; pages and DOI not seen).
  - **Definitions (verbatim):** "In the jumping window scheme, the counter starts at zero, at the beginning of a fixed time interval (window). The counter is incremented upon cell arrivals within the window, and resets to zero at the end of the window. The next window starts immediately after the preceding window." "In the moving window scheme, the maximum number of cell arrivals within a window of fixed time interval (W time slots) is limited as in the jumping window scheme. The difference is that adjacent windows overlap by W-1 slots. Thus, each cell has effect on a total number of windows equal to W. It therefore has higher implementation complexity since it requires that the arrival time of a cell be stor[e]d for W slots."
  - **Reference:** https://people.csail.mit.edu/awberger/papers/GLOBECOM90_performanceCharacterization_BergerEckbergHouLucantoni.pdf (accessed 2026-12-14). **Verified** (text); venue **Partially verified**.
- **Rathgeb, "Modeling and performance comparison of policing mechanisms for ATM networks",** IEEE JSAC 9(3), April 1991, DOI 10.1109/49.76630. Compares leaky bucket, jumping window, triggered jumping window, moving window, and EWMA. **Partially verified** (metadata and abstract via index only). Its specific conclusions (e.g. leaky bucket superior) come from secondary snippets and are **Unverified**.
- **Guan, "Designing Scalable Rate Limiting Systems: Algorithms, Architecture, and Distributed Solutions",** arXiv 2602.11741 (12 Feb 2026), single author, a non-peer-reviewed preprint. Verbatim: the fixed window "suffers from edge burst problems, allowing double the limit when requests span window boundaries" (§2.4). It also states the design accepts "AP (Availability and Partition Tolerance) from the CAP theorem". https://arxiv.org/abs/2602.11741 (accessed 2026-12-14). **Verified** (quote). It is weak as an authority.
- **Cloudflare blog, "Counting things, a lot of different things"** (7 June 2017; author not shown on the fetched page). The fixed-window counter "is not terribly accurate as the counter will be arbitrarily reset at regular intervals, allowing regular traffic spikes to go through the rate limiter". The fix is a sliding-window approximation, e.g. `rate = 42·((60−15)/60) + 18`, which "assumes a constant rate of requests during the previous sampling period". On 400M requests, "0.003% of requests have been wrongly allowed or rate limited". https://blog.cloudflare.com/counting-things-a-lot-of-different-things/ (accessed 2026-12-14). **Verified**, but this is an engineering blog, not a primary scientific source.
- **Deferrable server "double hit".** This is the real-time analogue and the best peer-reviewed statement of the boundary burst. See §3.2.
- **Elementary statement (our proof; standard).** Let a jumping-window policer admit ≤ L in each calendar window `[kW, (k+1)W)`.
  (i) *Lower bound:* admit L at `(k+1)W − ε` and L at `(k+1)W`. An interval of length `ε' > ε` then contains 2L. So no sliding bound below 2L holds for windows of length W (or for any positive length).
  (ii) *Upper bound:* an interval of length `t > 0` meets at most `⌈t/W⌉ + 1` calendar windows. So the policer guarantees the arrival curve `α_J(t) = L(⌈t/W⌉ + 1)`, and in particular ≤ 2L for every interval of length ≤ W.
  (iii) A moving window with the same (L, W) guarantees `R(t) − R(s) ≤ L` whenever `t − s ≤ W`. Its sub-additive closure is `L·⌈t/W⌉ = L·v_{W,0}(t)`. So the jumping window is exactly one window's worth (L) looser for every t.

### 1.5 GCRA in ITU-T I.371 / ATM Forum TM
- **Claim:** ITU-T Rec. I.371 ("Traffic control and congestion control in B-ISDN") and the ATM Forum Traffic Management specification define GCRA(I, L) in two equivalent forms: a **virtual scheduling** algorithm (theoretical arrival time TAT; a cell arriving before TAT − L is non-conforming and TAT is unchanged) and a **continuous-state leaky bucket**.
- **Status:** **Unverified** from the primary documents. I.371 was not retrieved. Only secondary sources (patents, Wikipedia) were seen, and edition years and clause numbers were not checked. The GCRA definition and its equivalence theorems used in this file come instead from Le Boudec & Thiran (§2.2), which **is** verified.

---

## 2. Network calculus: Le Boudec & Thiran

- **Contribution:** min-plus system theory for deterministic queuing. Arrival curves, service curves, shapers.
- **Date / authors / venue:** Jean-Yves Le Boudec, Patrick Thiran. *Network Calculus: A Theory of Deterministic Queuing Systems for the Internet*. Springer, LNCS 2050. The online version read is "Version August 23, 2022". The publication year 2001 for LNCS 2050 is from the citation convention and was not seen on the online title page, so it is **Partially verified**.
- **Reference:** https://leboudec.github.io/netcal/latex/netCalBook.pdf (accessed 2026-12-14). Definitions below **Verified** (read from the PDF text, Chapter 1 §1.2).

### 2.1 Arrival curves (verbatim)
- **Def. 1.2.1 (Arrival Curve):** "Given a wide-sense increasing function α defined for t ≥ 0 we say that a flow R is constrained by α if and only if for all s ≤ t: R(t) − R(s) ≤ α(t − s). We say that R has α as an arrival curve, or also that R is α-smooth." And: "Note that the condition is over a set of overlapping intervals."
- **Affine curves:** "γ_{r,b}(t) = rt + b for t > 0 and 0 otherwise. Having γ_{r,b} as an arrival curve allows a source to send b bits at once, but not more than r b/s over the long run." Here b is the burst tolerance and r the rate.
- **Stair curves:** "v_{T,τ}(t) = ⌈(t+τ)/T⌉ for t > 0 and 0 otherwise". "Parameter T (the 'interval') and τ (the 'tolerance') are expressed in time units."
- **Prop. 1.2.1 (Spacing as an arrival constraint):** for a flow of packets of constant size k with instantaneous arrivals (discrete time, or continuous time with R left-continuous), with t_n the arrival time of the n-th packet, the following are equivalent: "1. for all m, n, t_{m+n} − t_m ≥ nT − τ" and "2. the flow has k v_{T,τ} as an arrival curve."
- **Prop. 1.2.2:** for constant packet size k, with `r = k/T` and `b = k(τ/T + 1)`, "It is equivalent to say that R is constrained by γ_{r,b} or by k v_{T,τ}." Caveat, also verbatim: "In general, the two families of arrival curve do not provide identical constraints." Example: a unit-cell flow constrained by `k v_{T,τ}` with k > 1 "cannot be mapped to a constraint of the form γ_{r,b}."

### 2.2 Leaky bucket, GCRA, combination
- **Def. 1.2.2 (Leaky Bucket Controller):** "There is a pool (bucket) of fluid of size b. The bucket is initially empty. The bucket has a hole and leaks at a rate of r units of fluid per second when it is not empty. Data from the flow R(t) has to pour into the bucket an amount of fluid equal to the amount of data. Data that would cause the bucket to overflow is declared non-conformant".
- **Lemma 1.2.2:** a buffer served at rate r, empty at time 0, with no overflow on [0,t], has content `x(t) = sup_{s ≤ t} {R(t) − R(s) − r(t − s)}`.
- **Prop. 1.2.3:** "A leaky bucket controller with leak rate r and bucket size b forces a flow to be constrained by the arrival curve γ_{r,b}, namely: 1. the flow of conformant data has γ_{r,b} as an arrival curve; 2. if the input already has γ_{r,b} as an arrival curve, then all data is conformant."
- **Def. 1.2.3 (GCRA(T,τ)):** internal variable tat, initially 0. On a cell at time t: `if (t < tat − tau) NON-CONFORMANT; else { tat = max(t, tat) + T; CONFORMANT }`. The book's gloss: cells "may be early by 2 time units … however this may not be cumulated, otherwise the rate of 1/T would be exceeded". This is the **anti-accumulation** property in GCRA form.
- **Prop. 1.2.4:** for constant-size packets, "the flow is conformant to GCRA(T, τ)" ⇔ "the flow has (k v_{T,τ}) as an arrival curve." The proof gives the max-plus identity `θ_n = (t_n + T) ∨ (t_{n−1} + 2T) ∨ … ∨ (t_1 + nT)` for the tat after the n-th cell.
- **Cor. 1.2.1:** "satisfying the GCRA(T, τ) is equivalent to satisfying a leaky bucket controller, with rate r and burst tolerance b given by: b = (τ/T + 1)δ, r = δ/T", where δ is the packet size.
- **Parallel buckets:** with I leaky buckets (r_i, b_i) applied to the same flow, the conformant flow has arrival curve `α(t) = min_i (r_i t + b_i)`. The text continues that this family is the set of concave piecewise-linear functions. That clause was cut off in our excerpt, so treat it as **Partially verified**.

### 2.3 Sub-additive closure and minimum arrival curve
- **Def. 1.2.4 ("good" function):** α is good iff any of these equivalent properties holds: "1. α is sub-additive and α(0) = 0; 2. α = α ⊗ α; 3. α ⊘ α = α; 4. α = ᾱ (sub-additive closure of α)."
- **Thm 1.2.1 (Reduction of Arrival Curve to a Sub-Additive One):** "Saying that a flow is constrained by a wide-sense increasing function α is equivalent to saying that it is constrained by the sub-additive closure ᾱ." Also: "the sub-additive closure of a function α is the largest 'good' function ᾱ such that ᾱ ≤ α" (Thm 3.1.10).
- **Lemma 1.2.3:** "A flow R is constrained by arrival curve α if and only if R ≤ R ⊗ α".
- **Lemma 1.2.5:** "Let γ1 and γ2 be two 'good' functions. The sub-additive closure of min(γ1, γ2) is γ1 ⊗ γ2."
- **Thm 1.2.2 (Minimum Arrival Curve):** R ⊘ R is an arrival curve for R. It is ≤ every arrival curve of R, and it is good.

### 2.4 Assumptions
Cumulative functions are wide-sense increasing and, by the book's convention, left-continuous. Packet results (Props 1.2.1, 1.2.2, 1.2.4) assume constant packet size and instantaneous arrivals. All results describe **one flow at one point**, i.e. one serialization point. Nothing in network calculus addresses a limit enforced jointly by several independent meters.

### 2.5 Relationship to Bitcoin Invariant
- A "rate limit" should be specified as an **arrival curve on confirmed spend amounts, indexed by block height or MTP**: `Spent(h₂) − Spent(h₁) ≤ α(h₂ − h₁)` for all `h₁ ≤ h₂`. This gives one vocabulary for "sliding window", "token bucket" and "spacing", and Thm 1.2.1 says which α are meaningful (the good ones).
- Prop. 1.2.1 is the bridge to timelocks. **Minimum spacing between successive uses of one output lineage is exactly what a relative timelock enforces.** A `CSV T` on the recreated output gives `t_{m+1} − t_m ≥ T` along the chain. That is spacing with τ = 0, hence arrival curve `k·v_{T,0}` for spends of size ≤ k (§7).
- Conjunctions of constraints (e.g. CLTV vesting envelope ∧ CSV sliding window) are `min(α₁, α₂)`, and their good form is `α₁ ⊗ α₂` (Lemma 1.2.5).

---

## 3. Budget servers in real-time scheduling

### 3.1 Sprunt, Sha, Lehoczky: the Sporadic Server (1989)
- **Contribution:** an aperiodic server that keeps its budget at high priority, as the deferrable server does, but **replenishes only what was consumed, one period after the consumption window began**. This lets it be analysed as an ordinary periodic task.
- **Date / venue / authors:** Brinkley Sprunt, Lui Sha, John P. Lehoczky. "Aperiodic task scheduling for hard-real-time systems", *Real-Time Systems* 1:27–60, 1989, DOI 10.1007/BF02341920 (metadata only, not read). Technical-report version read: "Scheduling Sporadic and Aperiodic Events in a Hard Real-Time System", CMU/SEI-89-TR-011, April 1989.
- **Precise rules (verbatim from the TR, §3.1):** "A priority level, Pi, is considered to be active if the current priority of the system, Ps, is equal to or higher than the priority of Pi". Replenishment proceeds as follows:
  - "If the server has execution time available, the replenishment time, RTi, is set when priority level Pi becomes active. The value of RTi is set equal to the current time plus the period of Pi. If the server capacity has been exhausted, the next replenishment time can be set when the server's capacity becomes nonzero and Pi is active."
  - "Replenishment of any consumed server execution time is scheduled to occur at RTi, if either the priority level Pi becomes idle or the server's execution time has been exhausted. The amount to be replenished is equal to the amount of server execution time consumed."
  - Contrast (verbatim): "The DS and PE algorithms periodically replenish their server execution time to its full capacity. The SS algorithm only replenishes its server execution time after some or all of the execution time is consumed".
- **Theorem (verbatim, Theorem 4):** "A periodic task set that is schedulable with a task, τi, is also schedulable if τi is replaced by a sporadic server with the same period and execution time." The proof works by case split: none, all, or part of the budget consumed, the last being "equivalent to two periodic tasks: one that executes normally and one that is delayed". The TR says the replenishment method "compensates for any deferred execution of the sporadic server", in contrast with the deferrable server.
- **Assumptions:** fixed-priority (rate-monotonic) preemptive uniprocessor scheduling, Liu–Layland task model.
- **Known defect:** the original/POSIX rules allow "premature replenishment". Stanovich, Baker, Wang & González Harbour, "Defects of the POSIX Sporadic Server and How to Correct Them", RTAS 2010, pp. 35–45 (citation as given in Lyons et al. 2018 and in SPR 2025) give a corrected formulation. **The content of the correction is Unverified**, because the FSU TR-091026 PDF returned HTTP 403. Kökten et al. (2025) state that Stanovich et al. "demonstrated that tasks can consume processor capacity beyond the intended limits" (**Verified** quote of a citing paper).
- **Relationship:** the **direct analogue of relative-timelock renewal**. "Consumed amount is replenished at (start of consumption) + T" is "spent allowance reappears in an output locked `CSV T` from the spend's confirmation". Replenishing *only what was consumed* is what removes accumulation (no saving up), and it is the same property GCRA expresses as "may not be cumulated" (§2.2). The 2010 defect is a warning: anti-accumulation arguments are easy to get subtly wrong. Any Bitcoin encoding should come with a proof of the sliding-window bound (§7.1), not an appeal to the analogy.
- **References:** https://www.sei.cmu.edu/library/scheduling-sporadic-and-aperiodic-events-in-a-hard-real-time-system ; PDF https://www.sei.cmu.edu/documents/973/1989_005_001_15749.pdf ; https://doi.org/10.1007/BF02341920 (accessed 2026-12-14). **Verified** (TR text). Journal version **Partially verified** (metadata).

### 3.2 Deferrable server and the "double hit"
- **Primary:** J. K. Strosnider, J. P. Lehoczky, L. Sha, "The deferrable server algorithm for enhanced aperiodic responsiveness in hard real-time environments", IEEE Trans. Computers 44(1):73–91, 1995, DOI 10.1109/12.368008. **Partially verified** (metadata via dblp/Scilit; full text not read).
- **Statement of the burst (verbatim, from Kökten, Parmer, Brandenburg, "SPR: Shielded Processor Reservations with Bounded Management Overhead", §II):** "Deferrable servers reset b̂_i to b_i periodically every p_i, at times divisible by p_i. As such, deferrable servers replenish at fixed times irrespective of actual budget use—leading to the possibility of a 'double hit' of 2 × b_i contiguous consumption, once at the end of one period window and continuing at the start of the next." By contrast: "if a task τ_i is activated at time t_s and executes for e time units before becoming inactive again or depleting its current budget at time t_e, then e is added to τ_i's current budget b̂_i at time t_s + p_i." Also: "Theoretically, a sporadic server can generate a (virtually) unbounded number of pending replenishments. In practice, implementations often impose a limit".
- **SPR metadata:** Esma Kökten, Gabriel Parmer (George Washington Univ.), Björn B. Brandenburg (MPI-SWS). Venue RTAS 2025, inferred from the file name `rtas25-spr.pdf`, so the venue is **Unverified**. It also reports "Thundering Herd" attacks (Mergendahl et al.) against the seL4 sporadic-server implementation, where the number of pending replenishments, and hence timer processing, is attacker-influenced.
- **Relationship:** the deferrable server **is** the calendar-window / absolute-timelock design. Budget tranches that unlock at fixed instants `k·p` (CLTV `start_k`) give 2× at each boundary. In Bitcoin it is **worse**, because unspent tranches do not expire (`linear-logic.md` §7.11). The burst is therefore bounded only by the sum of all matured, unspent tranches, not by 2b.
- **Reference:** https://people.mpi-sws.org/~bbb/papers/pdf/rtas25-spr.pdf (accessed 2026-12-14). **Verified** (quotes).

### 3.3 Lyons, McLeod, Almatary, Heiser: scheduling-context capabilities (seL4 MCS, EuroSys 2018)
- **Contribution:** CPU time as a capability-controlled object (scheduling context, SC) with budget and period. SCs can be donated across IPC (passive servers), and timeout exceptions handle budget overruns.
- **Date / venue / authors:** Anna Lyons, Kent McLeod, Hesham Almatary, Gernot Heiser. EuroSys '18, Porto, 23–26 April 2018. DOI 10.1145/3190508.3190539.
- **Precise statements (verbatim, §3.x and §3.4.1):**
  - "We achieve this by representing an SC by a period, T, and a budget, C, where C ≤ T is the maximum amount of time the SC allows to be consumed in the period. U = C/T represents the maximum CPU utilisation the SC allows."
  - "For replenishment, we use the sporadic servers model [Sprunt et al. 1989] with an implementation based on the algorithms presented by Stanovic et al. [2010]. Sporadic servers work by preserving the sliding window constraint, meaning that during any time interval not exceeding the period, no more than C can be consumed. This stops a thread from saving budget until near the end of its period, and then running uninterrupted for more than C. It is achieved by tracking any leftover budget when a thread is preempted at time t, and scheduling a replenishment for time t + T."
  - "In practice, we cannot track an infinite number of replenishments, so in a real implementation, once the number of queued replenishments exceeds a threshold, any excess budget is discarded. If the threshold is one, the behaviour degrades to polling servers [Sprunt et al. 1989] where any unused budget is lost and the thread cannot run until the start of the next period." "We therefore make the threshold an attribute of the SC. SCs are variably sized". "Sporadic replenishments specify the time at which they become usable".
  - Threads with C = T "may monopolise whatever CPU bandwidth is left over" (that is, no rate limit).
- **How refills avoid accumulation:** each refill records (amount, eligible-time). Consumed time returns only at its eligible time t + T, never earlier, and the total over refills never exceeds C. Bounding the refill count is the safe direction: overflow **discards** budget, it never merges budget early.
- **Assumptions:** a single kernel per core serializes all budget accounting. The SC is not divisible among concurrently running holders. Donation moves the whole SC.
- **Relationship:** the closest OS precedent for **"rate-limited capability"**. The capability carries (C, T) and a refill list, which is a *time-indexed* quantity. The UTXO encoding (§7) replaces the refill list with **outputs**, the eligible time with **BIP68 relative maturity**, and the refill-count threshold with the holder's choice of how many refill outputs to keep. In the UTXO version, too many outputs costs fees and is a UX problem, not a safety one. Merging refills early is impossible, because spending an immature output is invalid, so the safe direction is automatic. The kernel's serialization is replaced by input-disjointness (Lemma A, `linear-logic.md` §7.10).
- **References:** https://sel4.systems/Research/pdfs/scheduling-context-capabilities.pdf ; https://trustworthy.systems/publications/abstracts/Lyons_MAH_18.abstract (accessed 2026-12-14). **Verified** (quotes from the PDF text; DOI via search/researchr).

---

## 4. Distributed rate limiting (extends `linear-logic.md` §7.8)

### 4.1 Raghavan, Vishwanath, Ramabhadran, Yocum, Snoeren: "Cloud Control with Distributed Rate Limiting" (SIGCOMM 2007)
- **Venue:** SIGCOMM'07, Kyoto, 27–31 Aug 2007 (ISBN 978-1-59593-713-1 on the PDF).
- **Goal (verbatim, §3):** "We are concerned with coordinating a set of topologically distributed limiters to enforce an aggregate traffic limit while retaining the behavior of a centralized limiter. That is, a receiver should not be able to tell whether the rate limit is enforced at one or many locations simultaneously. Specifically, we aim to approximate a centralized token-bucket traffic-policing mechanism."
- **Trade-off (verbatim, §1):** "A distributed limiter cannot be simultaneously perfectly accurate and responsive; the communication latency between limiters bounds how quickly one limiter can adapt to changing demand at another." This is **asserted, not proved**.
- **Static limits (verbatim, §2):** "Providers are no longer required to migrate requests to accomodate static bandwidth limits. Instead, the available bandwidth gravitates towards the sites with the most demand." "Independent rate limiters are insufficient, however, as content can be served from any of numerous mirrors". PlanetLab "provides work-conserving bandwidth limits at each individual site, but the system cannot coordinate bandwidth demands across multiple machines". *Correction to `linear-logic.md` §7.8:* the paper motivates against static/independent limits but does **not** analyse an explicit L/n baseline in the sections read. The "1/N" in the text refers to PlanetLab slices.
- **GTB (verbatim):** "each limiter's token bucket refreshes tokens at the global rate limit, but removes tokens both when bytes arrive locally and to account for expected arrivals at other limiters… GTB is highly sensitive to stale observations that continue to remove tokens at an outdated rate". Estimates are disseminated each estimate interval by gossip (Kempe et al.).
- **Assumptions (§2.4):** no QoS guarantee. "In the extreme, a provider may need to provision each limiter with enough capacity to support a service's entire aggregate limit." Enforcement is approximate and evaluated empirically: "All designs deliver the global limit over 1-second intervals".
- **Relationship:** DRL buys **work conservation** with **communication** and accepts **approximation** (transient over- and under-shoot). A hard ledger invariant cannot accept over-shoot, so the hard-bound counterpart is escrow plus explicit rebalancing transactions.
- **Reference:** https://raghavan.usc.edu/papers/drl-sigcomm07.pdf (accessed 2026-12-14). **Verified** (quotes from the PDF text).

### 4.2 Stanojević & Shorten: "Fully Decentralized Emulation of Best-Effort and Processor Sharing Queues" (SIGMETRICS 2008)
- **Venue / authors / date:** Rade Stanojević, Robert Shorten (Hamilton Institute, NUI Maynooth). SIGMETRICS'08, Annapolis, 2–6 June 2008. DOI 10.1145/1375457.1375501.
- **Contribution (verbatim abstract):** "The heuristic nature of existing DRL solutions makes their behavior unpredictable and analytically untractable." The paper proposes C3P (best effort) and D2R2 (processor sharing), where D2R2 "converges to a state that is, at most, O(1/α) away from the exact emulation of centralized processor sharing queue". Both are "fully decentralized (meaning that each node utilizes only state information from its neighbors)".
- **Mechanism (verbatim):** "Initially, all the C_i are set by the 1/N rule", i.e. `C_1(0) = … = C_N(0) = C/N`. Update (verbatim): "C_i is updated in discrete time steps by the simple rule: C_i ← C_i + η Σ_{(i,j)∈E} (p_i − p_j)". Rationale (verbatim): if loss rate p_i > p_j "some extra bandwidth should be allocated to limiter i which must be compensated by reducing the capacity of limiter j". The goal is to "keep the aggregate bandwidth at a prescribed level C".
- **Our observation:** over an undirected graph the update is antisymmetric per edge, so `Σ_i C_i = C` is **conserved** at every step. C3P is therefore a *conserved partition with pairwise transfers*: escrow plus demarcation-style limit changes, driven by measured loss instead of explicit requests.
- **Assumptions:** TCP-like flows (throughput ∝ 1/(RTT·√p)), a connected communication graph, synchronous updates (relaxations discussed), and per-limiter *rate* caps (virtual queues), not hard cumulative caps.
- **Relationship:** the cleanest networking precedent for "**static partition + neighbour rebalancing = conserved quantity**". In UTXO terms, each `C_i` is the allowance of lineage i, and a C3P step is a co-spend of two lineage outputs that re-splits allowance. That step is a coordination point (shared inputs), but only between the two parties involved.
- **Reference:** https://mural.maynoothuniversity.ie/id/eprint/1732/1/C3PD2R2_0.pdf (accessed 2026-12-14). **Verified** (abstract, problem formulation, initialisation).

### 4.3 Kumar et al.: BwE (SIGCOMM 2015)
- "BwE: Flexible, Hierarchical Bandwidth Allocation for WAN Distributed Computing", SIGCOMM 2015 (London), pp. 1–14, DOI 10.1145/2785956.2787478. Alok Kumar et al. (Google). A **centralized**, hierarchical allocator with bandwidth functions, delegation policies, and periodic recomputation. Enforcement happens at hosts.
- **Relationship:** hierarchical delegation of a rate (parent allocates to children, children enforce) is the shape of a UTXO allowance tree. BwE's re-allocation is centralized and periodic, i.e. coordination by a single allocator, the analogue of an issuer/state UTXO.
- **Reference:** https://research.google/pubs/bwe-flexible-hierarchical-bandwidth-allocation-for-wan-distributed-computing/ (accessed 2026-12-14). **Partially verified** (metadata and abstract only; full author list not checked).

### 4.4 Quota/lease systems (e.g. Google "Doorman")
- No peer-reviewed or primary design document was found in this session, so this is **Unverified** and not used.

---

## 5. Coordination-avoidance follow-ups: is "dynamic sharing needs coordination" a theorem?

- **Covered in `linear-logic.md` §7.1–7.5:** Bailis Thm 1 and Claims 12–13, Whittaker & Hellerstein segmented I-confluence (escrow as a segmentation, coordinate only at segment changes), Bounded Counter (transfer of rights requires a message), Indigo reservations.
- **Answer:**
  - **Established (theorem):** a *shared* lower-bounded counter (remaining budget ≥ 0) under decrements is not I-confluent (Bailis Claim 13), so it cannot be maintained coordination-free (Bailis Thm 1).
  - **Established (constructive):** a *partitioned* budget is I-closed and hence coordination-free (Whittaker & Hellerstein Thm 1 applied to the additive invariant, `linear-logic.md` §7.10 Prop. D).
  - **Folklore / informal:** that **work conservation** (any single holder may use up to the whole unused global budget) requires communication. Raghavan et al. assert it informally (§4.1). The Bounded Counter paper states the availability consequence ("the rights owned by the unreachable DC become temporarily unavailable"). No paper was found that states and proves it as a theorem for rate limits. §6 gives a short proof in the Bailis model.

---

## 6. Static partition vs work-conserving sharing (our analysis; short proof)

**Setting.** n holders, a global sliding-window limit L per window of length W, and input-local validity (Lemma A, `linear-logic.md` §7.10). Each holder i can act using only the outputs it spends.

**Definition (work-conserving).** For every i and every history in which no holder j ≠ i has spent in the last W, holder i can spend L within one window.

**Proposition W.** No input-local rule set with pairwise input-disjoint holders is both safe (≤ L per window globally) and work-conserving, for n ≥ 2 and L > 0.
*Proof.* Consider the history where all holders are idle for W. By work conservation, holder 1 has a valid transaction t₁ spending L, and holder 2 has a valid transaction t₂ spending L, with disjoint inputs. By Lemma A, both confirm in the same window, giving 2L > L. ∎
This is Bailis Claim 13 in time-windowed form. It is an indistinguishability argument: holder i cannot tell "others idle" from "others about to spend" without reading their state, and reading means sharing an input.

**Corollary (the trade-off is a partition).** A safe input-local scheme gives holder i a guaranteed share `L_i` with `Σ L_i ≤ L`, and holder i's spend per window is ≤ `L_i` plus whatever was *transferred* to it by a transaction that co-spent an output of another holder (coordination). Static partition is coordination-free but not work-conserving. Work conservation needs transfers, as in C3P, Bounded Counter, and demarcation.

---

## 7. Bitcoin encodings: absolute vs relative timelocks (our analysis)

### 7.1 Sporadic-server encoding with BIP68 (relative timelock)
**BIP68 facts (verbatim):** "When the relative lock-time is block-based, it is interpreted as a minimum block-height constraint over the input's age." For time-based locks, "The mining date of the output is equal to the median-time-past of the previous block which mined it". 512-second granularity. A 16-bit value (`0x0000ffff` mask). The disable flag is bit 31. Source: https://github.com/bitcoin/bips/blob/master/bip-0068.mediawiki (accessed 2026-12-14). **Verified.**

**Construction (needs an introspection covenant; not expressible in today's Bitcoin Script without pre-signed trees).** Allowance a(o) ≥ 0 is carried by outputs, with total C at creation. A transaction that consumes allowance inputs with total `a_in` and authorizes an external spend `x ≤ a_in` must create:
- a **refill** output with allowance exactly x, whose allowance-spending path requires `T OP_CHECKSEQUENCEVERIFY` (block-based), and
- optionally an unlocked change output with allowance `a_in − x`.

Allowance can also be moved between holders by co-spending, provided total allowance is conserved and no transaction gives an immature allowance input's value to an output with a shorter remaining lock.

**Proposition S (sliding window; no accumulation).** For every height t, the total x confirmed in heights `(t − T, t]` is ≤ C.
*Proof.* Total allowance is conserved at C, because every rule preserves Σ a. A spend of x confirmed at height s creates a refill of x that BIP68 makes unspendable before height s + T > t. So at height t, all refills created in `(t − T, t]` are unspent, and their allowance (the sum of the x's) is part of the conserved total C. ∎
*Consequences.*
(i) In Le Boudec's terms, the confirmed spend process has arrival curve `C·v_{T,0}` (heights as time; up to the half-open block-granularity convention). This is the sub-additive closure of "≤ C in any interval of length ≤ T". By Prop. 1.2.2's caveat, it is **not** equivalent to an affine curve. It does imply `γ_{C/T, C}`, since `⌈t/T⌉ ≤ t/T + 1`.
(ii) **No accumulation and no expiry needed.** Allowance never grows beyond C, because refills return only what was consumed. This removes the non-monotone "cap/discard" problem of `linear-logic.md` §7.11: the token-bucket cap is replaced by a **conservation law** plus **relative re-maturation**, and both are input-local and monotone.
(iii) The safety argument is **global**: it uses only total conservation, so it holds whatever the split into independently spendable outputs. Split outputs are coordination-free (Lemma A). Rebalancing matured allowance is a co-spend, which is coordination, and is safe.
(iv) **GCRA form.** k unit-allowance lineages, each recreated with `CSV kT`, give arrival curve `k·v_{kT,0} ≤ γ_{1/T,k}`. That is conformance to GCRA(T, (k−1)T) by Cor. 1.2.1 (δ = 1, b = τ/T + 1 = k). Enforcing GCRA(T,τ) *exactly* needs a single tat, which is a single state output, i.e. serialization.
(v) **Refill timing differs from SS/seL4.** Bitcoin starts the timer at the spend's **confirmation** (BIP68 measures from the block that mined the refill output). SS starts it at **activation**, which is ≤ consumption. The Bitcoin variant replenishes later, which is conservative and safe. Mempool delay shifts the window but not the bound, because the bound is over confirmation heights.
(vi) **Refill fragmentation:** seL4 bounds the refill count and discards the excess. In UTXO, each refill is an output, so fragmentation costs fees and dust. Merging two refills is valid only once both are mature, which is the safe direction automatically.

### 7.2 Calendar tranches with absolute timelocks (CLTV)
Tranche k carries L and `CLTV start_k = k·W`. This is a jumping window / deferrable server:
- 2L can be spent in an arbitrarily short interval around `k·W` (§1.4, §3.2).
- Because script cannot express "now < T", unspent tranches **do not expire**. The worst-case burst at height t is `L·#{k : start_k ≤ t}` minus what was already spent, i.e. the cumulative envelope of `linear-logic.md` §7.11(ii). That is an arrival curve with **no** finite burst parameter over the horizon.
- Remedy: combine with §7.1. The conjunction `min(envelope, C·v_{T,0})` gives both a vesting schedule and a sliding-window burst cap, and both checks are input-local.

---

## 8. Mapping table

| Concept | Precise guarantee | Coordination needed? | Bitcoin analogue |
|---|---|---|---|
| Arrival curve α (Cruz 1991; Le Boudec Def. 1.2.1) | `R(t) − R(s) ≤ α(t−s)` ∀ s ≤ t (shift-invariant) | Spec only. Enforcement depends on the meter | Spec for confirmed spends vs height/MTP |
| Token bucket (σ,ρ) / leaky bucket (r,b) (RFC 2697/2698; Le Boudec Prop. 1.2.3) | Conformant traffic ≤ σ + ρ(t−s) in every interval | Yes if shared by independent spenders (single counter; Bailis Cl. 13) | **Shared state UTXO** carrying the counter. Time enters via nLockTime/CLTV as a lower bound only. Under-claiming elapsed time only hurts the spender, so it is safe (our observation). The overflow cap is implementable only inside that single state |
| GCRA(T,τ) / virtual scheduling (Le Boudec Def. 1.2.3, Prop. 1.2.4, Cor. 1.2.1) | ⇔ `k·v_{T,τ}` ⇔ spacing `t_{m+n} − t_m ≥ nT − τ` ⇔ leaky bucket (δ/T, (τ/T+1)δ) | Exact form: yes (one tat) | Exact: **shared UTXO**. Approximation: **k split UTXO lineages with relative timelock kT** ⇒ GCRA(T,(k−1)T)-conformant (§7.1 iv) |
| Minimum spacing (Prop. 1.2.1, τ=0) | ≤ 1 packet per T along a chain | No (per chain) | **Relative timelock (CSV T)** on the recreated output of a single lineage |
| Moving / sliding window (Berger et al. 1990) | ≤ L in every interval of length W ⇒ closure `L·v_{W,0}` | No, if allowance is partitioned (§7.1 iii) | **Split UTXOs + refill outputs with CSV W** (sporadic-server encoding, Prop. S) |
| Jumping / fixed calendar window (Berger et al. 1990) | ≤ L per calendar window. Any W-interval ≤ 2L, tight (§1.4) | No | **Absolute timelock (CLTV)** tranches. Worse than 2L because tranches do not expire (§7.2) |
| Deferrable server (Strosnider et al. 1995) | Full budget restored at fixed instants ⇒ "double hit" 2b | No (single kernel) | **CLTV** periodic tranches |
| Sporadic server (Sprunt et al. 1989; Stanovich 2010) | Replenish consumed amount at RT = activation + T. Schedulable like a periodic task (Thm 4). "≤ C in any interval ≤ T" (Lyons 2018) | No coordination with *other* holders. Single kernel per server | **Relative timelock (BIP68 CSV, from parent confirmation)** on refill outputs. Conservation + re-maturation (Prop. S) |
| seL4 MCS scheduling context (Lyons et al. 2018) | (C,T) capability. Refill list bounded, excess discarded (polling server at threshold 1) | Kernel serializes | Allowance outputs = refills. Output count = refill threshold. Early merge impossible |
| Static partition (1/N rule; Stanojević & Shorten init) | Σ ≤ Σ L_i = L, no communication | **No**. Not work-conserving (Prop. W) | **Split UTXOs** with fixed allowance |
| DRL GTB/GRD/FPS (Raghavan et al. 2007) | Approximate global token bucket. Over/undershoot during estimate staleness | **Yes** (gossip each estimate interval) | No hard-bound analogue. Closest is periodic rebalancing co-spends |
| C3P (Stanojević & Shorten 2008) | Σ C_i = C conserved. Neighbour transfers equalize loss | **Yes, pairwise/neighbour only** | **Co-spend of two lineage UTXOs** re-splitting allowance |
| Escrow / Bounded Counter / segmented I-confluence (see `linear-logic.md` §7) | Local decrement iff local rights suffice. Transfers need a message | Only for transfers / segment changes | Allowance-carrying split UTXOs + rebalancing transactions |
| BwE (Kumar et al. 2015) | Central hierarchical allocation, periodic recompute | Yes (central allocator) | Issuer / **shared state UTXO** issuing allowance to children |
| KeyKOS meters (see `capability-systems.md`) | Hierarchical CPU budget (Unverified semantics) | Kernel serializes | Allowance tree. Kernel replaced by conservation rule |

---

## 9. Linear / bounded resource logics (brief)

- **Girard, Scedrov, Scott, "Bounded linear logic: a modular approach to polynomial-time computability",** *Theoretical Computer Science* 97(1):1–66, 1992. Resource bounds are built into the exponentials, so that the typable functions are exactly the polynomial-time ones (per the abstract). **Partially verified** (metadata via researchr/Utah TCS bib and the hosted PDF header; the content claim is abstract-level; the bounded-exponential syntax `!_x A` is from memory, **Unverified**). URL: https://www.site.uottawa.ca/~phil/papers/BLL.1992.pdf ; https://researchr.org/publication/GirardSS92/bibtex (accessed 2026-12-14).
  - **Relationship:** bounded exponentials index a resource by *how many times* it may be used. They have no time dimension. A "rate" type would index by (count, window), and no such logic was found.
- **Hofmann's resource-aware type systems, resource-aware session types, "time-bounded capabilities":** not investigated this session. **Unverified/omitted.**
- **Closest "rate-limited capability" found:** the seL4 scheduling context (§3.3), a kernel object whose authority is (C, T) with sporadic-server refills.

---

## 10. Unresolved uncertainties

1. ITU-T I.371 and ATM Forum TM 4.0 GCRA text, edition years and clause numbers: not retrieved (**Unverified**). The GCRA semantics used here rest on Le Boudec & Thiran.
2. Cruz 1991 exact (σ,ρ) definition wording: full text not read. The equivalent statement in Le Boudec is verified.
3. Le Boudec & Thiran LNCS 2050 print year (2001) not seen on the online version. The "concave piecewise-linear" clause for parallel buckets was only partially read.
4. Stanovich et al. (RTAS 2010) corrected sporadic-server rules: the PDF was blocked (403), so the correction's content is Unverified. Only its existence and pages are known, via citing papers.
5. Sprunt et al. 1989 *journal* version was not read. The quotes come from the SEI technical report (CMU/SEI-89-TR-011); the journal version is assumed equivalent.
6. Strosnider et al. 1995 full text not read. The "double hit" statement is quoted from the SPR paper; SPR's venue (RTAS 2025) is inferred from the file name.
7. Berger et al. GLOBECOM 1990 pages and DOI not seen. Rathgeb 1991 conclusions come from secondary snippets.
8. No peer-reviewed *networking* source found that states "fixed window admits 2× the limit". The available ones are a 2026 arXiv preprint (Guan) and the Cloudflare blog. The peer-reviewed analogue is the deferrable-server double hit. The 2× bound itself is elementary (§1.4).
9. "Work-conserving hard global limit requires coordination" is **not** found as a published theorem. Prop. W (§6) is our derivation in the Bailis model.
10. BwE full author list and details; Google Doorman (no primary source); Hofmann / resource-aware session types (not investigated).
11. Raghavan et al. DOI not seen. Conservation of Σ C_i in C3P is our derivation from the update rule, not a statement in the paper.
12. Prop. S (§7.1) assumes a covenant able to enforce the refill output's script, allowance amount and CSV. It is a design claim, not a statement about deployed Bitcoin. Fee, dust and mempool-pinning effects are not analysed.
