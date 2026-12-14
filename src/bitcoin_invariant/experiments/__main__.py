"""Usage: python -m bitcoin_invariant.experiments (all | EXP-NNN ...)."""

from __future__ import annotations

import sys

from .campaign import EXPERIMENTS
from .common import execute


def main(argv: list[str]) -> int:
    ids = sorted(EXPERIMENTS) if not argv or argv == ["all"] else argv
    for i in ids:
        if i not in EXPERIMENTS:
            print(f"unknown experiment {i}; known: {', '.join(sorted(EXPERIMENTS))}")
            return 2
        res = execute(EXPERIMENTS[i])
        print(f"{i}: {res.get('verdict', '')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
