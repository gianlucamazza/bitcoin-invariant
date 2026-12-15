"""Cycle-4 experiments EXP-027..031 (trace-level synthesis); hypotheses H23-H27 (registry)."""

from __future__ import annotations

import itertools
import math
from typing import Any

from ..expressibility.primitives import FAMILIES, PRIMITIVE_SETS, vocabulary
from ..oracle.trace_oracle import oracle_violation
from ..protocol.lift import t8_schema
from ..protocol.synth import config_for, decide, honest_at, honest_window, minimize
from ..protocol.trace import Calendar, Checker, Program, Spec, TraceModel, Window, accepted
from ..temporal.windows import calendar_max, max_window_sum

D, B, A0, H, K = 2, 1, 3, 8, 4
M = TraceModel(A0=A0, H=H, k=K)
NO_CSV = ("SIG", "CLTV", "CCV", "TXHASH")
EXPIRY_ROWS = {
    "E6' +EXPIRY+INTRO64": ("SIG", "CLTV", "CSV", "EXPIRY", "INTRO64"),
    "E6' +EXPIRY+CCV+TXHASH": ("SIG", "CLTV", "CSV", "EXPIRY", "CCV", "TXHASH"),
}


def _names(p: Program) -> list[list[str]]:
    return [[a.name for a in leaf] for leaf in p]


def _oracle_agrees(p: Program, m: TraceModel, spec: Spec) -> bool:
    mine = Checker(p, m, spec).violation() is not None
    kind, size = ("window", spec.W) if isinstance(spec, Window) else ("calendar", spec.P)
    other = oracle_violation(
        accepted(p), m.A0, m.H, m.k, m.split, kind, size, spec.L, m.progs, m.max_outs
    )
    return mine == other


def _cell(
    fams: tuple[str, ...], spec: Spec, honest: list[Any], m: TraceModel, do_min: bool = True
) -> dict[str, Any]:
    r = decide(fams, spec, honest, m)
    cell: dict[str, Any] = r.summary()
    prog = r.program if r.outcome == "found" else None
    if prog is not None:
        cell["oracle_agrees"] = _oracle_agrees(prog, m, spec)
        sent = m.sentinel(D)
        cell["sentinel_safe"] = Checker(prog, sent, spec).violation() is None
        if do_min:
            mp = minimize(prog, sent, spec)
            cell["minimized"] = _names(mp)
            cell["minimized_oracle_agrees"] = _oracle_agrees(mp, m, spec)
            cell["t8_schema"] = t8_schema(mp, D, B)
    elif r.counterexample:
        # the last rejected candidate must be unsafe for the independent oracle too
        cell["counterexample_len"] = len(r.counterexample)
        cell["oracle_agrees"] = _oracle_agrees(r.rejected, m, spec)
    return cell


# --------------------------------------------------------------------------- EXP-027
def exp027() -> dict[str, Any]:
    voc = {a.name: a for a in vocabulary(("SIG", "CLTV", "CSV", "INTRO64"), config_for(M))}
    p_t8: Program = ((voc["sig(hot)"], voc[f"older({D})"], voc[f"INTRO64.outflow<={B}"]),)
    rows = []
    mism = 0
    for W in range(1, 2 * D + 2):
        ck = Checker(p_t8, M, Window(W, B))
        v, tr = ck.worst()
        pred = min(A0, B * math.ceil(min(W, H - D) / D))
        log = [(h, c.outflow) for h, c in tr if c.outflow]
        ext = max_window_sum(log, W)[0] if log else 0
        ok = v == pred and ext == v
        mism += not ok
        rows.append(
            {
                "W": W,
                "max_window": v,
                "predicted": pred,
                "windows_py": ext,
                "witness": log,
                "ok": ok,
            }
        )
    cal_v, cal_tr = Checker(p_t8, M, Calendar(D, B)).worst()
    cal_log = [(h, c.outflow) for h, c in cal_tr if c.outflow]
    cal_ext = calendar_max(cal_log, D)[0] if cal_log else 0
    # independent oracle on a fixed program family x models x specs
    fam_progs: dict[str, Program] = {
        "T8": p_t8,
        "no_csv": ((voc[f"INTRO64.outflow<={B}"],),),
        "older1": ((voc["older(1)"], voc[f"INTRO64.outflow<={B}"]),),
        "cltv_only": ((voc[f"after({D})"], voc[f"INTRO64.outflow<={B}"]),),
    }
    oracle_rows = []
    for split in (False, True):
        m = TraceModel(A0=A0, H=H, k=K, split=split)
        for n, p in fam_progs.items():
            for spec in (Window(D, B), Window(D + 1, 2 * B), Calendar(D, B)):
                ag = _oracle_agrees(p, m, spec)
                oracle_rows.append({"split": split, "program": n, "spec": repr(spec), "agree": ag})
    dis = sum(1 for r in oracle_rows if not r["agree"])
    ok = mism == 0 and dis == 0 and cal_ext == cal_v
    return {
        "model": repr(M),
        "program": _names(p_t8),
        "window_rows": rows,
        "calendar_worst": {"value": cal_v, "calendar_max_py": cal_ext, "witness": cal_log},
        "oracle_rows": oracle_rows,
        "oracle_disagreements": dis,
        "verdict": "H23 supported (EXP-027 part)" if ok else "H23 falsified",
    }


