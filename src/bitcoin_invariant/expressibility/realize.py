"""Realizability decision, synthesis and certificates (synthesis.md).

Program class: a set of leaves; a leaf is a conjunction of atoms (<= 1 exclusive/CCV atom).
Semantics: a context is accepted iff some leaf's atoms all hold.

Key fact (Lemma R1, proof in synthesis.md §2): for a context ``c`` let ``Max(c)`` be the
conjunction of every non-exclusive atom true at ``c`` (plus optionally one exclusive atom true at
``c``). Any leaf accepting ``c`` uses only atoms true at ``c``, so it accepts a superset of some
``Max(c)``-variant. Hence ``c`` can be accepted by a *safe* leaf (one accepting only policy
contexts) iff some ``Max(c)``-variant is safe. This gives a complete decision procedure for the
finite model and vocabulary, plus small checkable non-realizability certificates: a target ``c``
and, for each variant, a non-policy context ``c'`` satisfying every atom of that variant.

Outcomes are labelled exactly as required by the charter: ``realized`` (construction found and
re-checked), ``none_in_model`` (complete negative answer *for this finite model and vocabulary*;
never a general impossibility by itself), ``unknown`` (budget exhausted).
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from typing import Any

from .model import Ctx, UniverseConfig, inner_parts, make_ctx, outer_parts
from .policies import Policy
from .primitives import Atom


def _bits(mask: int) -> Iterator[int]:
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


class Space:
    """The finite universe as a product outer x inner, with atom/policy bitmasks."""

    def __init__(self, cfg: UniverseConfig, atoms: list[Atom]) -> None:
        self.cfg = cfg
        self.outers = outer_parts(cfg)
        self.inners = inner_parts(cfg)
        self.O, self.M = len(self.outers), len(self.inners)
        self.full_o = (1 << self.O) - 1
        self.full_m = (1 << self.M) - 1
        self.atoms = atoms
        rep_m, rep_o = self.inners[0], self.outers[0]
        self.mask: list[int] = []
        for a in atoms:
            if a.scope == "outer":
                ctxs = (make_ctx(cfg, o, rep_m) for o in self.outers)
            else:
                ctxs = (make_ctx(cfg, rep_o, m) for m in self.inners)
            self.mask.append(sum(1 << j for j, c in enumerate(ctxs) if a(c)))
        self.outer_ids = [i for i, a in enumerate(atoms) if a.scope == "outer"]
        self.inner_ids = [i for i, a in enumerate(atoms) if a.scope == "inner"]

    def restrict(self, families: Iterable[str]) -> Space:
        """The same universe with only the atoms of ``families`` (masks reused, not recomputed)."""
        fams = set(families)
        sub = object.__new__(Space)
        sub.__dict__.update(self.__dict__)
        keep = [i for i, a in enumerate(self.atoms) if a.family in fams]
        sub.atoms = [self.atoms[i] for i in keep]
        sub.mask = [self.mask[i] for i in keep]
        sub.outer_ids = [j for j, a in enumerate(sub.atoms) if a.scope == "outer"]
        sub.inner_ids = [j for j, a in enumerate(sub.atoms) if a.scope == "inner"]
        return sub

    def ctx(self, o: int, m: int) -> Ctx:
        return make_ctx(self.cfg, self.outers[o], self.inners[m])

    def table(self, pred: Any) -> list[int]:
        """Per outer index, the inner mask of contexts satisfying ``pred``."""
        return [sum(1 << m for m in range(self.M) if pred(self.ctx(o, m))) for o in range(self.O)]

    def true_at(self, o: int, m: int) -> tuple[list[int], list[int]]:
        outs = [i for i in self.outer_ids if self.mask[i] >> o & 1]
        ins = [i for i in self.inner_ids if self.mask[i] >> m & 1]
        return outs, ins

    def cones(self, leaf: Iterable[int]) -> tuple[int, int]:
        co, cm = self.full_o, self.full_m
        for i in leaf:
            if self.atoms[i].scope == "outer":
                co &= self.mask[i]
            else:
                cm &= self.mask[i]
        return co, cm


@dataclass
class Result:
    policy: str
    families: tuple[str, ...]
    mode: str  # "exact" or "safe_live"
    outcome: str  # realized | none_in_model
    leaves: list[list[str]] = field(default_factory=list)
    cost: int = 0
    certificate: dict[str, Any] | None = None
    targets: int = 0
    uncoverable: int = 0

    def summary(self) -> dict[str, Any]:
        return {
            "policy": self.policy,
            "families": list(self.families),
            "mode": self.mode,
            "outcome": self.outcome,
            "n_leaves": len(self.leaves),
            "est_cost_bytes": self.cost,
            "targets": self.targets,
            "uncoverable_targets": self.uncoverable,
            "certificate": self.certificate,
        }


_TABLES: dict[tuple[UniverseConfig, str], list[int]] = {}


class Engine:
    def __init__(self, space: Space, policy: Policy) -> None:
        self.s = space
        self.policy = policy
        key = (space.cfg, policy.name + policy.description)
        if key not in _TABLES:
            _TABLES[key] = space.table(policy.pred)
        self.P = _TABLES[key]
        self._bad: dict[int, int] = {}

    def bad(self, cm: int) -> int:
        """Outer indices o such that some inner m in cm has (o, m) outside the policy."""
        if cm not in self._bad:
            self._bad[cm] = sum(1 << o for o in range(self.s.O) if cm & ~self.P[o])
        return self._bad[cm]

    def safe(self, leaf: Iterable[int]) -> bool:
        co, cm = self.s.cones(leaf)
        return co & self.bad(cm) == 0

    def max_leaf(self, o: int, m: int) -> list[int] | None:
        """A safe maximal leaf accepting (o, m), or None (Lemma R1)."""
        outs, ins = self.s.true_at(o, m)
        base = [i for i in outs if not self.s.atoms[i].exclusive] + ins
        if self.safe(base):
            return base
        for e in (i for i in outs if self.s.atoms[i].exclusive):
            if self.safe([*base, e]):
                return [*base, e]
        return None

    def certificate(self, o: int, m: int) -> dict[str, Any]:
        """Non-policy contexts that every accepting leaf variant for (o, m) must also accept."""
        outs, ins = self.s.true_at(o, m)
        base = [i for i in outs if not self.s.atoms[i].exclusive] + ins
        variants = [base] + [[*base, e] for e in outs if self.s.atoms[e].exclusive]
        wit = []
        for v in variants:
            co, cm = self.s.cones(v)
            bo = next(_bits(co & self.bad(cm)))
            bm = next(_bits(cm & ~self.P[bo]))
            wit.append(repr(self.s.ctx(bo, bm)))
        return {"target": repr(self.s.ctx(o, m)), "variants": len(variants), "witnesses": wit[:3]}

    def minimize(self, leaf: list[int]) -> list[int]:
        """Drop atoms (most expensive first) while the leaf stays safe: irredundant, not minimum."""
        cur = list(leaf)
        for i in sorted(leaf, key=lambda i: -self.s.atoms[i].cost):
            trial = [j for j in cur if j != i]
            if self.safe(trial):
                cur = trial
        return cur

    def targets(self, mode: str) -> list[tuple[int, int]]:
        if mode == "exact":
            return [(o, m) for o in range(self.s.O) for m in _bits(self.P[o])]
        idx = {(o_, m_): None for o_, m_ in self._honest_index()}
        return list(idx)

    def _honest_index(self) -> list[tuple[int, int]]:
        res = []
        for h in self.policy.honest:
            o = self.s.outers.index((h.extra_in, h.outs, h.in_data, h.in_amt))
            m = self.s.inners.index((h.age, h.height, h.signers))
            res.append((o, m))
        return res

    def decide(self, mode: str) -> bool:
        """Realizability only (stops at the first uncoverable target)."""
        cover: list[tuple[int, int]] = []
        for o, m in self.targets(mode):
            if any(co >> o & 1 and cm >> m & 1 for co, cm in cover):
                continue
            leaf = self.max_leaf(o, m)
            if leaf is None:
                return False
            cover.append(self.s.cones(self.minimize(leaf)))
        return True

    def accepts_self(self) -> bool:
        """Does the last synthesized program accept some context with a SELF output?"""
        for leaf in getattr(self, "_leaf_ids", []):
            co, cm = self.s.cones(leaf)
            if cm and any(o_.prog == "SELF" for i in _bits(co) for o_ in self.s.outers[i][1]):
                return True
        return False

    def solve(self, mode: str) -> Result:
        fams = tuple(sorted({a.family for a in self.s.atoms}))
        r = Result(self.policy.name, fams, mode, "realized")
        tg = self.targets(mode)
        r.targets = len(tg)
        chosen: list[tuple[list[int], int, int]] = []
        first_bad: tuple[int, int] | None = None
        for o, m in tg:
            if any(co >> o & 1 and cm >> m & 1 for _, co, cm in chosen):
                continue
            leaf = self.max_leaf(o, m)
            if leaf is None:
                r.uncoverable += 1
                first_bad = first_bad or (o, m)
                continue
            leaf = self.minimize(leaf)
            co, cm = self.s.cones(leaf)
            chosen.append((leaf, co, cm))
        if r.uncoverable:
            r.outcome = "none_in_model"
            assert first_bad is not None
            r.certificate = self.certificate(*first_bad)
            return r
        r.leaves = [sorted(self.s.atoms[i].name for i in leaf) for leaf, _, _ in chosen]
        r.cost = sum(sum(self.s.atoms[i].cost for i in leaf) for leaf, _, _ in chosen)
        self._leaf_ids = [leaf for leaf, _, _ in chosen]
        return r

    def recheck(self, mode: str) -> dict[str, int]:
        """Independent semantic re-check by direct evaluation on every context (no bitmasks)."""
        leaves = [[self.s.atoms[i] for i in leaf] for leaf in getattr(self, "_leaf_ids", [])]
        unsafe = missed = 0
        tg = set(self.targets(mode))
        for o in range(self.s.O):
            for m in range(self.s.M):
                c = self.s.ctx(o, m)
                acc = any(all(a(c) for a in leaf) for leaf in leaves)
                if acc and not self.policy.pred(c):
                    unsafe += 1
                if (o, m) in tg and not acc:
                    missed += 1
        return {"unsafe": unsafe, "missed": missed}


def cegis(engine: Engine, mode: str, max_iter: int | None = None) -> dict[str, Any]:
    """Counterexample-guided synthesis: start from one target, learn from counterexamples.

    Each positive example gets the first maximal-leaf variant that excludes every known negative.
    If no variant does, the positive plus those negatives is a non-realizability certificate for
    the finite model (Lemma R1). Otherwise the full-universe verifier returns either an unsafe
    acceptance (new negative) or an uncovered target (new positive).
    """
    s, P = engine.s, engine.P
    tg = engine.targets(mode)
    # Not a termination proof: re-added positives are not new. The bound was never hit in EXP-023;
    # if it is, the result is "unknown", never a false verdict.
    if max_iter is None:
        max_iter = 2 * s.O * s.M + 1
    if not tg:
        return {"outcome": "realized", "iterations": 0, "examples": 0}
    neg: list[tuple[int, int]] = []
    leaf: dict[tuple[int, int], tuple[int, int]] = {}

    def choose(o: int, m: int) -> tuple[int, int] | None:
        outs, ins = s.true_at(o, m)
        base = [i for i in outs if not s.atoms[i].exclusive] + ins
        for v in [base] + [[*base, e] for e in outs if s.atoms[e].exclusive]:
            co, cm = s.cones(v)
            if not any(co >> no & 1 and cm >> nm & 1 for no, nm in neg):
                return co, cm
        return None

    new_pos: list[tuple[int, int]] = [tg[0]]
    for it in range(1, max_iter + 1):
        for o, m in new_pos:
            got = choose(o, m)
            if got is None:
                return {
                    "outcome": "none_in_model",
                    "iterations": it,
                    "examples": len(leaf) + 1 + len(neg),
                }
            leaf[(o, m)] = got
        new_pos = []
        cex: tuple[str, int, int] | None = None
        for co, cm in leaf.values():
            hit = co & engine.bad(cm)
            if hit:
                bo = next(_bits(hit))
                cex = ("neg", bo, next(_bits(cm & ~P[bo])))
                break
        if cex is None:
            cov = [0] * s.O
            for co, cm in leaf.values():
                for o in _bits(co):
                    cov[o] |= cm
            for o, m in tg:
                if not cov[o] >> m & 1:
                    cex = ("pos", o, m)
                    break
        if cex is None:
            return {"outcome": "realized", "iterations": it, "examples": len(leaf) + len(neg)}
        _, o, m = cex
        if cex[0] == "pos":
            new_pos.append((o, m))
        else:
            neg.append((o, m))
            for k, (co, cm) in list(leaf.items()):  # re-choose leaves that accept the negative
                if co >> o & 1 and cm >> m & 1:
                    del leaf[k]
                    new_pos.append(k)
    return {"outcome": "unknown", "iterations": max_iter, "examples": len(leaf) + len(neg)}
