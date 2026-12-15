"""``invariant`` — provisional research CLI (cycle 3). Every subcommand is backed by a working,
tested model; nothing here talks to a network or handles keys.

  invariant verify            run the Lean checks (`make lean`) and/or Z3 checks (`make verify`)
  invariant classify          capability matrix (policy x primitive set) in the finite model
  invariant synthesize P S    program for policy P with primitive set S (exact or safe_live)
  invariant compare S1 S2     policies separating two primitive sets
  invariant counterexample P S  non-realizability certificate (finite model only)
  invariant benchmark         timing of the decision procedure per primitive set

Results are statements about the finite model (research/expressibility/formal-model.md);
``none_in_model`` is never a general impossibility.
"""

from __future__ import annotations

import argparse
import functools
import json
import subprocess
import sys
import time
from pathlib import Path

from .expressibility.model import UniverseConfig
from .expressibility.policies import RECURSIVE, catalog, catalog_for
from .expressibility.primitives import PRIMITIVE_SETS, vocabulary
from .expressibility.realize import Engine, Space, cegis

ALL = ("SIG", "CLTV", "CSV", "CTV", "TXHASH", "TXHASHX", "CCV", "INTRO64", "CATCSFS", "EXPIRY")


INSTANCE = UniverseConfig()
UNIFORM = UniverseConfig(in_amts=(1, 2, 3, 4))


@functools.cache
def _space(cfg: UniverseConfig) -> Space:
    return Space(cfg, vocabulary(ALL, cfg))


def _cfg(policy: str, semantics: str) -> UniverseConfig:
    """Primary semantics: uniform (amount varies) for recursive policies, instance otherwise."""
    if semantics == "primary":
        return UNIFORM if policy in RECURSIVE else INSTANCE
    return UNIFORM if semantics == "uniform" else INSTANCE


def _engine(policy: str, fams: tuple[str, ...], semantics: str) -> Engine:
    cfg = _cfg(policy, semantics)
    return Engine(_space(cfg).restrict(fams), catalog_for(cfg.amounts)[policy])


def _set(name: str) -> tuple[str, ...]:
    if name in PRIMITIVE_SETS:
        return PRIMITIVE_SETS[name]
    fams = tuple(name.split("+"))
    unknown = [f for f in fams if f not in ALL]
    if unknown:
        raise SystemExit(
            f"unknown families {unknown}; sets: {list(PRIMITIVE_SETS)} or e.g. SIG+CCV"
        )
    return fams


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="invariant", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("verify")
    v.add_argument("--what", choices=("lean", "z3", "all"), default="all")
    sub.add_parser("classify").add_argument(
        "--mode", choices=("exact", "safe_live"), default="exact"
    )
    s = sub.add_parser("synthesize")
    s.add_argument("policy")
    s.add_argument("primitives")
    s.add_argument("--mode", choices=("exact", "safe_live"), default="exact")
    s.add_argument("--cegis", action="store_true")
    c = sub.add_parser("compare")
    c.add_argument("a")
    c.add_argument("b")
    c.add_argument("--mode", choices=("exact", "safe_live"), default="exact")
    x = sub.add_parser("counterexample")
    x.add_argument("policy")
    x.add_argument("primitives")
    x.add_argument("--mode", choices=("exact", "safe_live"), default="exact")
    sub.add_parser("benchmark")
    ap.add_argument(
        "--semantics",
        choices=("primary", "uniform", "instance"),
        default="primary",
        help="primary = uniform amounts for recursive policies, instance otherwise",
    )
    a = ap.parse_args(argv)
    cfg = UNIFORM
    pols = catalog()

    if a.cmd == "verify":
        root = Path(__file__).resolve().parents[2]
        targets = (
            ["lean", "verify"] if a.what == "all" else ["lean" if a.what == "lean" else "verify"]
        )
        rc = 0
        for tgt in targets:
            rc |= subprocess.run(["make", tgt], cwd=root).returncode
        return rc
    if a.cmd == "classify":
        print("set".ljust(18), " ".join(p[:9].ljust(9) for p in pols))
        for row, fams in PRIMITIVE_SETS.items():
            cells = []
            for p in pols:
                r = _engine(p, fams, a.semantics).solve(a.mode)
                cells.append(("yes" if r.outcome == "realized" else "no").ljust(9))
            print(row.ljust(18), " ".join(cells))
        print(f"\n{a.mode}; {a.semantics} semantics; 'no' = none in this model, not impossibility")
        return 0
    if a.cmd in ("synthesize", "counterexample"):
        if a.policy not in pols:
            raise SystemExit(f"unknown policy; known: {list(pols)}")
        eng = _engine(a.policy, _set(a.primitives), a.semantics)
        if a.cmd == "synthesize" and a.cegis:
            print(json.dumps(cegis(eng, a.mode), indent=2))
            return 0
        r = eng.solve(a.mode)
        if a.cmd == "counterexample" and r.outcome == "realized":
            print("realized in the finite model: no certificate exists")
            return 1
        out = r.summary()
        if r.outcome == "realized":
            out["leaves"] = r.leaves
            out["recheck"] = eng.recheck(a.mode)
        print(json.dumps(out, indent=2))
        return 0
    if a.cmd == "compare":
        ra = {p for p in pols if _engine(p, _set(a.a), a.semantics).decide(a.mode)}
        rb = {p for p in pols if _engine(p, _set(a.b), a.semantics).decide(a.mode)}
        print(
            json.dumps(
                {
                    "only_" + a.a: sorted(ra - rb),
                    "only_" + a.b: sorted(rb - ra),
                    "both": sorted(ra & rb),
                },
                indent=2,
            )
        )
        return 0
    if a.cmd == "benchmark":
        t0 = time.perf_counter()
        sp = _space(cfg)
        print(
            f"universe {sp.O * sp.M} contexts, {len(sp.atoms)} atoms, "
            f"build {time.perf_counter() - t0:.2f}s"
        )
        for row, fams in PRIMITIVE_SETS.items():
            t = time.perf_counter()
            for p in pols:
                _engine(p, fams, a.semantics).solve("exact")
            print(f"{row:18s} {time.perf_counter() - t:7.2f}s for {len(pols)} policies (exact)")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
