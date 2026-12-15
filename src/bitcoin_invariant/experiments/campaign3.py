"""Cycle-3 campaign: Lean status and Bitcoin Script expressibility (EXP-018 .. EXP-026).

Protocols: research/experiments/EXP-018.md .. EXP-026.md. Predictions H14-H22 were committed in
research/hypotheses/registry.md (ff3a087) before these experiments were run (H14 excepted, see
there).
"""

from __future__ import annotations

import functools
import itertools
import json
import random
import re
from pathlib import Path
from typing import Any

from ..expressibility.model import Ctx, Out, UniverseConfig, universe
from ..expressibility.policies import RECURSIVE, Policy, catalog, catalog_for
from ..expressibility.primitives import FAMILIES, PRIMITIVE_SETS, vocabulary
from ..expressibility.realize import Engine, Space, cegis
from ..oracle.policy_oracle import oracle_policy

ROOT = Path(__file__).resolve().parents[3]
CFG = UniverseConfig()  # instance semantics: one known covenant amount
CFG_U = UniverseConfig(in_amts=(1, 2, 3, 4))  # uniform semantics: required for SELF recursion
CFG_V = UniverseConfig(in_amts=(1, 2, 3, 4, 5, 6))  # wider amounts: sampled recursion validation
SEM = {"uniform": CFG_U, "instance": CFG, "validation": CFG_V}
MODES = ("exact", "safe_live")
ALL_FAMS = (*FAMILIES, "TXHASHX", "CATCSFS")


@functools.cache
def _space(sem: str = "uniform") -> Space:
    cfg = SEM[sem]
    return Space(cfg, vocabulary(ALL_FAMS, cfg))


def _pols(sem: str) -> dict[str, Policy]:
    """Policies with honest witnesses at every covenant amount of the semantics' universe."""
    return catalog_for(SEM[sem].amounts)


def _validate(leaves: list[list[str]], pol: str, n: int = 20_000) -> dict[str, int]:
    """Sampled validation of a named-atom program over amounts 1..6 (CFG_V) against the oracle."""
    voc = {a.name: a for a in vocabulary(ALL_FAMS, CFG_V)}
    prog = [[voc[x] for x in leaf] for leaf in leaves]
    rng = random.Random(210000)
    unsafe = 0
    for _ in range(n):
        c = _random_ctx(rng, CFG_V)
        if any(all(a(c) for a in leaf) for leaf in prog) and not oracle_policy(pol, c):
            unsafe += 1
    return {"sampled": n, "unsafe": unsafe}


@functools.cache
def _matrix(sem: str = "uniform") -> dict[tuple[str, str, str], dict[str, Any]]:
    sp, pols = _space(sem), _pols(sem)
    out: dict[tuple[str, str, str], dict[str, Any]] = {}
    for row, fams in PRIMITIVE_SETS.items():
        sub = sp.restrict(fams)
        for p in pols.values():
            eng = Engine(sub, p)
            for mode in MODES:
                r = eng.solve(mode)
                cell = r.summary()
                cell["leaves"] = r.leaves
                if r.outcome == "realized":
                    cell["recheck"] = eng.recheck(mode)
                    cell["accepts_self_outputs"] = eng.accepts_self()
                    if cell["accepts_self_outputs"]:
                        cell["validation_amounts_1_6"] = _validate(r.leaves, p.name)
                out[(row, p.name, mode)] = cell
    return out


def _primary(row: str, pol: str, mode: str) -> dict[str, Any]:
    """Primary semantics: uniform for recursive policies, instance for the others."""
    return _matrix("uniform" if pol in RECURSIVE else "instance")[(row, pol, mode)]


def _yn(cell: dict[str, Any]) -> str:
    return "Y" if cell["outcome"] == "realized" else "n"


# --------------------------------------------------------------------------- EXP-018
def exp018() -> dict[str, Any]:
    """Status of the Lean development as committed (the build itself is `make lean`)."""
    lean = ROOT / "formal" / "lean"
    ax = json.loads((lean / "axioms.json").read_text())
    files = [*sorted((lean / "BitcoinInvariant").glob("*.lean")), lean / "Temporal.lean"]
    banned = re.compile(r"\bsorry\b|\badmit\b|^axiom |native_decide|implemented_by", re.M)
    hits = [f.name for f in files if banned.search(f.read_text())]
    profile: dict[str, int] = {}
    for axs in ax["theorems"].values():
        k = ",".join(axs) or "none"
        profile[k] = profile.get(k, 0) + 1
    ok = ax["ok"] and not hits
    return {
        "lean_files": [f.name for f in files],
        "theorems_in_axiom_report": len(ax["theorems"]),
        "axiom_profile": dict(sorted(profile.items())),
        "banned_tokens_found_in": hits,
        "verdict": "H14 criteria met (registered post hoc)" if ok else "H14 criteria NOT met",
    }


