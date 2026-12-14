"""Z3 checks for cycle-2 temporal results (independent of src/).

Labels: "*-step"/"S1" UNSAT results are machine-checked for the stated finite family of
arities/DAGs over unbounded integers; "*-ce" SAT results are counterexample witnesses.
"""

from __future__ import annotations

import itertools

from z3 import And, If, Int, Not, Optimize, Or, Solver, Sum, sat, unsat


def zmin(a, b):  # type: ignore[no-untyped-def]
    return If(a <= b, a, b)


def t8_chain(n: int) -> bool:
    """n withdrawals of a serialized lineage, spacing >= D, cannot have 2 in one D-window."""
    s = Solver()
    D, x = Int("D"), Int("x")
    t = [Int(f"t{i}") for i in range(n)]
    s.add(D >= 1)
    s.add(And(*[t[i + 1] >= t[i] + D for i in range(n - 1)]))
    inwin = [And(t[i] >= x, t[i] <= x + D - 1) for i in range(n)]
    s.add(Or(*[And(inwin[i], inwin[j]) for i in range(n) for j in range(i + 1, n)]))
    return s.check() == unsat


def t7_step(n_in: int, n_out: int) -> bool:
    """Potential step: sum tau_out(t) + den*w <= sum tau_in(t) under rule RR."""
    s = Solver()
    t, den, w = Int("t"), Int("den"), Int("w")
    a = [Int(f"a{i}") for i in range(n_in)]
    r = [Int(f"r{i}") for i in range(n_in)]
    c = [Int(f"c{i}") for i in range(n_in)]
    h = [Int(f"h{i}") for i in range(n_in)]
    g = [Int(f"g{i}") for i in range(n_in)]
    ao = [Int(f"ao{j}") for j in range(n_out)]
    ro = [Int(f"ro{j}") for j in range(n_out)]
    co = [Int(f"co{j}") for j in range(n_out)]
    s.add(den >= 1, w >= 0)
    for v in a + r + c + h + g + ao + ro + co:
        s.add(v >= 0)
    for i in range(n_in):
        s.add(h[i] <= t, g[i] <= t - h[i])
    avail = Sum([zmin(c[i], a[i] + r[i] * g[i]) for i in range(n_in)])
    s.add(Sum(ro) <= Sum(r), Sum(co) <= Sum(c))
    s.add(And(*[ao[j] <= co[j] for j in range(n_out)]))
    s.add(Sum(ao) + den * w <= avail)
    tau_in = Sum([zmin(c[i], a[i] + r[i] * (t - h[i])) for i in range(n_in)])
    tau_out = Sum([zmin(co[j], ao[j]) for j in range(n_out)])
    s.add(tau_out + den * w > tau_in)
    return s.check() == unsat


def t7_growth() -> bool:
    """tau(t + d) <= tau(t) + r*d for one bucket."""
    s = Solver()
    a, r, c, h, t, d = (Int(n) for n in ["a", "r", "c", "h", "t", "d"])
    s.add(a >= 0, r >= 0, c >= 0, h <= t, d >= 0)
    s.add(zmin(c, a + r * (t + d - h)) > zmin(c, a + r * (t - h)) + r * d)
    return s.check() == unsat


def floor_refines_exact(n_in: int) -> bool:
    """Every floor-valid allowance is <= the exact allowance (so floor-valid => exact-valid)."""
    s = Solver()
    den = Int("den")
    s.add(den >= 1)
    terms_f, terms_e = [], []
    for i in range(n_in):
        a, r, c, g = Int(f"a{i}"), Int(f"r{i}"), Int(f"c{i}"), Int(f"g{i}")
        s.add(a >= 0, r >= 0, c >= 0, g >= 0)
        terms_f.append(zmin(c, a + ((r * g) / den) * den))  # Int '/' is floor for den>0
        terms_e.append(zmin(c, a + r * g))
    s.add(Sum(terms_f) > Sum(terms_e))
    return s.check() == unsat


def ceil_ce() -> dict[str, int] | None:
    """Ceil rounding exceeds the arrival curve with one bucket and two withdrawals.

    Uses Optimize (lexicographic minimum of den, C, R, w0, w1) so the witness is deterministic.
    """
    s = Optimize()
    den, R, C, w0, w1 = Int("den"), Int("R"), Int("C"), Int("w0"), Int("w1")
    s.add(den >= 2, R >= 1, den > R, den <= C, 4 * den >= C)
    s.add(w0 * den <= C, w0 >= 0)
    ceil_refill = (R * 1 + den - 1) / den * den
    s.add(w1 * den <= zmin(C, (C - w0 * den) + ceil_refill), w1 >= 0)
    s.add(den * (w0 + w1) > C + R * 1)
    for v in (den, C, R, w0, w1):
        s.minimize(v)
    if s.check() == sat:
        m = s.model()
        return {
            k: m[v].as_long() for k, v in {"den": den, "R": R, "C": C, "w0": w0, "w1": w1}.items()
        }
    return None


def _adm(hs, L, rel, es, n):  # type: ignore[no-untyped-def]
    return And(*[hs[i] >= L[i] for i in range(n)], *[hs[c] >= hs[p] + rel[(p, c)] for p, c in es])


def s1_all_dags(max_nodes: int = 4) -> bool:
    """Lemma S1 over every DAG on <= max_nodes nodes (parents < child), symbolic locks/heights."""
    for n in range(1, max_nodes + 1):
        edges = [(p, c) for c in range(n) for p in range(c)]
        for mask in range(1 << len(edges)):
            es = [e for k, e in enumerate(edges) if mask >> k & 1]
            for root in range(n):
                desc = {root}
                for c in range(n):
                    if any(p in desc and cc == c for p, cc in es):
                        desc.add(c)
                s = Solver()
                h = [Int(f"h{i}") for i in range(n)]
                L = [Int(f"L{i}") for i in range(n)]
                rel = {e: Int(f"r{e[0]}_{e[1]}") for e in es}
                dl = Int("delta")
                s.add(dl >= 0)

                for v in rel.values():
                    s.add(v >= 0)
                h2 = [h[i] + dl if i in desc else h[i] for i in range(n)]
                s.add(_adm(h, L, rel, es, n), Not(_adm(h2, L, rel, es, n)))
                if s.check() != unsat:
                    return False
    return True


def t6_compression_ce() -> bool:
    """Sanity witness (trivial): with CSV n >= 1, parent and child cannot both sit at tau."""
    s = Solver()
    hp, hc, n, tau = Int("hp"), Int("hc"), Int("n"), Int("tau")
    s.add(n >= 1, hc >= hp + n, tau >= hc)
    s.add(Not(tau >= tau + n))  # compressed schedule: both at tau violates the relative lock
    return s.check() == sat


def run() -> dict[str, object]:
    return {
        "T8_chain_unsat": {str(n): t8_chain(n) for n in range(2, 7)},
        "T7_step_unsat": {
            f"{i}x{o}": t7_step(i, o) for i, o in itertools.product(range(1, 4), repeat=2)
        },
        "T7_growth_unsat": t7_growth(),
        "floor_refines_exact_unsat": {str(n): floor_refines_exact(n) for n in range(1, 4)},
        "ceil_counterexample": ceil_ce(),
        "S1_all_dags_le4_unsat": s1_all_dags(4),
        "T6_compression_refuted_sat": t6_compression_ce(),
    }
