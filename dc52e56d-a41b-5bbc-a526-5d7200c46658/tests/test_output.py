"""Compiled criteria over /workspace/answer.md; the data they read is tests/sites.json."""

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
ENTRY = re.compile(r"^(\d+)[.)][ \t]+(.*)$")
COUNT = re.compile(r"^[ \t]*root cause count:[ \t]*(\d+)[ \t]*$", re.IGNORECASE | re.MULTILINE)
CACHE = {}


def _answer():
    try:
        return ANSWER.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _section(text):
    lines, inside = [], False
    for line in text.splitlines():
        if re.match(r"^##[ \t]+", line):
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
    value = _clean(value).replace("\\", "/")
    for prefix in ("/workspace/", "./", DATA["checkout"] + "/"):
        if value.startswith(prefix):
            value = value[len(prefix):]
    return value


def _last(value):
    return re.split(r"::|\.", _clean(value))[-1]


def _entries(text):
    out, raw, last = [], [], -1
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if re.match(r"^##[ \t]+root causes[ \t]*$", line, re.I)), None)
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
    after = stated is not None and last >= 0 and text[: stated.start()].count("\n") > last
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
