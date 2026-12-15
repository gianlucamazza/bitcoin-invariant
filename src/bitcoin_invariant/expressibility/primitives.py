"""Primitive families as vocabularies of *assert-only* atoms over spend contexts.

Every atom is a predicate that one taproot leaf can assert about the spending transaction with
the named consensus primitive (formal-model.md §3). Bitcoin's VERIFY-style checks (CSV, CLTV,
CTV, CCV, signature checks — the adversary can always supply an empty signature) cannot be
usefully negated, so a program is a set of leaves, each a conjunction of atoms.

Each atom has a *scope*: ``outer`` atoms read only (outputs, extra input, input amount, input
data); ``inner`` atoms read only (age, height, signers). The engine exploits this product
structure; it is a property of the primitives modelled, not an assumption about policies.

Costs are *estimated* leaf bytes (spec-extracts.md, ccv-comparison.md) and are reported as
estimates.

Faithfulness notes (modelling assumptions, repeated in formal-model.md §3):
- CTV cannot commit to its own script (hash cycle, BIP 119): no ``SELF`` templates. CTV commits
  to all outputs, the output count and the input count; not to input amounts.
- TXHASH (BIP 346) is modelled conservatively: equality of output fields with constants fixed at
  creation, output count, input count. ``TXHASHX`` adds equality *between* the current input's
  prevout scriptPubKey/value and an output's (TXFS_INPUTS_PREV_SCRIPTPUBKEYS / PREV_VALUES), which
  presumes the per-field hash serialization makes such hashes comparable — **Unverified**
  (ref-impl not read).
- CCV atoms are whole per-leaf CCV programs (<= 2 checks) because checks in one leaf interact
  through the residual amount; at most one CCV atom per leaf (``exclusive``). Mode ``1`` ignores
  amounts, ``0`` = default (output >= residual), ``2`` = deduct (output <= residual). ``*`` = output
  key taken from the witness (any program).
- ``INTRO64``: Elements-style amount introspection with 64-bit arithmetic plus the ability to
  check an output is SELF *with a new state* (needs a key-tweak operation; whether Elements
  provides one was not checked in this repository's extracts — Unverified). Not Bitcoin.
- ``CATCSFS``: the same amount/output observations as INTRO64 at higher cost, but SELF only with
  the *same* state (spk equality via sighash reconstruction; no tweak arithmetic modelled). That
  is a modelling claim backed only by construction sketches (sighash reconstruction + limb
  arithmetic), not by a checked script; capability-matrix.md labels it accordingly.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal

from .model import Ctx, Out, UniverseConfig

FIXED_PROGS = ("NEXT", "COLD", "HOT")  # scripts known at covenant creation
Scope = Literal["outer", "inner"]
CcvCheck = tuple[int, str, int, int]  # (output index, program or "*", data, mode)


@dataclass(frozen=True, slots=True)
class Atom:
    name: str
    family: str
    cost: int  # estimated leaf bytes
    scope: Scope
    fn: Callable[[Ctx], bool]
    exclusive: bool = False  # at most one exclusive atom per leaf

    def __call__(self, c: Ctx) -> bool:
        return self.fn(c)


def _out(c: Ctx, i: int) -> Out | None:
    return c.outs[i] if i < len(c.outs) else None


def _amt(c: Ctx, i: int) -> int:
    o = _out(c, i)
    return -1 if o is None else o.amt


def ccv_eval(c: Ctx, checks: tuple[CcvCheck, ...]) -> bool:
    """BIP 443 amount semantics for one covenant input (the only CCV input of the tx)."""
    residual = c.in_amt
    default_done: set[int] = set()
    deduct_done: set[int] = set()
    for idx, prog, data, mode in checks:
        o = _out(c, idx)
        if o is None:
            return False
        if prog != "*" and (o.prog != prog or o.data != data):
            return False
        if mode == 0:
            if idx in deduct_done or o.amt < residual:
                return False
            residual = 0
            default_done.add(idx)
        elif mode == 2:
            if idx in default_done or idx in deduct_done or o.amt > residual:
                return False
            residual -= o.amt
            deduct_done.add(idx)
    return True


def _cmp_amt(i: int, a: int, op: str) -> Callable[[Ctx], bool]:
    def f(c: Ctx) -> bool:
        o = _out(c, i)
        if o is None:
            return False
        if op == "eq":
            return o.amt == a
        return o.amt <= a if op == "le" else o.amt >= a

    return f


def _eq_pd(i: int, p: str, d: int) -> Callable[[Ctx], bool]:
    def f(c: Ctx) -> bool:
        o = _out(c, i)
        return o is not None and o.prog == p and o.data == d

    return f


def _self_same(i: int) -> Callable[[Ctx], bool]:
    def f(c: Ctx) -> bool:
        o = _out(c, i)
        return o is not None and o.prog == "SELF" and o.data == c.in_data

    return f


def _bind(fn: Callable[[Ctx, Any], bool], arg: Any) -> Callable[[Ctx], bool]:
    return lambda c: fn(c, arg)


def _a(name: str, fam: str, cost: int, scope: Scope, fn: Callable[[Ctx], bool]) -> Atom:
    return Atom(name, fam, cost, scope, fn)


def _ccv_atoms(cfg: UniverseConfig) -> list[Atom]:
    idxs = range(cfg.max_outs)
    keyed = [(i, "SELF", d) for i in idxs for d in cfg.datas]
    keyed += [(i, p, 0) for i in idxs for p in (*FIXED_PROGS, "*")]
    seqs: list[tuple[CcvCheck, ...]] = [((*k, m),) for k in keyed for m in (0, 1, 2)]
    for a_ in keyed:
        for b_ in keyed:
            if a_[0] == b_[0]:
                continue
            seqs.append(((*a_, 2), (*b_, 0)))  # deduct then default (ccv-amount-review.md)
            seqs.append(((*a_, 1), (*b_, 0)))
            seqs.append(((*a_, 1), (*b_, 1)))
    out: list[Atom] = []
    for seq in seqs:
        name = "ccv[" + ";".join(f"o{i}:{p}/{d}/m{m}" for i, p, d, m in seq) + "]"
        out.append(
            Atom(name, "CCV", 45 * len(seq), "outer", _bind(lambda c, s: ccv_eval(c, s), seq), True)
        )
    for d in cfg.datas:
        out.append(
            _a(f"ccv.in_data={d}", "CCV", 40, "outer", _bind(lambda c, d: c.in_data == d, d))
        )
    return out


def _txhash_atoms(fam: str, cfg: UniverseConfig) -> list[Atom]:
    amts = range(cfg.max_value + 1)
    v = [_a(f"{fam}.n_in=1", fam, 40, "outer", lambda c: c.extra_in == 0)]
    for n in range(1, cfg.max_outs + 1):
        v.append(_a(f"{fam}.n_out={n}", fam, 40, "outer", _bind(lambda c, n: len(c.outs) == n, n)))
    for a in amts:  # TXFS_INPUTS_PREV_VALUES (BIP 346): current input and the extra input
        v.append(_a(f"{fam}.in_value={a}", fam, 40, "outer", _bind(lambda c, a: c.in_amt == a, a)))
        v.append(
            _a(f"{fam}.in1_value={a}", fam, 40, "outer", _bind(lambda c, a: c.extra_in == a, a))
        )
    for i in range(cfg.max_outs):
        for a in amts:
            v.append(_a(f"{fam}.amt[{i}]={a}", fam, 40, "outer", _cmp_amt(i, a, "eq")))
        for p in FIXED_PROGS:
            v.append(_a(f"{fam}.prog[{i}]={p}", fam, 40, "outer", _eq_pd(i, p, 0)))
        if fam == "TXHASHX":  # spk equality with the current input: same program, same data
            v.append(_a(f"{fam}.prog[{i}]=SELF/same", fam, 60, "outer", _self_same(i)))
            v.append(
                _a(
                    f"{fam}.amt[{i}]=in",
                    fam,
                    60,
                    "outer",
                    _bind(lambda c, i: _amt(c, i) == c.in_amt, i),
                )
            )
    return v


def _intro_atoms(fam: str, mult: int, cfg: UniverseConfig) -> list[Atom]:
    amts = range(cfg.max_value + 1)
    v = [_a(f"{fam}.n_in=1", fam, 8 * mult, "outer", lambda c: c.extra_in == 0)]
    for n in range(1, cfg.max_outs + 1):
        v.append(
            _a(f"{fam}.n_out={n}", fam, 8 * mult, "outer", _bind(lambda c, n: len(c.outs) == n, n))
        )
    for i in range(cfg.max_outs):
        for p in FIXED_PROGS:
            v.append(_a(f"{fam}.out[{i}]={p}", fam, 40 * mult, "outer", _eq_pd(i, p, 0)))
        v.append(_a(f"{fam}.out[{i}]=SELF/same", fam, 40 * mult, "outer", _self_same(i)))
        if fam == "INTRO64":  # SELF with new state needs a key-tweak opcode (see module doc)
            for d in cfg.datas:
                v.append(_a(f"{fam}.out[{i}]=SELF/{d}", fam, 60, "outer", _eq_pd(i, "SELF", d)))
        for a in amts:
            v.append(_a(f"{fam}.amt[{i}]<={a}", fam, 20 * mult, "outer", _cmp_amt(i, a, "le")))
            v.append(_a(f"{fam}.amt[{i}]>={a}", fam, 20 * mult, "outer", _cmp_amt(i, a, "ge")))
        v.append(
            _a(
                f"{fam}.amt[{i}]>=in",
                fam,
                25 * mult,
                "outer",
                _bind(lambda c, i: _amt(c, i) >= c.in_amt, i),
            )
        )
    for a in amts:
        v.append(
            _a(
                f"{fam}.outflow<={a}",
                fam,
                45 * mult,
                "outer",
                _bind(lambda c, a: c.outflow <= a, a),
            )
        )
    for d in cfg.datas:
        v.append(
            _a(f"{fam}.in_data={d}", fam, 30 * mult, "outer", _bind(lambda c, d: c.in_data == d, d))
        )
    return v


def vocabulary(families: tuple[str, ...], cfg: UniverseConfig) -> list[Atom]:
    """Atoms available with the given primitive families (constants drawn from ``cfg``)."""
    v: list[Atom] = []
    amts = range(cfg.max_value + 1)
    if "SIG" in families:
        for key in ("hot", "cold"):
            v.append(_a(f"sig({key})", "SIG", 34, "inner", _bind(lambda c, k: k in c.signers, key)))
    if "CLTV" in families:
        for n in sorted(set(cfg.heights) - {0}):
            v.append(_a(f"after({n})", "CLTV", 3, "inner", _bind(lambda c, n: c.height >= n, n)))
    if "CSV" in families:
        for n in sorted(set(cfg.ages) - {0}):
            v.append(_a(f"older({n})", "CSV", 3, "inner", _bind(lambda c, n: c.age >= n, n)))
    if "EXPIRY" in families:  # hypothetical primitive: strict upper bound on height
        for n in sorted(set(cfg.heights) - {0}):
            v.append(_a(f"before({n})", "EXPIRY", 3, "inner", _bind(lambda c, n: c.height < n, n)))
    if "CTV" in families:
        singles = [Out(a, p, 0) for a in amts for p in FIXED_PROGS]
        for k in range(1, cfg.max_outs + 1):
            for tpl in itertools.product(singles, repeat=k):
                if sum(o.amt for o in tpl) > max(cfg.amounts):
                    continue
                name = "ctv[" + ",".join(f"{o.prog}:{o.amt}" for o in tpl) + "]"
                v.append(
                    _a(
                        name,
                        "CTV",
                        34,
                        "outer",
                        _bind(lambda c, t: c.extra_in == 0 and c.outs == t, tpl),
                    )
                )
    for fam in ("TXHASH", "TXHASHX"):
        if fam in families:
            v += _txhash_atoms(fam, cfg)
    if "CCV" in families:
        v += _ccv_atoms(cfg)
    for fam, mult in (("INTRO64", 1), ("CATCSFS", 12)):
        if fam in families:
            v += _intro_atoms(fam, mult, cfg)
    return v


BASE = ("SIG", "CLTV", "CSV")
# Named primitive sets (rows of the capability matrix). E-class labels per formal-model.md §4.
PRIMITIVE_SETS: dict[str, tuple[str, ...]] = {
    "E0 tapscript": BASE,
    "E2 +CTV": (*BASE, "CTV"),
    "E3 +TXHASH": (*BASE, "TXHASH"),
    "E3 +TXHASHX*": (*BASE, "TXHASHX"),
    "E4 +CCV": (*BASE, "CCV"),
    "E4 +CCV+CTV": (*BASE, "CCV", "CTV"),
    "E4 +CCV+TXHASH": (*BASE, "CCV", "TXHASH"),
    "E5 +CAT+CSFS*": (*BASE, "CATCSFS"),
    "E5 +INTRO64": (*BASE, "INTRO64"),
    "E6 +EXPIRY": (*BASE, "EXPIRY"),
}
FAMILIES = ("SIG", "CLTV", "CSV", "CTV", "TXHASH", "CCV", "INTRO64", "EXPIRY")