# --------------------------------------------------------------------------- EXP-019
def exp019() -> dict[str, Any]:
    pols = _pols("uniform")
    ctxs = list(universe(CFG_U))
    rows = {}
    total_dis = 0
    for p in pols.values():
        dis = sum(p.pred(c) != oracle_policy(p.name, c) for c in ctxs)
        size = sum(p.pred(c) for c in ctxs)
        honest_ok = all(p.pred(h) for h in p.honest)
        rows[p.name] = {
            "policy_size": size,
            "universe": len(ctxs),
            "oracle_disagreements": dis,
            "honest_in_policy": honest_ok,
            "nontrivial": 0 < size < len(ctxs),
        }
        total_dis += dis
    ok = total_dis == 0 and all(r["honest_in_policy"] and r["nontrivial"] for r in rows.values())
    return {"policies": rows, "verdict": "H15 supported" if ok else "H15 falsified"}


# --------------------------------------------------------------------------- EXP-020
def exp020() -> dict[str, Any]:
    m = _matrix()
    row = "E0 tapscript"
    pols = list(catalog())
    got = {p: _yn(m[(row, p, "exact")]) + _yn(m[(row, p, "safe_live")]) for p in pols}
    predicted = {p: ("YY" if p in ("auth", "auth_after", "multisig") else "nn") for p in pols}
    # Lemma checks used by the parametric proofs (separation-results.md L1, L2), on this model.
    vocab = vocabulary(FAMILIES, CFG)
    e0_output_blind = all(a.scope == "inner" for a in vocab if a.family in ("SIG", "CLTV", "CSV"))
    hs = sorted(CFG.heights)
    nonmono = []
    for a in vocab:
        for c in itertools.islice(universe(CFG), 0, None, 97):
            for h1, h2 in itertools.pairwise(hs):
                lo = Ctx(c.in_amt, c.in_data, c.age, h1, c.signers, c.extra_in, c.outs)
                hi = Ctx(c.in_amt, c.in_data, c.age, h2, c.signers, c.extra_in, c.outs)
                if a(lo) and not a(hi):
                    nonmono.append(a.name)
    mismatches = {p: (got[p], predicted[p]) for p in pols if got[p] != predicted[p]}
    return {
        "E0_exact_safe_live": got,
        "predicted": predicted,
        "mismatches": mismatches,
        "lemma_L1_E0_atoms_output_blind": e0_output_blind,
        "lemma_L2_non_height_monotone_atoms": sorted(set(nonmono)),
        "verdict": "H16 supported" if not mismatches else "H16 falsified",
    }


# --------------------------------------------------------------------------- EXP-021
H17_PRED = {  # (row, policy): (exact, safe_live), from registry.md H17 (only predicted cells)
    **{("E2 +CTV", p): "nY" for p in ("vault", "sweep_cold", "single_input")},
    **{
        ("E2 +CTV", p): "nn"
        for p in ("conserve", "spend_limit", "rate_limit", "state_step", "attenuate")
    },
    **{("E4 +CCV", p): "Y?" for p in ("conserve", "state_step", "attenuate", "sweep_cold")},
    **{("E4 +CCV", p): "nn" for p in ("single_input", "spend_limit", "rate_limit")},
    **{("E4 +CCV+TXHASH", p): "?Y" for p in ("spend_limit", "rate_limit")},
    **{(r, p): "Y?" for r in ("E5 +INTRO64", "E5 +CAT+CSFS*") for p in catalog() if p != "expiry"},
    **{(r, "expiry"): "nn" for r in PRIMITIVE_SETS if r != "E6 +EXPIRY"},
}


def _table(sem: str) -> dict[str, dict[str, str]]:
    m, pols = _matrix(sem), list(catalog())
    return {
        r: {p: _yn(m[(r, p, "exact")]) + _yn(m[(r, p, "safe_live")]) for p in pols}
        for r in PRIMITIVE_SETS
    }


def _check_preds(table: dict[str, dict[str, str]]) -> list[dict[str, str]]:
    out = []
    for (r, p), pred in H17_PRED.items():
        got = table[r][p]
        if any(x != "?" and x != y for x, y in zip(pred, got, strict=True)):
            out.append({"row": r, "policy": p, "predicted": pred, "got": got})
    return out