# --------------------------------------------------------------------------- EXP-028
H24_FOUND = {"E4 +CCV+TXHASH", "E5 +INTRO64"}
H24_NONE = {
    "E0 tapscript",
    "E2 +CTV",
    "E3 +TXHASH",
    "E4 +CCV",
    "E4 +CCV+CTV",
    "no-CSV {SIG,CLTV,CCV,TXHASH}",
}


def exp028() -> dict[str, Any]:
    spec, hon = Window(D, B), honest_window(M, D, B)
    rows: dict[str, Any] = {}
    sets = dict(PRIMITIVE_SETS)
    sets["no-CSV {SIG,CLTV,CCV,TXHASH}"] = NO_CSV
    for name, fams in sets.items():
        rows[name] = _cell(fams, spec, hon, M)
    misses = [n for n in H24_FOUND if rows[n]["outcome"] != "found"]
    misses += [n for n in H24_NONE if rows[n]["outcome"] != "none_within_bounds"]
    schema_fail = [n for n in H24_FOUND if not rows[n].get("t8_schema", {}).get("schema_ok")]
    oracle_bad = [
        n
        for n, r in rows.items()
        if r.get("oracle_agrees") is False or r.get("minimized_oracle_agrees") is False
    ]
    verdict = "H24 cells: " + ("supported" if not misses else f"falsified {sorted(misses)}")
    verdict += "; T8 schema of minimized programs: " + (
        "supported" if not schema_fail else f"falsified {sorted(schema_fail)}"
    )
    return {
        "model": repr(M),
        "spec": repr(spec),
        "honest": [(h, repr(c)) for h, c in hon],
        "rows": rows,
        "unpredicted_rows": sorted(set(rows) - H24_FOUND - H24_NONE),
        "oracle_disagreements": oracle_bad,
        "verdict": verdict,
    }


# --------------------------------------------------------------------------- EXP-029
def exp029() -> dict[str, Any]:
    spec = Calendar(D, B)
    exact_hon = honest_at(M, [D - 1, D], B)
    safety_hon = honest_at(M, [D, 2 * D, 3 * D], B)
    exact: dict[str, Any] = {}
    for name, fams in {**PRIMITIVE_SETS, **EXPIRY_ROWS}.items():
        exact[name] = _cell(fams, spec, exact_hon, M, do_min=False)
    safety = {
        "{CSV,CCV,TXHASH}": _cell(("CSV", "CCV", "TXHASH"), spec, safety_hon, M, do_min=False),
        "{CSV,INTRO64}": _cell(("CSV", "INTRO64"), spec, safety_hon, M, do_min=False),
    }
    miss = [n for n in PRIMITIVE_SETS if exact[n]["outcome"] != "none_within_bounds"]
    miss += [n for n in EXPIRY_ROWS if exact[n]["outcome"] != "found"]
    miss += [n for n, r in safety.items() if r["outcome"] != "found"]
    return {
        "model": repr(M),
        "spec": repr(spec),
        "exact_reset_honest": [(h, repr(c)) for h, c in exact_hon],
        "safety_honest": [(h, repr(c)) for h, c in safety_hon],
        "exact_reset": exact,
        "safety_only": safety,
        "independent_theorem": "C-cal (formal/lean CalSliding / T6b shift closure)",
        "verdict": "H26 supported" if not miss else f"H26 falsified {sorted(miss)}",
    }


