# All targets run inside the uv-managed environment pinned by uv.lock.
UV ?= uv
PY := $(UV) run --python 3.11
LINT_PATHS := src tests formal

.PHONY: setup fmt lint typecheck test exhaustive experiments verify check clean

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

verify:
	$(UV) run --python 3.11 --extra verify python formal/z3/check_all.py

check: lint typecheck test

clean:
	rm -rf .mypy_cache .ruff_cache .pytest_cache .hypothesis