def exp021() -> dict[str, Any]:
    res: dict[str, Any] = {}
    for sem in ("instance", "uniform"):
        m = _matrix(sem)
        table = _table(sem)
        mism = _check_preds(table)
        rech = [list(k) for k, v in m.items() if "recheck" in v and any(v["recheck"].values())]
        res[sem] = {
            "table_exact_safe_live": table,
            "prediction_mismatches": mism,
            "recheck_failures": rech,
            "cells": {
                f"{r} | {p} | {mode}": {k: v for k, v in c.items() if k != "leaves"}
                for (r, p, mode), c in sorted(m.items())
            },
        }
    unsound = {
        sem: sorted(
            f"{r} | {p} | {mode}"
            for (r, p, mode), c in _matrix(sem).items()
            if c.get("validation_amounts_1_6", {}).get("unsafe", 0) > 0
        )
        for sem in ("instance", "uniform")
    }
    pols = list(catalog())
    primary = {
        r: {p: _yn(_primary(r, p, "exact")) + _yn(_primary(r, p, "safe_live")) for p in pols}
        for r in PRIMITIVE_SETS
    }
    primary_unsound = sorted(
        f"{r} | {p} | {mode}"
        for r in PRIMITIVE_SETS
        for p in RECURSIVE
        for mode in MODES
        if _primary(r, p, mode).get("validation_amounts_1_6", {}).get("unsafe", 0) > 0
    )
    n = len(H17_PRED)
    return {
        "semantics": {k: repr(v) for k, v in SEM.items()},
        **res,
        "primary_table_exact_safe_live": primary,
        "primary_semantics": "uniform for " + ", ".join(RECURSIVE) + "; instance otherwise",
        "programs_accepting_self_and_unsafe_at_amounts_1_6": unsound,
        "primary_recursive_programs_unsafe_at_amounts_1_6": primary_unsound,
        "verdict": (
            "H17 (as registered, instance semantics): "
            f"{n - len(res['instance']['prediction_mismatches'])}/{n} cells confirmed; uniform: "
            f"{n - len(res['uniform']['prediction_mismatches'])}/{n}; "
            f"{len(primary_unsound)} primary recursive programs unsafe at amounts 1..6 (sampled)"
        ),
    }


# --------------------------------------------------------------------------- EXP-022
def _minimal(sem: str) -> dict[str, list[list[str]]]:
    sp, pols = _space(sem), _pols(sem)
    res: dict[str, list[list[str]]] = {}
    for p in pols.values():
        for mode in MODES:
            ok_sets: list[tuple[str, ...]] = []
            for k in range(len(FAMILIES) + 1):
                for sub in itertools.combinations(FAMILIES, k):
                    if any(set(s) <= set(sub) for s in ok_sets):
                        continue  # superset of a realizing set: realizable (monotone), not minimal
                    if Engine(sp.restrict(sub), p).decide(mode):
                        ok_sets.append(sub)
            res[f"{p.name}|{mode}"] = [sorted(s) for s in ok_sets]
    return res


def exp022() -> dict[str, Any]:
    pred = sorted([["CCV", "SIG", "TXHASH"], ["INTRO64", "SIG"]])
    out: dict[str, Any] = {"families_searched": list(FAMILIES)}
    verdicts = []
    for sem in ("instance", "uniform"):
        ms = _minimal(sem)
        out[sem] = ms
        ok = sorted(ms["spend_limit|exact"]) == pred
        verdicts.append(f"{sem}: {'supported' if ok else 'falsified'}")
    out["primary"] = {
        k: out["uniform" if k.split("|")[0] in RECURSIVE else "instance"][k] for k in out["uniform"]
    }
    ok = sorted(out["primary"]["spend_limit|exact"]) == pred
    verdicts.append(f"primary: {'supported' if ok else 'falsified'}")
    out["verdict"] = "H18 " + "; ".join(verdicts)
    return out