# --------------------------------------------------------------------------- EXP-030
def exp030() -> dict[str, Any]:
    ms = TraceModel(A0=A0, H=H, k=K, split=True)
    spec = Window(D, B)
    voc = {a.name: a for a in vocabulary(("SIG", "CSV", "INTRO64"), config_for(ms))}
    p_t8: Program = ((voc["sig(hot)"], voc[f"older({D})"], voc[f"INTRO64.outflow<={B}"]),)
    ce = Checker(p_t8, ms, spec).violation()
    part_a = {
        "violation_found": ce is not None,
        "trace": [(h, repr(c)) for h, c in (ce or [])],
        "oracle_agrees": _oracle_agrees(p_t8, ms, spec),
    }
    sets = {
        "{CSV,CCV,TXHASH}": ("CSV", "CCV", "TXHASH"),
        "{CSV,INTRO64}": ("CSV", "INTRO64"),
        "E4 +CCV+TXHASH": PRIMITIVE_SETS["E4 +CCV+TXHASH"],
        "E5 +INTRO64": PRIMITIVE_SETS["E5 +INTRO64"],
    }
    to_any = {
        n: _cell(f, spec, honest_window(ms, D, B, "ANY"), ms, do_min=False) for n, f in sets.items()
    }
    to_hot = {
        n: _cell(f, spec, honest_window(ms, D, B, "HOT"), ms, do_min=False) for n, f in sets.items()
    }
    miss = []
    if ce is None:
        miss.append("(a)")
    miss += [f"(b) {n}" for n, r in to_any.items() if r["outcome"] != "none_within_bounds"]
    miss += [
        f"(c) {n}" for n in ("{CSV,CCV,TXHASH}", "{CSV,INTRO64}") if to_hot[n]["outcome"] != "found"
    ]
    return {
        "model": repr(ms),
        "spec": repr(spec),
        "a_fragmentation": part_a,
        "b_withdraw_to_ANY": to_any,
        "c_withdraw_to_HOT": to_hot,
        "verdict": "H25 supported" if not miss else f"H25 falsified {miss}",
    }


# --------------------------------------------------------------------------- EXP-031
H27_PRED = sorted(
    [
        ["CCV", "CSV", "TXHASH"],
        ["CSV", "INTRO64"],
        ["CCV", "CLTV", "EXPIRY", "TXHASH"],
        ["CLTV", "EXPIRY", "INTRO64"],
    ]
)


def exp031() -> dict[str, Any]:
    spec, hon = Window(D, B), honest_window(M, D, B)
    ok_sets: list[tuple[str, ...]] = []
    tried = 0
    for n in range(len(FAMILIES) + 1):
        for sub in itertools.combinations(FAMILIES, n):
            if any(set(s) <= set(sub) for s in ok_sets):
                continue  # monotone: supersets realize too, and are not minimal
            tried += 1
            if decide(sub, spec, hon, M).outcome == "found":
                ok_sets.append(sub)
    got = sorted(sorted(s) for s in ok_sets)
    return {
        "families": list(FAMILIES),
        "subsets_decided": tried,
        "minimal_sets": got,
        "predicted": H27_PRED,
        "verdict": "H27 supported" if got == H27_PRED else "H27 falsified",
    }


# --------------------------------------------------------------------------- EXP-032
def _predict(leaf: Any, age: int, h: int, seq: int, lock: int, right_key: bool) -> bool:
    """Model prediction for a concrete spend via the documented correspondence.

    Effective context: the spender's nSequence claims an age, nLockTime claims an earliest height
    ``lock + 1``. Consensus validity = claims not exceeding reality (BIP 68 / IsFinalTx) and every
    atom true at the claimed context (formal-model.md §3: older(n) age>=n, after(n) height>=n).
    """
    disabled = bool(seq & (1 << 31))
    if not disabled and seq > age:  # BIP 68 relative lock not yet met
        return False
    if lock >= h and seq != 0xFFFFFFFF:  # IsFinalTx: nLockTime < height
        return False
    eff_age = -1 if disabled else seq
    ok = right_key
    if leaf.older is not None:
        ok = ok and eff_age >= leaf.older
    if leaf.after is not None:
        ok = ok and lock + 1 >= leaf.after
    return ok


