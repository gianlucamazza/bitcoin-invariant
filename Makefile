# All targets run inside the uv-managed environment pinned by uv.lock.
UV ?= uv
PY := $(UV) run --python 3.11
LINT_PATHS := src tests formal

.PHONY: setup fmt lint typecheck test exhaustive experiments experiments-ci regtest verify lean check clean

setup:
	$(UV) sync --python 3.11 --all-groups

fmt:
	$(PY) ruff format $(LINT_PATHS)
	$(PY) ruff check --fix $(LINT_PATHS)

lint:
	$(PY) ruff format --check $(LINT_PATHS)
	$(PY) ruff check $(LINT_PATHS)

typecheck:
	$(PY) mypy

test:
	$(PY) pytest

exhaustive:
	$(PY) pytest -m exhaustive

experiments:
	$(PY) python -m bitcoin_invariant.experiments all

# Fast deterministic subset re-run by CI (no Lean, no bitcoind, no hour-long campaigns).
CI_EXPERIMENTS = EXP-002 EXP-003 EXP-004 EXP-005 EXP-010 EXP-015 EXP-016 EXP-017 EXP-019 EXP-027 EXP-029
experiments-ci:
	$(PY) python -m bitcoin_invariant.experiments $(CI_EXPERIMENTS)

# EXP-032 against an isolated regtest bitcoind (BITCOIN_BIN=<dir with bitcoind, bitcoin-cli>).
regtest:
	$(PY) python -m bitcoin_invariant.experiments EXP-032

verify:
	$(UV) run --python 3.11 --extra verify python formal/z3/check_all.py

# Lean 4 (elan toolchain pinned by formal/lean/lean-toolchain): build, reject sorry/admit/
# axioms/native_decide, regenerate Python->Lean vectors, axiom report, kernel replay.
LEAN_ENV := PATH=$(HOME)/.elan/bin:$$PATH
lean:
	! grep -rnE '\bsorry\b|\badmit\b|^axiom |native_decide' formal/lean/BitcoinInvariant formal/lean/Temporal.lean
	$(PY) python formal/lean/gen_vectors.py
	cd formal/lean && $(LEAN_ENV) lake build
	cd formal/lean && $(LEAN_ENV) python3 check_axioms.py
	cd formal/lean && $(LEAN_ENV) lake env leanchecker BitcoinInvariant Temporal

check: lint typecheck test

clean:
	rm -rf .mypy_cache .ruff_cache .pytest_cache .hypothesis