# --------------------------------------------------------------------------- EXP-023
def exp023() -> dict[str, Any]:
    sp, pols = _space(), _pols("uniform")
    m = _matrix()
    rows = []
    disagreements = 0
    for r, fams in PRIMITIVE_SETS.items():
        sub = sp.restrict(fams)
        for p in pols.values():
            for mode in MODES:
                c = cegis(Engine(sub, p), mode)
                full = m[(r, p.name, mode)]["outcome"]
                disagreements += c["outcome"] != full
                rows.append(
                    {
                        "row": r,
                        "policy": p.name,
                        "mode": mode,
                        "full": full,
                        "cegis": c["outcome"],
                        "examples": c["examples"],
                        "iterations": c["iterations"],
                    }
                )
    universe_size = sp.O * sp.M
    mean_frac_ppm = sum(x["examples"] for x in rows) * 1_000_000 // (len(rows) * universe_size)
    rech = [v["recheck"] for v in m.values() if "recheck" in v]
    bad = sum(1 for x in rech if any(x.values()))
    ok = disagreements == 0 and mean_frac_ppm < 100_000 and bad == 0
    return {
        "universe_size": universe_size,
        "cells": len(rows),
        "verdict_disagreements": disagreements,
        "mean_examples_fraction_ppm": mean_frac_ppm,
        "max_examples": max(x["examples"] for x in rows),
        "realized_programs_rechecked": len(rech),
        "recheck_failures": bad,
        "rows": rows,
        "verdict": "H19 supported" if ok else "H19 falsified",
    }


# --------------------------------------------------------------------------- EXP-024
def _separations(sem: str, mode: str) -> dict[str, list[str]]:
    pols = list(catalog())

    def cell(r: str, p: str) -> dict[str, Any]:
        return _primary(r, p, mode) if sem == "primary" else _matrix(sem)[(r, p, mode)]

    def realizes(r: str) -> set[str]:
        return {p for p in pols if cell(r, p)["outcome"] == "realized"}

    out = {}
    for a, b in itertools.permutations(PRIMITIVE_SETS, 2):
        only_a = sorted(realizes(a) - realizes(b))
        if only_a:
            out[f"{a} > {b}"] = only_a
    return out


def exp024() -> dict[str, Any]:
    predicted = [
        "E2 +CTV > E0 tapscript",
        "E4 +CCV > E0 tapscript",
        "E2 +CTV > E4 +CCV",
        "E4 +CCV > E2 +CTV",
        "E4 +CCV+TXHASH > E4 +CCV",
        "E6 +EXPIRY > E5 +INTRO64",
    ]
    res: dict[str, Any] = {}
    missing: dict[str, list[str]] = {}
    for sem in ("primary", "uniform", "instance"):
        ex, sl = _separations(sem, "exact"), _separations(sem, "safe_live")
        res[sem] = {
            "exact_separations": ex,
            "safe_live_separations": sl,
            "predicted_witnesses": {
                k: {"exact": ex.get(k), "safe_live": sl.get(k)} for k in predicted
            },
        }
        missing[sem] = [k for k in predicted if not (ex.get(k) or sl.get(k))]
    return {
        **res,
        "missing": missing,
        "verdict": "H20 supported (bounded witnesses, both semantics)"
        if not any(missing.values())
        else f"H20 falsified: missing {missing}",
    }


# --------------------------------------------------------------------------- EXP-025
BIG = UniverseConfig(
    in_amts=(1, 2, 3, 4, 5),
    datas=(0, 1, 2),
    extras=(0, 1, 2),
    max_outs=3,
    ages=(0, 1, 2, 3),
    heights=(0, 1, 2, 3),
)
BIG_I = UniverseConfig(
    in_amt=3, datas=(0, 1, 2), extras=(0, 1, 2), max_outs=3, ages=(0, 1, 2, 3), heights=(0, 1, 2, 3)
)


def _random_ctx(rng: random.Random, cfg: UniverseConfig) -> Ctx:
    extra = rng.choice(cfg.extras)
    amt = rng.choice(cfg.amounts)
    budget = amt + extra
    k = rng.randint(1, cfg.max_outs)
    outs = []
    for _ in range(k):
        a = rng.randint(0, budget)
        budget -= a
        p = rng.choice(cfg.progs)
        d = rng.choice(cfg.datas) if p == "SELF" else 0
        outs.append(Out(a, p, d))
    rng.shuffle(outs)
    return Ctx(
        amt,
        rng.choice(cfg.datas),
        rng.choice(cfg.ages),
        rng.choice(cfg.heights),
        rng.choice(cfg.signer_sets),
        extra,
        tuple(outs),
    )


def _cause(c: Ctx, sem: str = "uniform") -> str:
    syn = CFG_U if sem == "uniform" else CFG
    if c.in_amt not in syn.amounts:
        return "covenant amount outside synthesis universe"
    if len(c.outs) > syn.max_outs:
        return "more outputs than synthesis universe"
    if c.in_data not in syn.datas or any(o.data not in syn.datas for o in c.outs):
        return "state value outside synthesis universe"
    if c.extra_in not in syn.extras:
        return "extra input value outside synthesis universe"
    if c.age not in syn.ages or c.height not in syn.heights:
        return "time value outside synthesis universe"
    return "UNEXPLAINED"


