"""Trace-level synthesis: decide safe+live realizability of a temporal spec (Lemma R1-T).

Lemma R1-T (proof in protocol-synthesis.md §3). Let ``hon`` be the honest trace. Any program
accepting an honest step ``c`` has a leaf whose atoms are all true at ``c``; with at most one
exclusive (CCV) atom, its cone contains the cone of ``Max_e(c) = {non-exclusive atoms true at c}
plus {e}`` for some exclusive ``e`` true at ``c`` (or of ``Max(c)`` if none is true). Trace
safety is
downward closed in the set of accepted spends. Hence a safe+live program exists **in the
vocabulary** iff some choice of one ``Max_e`` per honest step is trace-safe. The search over
choices uses nogoods: a violating trace whose steps are accepted by leaves ``S`` stays accepted
by every choice that keeps the leaves in ``S``.

Outcomes: ``found`` (program re-checked), ``none_within_bounds`` (complete for the vocabulary
and the trace bounds; never a general impossibility), ``unknown`` (budget exhausted).
"""

from __future__ import annotations

import itertools
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from ..expressibility.model import Ctx, Out, UniverseConfig
from ..expressibility.primitives import Atom, vocabulary
from .trace import HOT, Checker, Leaf, Program, Spec, Step, TraceModel, blame


def config_for(m: TraceModel) -> UniverseConfig:
    """Vocabulary constants: amounts 0..A0, every height and age up to H, data 0 only."""
    return UniverseConfig(
        in_amt=m.A0,
        in_amts=tuple(range(1, m.A0 + 1)),
        max_outs=m.max_outs,
        datas=(0,),
        ages=tuple(range(m.H + 1)),
        heights=tuple(range(m.H + 1)),
        extras=(0,),
    )


def honest_window(m: TraceModel, D: int, B: int, dest: str = "ANY") -> list[Step]:
    """Withdraw ``B`` every ``D`` blocks (heights D, 2D, ...) from the single lineage."""
    steps: list[Step] = []
    amt, created, i = m.A0, 0, 1
    while i * D < m.H and amt >= B:
        h = i * D
        steps.append((h, Ctx(amt, 0, h - created, h, HOT, 0, (Out(amt - B, "SELF"), Out(B, dest)))))
        amt, created, i = amt - B, h, i + 1
    return steps


def honest_at(m: TraceModel, heights: Sequence[int], B: int, dest: str = "ANY") -> list[Step]:
    steps: list[Step] = []
    amt, created = m.A0, 0
    for h in heights:
        steps.append((h, Ctx(amt, 0, h - created, h, HOT, 0, (Out(amt - B, "SELF"), Out(B, dest)))))
        amt, created = amt - B, h
    return steps


def max_variants(c: Ctx, atoms: Sequence[Atom]) -> list[Leaf]:
    true = [a for a in atoms if a(c)]
    base = tuple(a for a in true if not a.exclusive)
    excl = [a for a in true if a.exclusive]
    return [(*base, e) for e in excl] if excl else [base]


@dataclass
class Result:
    outcome: str
    program: Program = ()
    counterexample: list[Step] | None = None
    rejected: Program = ()  # last rejected candidate (its counterexample is ``counterexample``)
    checks: int = 0
    states: int = 0
    notes: dict[str, Any] = field(default_factory=dict)

    def summary(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "outcome": self.outcome,
            "checks": self.checks,
            "states": self.states,
            **self.notes,
        }
        if self.program:
            d["leaves"] = [[a.name for a in leaf] for leaf in self.program]
        if self.rejected:
            d["rejected_leaves"] = [[a.name for a in leaf] for leaf in self.rejected]
        if self.counterexample:
            d["counterexample"] = [(h, repr(c)) for h, c in self.counterexample]
        return d


def decide(
    families: tuple[str, ...],
    spec: Spec,
    honest: list[Step],
    m: TraceModel,
    budget: int = 20000,
) -> Result:
    atoms = vocabulary(families, config_for(m))
    options = [max_variants(c, atoms) for _, c in honest]
    nogoods: list[dict[int, int]] = []
    res = Result("none_within_bounds")
    last_ce: list[Step] | None = None
    for choice in itertools.product(*[range(len(o)) for o in options]):
        if any(all(choice[i] == v for i, v in ng.items()) for ng in nogoods):
            continue
        if res.checks >= budget:
            res.outcome = "unknown"
            return res
        prog: Program = tuple(options[i][v] for i, v in enumerate(choice))
        ck = Checker(prog, m, spec)
        ce = ck.violation()
        res.checks += 1
        res.states += ck.states
        if ce is None:
            res.outcome, res.program = "found", prog
            return res
        last_ce = ce
        res.rejected = prog
        nogoods.append({i: choice[i] for i in blame(prog, ce)})
    res.counterexample = last_ce
    res.notes["choices"] = 1
    for o in options:
        res.notes["choices"] *= len(o)
    return res


def safe(program: Program, m: TraceModel, spec: Spec) -> bool:
    return Checker(program, m, spec).violation() is None


def minimize(program: Program, m: TraceModel, spec: Spec) -> Program:
    """Greedily drop atoms (most expensive first) while the program stays trace-safe in ``m``.

    Dropping atoms only enlarges cones, so liveness is preserved. Irredundant, not minimum.
    """
    cur = [list(leaf) for leaf in program]
    for li in range(len(cur)):
        for a in sorted(cur[li], key=lambda a: (-a.cost, a.name)):
            trial = [list(x) for x in cur]
            trial[li] = [b for b in trial[li] if b is not a]
            if safe(tuple(tuple(x) for x in trial), m, spec):
                cur = trial
    # drop leaves subsumed by another (fewer atoms, subset) for readability
    out: list[Leaf] = []
    for leaf in cur:
        t = tuple(leaf)
        if t not in out:
            out.append(t)
    return tuple(out)
