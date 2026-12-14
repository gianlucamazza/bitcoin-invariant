# ADR-0010 — Experimental reproducibility

- Status: Accepted
- Date: 2026-12-14

## Decision
- Experiments have immutable identifiers `EXP-NNN` and a version; changing a protocol bumps the
  version, never silently edits it.
- Randomness only via `random.Random(seed)`; seeds are recorded.
- Each run writes two files under `research/results/EXP-NNN/`:
  - `result.json` — id, version, parameters, seeds, expected vs observed, counterexamples, verdict.
    It must be **byte-identical** across reruns on any machine (CI checks this with `git diff`).
  - `provenance.json` — git commit, Python version, platform, wall-clock timings. These legitimately
    vary between runs and are excluded from the reproducibility diff.
- JSON is written with sorted keys and a trailing newline.
