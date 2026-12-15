# EXP-009 (revised): expressibility of temporal budgets across Script targets

Status: 2026-12-15. **Analytical** — no script was executed against an interpreter; no regtest.
Spec text: `spec-extracts.md` (quotes from BIP 443/440/441/346/341/342/141/65/112 and Elements
`tapscript_opcodes.md`, accessed 2026-12-14). Byte counts are **hand estimates** from those specs,
labelled *est.*; they are not measured.

## 1. Properties to express

| Id | Property | Needs |
|---|---|---|
| S | Spacing: next withdrawal ≥ `D` blocks after the previous one (T8) | CSV + forcing the successor's script |
| A | Amount cap: withdrawal `w ≤ B` | read/compare an output amount (or fix it by signature/template) |
| V | Value conservation: successor gets `input − w` (fees exogenous) | amount accounting across in/out |
| R | Relative-age refill `min(cap, tok + r·g)` (T7) | amounts + multiplication + state in the successor |
| P | Split/merge with conserved `b`/rate/cap (T7, T8′) | cross-input summation + per-output state |
| U | Unbounded lifetime (no pre-enumerated depth) | recursion (a covenant that re-commits to itself) |

## 2. Targets

### A. Deployed Script (tapscript, CLTV/CSV, no covenant)
- **S:** only for spends that the key holder chooses to make into a CSV-locked output; nothing
  forces the successor. Not enforceable.
- **A, V, R, P, U:** not enforceable. Script cannot read output amounts or scripts.
- Trust: keys only. Category: `[SCRIPT]` for CSV on a given output, `[WALLET]` for the policy.

### B. Finite presigned chain / deleted-key (works today)
- **S, A, V:** yes for a fixed schedule: presign `k` withdrawal transactions, each spending the
  previous successor with nSequence `D`, amount `≤ B` fixed by signature. EXP-015 semantics apply.
- **R, P:** only as an enumerated tree; exponential blow-up in branching (each possible split or
  amount is a separate presigned path).
- **U:** no — finite depth `k`; renewal requires the setup party again.
- Trust: `[SETUP]` (keys deleted / signers honest at setup). State growth: `k` presigned txs
  (*est.* ~150–200 vB each) stored off-chain.
- Prior art: Bishop 2019 presigned vaults; Rubin's Sapio `VaultTwo` (CTV, same shape).

### C. BIP 443 CCV alone (Draft, not deployed)
- **S:** yes. Leaf `<D> CSV DROP` + CCV(output, same program, mode 0 or 2) forces the successor to
  carry the same taptree; recursion is native, so **U: yes**.
- **A: no.** CCV takes no amount argument and pushes nothing (`stack.pop(5)`); deduct mode
  "does not allow to check the exact amount of its output", and the BIP says amounts "should be
  constrained either with a signature, or with future introspection opcodes". CCV can force
  *successor ≥ residual* (mode 2 to the withdrawal, then mode 0 to the successor), so **V: yes**,
  but the withdrawal output can take any amount the residual allows — the cap `B` is not
  expressible. A CCV-only lineage therefore enforces "≤ 1 withdrawal per `D` blocks of
  unbounded size": useless as a budget unless a co-signer or presigned signature fixes amounts.
- **R, P: no** (no arithmetic on amounts; state in CCV `data` is a hash commitment that script can
  only reproduce, not compute over amounts).
- **Do not attribute A/R/P to CCV.**
- Size *est.*: leaf ≈ 3 (CSV push+op+DROP) + ~5 (CCV args with `-1`/empty placeholders) + 1 (CCV)
  + 34 (key + CHECKSIG) ≈ 45 bytes; control block 33 + 32·depth.

### D. CCV + explicit arithmetic (BIP 440/441 "GSR" Draft)
- GSR re-enables arithmetic over arbitrary-length unsigned integers but **defines no
  introspection** (spec-extracts §2.6). Arithmetic has no amount to operate on.
- **A, R, P: still no.** Same as C plus arithmetic over witness-supplied numbers that are not bound
  to the transaction.
- With CAT (BIP 347 / 441) + CSFS (BIP 348) one can, as a *technique* not specified in any BIP,
  reconstruct the BIP 341 sighash from witness-supplied fields (including `sha_amounts`,
  `sha_outputs`) and check it with CSFS + CHECKSIG on the same key, thereby binding witness numbers
  to real amounts. Then **A, V, R** become expressible in principle; **P** additionally needs
  per-input amounts (available in sighash only per current input with ANYONECANPAY, or hashed
  together). Cost *est.*: hundreds of bytes of witness per input for preimage pieces; varops budget
  is `weight × 10,000`, arithmetic 6 units/byte, hashing 50 units/byte — affordable; script
  complexity and audit risk are the real cost. **Unverified** as a working construction (not built).

### E. Alternative covenant compositions
- **CTV (BIP 119, Draft) template trees:** S, A, V for finite enumerated amounts and depth (MCCV,
  Delving 2026, enumerates amount increments in leaves; `k` amounts → `k` leaves per level). U: no.
