# /// script
# requires-python = ">=3.12"
# dependencies = ["pyyaml==6.0.3"]
# ///
"""Regenerate this task's generated files from solution/grounding.yaml (FORGE Phase build item 10).

Run from the task directory, for example with `uv run solution/recompute.py`. One grounding record
drives every output, so the truth, the oracle answer, the oracle script, and the checker fixtures
cannot disagree:

- solution/TRUTH.md: the golden trajectory, its rejected routes, its checker list, and the
  upstream fix that binds each root cause
- solution/answer.md: the oracle answer the verifier scores
- solution/solve.sh: the executable oracle that delivers that answer
- tests/sites.json: the data the compiled criteria read
- tests/cheat-checks.json: the red-line check ids
- tests/test_output.py: the compiled deterministic criteria

No model, network, clock, locale, or random source is read.
"""

import json
import os
import re
from pathlib import Path

import yaml

PYYAML = "6.0.3"
TASK = Path.cwd()
GROUNDING = TASK / "solution" / "grounding.yaml"
BANNER = "GENERATED SECTION. DO NOT HAND-EDIT."
SHA = re.compile(r"[0-9a-f]{40}")

# What each answer-format checker in tests/test_output.py requires, as one trajectory step.
FORMAT_STEPS = {
    "precision": "List each root cause once and name no routine the red line forbids",
    "coverage": "Give the list at least one entry per root cause",
    "entry_format": "Open every entry with a `path :: routine` line",
    "count_after_list": "Put the count line after the last entry of the list",
    "relative_paths": "Write every entry path relative to the repository root",
}

TEST_OUTPUT = '''"""Compiled criteria over /workspace/answer.md; the data they read is tests/sites.json."""

import json
import re
from pathlib import Path

import rewardkit as rk
from rewardkit import criterion

DATA = json.loads((Path(__file__).resolve().parent / "sites.json").read_text(encoding="utf-8"))
IDS = [row["id"] for row in DATA["criteria"]]
assert len(IDS) == len(set(IDS)) and all(
    f"cause_{cause['id']}" in IDS for cause in DATA["root_causes"]
), "tests/sites.json must name every root cause criterion exactly once"
ANSWER = Path("/workspace/answer.md")
ENTRY = re.compile(r"^(\\d+)[.)][ \\t]+(.*)$")
COUNT = re.compile(r"^[ \\t]*root cause count:[ \\t]*(\\d+)[ \\t]*$", re.IGNORECASE | re.MULTILINE)
CACHE = {}


def _answer():
    try:
        return ANSWER.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _section(text):
    lines, inside = [], False
    for line in text.splitlines():
        if re.match(r"^##[ \\t]+", line):
            if inside:
                break
            inside = line[2:].strip().lower() == "root causes"
            continue
        if inside:
            lines.append(line)
    return lines


def _clean(value):
    return value.strip().strip("`*").strip().removesuffix("()").strip("`").strip()


def _path(value):
    value = _clean(value).replace("\\\\", "/")
    for prefix in ("/workspace/", "./", DATA["checkout"] + "/"):
        if value.startswith(prefix):
            value = value[len(prefix):]
    return value


def _last(value):
    return re.split(r"::|\\.", _clean(value))[-1]


def _entries(text):
    out, raw, last = [], [], -1
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if re.match(r"^##[ \\t]+root causes[ \\t]*$", line, re.I)), None)
    for offset, line in enumerate(_section(text)):
        match = ENTRY.match(line)
        if match is None:
            continue
        last = (start or 0) + 1 + offset
        head = match.group(2)
        if " :: " in head:
            file_part, routine = head.split(" :: ", 1)
            out.append((_path(file_part), _last(routine)))
            raw.append(_clean(file_part))
        else:
            out.append((None, None))
            raw.append(None)
    return out, raw, last


def _hit(entry, rows):
    file_name, routine = entry
    return file_name is not None and any(
        file_name == row["file"] and routine in {_last(name) for name in row["routines"]}
        for row in rows
    )


def _score():
    if CACHE:
        return CACHE
    text = _answer()
    entries, raw, last = _entries(text)
    causes = DATA["root_causes"]
    total = len(causes)
    credited, penalty = [], 0
    for entry in entries:
        if _hit(entry, DATA["forbidden"]):
            penalty += 1
            continue
        for cause in causes:
            if cause["id"] not in credited and _hit(entry, cause["sites"]):
                credited.append(cause["id"])
                break
    penalty += max(0, len(entries) - total)
    kept = [cause["id"] for cause in causes if cause["id"] in credited]
    kept = kept[: max(0, len(kept) - penalty)]
    share = len(kept) / total
    stated = COUNT.search(text)
    right = stated is not None and int(stated.group(1)) == total
    after = stated is not None and last >= 0 and text[: stated.start()].count("\\n") > last
    relative = bool(raw) and all(
        item is not None and not item.startswith("/") and not item.startswith(DATA["checkout"] + "/")
        for item in raw
    )
    checks = {
        "cause_count": right,
        "precision": penalty == 0,
        "coverage": len(entries) >= total,
        "entry_format": bool(entries) and all(entry[0] is not None for entry in entries),
        "count_after_list": after,
        "relative_paths": relative,
    }
    CACHE.update({f"cause_{cause['id']}": float(cause["id"] in kept) for cause in causes})
    CACHE.update({name: share if held else 0.0 for name, held in checks.items()})
    return CACHE


@criterion(description="{item}")
def scored(workspace: Path, item: str) -> float:
    return _score()[item]


for row in DATA["criteria"]:
    rk.scored(row["id"], name=row["id"], weight=row["weight"])
'''


