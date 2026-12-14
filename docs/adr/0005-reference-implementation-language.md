# ADR-0005 — Reference implementation language

- Status: Accepted
- Date: 2026-12-14

## Decision
Python ≥ 3.11, **standard library only** at runtime, for the executable model. Frozen dataclasses,
`int` arithmetic with explicit bounds, no floats. Development tools (pytest, hypothesis, ruff, mypy)
are pinned through `uv.lock`. Rust is reserved for performance-sensitive components once semantics
stabilize; C++ only for Bitcoin Core experiments if later milestones justify them.

## Rationale
Readability and fast iteration dominate at this stage; validation costs of interest are asymptotic
operation counts, which are measured by instrumentation rather than wall-clock speed.
Python 3.11 is the oldest supported target; CI runs on 3.11.