def exp032() -> dict[str, Any]:
    import hashlib

    from ..lowering import regtest as rt
    from ..lowering.secp import N, xonly
    from ..lowering.tapscript import Leaf, p2tr_address, p2tr_spk, taproot_output
    from ..lowering.tx import Spend, signed_script_spend

    bindir = rt.bin_dir()
    if bindir is None:
        return {"verdict": "not run: bitcoind not found (set BITCOIN_BIN)"}

    def key(tag: str) -> int:
        return (
            int.from_bytes(
                hashlib.sha256(b"bitcoin-invariant/regtest/" + tag.encode()).digest(), "big"
            )
            % N
        )

    hot, internal_sk, wrong = key("hot"), key("internal"), key("wrong")
    hot_x, internal = xonly(hot), xonly(internal_sk)
    rows: list[dict[str, Any]] = []
    with rt.Node(bindir) as node:
        version = node.cli("getnetworkinfo")["subversion"]
        node.cli("createwallet", "w")
        mine_to = node.cli("getnewaddress", "", "bech32m")
        node.cli("generatetoaddress", "110", mine_to)
        dest_spk = bytes.fromhex(node.cli("getaddressinfo", mine_to)["scriptPubKey"])

        def run(
            label: str, mk_leaf: Any, age: int, dh: int, seq: int, dlock: int, right: bool = True
        ) -> None:
            tip = int(node.cli("getblockcount"))
            c = tip + 1  # funding confirms in the next block
            leaf = mk_leaf(c)
            script = leaf.script()
            qx, _ = taproot_output(internal, script)
            addr = p2tr_address(qx)
            desc = node.cli(
                "getdescriptorinfo", f"tr({internal.hex()},{leaf.miniscript(hot_x.hex())})"
            )
            core_addr = node.cli("deriveaddresses", desc["descriptor"])[0]
            txid = node.cli("sendtoaddress", addr, "0.001")
            node.cli("generatetoaddress", "1", mine_to)
            raw = node.cli("getrawtransaction", txid, "true")
            vout = next(o for o in raw["vout"] if o["scriptPubKey"]["hex"] == p2tr_spk(qx).hex())
            h = c + age  # inclusion height of the spend = next block
            while int(node.cli("getblockcount")) < h - 1:
                node.cli("generatetoaddress", "1", mine_to)
            lock = h + dlock
            amount = rt.sats(vout["value"])
            sp = Spend(
                txid,
                int(vout["n"]),
                amount,
                p2tr_spk(qx),
                seq,
                max(lock, 0),
                amount - 1000,
                dest_spk,
            )
            tx = signed_script_spend(sp, hot if right else wrong, internal, script).hex()
            res = node.cli("testmempoolaccept", json_list(tx))[0]
            allowed = bool(res["allowed"])
            mined = None
            if allowed:
                node.cli("sendrawtransaction", tx)
                node.cli("generatetoaddress", "1", mine_to)
                mined = (
                    int(node.cli("getrawtransaction", res["txid"], "true").get("confirmations", 0))
                    >= 1
                )
            pred = _predict(leaf, age, h, seq, max(lock, 0), right)
            rows.append(
                {
                    "label": label,
                    "script": script.hex(),
                    "address_matches_core": addr == core_addr,
                    "coin_height": c,
                    "spend_height": h,
                    "age": age,
                    "nSequence": seq,
                    "nLockTime": max(lock, 0),
                    "core_allowed": allowed,
                    "reject_reason": res.get("reject-reason"),
                    "mined": mined,
                    "model_predicts": pred,
                    "match": pred == allowed and (mined in (None, True)),
                }
            )

        nofin = 0xFFFFFFFE
        run("pk", lambda c: Leaf(hot_x), 1, 0, nofin, -1)
        run("pk wrong key", lambda c: Leaf(hot_x), 1, 0, nofin, -1, right=False)
        for age, seq in ((2, 2), (3, 3), (4, 4), (3, 2), (4, 3), (3, 4)):
            run(f"older(3) age={age} seq={seq}", lambda c: Leaf(hot_x, older=3), age, 0, seq, -1)
        # after(n) with n = c + 3; spend heights n-1, n, n+1 with various locktimes
        for age, dlock in ((2, -1), (3, -1), (4, -1), (4, -3), (3, 0)):
            run(
                f"after(c+3) h=c+{age} lock=h{dlock:+d}",
                lambda c: Leaf(hot_x, after=c + 3),
                age,
                0,
                nofin,
                dlock,
            )
        for seq in (3, 2):
            run(
                f"after(c+3)&older(3) seq={seq}",
                lambda c: Leaf(hot_x, after=c + 3, older=3),
                3,
                0,
                seq,
                -1,
            )
    mism = [r["label"] for r in rows if not r["match"]]
    bsst = _bsst_runs()
    addr_bad = [r["label"] for r in rows if not r["address_matches_core"]]
    ok = not mism and not addr_bad
    return {
        "bitcoind": version,
        "bitcoind_sha256": _sha256_file(bindir / "bitcoind"),
        "rows": rows,
        "bsst": bsst,
        "mismatches": mism,
        "address_mismatches": addr_bad,
        "verdict": "H28 supported" if ok else f"H28 falsified {mism + addr_bad}",
    }


