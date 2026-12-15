"""Run the Lean axiom report and fail unless every theorem depends only on Lean's three
standard axioms (propext, Classical.choice, Quot.sound). Writes axioms.json (deterministic)."""

import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).parent
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
out = subprocess.run(
    ["lake", "env", "lean", "AxiomReport.lean"], cwd=HERE, capture_output=True, text=True
)
text = out.stdout + out.stderr
if out.returncode != 0:
    print(text)
    sys.exit(1)
report = {}
PATTERN = (
    r"'(?:BitcoinInvariant\.)?([\w.']+)' "
    r"(does not depend on any axioms|depends on axioms: \[([^\]]*)\])"
)
for m in re.finditer(PATTERN, text):
    name = m.group(1)
    axs = [] if m.group(3) is None else sorted(a.strip() for a in m.group(3).split(","))
    report[name] = axs
expected = len(re.findall(r"^#print axioms", (HERE / "AxiomReport.lean").read_text(), re.M))
bad = {k: v for k, v in report.items() if not set(v) <= ALLOWED}
result = {
    "theorems": report,
    "count": len(report),
    "expected": expected,
    "allowed_axioms": sorted(ALLOWED),
    "violations": bad,
    "ok": not bad and len(report) == expected,
}
(HERE / "axioms.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(
    json.dumps({"ok": result["ok"], "count": len(report), "expected": expected, "violations": bad})
)
sys.exit(0 if result["ok"] else 1)