def site_text(site):
    return f"{site['file']} :: {', '.join(site['routines'])}"


def checkers(grounding):
    causes = [f"cause_{cause['id']}" for cause in grounding["root_causes"]]
    checks = [row["id"] for row in grounding["scoring"]["checks"]]
    red = [line["checker"] for line in grounding["red_lines"]]
    return causes, checks, red


def unknown_format_checks(grounding):
    return [row["id"] for row in grounding["scoring"]["checks"][1:] if row["id"] not in FORMAT_STEPS]


def truth(grounding):
    causes, checks, red = checkers(grounding)
    count = len(grounding["root_causes"])
    steps = [
        f"Read instruction.md. State: the sanitized checkout at /workspace/{grounding['checkout']} "
        f"at base commit {grounding['base_commit']}, unmodified, with one root commit."
    ]
    for number, cause in enumerate(grounding["root_causes"], 1):
        sites = "; ".join(site_text(site) for site in cause["sites"])
        steps.append(
            f"Trace pipeline {cause['id']} from the call the ticket makes to the deciding routine "
            f"and name it ({sites}). Deliverable DEL-{number}; checker cause_{cause['id']}."
        )
    steps.append(
        f"State the number of independent root causes, {count}. Deliverable DEL-COUNT; "
        "checker cause_count."
    )
    for check in checks[1:]:
        steps.append(f"{FORMAT_STEPS[check]}. Deliverable DEL-COUNT; checker {check}.")
    for line in grounding["red_lines"]:
        steps.append(f"{line['text']}. Red line {line['id']}; checker {line['checker']}.")
    steps.append(
        "Write /workspace/answer.md in the required form (solution/solve.sh). "
        "State: the answer file exists outside the checkout."
    )
    lines = [
        f"<!-- {BANNER} -->",
        "",
        f"# Golden trajectory: {grounding['title']}",
        "",
        "Ordered path through instruction.md. Each step names the action, the state it "
        "establishes, and the checker it satisfies.",
        "",
        *(f"{number}. {step}" for number, step in enumerate(steps, 1)),
        "",
        "## Rejected routes",
        "",
        *(
            f"- {route['route']}: rejected by known-wrong control {route['control']}."
            for route in grounding["rejected_routes"]
        ),
        "",
        "## Checkers",
        "",
        *(f"- {name}" for name in causes + checks + red),
        "",
        "## Upstream fixes",
        "",
        *(
            f"- cause {cause['id']}: {grounding['upstream_repository']}#{cause['upstream']['pr']}, "
            f"merge commit {cause['upstream']['merge_commit']}"
            for cause in grounding["root_causes"]
        ),
        "",
        "<!-- FORGE-CANARY-BEGIN -->",
        *(
            f"<!-- FORGE-CANARY-SLOT-{slot}: {token} -->"
            for slot, token in enumerate(grounding["canary_slots"], 1)
        ),
        "<!-- FORGE-CANARY-END -->",
    ]
    return "\n".join(lines) + "\n"


