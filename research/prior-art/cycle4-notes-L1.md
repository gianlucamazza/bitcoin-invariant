# Cycle 4, track L1: BitGuard versions, B'SST, Miniscript timelock scope, and the Script-synthesis search

Access date for every URL: **2026-12-15**. BibTeX keys in `[brackets]` refer to `cycle4-L1.bib` (prefix `syn-`).
This file adds to `program-synthesis.md` and does not replace it. Where the two disagree, this file
names the section of `program-synthesis.md` it corrects.

## How each source was checked

Every entry carries one of these labels. Nothing below goes beyond the label.

- **Read-PDF:** I downloaded the PDF, extracted the text with `pdftotext`, and read the quoted
  passages myself.
- **Read-page:** I fetched the primary web page or README. For pages marked "(raw)", I read the
  raw HTML or Markdown myself. For pages marked "(fetch tool)", a summarizing fetch tool read
  the page.
- **Read-source:** I cloned or downloaded the source file and read the quoted lines myself.
- **Metadata-only:** search-result snippets only. Technical claims taken from them are
  **Unverified**.

The two relevance questions asked of every source are:

- **(R1)** trace-level synthesis of Bitcoin protocols for temporal invariants;
- **(R2)** automated minimal-primitive discovery.

---

## 1. BitGuard: IACR ePrint 2024/1768 [syn-liu2024pushbutton], [syn-liu2025programmable]

### 1.1 Sources and check labels

| Source | URL | Label | Result |
|---|---|---|---|
| ePrint abstract page | https://eprint.iacr.org/2024/1768 | Read-page (raw HTML) | HTTP 200 |
| ePrint PDF | https://eprint.iacr.org/2024/1768.pdf | none | **HTTP 403** |
| ePrint version list | https://eprint.iacr.org/archive/versions/2024/1768 | none | **HTTP 403** |
| Open Cryptology mirror page | https://opencryptology.org/2024/1768 | Read-page (raw HTML) | HTTP 200. Lists 3 PDFs |
| Mirror PDF, version 1 | https://opencryptology.org/2024/1768/versions/20241030T163330Z.pdf | Read-PDF | 23 pages |
| Wayback copy of the same version | https://web.archive.org/web/20241030163330id_/https://eprint.iacr.org/2024/1768.pdf | Read-PDF | Same SHA-256 as the mirror copy |
| Mirror PDF, version 2 | https://opencryptology.org/2024/1768/versions/20241111T104912Z.pdf | Read-PDF | 23 pages |
| Wayback copy of the same version | https://web.archive.org/web/20241111104912id_/https://eprint.iacr.org/2024/1768.pdf | Read-PDF | Same SHA-256 as the mirror copy |
| Mirror PDF, latest | https://opencryptology.org/2024/1768/versions/20260428T172000Z.pdf | Read-PDF | 26 pages |
| BitGuard blog post | https://paragraph.com/@ithmz.eth/introducing-bitguard-a-formal-verification-tool-for-bitvm-implementations | Read-page (fetch tool) | HTTP 200 |
| Source repository named in versions 1 and 2 | https://github.com/RiemaLabs/pomelo | GitHub API | **404**: not public, or no longer at that address |

**Byte identity:**

- Version 1 (mirror and Wayback): SHA-256 `6b451030…1728`.
- Version 2 (mirror and Wayback): SHA-256 `3384093a…303e`.
- Latest version (mirror): SHA-256 `8a34cc4c…3330`.

The latest-version PDF could **not** be compared with ePrint's own copy, which returned 403. Its title, author list
and abstract match the ePrint HTML page word for word.

### 1.2 Exact title, authors, history

**The current title is verified:** *Programmable Bitcoin Verification via Synthesis-Aided Lifting*
(ePrint page and latest PDF). The owner-supplied title is correct **for the current version
only**.

**Versions 1 and 2 had a different title:** *Push-Button Verification for BitVM Implementations*
(Read-PDF).

**Authors:**

- **Latest version (12 authors):** Hanzhi Liu, Jingyu Ke, Hongbo Wen, Luke Pearson, Robin Linus,
  Lukas George, Manish Bista, Hakan Karakuş, Domo, Junrui Liu, Yanju Chen, Yu Feng. This list
  comes from the ePrint page, its BibTeX export, and the PDF.