def json_list(tx: str) -> str:
    return '["' + tx + '"]'


def _sha256_file(p: Any) -> str:
    import hashlib

    return hashlib.sha256(p.read_bytes()).hexdigest()


def _bsst_runs() -> dict[str, Any]:
    """Recorded B'SST cross-check (no prediction, H28). Z3 mode is disabled: it did not finish
    within 300 s per leaf on this machine; without Z3, B'SST reports constraint shapes only."""
    import os
    import re
    import subprocess
    import sys
    import tempfile
    from pathlib import Path

    root = Path(os.environ.get("BSST_DIR", Path.home() / ".local/opt/bsst"))
    tool = root / "bsst/__init__.py"
    if not tool.exists():
        return {"run": False, "reason": "B'SST not installed (set BSST_DIR)"}
    commit = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True
    ).stdout.strip()
    out: dict[str, Any] = {"run": True, "z3": False, "tool": "bsst", "commit": commit}
    for name, src in (
        ("sig&older(3)", "$pk CHECKSIGVERIFY 3 CHECKSEQUENCEVERIFY"),
        (
            "sig&after(5)&older(3)",
            "$pk CHECKSIGVERIFY 4 CHECKLOCKTIMEVERIFY VERIFY 3 CHECKSEQUENCEVERIFY",
        ),
    ):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write(src + "\n")
        r = subprocess.run(
            [sys.executable, "-I", str(tool), f"--input-file={f.name}"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        Path(f.name).unlink()
        cons = re.findall(r"^\s+((?:CHECKSIG|CLTV|CSV)\([^)]*\))", r.stdout, re.M)
        out[name] = {"script": src, "constraints": cons}
    return out


# --------------------------------------------------------------------------- EXP-033
def _programs_from_results() -> list[tuple[str, Program, TraceModel, Spec]]:
    """Every program recorded by EXP-027..030 (read back from research/results), by atom name."""
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parents[3] / "research" / "results"
    fams = ("SIG", "CLTV", "CSV", "CTV", "TXHASH", "TXHASHX", "CCV", "INTRO64", "CATCSFS", "EXPIRY")
    voc = {a.name: a for a in vocabulary(fams, config_for(M))}

    def prog(leaves: list[list[str]]) -> Program:
        return tuple(tuple(voc[n] for n in leaf) for leaf in leaves)

    out: list[tuple[str, Program, TraceModel, Spec]] = []
    r27 = json.loads((root / "EXP-027" / "result.json").read_text())
    out.append(("EXP-027 T8", prog(r27["program"]), M, Window(D, B)))
    ms = TraceModel(A0=A0, H=H, k=K, split=True)
    for exp, key, model, spec in (
        ("EXP-028", "rows", M, Window(D, B)),
        ("EXP-029", "exact_reset", M, Calendar(D, B)),
        ("EXP-029", "safety_only", M, Calendar(D, B)),
        ("EXP-030", "b_withdraw_to_ANY", ms, Window(D, B)),
        ("EXP-030", "c_withdraw_to_HOT", ms, Window(D, B)),
    ):
        res = json.loads((root / exp / "result.json").read_text())[key]
        for row, cell in res.items():
            for field in ("leaves", "minimized", "rejected_leaves"):
                if cell.get(field):
                    out.append((f"{exp} {key} {row} {field}", prog(cell[field]), model, spec))
    return out


def exp033() -> dict[str, Any]:
    try:
        from ..oracle.trace_smt import smt_violation
    except ImportError:  # pragma: no cover
        return {"verdict": "not run: z3-solver not installed"}
    rows = []
    for label, p, m, spec in _programs_from_results():
        mine = Checker(p, m, spec).violation() is not None
        kind, size = ("window", spec.W) if isinstance(spec, Window) else ("calendar", spec.P)
        smt = smt_violation(
            accepted(p), m.A0, m.H, m.k, m.split, kind, size, spec.L, m.progs, m.max_outs
        )
        rows.append(
            {
                "program": label,
                "checker": mine,
                "smt": smt["violation"],
                "contexts": smt["contexts"],
                "agree": mine == smt["violation"],
            }
        )
    dis = [r["program"] for r in rows if not r["agree"]]
    return {
        "programs": len(rows),
        "rows": rows,
        "disagreements": dis,
        "verdict": "H29 supported" if not dis else f"H29 falsified ({len(dis)} disagreements)",
    }
