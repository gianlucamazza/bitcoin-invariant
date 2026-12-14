"""Experiment harness (ADR-0010): deterministic result.json + variable provenance.json."""

from __future__ import annotations

import json
import platform
import subprocess
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

RESULTS_DIR = Path(__file__).resolve().parents[3] / "research" / "results"


@dataclass(frozen=True)
class Experiment:
    id: str
    version: int
    question: str
    hypotheses: tuple[str, ...]
    run: Callable[[], dict[str, Any]]


def _git_commit() -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
            cwd=RESULTS_DIR.parent.parent,
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--", "src"],
            capture_output=True,
            text=True,
            cwd=RESULTS_DIR.parent.parent,
        ).stdout.strip()
        return out + ("-dirty" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def execute(exp: Experiment) -> dict[str, Any]:
    t0 = time.perf_counter()
    body = exp.run()
    elapsed = time.perf_counter() - t0
    result = {
        "id": exp.id,
        "version": exp.version,
        "question": exp.question,
        "hypotheses": list(exp.hypotheses),
        **body,
    }
    out = RESULTS_DIR / exp.id
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    prov = {
        "git_commit": _git_commit(),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "wall_clock_seconds": round(elapsed, 3),
    }
    (out / "provenance.json").write_text(json.dumps(prov, indent=2, sort_keys=True) + "\n")
    return result