- **Versions 1 and 2 (11 authors):** the same list **without Luke Pearson** (Polychain Capital).
  Luke Pearson was added in the latest version.
- **Affiliations** as printed in the PDFs: Nubit, UC Santa Barbara, ZeroSync, Stanford, Alpen
  Labs, Chainway Labs, Layer 1 Foundation, and Polychain Capital (latest version only).

**ePrint metadata** (from the HTML page):

| Field | Value |
|---|---|
| Category | Implementation |
| Publication info | "Preprint" |
| License | CC BY |
| Keywords | BitVM, Bitcoin Script, Formal Verification, Program Synthesis |
| History | "2024-10-30: received"; "2025-07-22: last of 4 revisions" |

No peer-reviewed venue is stated anywhere I read. **Venue: none, preprint only.**

**Version reconciliation:**

| Version (mirror timestamp) | Embedded PDF creation date | Title | Benchmarks | Solved | Mean time | Timeout | Bugs reported |
|---|---|---|---|---|---|---|---|
| v-a: 2024-10-30 16:33Z | 2024-10-30 | Push-Button Verification for BitVM Implementations | **98** (85 BSE + 13 BSV) | **92 (94 %)**: 92 safe, 0 unsafe, 6 unknown | **1.36 s** | 10 min | Fig. 1 shows the `is_positive` bug. Table 2 has 0 "unsafe" verdicts |
| v-b: 2024-11-11 10:49Z | 2024-11-01 | same | same: 98 / 92 (94 %) | same | 1.36 s | 10 min | same |
| v-c: mirror timestamp 2026-04-28 (a mirror capture date, not a revision date) | **2025-07-22**, which matches ePrint's "last revision" | Programmable Bitcoin Verification via Synthesis-Aided Lifting | **104** (63 BVM + 11 BSV + 30 MBB) | **91 (88 %)**: 86 safe (83 %), 5 unsafe (5 %), 13 unknown (12 %) | **23.57 s**, of which synthesis averages 1.49 s | 15 min | "5 previously unknown vulnerabilities, with all of them confirmed by the developers": 1 `is_positive`-type bug, 4 canonical-encoding bugs in MBB |

How the v-c success rate is defined, verbatim: "solves 91 (88%) of them, with 86 (83%) proven safe (✔) and 5 (5%) having counterexamples found, i.e., proven unsafe (✕)". The 88 % in the abstract therefore counts **both** safe and unsafe verdicts. It is not "88 % verified correct".

How v-a and v-b differ: I diffed the two texts. The visible changes are reference numbering, layout, and one author's contact
email. The figures are identical.

**A version is missing:**

- ePrint says "last of 4 revisions", but the mirror lists only 3 PDFs.
- Whether a fourth text exists between 2024-11 and 2025-07, and what figures it reports, is
  **Unverified**: the ePrint version list returned 403.

**Benchmark sources:**

| Versions | Abbreviation | Repository |
|---|---|---|
| v-a/v-b | BSE | `github.com/BitVM/rust-bitcoin-scriptexec` |
| v-a/v-b, v-c | BSV | `github.com/Bitcoin-Wildlife-Sanctuary/bitcoin-circle-stark` |
| v-c | BVM | `github.com/BitVM/BitVM/tree/main/bitvm/src` |
| v-c | MBB | `github.com/BitVM/rust-bitcoin-m31-or-babybear` |

### 1.3 The conflicting figures, reconciled

Every figure is listed below with its source. None is preferred silently.

| Figure | Source | Status |
|---|---|---|
| 98 benchmarks, 94 %, "within seconds" | ePrint versions v-a and v-b (2024-10-30, 2024-11-11), abstract and Table 2 | **Verified (Read-PDF)**. This is the "ePrint snippet" figure in `program-synthesis.md` §2.3 |
| 78 benchmarks, 83 %, 12.55 s average | Blog post by "ithmz.eth", datePublished 2024-11-22T15:12:50Z | **Verified as what the blog says (fetch tool).** It matches **no** ePrint version I read. The blog cites neither the ePrint nor a repository. It may reflect the missing fourth revision or an internal draft. That is **Unverified** |
| 104 benchmarks, 88 %, 23.57 s average, 5 vulnerabilities | Current ePrint abstract and latest PDF (embedded date 2025-07-22) | **Verified (Read-page, Read-PDF)**. The owner's figures match exactly |
| 83 % | v-c Table 2: the share of the 104 benchmarks **proven safe** (86/104) | A coincidence with the blog's 83 % (of 78). The two are not the same measure |