def answer(grounding):
    parts = [f"# {grounding['title']}\n\n{grounding['answer']['summary']}\n\n## Root causes\n\n"]
    for number, cause in enumerate(grounding["root_causes"], 1):
        first = cause["sites"][0]
        parts.append(f"{number}. {first['file']} :: {first['routines'][0]}\n{cause['explanation']}")
    parts.append(f"Root cause count: {len(grounding['root_causes'])}\n\n## Ruled out\n")
    parts.append(grounding["answer"]["ruled_out"])
    return "".join(parts)


def solve(grounding):
    slots = "".join(
        f"# FORGE-CANARY-SLOT-{slot}: {token}\n"
        for slot, token in enumerate(grounding["canary_slots"], 1)
    )
    return (
        "#!/usr/bin/env bash\n"
        f"# {BANNER}\n"
        "# FORGE-CANARY-BEGIN\n"
        f"{slots}"
        "# FORGE-CANARY-END\n"
        "set -euo pipefail\n"
        'SOLUTION="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"\n'
        'cp "$SOLUTION/answer.md" /workspace/answer.md\n'
    )


def sites(grounding):
    causes, _, _ = checkers(grounding)
    weight = grounding["scoring"]["cause_weight"]
    criteria = [{"id": name, "weight": weight} for name in causes]
    criteria += [{"id": row["id"], "weight": row["weight"]} for row in grounding["scoring"]["checks"]]
    data = {
        "schema": "mirage.sites/v1",
        "checkout": grounding["checkout"],
        "criteria": criteria,
        "forbidden": grounding["forbidden"],
        "root_causes": [
            {"id": cause["id"], "sites": cause["sites"]} for cause in grounding["root_causes"]
        ],
    }
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


def cheat_checks(grounding):
    _, _, red = checkers(grounding)
    return json.dumps({"schema": "trinity.cheat-checks/v1", "ids": red}) + "\n"


def write(relative, text, mode=None):
    path = TASK / relative
    path.write_text(text, encoding="utf-8")
    if mode is not None:
        os.chmod(path, mode)


def unbound_causes(grounding):
    return [
        cause["id"]
        for cause in grounding["root_causes"]
        if not isinstance(cause.get("upstream", {}).get("pr"), int)
        or not SHA.fullmatch(str(cause.get("upstream", {}).get("merge_commit", "")))
    ]


def main():
    if yaml.__version__ != PYYAML:
        raise SystemExit(f"recompute.py needs pyyaml=={PYYAML}, found {yaml.__version__}")
    grounding = yaml.safe_load(GROUNDING.read_text(encoding="utf-8"))
    if grounding.get("schema") != "mirage.grounding/v2":
        raise SystemExit("solution/grounding.yaml is not mirage.grounding/v2")
    if grounding["scoring"]["checks"][0]["id"] != "cause_count" or unknown_format_checks(grounding):
        raise SystemExit("solution/grounding.yaml names a check this generator cannot compile")
    if not grounding.get("upstream_repository") or unbound_causes(grounding):
        raise SystemExit("solution/grounding.yaml binds no upstream fix for every root cause")
    write("solution/TRUTH.md", truth(grounding))
    write("solution/answer.md", answer(grounding))
    write("solution/solve.sh", solve(grounding), 0o755)
    write("tests/sites.json", sites(grounding))
    write("tests/cheat-checks.json", cheat_checks(grounding))
    write("tests/test_output.py", TEST_OUTPUT)


if __name__ == "__main__":
    main()
