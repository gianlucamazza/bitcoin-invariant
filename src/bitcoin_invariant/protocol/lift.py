"""Lift a bounded result to an unbounded one when the program matches the T8 schema.

Schema (lineage adversary, i.e. T8's ``Lineage`` hypothesis holds by the trace model):
every leaf has a *proved* per-step outflow bound ``b``, with ``b <= B``; and every leaf with
``b > 0`` requires a relative age ``>= D``. Proved per-leaf bounds recognised:

- ``INTRO64.outflow<=b`` (by definition of the atom);
- L5 pattern: ``ccv[o1:*/0/m2;o0:SELF/0/m0]`` with ``TXHASH.amt[1]=b``
  (separation-results.md L5, formal proof for one covenant input);
- ``ccv[o0:SELF/0/m0]`` alone: output 0 is SELF with at least the input amount, so ``b = 0``.

Then the withdrawing spends of any trace form a subsequence spaced by ``>= D`` (a zero-outflow
spend only restarts the age), so ``T8_clock`` (formal/lean, mechanically verified) gives
``<= B`` in every ``D``-window for **every** horizon. The glue step (subsequence spacing) is a
paper argument (protocol-synthesis.md §4), so the label is "unbounded: Lean T8_clock + paper
glue", not "mechanically verified".
"""

from __future__ import annotations

import re
from typing import Any

from .trace import Program

_L5 = "ccv[o1:*/0/m2;o0:SELF/0/m0]"
_DEFAULT0 = "ccv[o0:SELF/0/m0]"


def leaf_bound(names: set[str]) -> int | None:
    bounds = [int(m.group(1)) for n in names if (m := re.fullmatch(r"INTRO64\.outflow<=(\d+)", n))]
    if _L5 in names:
        bounds += [
            int(m.group(1)) for n in names if (m := re.fullmatch(r"TXHASH\.amt\[1\]=(\d+)", n))
        ]
    if _DEFAULT0 in names:
        bounds.append(0)
    return min(bounds) if bounds else None


def t8_schema(program: Program, D: int, B: int) -> dict[str, Any]:
    reasons: list[str] = []
    for i, leaf in enumerate(program):
        names = {a.name for a in leaf}
        b = leaf_bound(names)
        if b is None:
            reasons.append(f"leaf {i}: no proved per-step outflow bound")
            continue
        if b > B:
            reasons.append(f"leaf {i}: bound {b} > B")
        ages = [int(m.group(1)) for n in names if (m := re.fullmatch(r"older\((\d+)\)", n))]
        if b > 0 and max(ages, default=0) < D:
            reasons.append(f"leaf {i}: outflow up to {b} without older(>= {D})")
    return {"schema_ok": not reasons, "reasons": reasons}