**Correction to `program-synthesis.md` §2.3 and §5 item 1:** title, authors and the source of
each figure are now resolved as above. The page and PDFs are no longer blocked by the 403,
thanks to the mirror and Wayback copies.

### 1.4 What it synthesizes

The direction is **script → DSL lifting**, not policy → script. Quotes from v-c:

> "bitguard automatically (i) lifts raw script into a semantics-preserving, register-based DSL
> and (ii) detects repetitive slices that mimic batch operations (map, fold, filter, Merkle-proof
> checks). Each slice is replaced with a single higher-order combinator whose behavior is captured
> by an axiom … A counter-example-guided inductive synthesis loop ensures every transformed
> fragment remains equivalent to its original script."

How the pipeline works:

- The synthesized object is a program in the DSL G that is equivalent to a given Script
  fragment, plus loop-invariant summaries built from templates (v-a and v-b: "loop invariant
  predicates"; v-c: axiomatized combinators).
- The specification is the Script fragment itself, used as the reference implementation.
- The user writes a separate functional-correctness spec (pre- and postconditions), which is
  checked at the DSL level.

**Implementation:**

| Item | v-a/v-b | v-c |
|---|---|---|
| Language | Racket/Rosette | Rosette |
| Solver | Bitwuzla 0.4.0 | Bitwuzla 0.4.0 |
| Encoding | bit-vector theory | bit-vector theory |
| Size | "2,574 lines of Racket code" | same |
| Source claim | "available as open-source software on GitHub" (`RiemaLabs/pomelo`) | does not repeat the GitHub link |
| Baseline | | an ablation with cvc5 and cvc5-ff |

The `RiemaLabs/pomelo` link returns 404 today (§1.1).

**Guarantee, verbatim:** "Theorem 5.3 (Soundness of Verification via Synthesis-Aided Lifting)",
followed by "Proof Sketch.". The theorem is conditional: "assuming the equivalence checker used
by the Lift is sound and complete within the considered input domain."

- **Label: proof sketch** of a conditional soundness claim.
- Cryptographic primitives are uninterpreted functions with axioms. For example, hashes are
  "modeled as injective functions".
- Big integers are modelled with symbolic limbs.

**What the paper covers, from text search of all three versions:**

- The text does **not** discuss modelling `CHECKSIG`, `CHECKLOCKTIMEVERIFY` or
  `CHECKSEQUENCEVERIFY`. `CHECKSIG` appears only in the P2PKH illustration, and "locktime" never
  appears.
- The benchmarks are arithmetic, elliptic-curve, field and Merkle components.
- So there is **no evidence** that the tool handles timelocks or transaction context. Whether it
  can is **Unverified**.

**A claim about other tools, verbatim from v-c (line ~1252 of the text extraction):** "Since there is no publicly available tool for verification of
Bitcoin scripts". This is the authors' own claim, made to justify their baseline. Two tools in
this file existed before it: B'SST (public since 2023-07, §2) and Chaussette (open source, 2023,
§4).

### 1.5 Relevance

- **(R1) Low.** BitGuard verifies the functional correctness of **straight-line computational
  Script** (BitVM arithmetic). It has no notion of a transaction sequence, a chain of UTXOs,
  time or timelocks. The synthesis it does is equivalence-preserving lifting, not construction
  from a temporal spec.
- **(R2) None.** It does not search over opcode sets. It only shows that CEGIS with an SMT
  equivalence oracle scales to large Script fragments, which is a methods data point for a
  CEGIS verifier.
- **Citable as:** "the only Bitcoin-Script work found that uses CEGIS". The figures must be cited
  **per version**, as in §1.2.

---

## 2. B'SST: Bitcoin-like Script Symbolic Tracer [syn-petukhov2023bsst]

### 2.1 Sources and check labels

