# Contributing

1. Read [`AGENTS.md`](AGENTS.md); its rules apply to every contributor.
2. `make setup && make check` must pass.
3. Every claim needs a guarantee category and an evidence label (proof / sketch / bounded /
   empirical / conjecture).
4. Citations must point to a source you actually read; add it to `research/bibliography.bib`
   with `note = {Accessed YYYY-MM-DD}`.
5. New design decisions get an ADR in `docs/adr/`.
6. New experiments get an immutable identifier `EXP-NNN`, a protocol file in
   `research/experiments/`, and pre-registered criteria before they are run.
7. Commits are small and coherent; do not mix refactors with research results.