def exp025() -> dict[str, Any]:
    """Primary programs (both modes) re-validated in larger universes against the oracle.

    Recursive policies (uniform semantics) are sampled over amounts 1..5; non-recursive ones
    (instance semantics) at their instance amount 3. ``missed`` is counted for exact mode only.
    """
    rng = random.Random(250000)
    samples = {
        "uniform": [_random_ctx(rng, BIG) for _ in range(6000)],
        "instance": [_random_ctx(rng, BIG_I) for _ in range(6000)],
    }
    vocab = {a.name: a for a in vocabulary(ALL_FAMS, BIG)}
    rows = []
    causes: dict[str, int] = {}
    for r in PRIMITIVE_SETS:
        for p in catalog():
            for mode in MODES:
                cell = _primary(r, p, mode)
                if cell["outcome"] != "realized":
                    continue
                sem = "uniform" if p in RECURSIVE else "instance"
                leaves = [[vocab[n] for n in leaf] for leaf in cell["leaves"]]
                unsafe = missed = 0
                cell_causes: dict[str, int] = {}
                for c in samples[sem]:
                    acc = any(all(a(c) for a in leaf) for leaf in leaves)
                    want = oracle_policy(p, c)
                    if acc == want or (want and mode != "exact"):
                        continue
                    if acc:
                        unsafe += 1
                    else:
                        missed += 1
                    k = ("unsafe: " if acc else "missed: ") + _cause(c, sem)
                    cell_causes[k] = cell_causes.get(k, 0) + 1
                    causes[k] = causes.get(k, 0) + 1
                rows.append(
                    {
                        "row": r,
                        "policy": p,
                        "mode": mode,
                        "semantics": sem,
                        "unsafe": unsafe,
                        "missed": missed,
                        "causes": cell_causes,
                    }
                )
    unexplained = sum(v for k, v in causes.items() if "UNEXPLAINED" in k)
    return {
        "sample_size_per_semantics": 6000,
        "big_universe": repr(BIG),
        "big_instance_universe": repr(BIG_I),
        "programs_validated": len(rows),
        "programs_with_failures": sum(1 for x in rows if x["unsafe"] or x["missed"]),
        "programs_unsafe": sorted(
            f"{x['row']} | {x['policy']} | {x['mode']}" for x in rows if x["unsafe"]
        ),
        "failure_causes": dict(sorted(causes.items())),
        "rows": rows,
        "verdict": "H21 supported" if unexplained == 0 else "H21 falsified (unexplained failure)",
    }


# --------------------------------------------------------------------------- EXP-026
def exp026() -> dict[str, Any]:
    rows = []
    sets = {
        k: PRIMITIVE_SETS[k]
        for k in ("E4 +CCV+TXHASH", "E5 +INTRO64", "E5 +CAT+CSFS*", "E3 +TXHASHX*")
    }
    for B in (1, 2, 3):
        cfg = UniverseConfig(in_amt=4, in_amts=tuple(sorted({B + 1, 4})), datas=(0,), extras=(0, 1))
        pol = catalog(in_amt=4, B=B)["spend_limit"]
        sp = Space(cfg, vocabulary(ALL_FAMS, cfg))
        for name, fams in sets.items():
            eng = Engine(sp.restrict(fams), pol)
            for mode in MODES:
                r = eng.solve(mode)
                rows.append(
                    {
                        "B": B,
                        "row": name,
                        "mode": mode,
                        "outcome": r.outcome,
                        "n_leaves": len(r.leaves),
                        "est_cost_bytes": r.cost,
                        "max_leaf_atoms": max((len(x) for x in r.leaves), default=0),
                    }
                )
    sweep = Engine(_space().restrict(PRIMITIVE_SETS["E2 +CTV"]), catalog()["sweep_cold"]).solve(
        "safe_live"
    )

    def leaves(row: str) -> list[int]:
        return [int(x["n_leaves"]) for x in rows if x["row"] == row and x["mode"] == "exact"]

    ccv, intro = leaves("E4 +CCV+TXHASH"), leaves("E5 +INTRO64")
    ok = ccv == sorted(ccv) and ccv[0] < ccv[-1] and len(set(intro)) == 1 and len(sweep.leaves) == 1
    return {
        "rows": rows,
        "ctv_sweep_cold_safe_live_leaves": len(sweep.leaves),
        "verdict": "H22 supported" if ok else "H22 falsified (see rows)",
        "note": "leaf counts come from a greedy cover of irredundant leaves: upper bounds",
    }