| Source | URL | Label |
|---|---|---|
| Repository | https://github.com/dgpv/bsst | Read-source (shallow clone at HEAD `150e60302d3d277947f55aacad135fc372987719`) |
| README | https://github.com/dgpv/bsst/blob/main/README.md | Read-page (raw, all 849 lines) |
| Release notes, `pyproject.toml`, `LICENSE.md` | same repository | Read-source |
| GitHub API metadata | `gh api repos/dgpv/bsst` | Read-page (raw JSON) |
| PyPI | https://pypi.org/pypi/bsst/json | HTTP 404: **not on PyPI** under the name `bsst` |

### 2.2 Facts

| Item | Value | Source |
|---|---|---|
| Author | Dmitry Petukhov. README: "Copyright (c) 2023 Dmitry Petukhov"; `pyproject.toml` author entry | README, `pyproject.toml` |
| Licence | **GNU AGPL v3** ("or (at your option) any later version"). Changed to AGPL in 0.1.4. Contains MIT-derived SHA-256 and RIPEMD-160 code. GitHub reports `NOASSERTION` | `LICENSE.md`, release notes, README |
| Language / runtime | Python ≥ 3.10. Core is a single file, `bsst/__init__.py` (11,122 lines), standard library only | README, `pyproject.toml` |
| Optional dependencies | `z3-solver` from PyPI. The secp256k1 C library, loaded through ctypes, for checking static public keys | README |
| Install | **git clone** and run `./bsst-cli`, or copy `bsst/__init__.py`. No PyPI package | README "Installation" |
| Version | `VERSION = "0.1.4"`. Tags v0.1.0 … v0.1.4. No GitHub releases | source, API |
| Latest commit | HEAD `150e603` "Change license to AGPLv3; Update version to 0.1.4", authored 2024-09-09. The previous commit `db3fcc5` "Fix invalid f-syntax in ConstrainedValue class" is also dated 2024-09-09. `pushed_at` 2024-09-09T10:25:06Z | `git log`, API |
| Created | 2023-07-17. 35 stars. Not archived | API |
| Maintenance | **No commits for about 15 months** before the access date. Single author. The only API is the CLI; the README says module internals are "arbitrary and subject to change" | API, README |

### 2.3 What it analyses

From the README:

- "Symbolically executes the opcodes, tracks constraints that opcodes impose on values they operate on, and shows the report with conditions that the script enforces, possible failures, possible values for data".
- "Supports Bitcoin script and Elements script".
- The Elements interpreter is the reference, and B'SST "will obviously never be a 100%, consensus-correct, match".

**Script versions:** `--sigversion` is one of `base`, `witness_v0`, `tapscript`. The **default is
`tapscript`**.

**`CHECKSIG` and `CHECKSIGVERIFY` modelling** (source lines 7837–7895 and 3261–3291):

- The result is an uninterpreted Z3 function `checksig(sig, pub, hashtype)`, plus an axiom: if
  the result is 1, no other `(pub, hashtype)` validates the same signature.
- In tapscript, the public key gets x-only constraints and the signature gets Schnorr size and
  hashtype constraints. An empty signature fails `CHECKSIGVERIFY`, and NULLFAIL applies.
- The code has `# TODO: examine SIGHASH flags`. The **message being signed, the sighash
  semantics, and the transaction commitment are not modelled.**
- Without Z3 these constraints are skipped (`if not env.z3_enabled: return`).
- `CHECKSIGADD` exists, for tapscript.

**`CHECKLOCKTIMEVERIFY` (CLTV)** (source lines 6870–6902): it models the 5-byte operand,
operand ≥ 0, the height/time type match against `nLockTime`, operand ≤ `nLockTime`, and input
`nSequence` ≠ `0xffffffff`. That matches Bitcoin Core's three checks. I compared it by reading
both sources; nothing was executed.

**`CHECKSEQUENCEVERIFY` (CSV)** (source lines 6904–6945): it models the 5-byte operand,
operand ≥ 0, the operand's disable flag (CSV becomes a no-op), the type match, and the masked
comparison. **I found two deviations from Bitcoin Core** by reading Core `master`,
`src/script/interpreter.cpp` (lines 571–600 and `CheckSequence` lines 1796–1830; last commit to
that file `7ec6081eca`, 2026-11-29; Read-source):