- **TXHASH (BIP 346, Draft):** selects amounts but outputs only a hash; can enforce *equality* of an
  output amount to a committed value, not `≤ B` ("Neither of these alternatives can be used to
  enforce small value differences without the availability of 64-bit arithmetic in Script").
  TXHASH + CCV: A by enumerating allowed amounts as leaves (finite set), U via CCV.
- **Elements/Liquid** (not Bitcoin): `OP_INSPECTOUTPUTVALUE` + `OP_LESSTHANOREQUAL64` +
  `OP_PUSHCURRENTINPUTINDEX` give A, V, R directly; P with per-input loops bounded by
  `OP_INSPECTNUMINPUTS`. All six properties expressible on Elements today (analytical).

### F. Hypothetical dedicated primitive
A single opcode "check that outputs carrying this program conserve `(value, rate, cap, tokens)`
under rule RR and that `w ≤ refill`" would express everything in ~1 opcode per input. **No
minimality or efficiency advantage was demonstrated** over E-Elements-style introspection + 64-bit
arithmetic + CCV, which compose the same thing with general-purpose primitives. Per the charter,
no opcode is specified.

## 3. Summary matrix

| Target | S | A | V | R | P | U | Extra consensus | Trust |
|---|---|---|---|---|---|---|---|---|
| A deployed Script | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | none | keys |
| B presigned chain | ✓ | ✓ | ✓ | enum. | enum. | ✗ | none | `[SETUP]` |
| C CCV alone | ✓ | **✗** | ✓ | ✗ | ✗ | ✓ | BIP 443 | script |
| D CCV + GSR | ✓ | ✗ (✓ only via unspecified CAT+CSFS sighash technique) | ✓ | ✗ / (✓) | ✗ / partial | ✓ | 443 + 440/441 (+347/348) | script |
| E CTV tree | ✓ | enum. | ✓ | ✗ | ✗ | ✗ | BIP 119 | script |
| E TXHASH + CCV | ✓ | enum. | ✓ | ✗ | ✗ | ✓ | 346 + 443 | script |
| E Elements | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | n/a (other chain) | script |
| F dedicated op | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | new opcode | script |

Liveness/recovery for all covenant targets: a cold-key or timeout recovery leaf is needed; parallel
capacity is 1 withdrawal per lineage per `D` blocks for S, and per-UTXO under P.

## 4. Conclusion

The temporal part of the problem (S) is solved by **deployed** CSV plus *any* recursive covenant
(CCV suffices). The binding gap for Bitcoin is **amount introspection with comparison** (A), which
no numbered Bitcoin BIP provides; the CAT+CSFS sighash route is a technique, not a specification.
A new temporal primitive is not justified by these results.

## 5. Cycle-3 revisit (2026-12-15)

Sources:
- the independent BIP 443 amount review (`research/reviews/ccv-amount-review.md`);
- the finite-model decision procedure (EXP-021, uniform semantics);
- the paper proofs L4/L5 in `separation-results.md`.

Status of each cycle-2 entry:

- **C, A ✗ — confirmed and strengthened.**
  - It is now a *formal proof relative to the modelled semantics* (L4): every leaf over
    SIG/CLTV/CSV/CCV that accepts an honest withdrawal of `B` also accepts a full drain.
  - CCV compares amounts only against the residual (default: output ≥ residual; deduct:
    output ≤ residual). Script never learns amounts, and no constant can be compared.
  - Pitfall from the review: the mode must be a hard-coded push. An undefined mode is
    OP_SUCCESS for the input.
- **C, V ✓ — qualified.** CCV gives *successor ≥ input − w*, an inequality, not equality. Exact
  value preservation `output == input` is not expressible with CCV alone.
- **C, S ✓ — qualified.** Spacing is per lineage. Two more requirements:
  - The key path must be unspendable (NUMS).
  - The hot key can send a withdrawal into a fresh copy of the vault program, which starts its
    own CSV clock. Those funds were already counted as withdrawn, so this adds no value loss
    beyond `B` per window. It does mean "one withdrawal per `D` per lineage" is a statement about
    *this* lineage, not about the owner's total activity.
- **E, TXHASH + CCV — corrected from "enum." to "✓ (safe+live)".**
  - One exact-amount check suffices: `CCV deduct(o₁, *) ; CCV default(o₀, SELF) ; TXHASH(amt[1] = B)`
    bounds outflow by `B` for every input amount (L5).
  - Withdrawals of less than `B` need one leaf per amount (up to `B + 1` leaves), or
    fixed-size chunks.
  - It is not an *exact* realization: a fee-only spend (value leaving to fees) is indistinguishable from a larger one with a bigger input (`separation-results.md` L5).
  - Pre-splitting the funds into UTXOs of value ≤ `B` is a separate option that needs no
    amount check. It costs parallel lineages, which multiplies the window bound by the number of
    UTXOs (cycle 2, H13).
- **Reference implementation status.** Bitcoin Core PR #32080 is closed, and the work moved to
  Bitcoin Inquisition PR #102. That PR was **not read** (Unverified).
- **Conclusion (unchanged).** The binding gap is still amount comparison against constants. The
  smallest numbered-BIP combination that closes it *safe+live* is CCV + TXHASH. Exact
  realization needs 64-bit introspection (E5). No new temporal primitive is justified.
