"""Write /logs/verifier/ctrf.json from a scratch Reward Kit run; Reward Kit never reads this directory."""

import json
import sys
from pathlib import Path

scratch = Path(sys.argv[1])
declared = json.loads((Path(__file__).resolve().parent.parent / "sites.json").read_text(encoding="utf-8"))["criteria"]
ids = [row["id"] for row in declared] + ["modified_code_penalty"]


def walk(node):
    if not isinstance(node, dict):
        return
    yield from node.get("criteria") or []
    for part in node.get("components") or []:
        yield from walk(part.get("detail") if isinstance(part, dict) else None)


values = {}
try:
    details = json.loads((scratch / "reward-details.json").read_text(encoding="utf-8"))
    for detail in details.values():
        for row in walk(detail):
            values[str(row["name"])] = float(row["value"])
except (OSError, KeyError, TypeError, ValueError, AttributeError):
    values = {}
tests = [
    {"name": name, "status": "passed" if values.get(name, 0.0) > 0 else "failed", "duration": 0}
    for name in ids
]
passed = sum(values.get(name, 0.0) > 0 for name in ids)
report = {
    "results": {
        "tool": {"name": "rewardkit"},
        "summary": {
            "tests": len(tests),
            "passed": passed,
            "failed": len(tests) - passed,
            "pending": 0,
            "skipped": 0,
            "other": 0,
            "start": 0,
            "stop": 0,
        },
        "tests": tests,
    }
}
Path("/logs/verifier/ctrf.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