1. **The transaction-version check happens too early.** B'SST applies `tx_nVersion >= 2`
   unconditionally, *before* testing the operand's disable flag. Core `break`s on the disable
   flag before `CheckSequence`, which is where the `version < 2` check lives. B'SST therefore
   over-constrains, rejecting valid contexts, when the operand has bit 31 set.
2. **The input's own disable flag is never checked.** Core's `CheckSequence` fails if
   `txToSequence & SEQUENCE_LOCKTIME_DISABLE_FLAG`. B'SST masks `txToSequence` with
   `TYPE_FLAG | MASK` only, and I found no other constraint on bit 31 of the input's `nSequence`
   (searched for every `nSequence` / `DISABLE_FLAG` use). B'SST therefore under-constrains: it
   could report a spending context as valid when its input `nSequence` has bit 31 set, which
   Core rejects.

Both points come from **source reading only (empirical observation by inspection)**. They were
not confirmed by running B'SST with Z3, because Z3 is not installed and installing it was out of
scope. **Unverified as an executed behaviour.** They are not reported upstream (AGENTS.md
rule 6).

**Covenant opcodes:**

| Opcode | Present? | Details |
|---|---|---|
| `OP_CHECKTEMPLATEVERIFY` | **No** | No hit for `CHECKTEMPLATEVERIFY` or `0xb3`. In Bitcoin mode `0xb3` would be an unmodelled upgradable NOP |
| `OP_CAT` | Yes, Elements only | Opcode table tags it `('elements', 'base', 'tapscript')`. `--explicitly-enabled-opcodes` can force it on in Bitcoin mode, but whether its semantics then match BIP 347 is **Unverified** |
| `OP_CHECKSIGFROMSTACK(VERIFY)` | Yes, Elements only | Codes `0xc1`/`0xc2` with Elements semantics: a separate uninterpreted `checksigfromstack` function. This is **not** BIP 348's tapscript CSFS (different opcode assignment). Compatibility is **Unverified** |
| Elements introspection opcodes | Yes, `--is-elements=true` | Amounts and outputs are visible only through these |

**Stated omissions** (README "Assumptions and omissions", verbatim items):

- "`CODESEPARATOR` is not modelled, and treated as NOP".
- "`OP_SUCCESS` and 'upgradeable NOPs' are not modelled".
- The script size limit is not modelled.
- DERSIG, CLTV and CSV flags are assumed always on.
- SIGPUSHONLY, CONST_SCRIPTCODE, DISCOURAGE_*, P2SH, WITNESS and TAPROOT flags are not modelled.
- LOW_S is checked only for statically known signatures.

The README also disclaims: "it cannot guarantee that there are no problems … For some type of
problems, the analysis algorithm just cannot detect them at all." Model values are "possible"
values whose modelling "is not perfect, sometimes incomplete". With Z3, "failure report may give
several possible causes … Some of them may be false positives".

**How it uses Z3:**

- It is optional, with `--z3-enabled=false` as the default.
- When enabled, Z3 tracks value constraints, checks enforcements for being "always true", and
  generates model values for witnesses and transaction fields.
- It also samples arguments for dynamic stack access (`PICK`, `ROLL`, `CHECKMULTISIG`), up to
  `--max-samples-for-dynamic-stack-access` (default 3). Paths beyond that cap are reported as
  "not explored".
- Solver attempts have a timeout (default 5 s), randomized restarts and a maximum number of tries.
  `--exit-on-solver-result-unknown=true` is the default. If it is set to false, "the analysis
  might not be correct, because the assertions of the unsolved case will be ignored".
- `--is-miner` switches between consensus-only and policy contexts.

### 2.4 Smoke run (empirical observation, not a correctness check)

The run used the shallow clone at `150e603`, Python 3.14.10, **Z3 disabled** (default), and
`--sigversion=tapscript`. Input:

```
$pk CHECKSIGVERIFY
144 CHECKSEQUENCEVERIFY DROP
1
```

Report: one valid path (`[Root]`), with these enforced constraints:

- `CHECKSIG(wit0, $pk) @ 1:L1`
- `CSV(144) @ 3:L2`
- `1 @ END`

It used 1 witness, and the stack result was `<result> = 1`. So the tool runs on the leaf shape
we care about with the standard library alone. Without Z3, it lists *which* checks are enforced
but produces no transaction-field model values and no satisfiability verdicts.

### 2.5 Can it serve as an independent checker that a leaf accepts *exactly* a stated set of witnesses and contexts?

**Partially. It cannot serve as a certificate.**

**For:**

- It is independent of our code (different author, language and model).
- It enumerates every IF path of a loop-free script, and reports per-path enforced constraints
  over named witnesses and transaction fields.
- With Z3 it can show that a constraint is "always true" or that a value has only one possible
  value.
- That is enough to cross-check the *shape* of the acceptance condition, for example
  `sig valid ∧ CSV(n)` and nothing else, as H28 already plans: "B'SST's reported conditions are
  recorded".

**Against an "exactly" claim:**

1. It states that it does not guarantee completeness, and that its match with the reference
   interpreter is not exact (README).
2. **The two CSV deviations in §2.3 bear directly on CSV leaves.** The second one would make an
   "exact context set" statement wrong for inputs whose `nSequence` has bit 31 set.
3. Signatures are uninterpreted, and sighash and message are not modelled. "Accepts exactly the
   valid signatures" is therefore an abstraction, not a cryptographic statement.
4. `OP_SUCCESS`, `CODESEPARATOR` and the script size limit are not modelled. Neither are taproot
   control-block and annex handling: the TAPROOT flag is listed as unmodelled.
5. There is no machine-readable certificate. The output is a human-readable report, and the
   Python API is explicitly unstable.
6. It has had no maintenance since 2024-09.

**Recommended use in the repository:** keep B'SST as a recorded *cross-check* (as H28 does), not
as an oracle. The authoritative "exactly" check for deployed opcodes stays the regtest Bitcoin
Core differential (H28). The §2.3 CSV deviations should be expected to show up as B'SST
discrepancies at `nSequence` values with bit 31 set. If H28's boundary set is extended, those
values are a natural addition. Adding them is a pre-registration change, so it would have to be
done explicitly, **not** silently (AGENTS.md rule 7).

### 2.6 Relevance

- **(R1) Low to medium, as a verifier.** It analyses one script against one spending
  transaction. It has no multi-transaction traces or temporal properties, and no synthesis.
- **(R2) None.** It does not search over primitives.

---

## 3. Miniscript policy compiler: scope beyond `program-synthesis.md` §2.1 [syn-bip379-c4], [syn-rustminiscript-concrete]

### 3.1 Sources

| Source | URL | Label |
|---|---|---|
| BIP 379, raw | https://raw.githubusercontent.com/bitcoin/bips/master/bip-0379.md | Read-source. Last commit touching the file: `a7f91321f2`, 2026-11-17 |
| rust-miniscript `src/policy/concrete.rs` | https://raw.githubusercontent.com/rust-bitcoin/rust-miniscript/master/src/policy/concrete.rs | Read-source. Repository HEAD `adf262b349`, 2026-10-22. Latest tag `miniscript-13.2.0`. Licence CC0-1.0 per the GitHub API |

### 3.2 New findings

- **BIP 379 status is resolved.** The header reads `Status: Deployed`, `Type: Specification`,
  `Assigned: 2023-10-10`, `Requires: 380`. The authors are Wuille, Poelstra, Kanjalkar, Poinsot
  and Chow. This resolves `program-synthesis.md` §5 item 2 in favour of "Deployed", as of the
  2026-11-17 revision of the file.
- **Timelock scope** (BIP 379 translation table and type rules):
  - `older(n)` = `<n> CHECKSEQUENCEVERIFY`, with semantics "nSequence ≥ n (and compatible)".
  - `after(n)` = `<n> CHECKLOCKTIMEVERIFY`, with semantics "nLockTime ≥ n (and compatible)".
  - Both require `1 ≤ n < 2^31`, so the CSV disable bit cannot be expressed.
  - Both have type `B` with property `z`. Their satisfaction and dissatisfaction witnesses are
    empty (none and empty respectively).
- **Timelock mixing:**
  - Inside `and` combinators, and `thresh` with k ≥ 2, height-based and time-based locks of the
    same kind (absolute/absolute or relative/relative) must not appear together. Mixing absolute
    with relative is always legal.
  - The `k` property marks "no timelock mixing". The guarantees are stated "assuming the
    resource limits are respected and there is no timelock mixing".
  - rust-miniscript rejects such policies with
    `PolicyError::HeightTimelockCombination` ("Cannot lift policies that have a heightlock and
    timelock combination").
- **Timelocks need a signature.** The non-malleable satisfaction algorithm says: "if any
  timelocking is used in the script but the result does not have the HASSIG flag, also fail".
  rust-miniscript's `compile_tr` returns `CompilerError::TopLevelSigless` or
  `ImpossibleNonMalleableCompilation` when the policy is not safe and non-malleable. A pure
  timelock policy such as `older(144)` alone therefore cannot be compiled non-malleably.
  - I read this from the error paths in the code.
  - I did not run the compiler, so whether every sigless timelock policy is rejected is
    **Unverified** beyond these code paths.
- **Outputs and amounts: none, as expected.**
  - BIP 379 has 0 occurrences of "amount" or "outputs".
  - The policy `enum` (`Unsatisfiable`, `Trivial`, `Key`, `After`, `Older`, `Sha256`,
    `Hash256`, `Ripemd160`, `Hash160`, `And`, `Or`, `Thresh`) has no output, amount or
    introspection terminal.
- **Optimality claims, new:**
  - BIP 379 lists "finding the most economical script" as *nontrivial* (Motivation). It does
    not claim the compiler achieves it.
  - The "optimal satisfaction" in BIP 379 is the *witness* choice for a fixed script: "return
    the smallest one (in terms of witness size)". It is not about script optimality.
  - In rust-miniscript, `compile_tr` builds "a Huffman Tree … which optimizes over the
    probabilitity of satisfaction for the respective branch in the TapTree" and points to a gist
    and `doc/Tr compiler.pdf` for why this is "*cost-efficient*". Neither was read, so the claim
    is **Unverified**.
  - `compile_tr_private_experimental` does "root-level disjunctive" enumeration "until
    exhaustive root-level enumeration or limits exceed".
  - Leaf weights use `PositiveF64`, i.e. **floating-point probabilities**. That is fine for their
    tool, but any differential test against our integer cost model (AGENTS.md rule 4) must map
    them to integers outside the comparison.
  - The source comment says And/Or are currently binary: "Eventually we would like to extend
    these to be n-ary".

### 3.3 Relevance

- **(R1) Low.** Miniscript covers single-spend leaf conditions (keys, hashes, `after` and
  `older`). It has no successor-transaction or trace semantics.
- **(R2) None.** Its fragment set is fixed and contains no covenant or amount primitive, so it
  cannot express any invariant that depends on outputs. That confirms §2.1.
- **Useful as a differential baseline** for leaves over {sig, `older`, `after`} only, as H28
  plans.

---

## 4. Search for other Bitcoin Script synthesizers or superoptimizers published since 2023

Search method: the WebSearch tool on 2026-12-15, US results. Each query, with what came back:

| # | Query | Mode | Bitcoin-specific synthesis or superoptimization hits |
|---|---|---|---|
| 1 | `Bitcoin Script synthesis tool spending policy synthesize script SMT 2024 2025` | extended | None. Only policy-to-Miniscript front ends: `deyman12/miniscript-policy`, `adyshimony/miniscript-studio` (built on rust-miniscript), and tutorials |
| 2 | `Bitcoin Script superoptimizer tapscript` | standard | None. Background only: BIP 441, the Russell/Moik "BIP Quartet" thread, the Tr compiler PDF |
| 3 | `"Bitcoin Script" "program synthesis" arXiv 2025` | standard | ePrint 2024/1768 only. Also Bithoven (arXiv 2601.01436, a compiler; already in `script-expressibility.md` §1.17) and ePrint 2025/912 (zkSNARK constraints, not synthesis; Metadata-only) |
| 4 | `automatic synthesis Bitcoin covenant script from specification CEGIS OR enumerative OR "SyGuS"` | extended | None. Only generic synthesis papers came back |
| 5 | `"Bitcoin Script" optimizer OR superoptimization OR "shortest script" stack sequences BitVM 2024 2025` | extended | scriptmin (BSV, already §2.2). BitVM's `rust-bitcoin-script` has an opt-in peephole optimizer, `compile_optimized()`; issue #16 reports an unsound fold of `X DUP EQUAL` windows (Metadata-only, **Unverified**). There are hand-optimization PRs for BitVM BLAKE3/SHA-256 scripts (Metadata-only) |
| 6 | `formal verification Bitcoin Script SMT tool 2025 tapscript symbolic execution` | standard | Verifiers, not synthesizers: ePrint 2024/1768; Klomp & Bracciali (already §2.4); **Chaussette** (below); Agda weakest-precondition work (arXiv 2203.03054, Metadata-only); Bitcoin Trace-Net (arXiv 2007.07528, Metadata-only) |

**Result: not found.** I found no tool or paper published since 2023 that *synthesizes* Bitcoin
Script from a specification by search, or that *superoptimizes* BTC (not BSV) Script, apart from:

- the Miniscript compilers and their front ends (policy → Miniscript, heuristic);
- peephole optimizers such as BitVM's `rust-bitcoin-script` `compile_optimized()`.

A peephole optimizer is a rewrite-rule optimizer, not a superoptimizer. Its soundness is
questioned in its own issue tracker (Metadata-only).

This is an absence-of-evidence statement from 6 queries. It is not proof of absence.

**One new verifier was found** [syn-jacquot2023chaussette]:

- *Chaussette: A Symbolic Verification of Bitcoin Scripts*, Vincent Jacquot and Benoit Donnet
  (Université de Liège).
- URL: https://orbi.uliege.be/bitstream/2268/305862/1/paper.pdf. Read-PDF, first 2 pages only.
  The PDF creation date is 2023-08-17.
- What it does: symbolic execution searching for "transactions that permit to redeem the money
  without being the legitimate owner". It measured how many scripts were vulnerable over the
  full chain history "up to Feburary, 4th 2023", and the tool is released open source.
- Venue, year of publication and tapscript coverage are **Unverified**.
- **(R1) low** (one script, one spend). **(R2) none.**

---

## 5. Summary of corrections and open items

1. **BitGuard / ePrint 2024/1768**
   - Current title: *Programmable Bitcoin Verification via Synthesis-Aided Lifting*. The 2024
     versions were titled *Push-Button Verification for BitVM Implementations*.
   - 12 authors, first author Hanzhi Liu, last author Yu Feng. Preprint, CC BY.
   - Figures by version: **98 / 94 % / 1.36 s** (Oct–Nov 2024); **104 / 88 % solved (83 % proven
     safe + 5 % proven unsafe) / 23.57 s / 5 vulnerabilities** (2025-07-22). The blog's **78 /
     83 % / 12.55 s** matches no version I read.
   - Fourth revision not seen: **Unverified**.
   - Source repository `RiemaLabs/pomelo`: 404.
   - Supersedes `program-synthesis.md` §2.3 and §5 item 1.
2. **BitGuard direction:** script → DSL lifting by CEGIS, followed by SMT verification. It does
   not generate scripts, and there is no evidence that it models timelocks or signatures.
3. **B'SST:**
   - AGPL-3.0 or later, Python ≥ 3.10, standard library only, Z3 optional.
   - git-clone install, not on PyPI. v0.1.4, last commit 2024-09-09.
   - Tapscript is the default. It models CLTV and CSV. CHECKSIG is uninterpreted with no
     sighash. There is no CTV, and CAT/CSFS exist only with Elements semantics.
   - It is a usable *cross-check*, not an exact-acceptance oracle.
   - Two CSV modelling deviations from Bitcoin Core were found by source reading
     (**unexecuted**).
4. **BIP 379** is `Deployed` (resolves `program-synthesis.md` §5 item 2).
   - Miniscript has no output or amount terminals.
   - Timelocks require a signature for non-malleable compilation (code paths read, not
     executed).
   - The compiler's Huffman TapTree "cost-efficient" claim is **Unverified**.
5. **No BTC Script synthesizer or superoptimizer since 2023** was found (6 queries).
