#!/bin/bash
# Deterministic verifier. Reward Kit scores /workspace/answer.md against tests/sites.json and
# reads the collected checkout diff; no judge, no network, no provider key.
# Fail closed: /logs/verifier/reward.txt holds 0 from the first line on. Every exit runs the EXIT
# trap, which copies the "reward" Reward Kit wrote to /logs/verifier/reward.json into
# /logs/verifier/reward.txt, or keeps 0 and records why in /logs/verifier/reward-reason.txt.
mkdir -p /logs/verifier
rm -f /logs/verifier/reward.json /logs/verifier/reward-reason.txt
printf '0\n' > /logs/verifier/reward.txt
write_reward() {
  verifier_status=$?
  python3 - "$verifier_status" <<'TRINITY_REWARD' || printf '0\n' > /logs/verifier/reward.txt
import json
import math
import sys
from pathlib import Path

status = sys.argv[1]
source = Path("/logs/verifier/reward.json")
reward, reason = 0.0, None
try:
    value = float(json.loads(source.read_text(encoding="utf-8"))["reward"])
    if math.isfinite(value) and 0.0 <= value <= 1.0:
        reward = value
    else:
        reason = f"reward {value!r} in {source} is outside [0, 1]"
except FileNotFoundError:
    reason = f"verifier exited {status} before Reward Kit wrote {source}"
except (OSError, KeyError, TypeError, ValueError) as error:
    reason = f"{source} holds no numeric reward: {error}"
Path("/logs/verifier/reward.txt").write_text(f"{reward}\n", encoding="utf-8")
if reason is not None:
    Path("/logs/verifier/reward-reason.txt").write_text(f"reward 0: {reason}\n", encoding="utf-8")
    print(f"[reward] 0, reason: {reason}", file=sys.stderr)
TRINITY_REWARD
}
trap write_reward EXIT
ctrf_scratch="$(mktemp -d)" || exit 1
mkdir "$ctrf_scratch/tests" || exit 1
cp -R /tests/. "$ctrf_scratch/tests/" || exit 1
rm -rf "$ctrf_scratch/tests/.veto" "$ctrf_scratch/tests/.ctrf" || exit 1
rewardkit "$ctrf_scratch/tests" --output "$ctrf_scratch/reward.json" > /dev/null 2>&1
python3 /tests/.ctrf/ctrf.py "$ctrf_scratch"
# trinity veto route begin (build item 8, #643): keep every line byte-identical to the template
veto_scratch="$(mktemp -d)" || exit 1
mkdir "$veto_scratch/compiled" || exit 1
cp -R /tests/. "$veto_scratch/compiled/" || exit 1
rm -rf "$veto_scratch/compiled/.gate" "$veto_scratch/compiled/.veto" || exit 1
find "$veto_scratch/compiled" -name '*.toml' -exec rm -f {} + || exit 1
rewardkit "$veto_scratch/compiled" --output "$veto_scratch/reward.json" || exit 1
veto_status=0
TRINITY_VETO_SCRATCH="$veto_scratch" python3 - <<'TRINITY_VETO' || veto_status=$?
import json
import os
import sys
import tomllib
from pathlib import Path

TESTS = Path("/tests")
SCRATCH = Path(os.environ["TRINITY_VETO_SCRATCH"])


def load(path):
    with path.open("rb") as handle:
        return tomllib.load(handle)


def walk(node):
    if not isinstance(node, dict):
        return
    yield from node.get("criteria") or []
    for part in node.get("components") or []:
        yield from walk(part.get("detail") if isinstance(part, dict) else None)


try:
    sets = load(TESTS / ".veto/veto.toml")["veto"]
    details = json.loads((SCRATCH / "reward-details.json").read_text(encoding="utf-8"))
    rows, values = [], {}
    for detail in details.values():
        for row in walk(detail):
            name, value = str(row["name"]), float(row["value"])
            rows.append((name, float(row.get("weight", 1.0))))
            values[name] = min(value, values.get(name, value))
    for path in sorted(TESTS.rglob("*.toml")):
        parts = path.relative_to(TESTS).parts
        if path.name == "reward.toml" or parts[0] in (".gate", ".veto"):
            continue
        for item in load(path).get("criterion") or []:
            if not isinstance(item.get("id"), str):
                sys.exit(2)
            rows.append((item["id"], float(item.get("weight", 1.0))))
    root = TESTS / "reward.toml"
    tables = load(root).get("reward") or [] if root.exists() else []
    names = ["reward"] + (["compiled"] if any(t.get("name") == "compiled" for t in tables) else [])
    failed, fired = [], False
    for veto in sets:
        broken = [g for g in veto["groups"] if any(values.get(i, 0.0) <= 0 for i in g)]
        fired = fired or len(broken) >= veto["k"]
        failed += [i for g in veto["groups"] for i in g if values.get(i, 0.0) <= 0]
except (OSError, KeyError, TypeError, ValueError, AttributeError):
    sys.exit(2)
if not fired:
    sys.exit(0)
route = SCRATCH / "route"
route.mkdir()
(route / "zeroed.py").write_text(
    "import json\n\nimport rewardkit as rk\n\n\n"
    '@rk.criterion(description="zeroed by the veto: {item}")\n'
    "def trinity_zeroed(workspace, item: str) -> float:\n    return 0.0\n\n\n"
    f"for name, weight in json.loads({json.dumps(rows)!r}):\n"
    "    rk.trinity_zeroed(name, name=name, weight=weight)\n",
    encoding="utf-8",
)
(route / "trinity_veto.py").write_text(
    "import rewardkit as rk\n\n\n"
    '@rk.criterion(description="veto failed: {items}")\n'
    "def trinity_veto(workspace, items: str) -> float:\n    return 0.0\n\n\n"
    f'rk.trinity_veto({", ".join(failed)!r}, name="trinity_veto", weight=0)\n',
    encoding="utf-8",
)
(route / "reward.toml").write_text(
    "".join(
        f'[[reward]]\nname = "{name}"\naggregation = "weighted-mean"\n'
        "weights = { zeroed = 1, trinity_veto = 0 }\n"
        for name in names
    ),
    encoding="utf-8",
)
sys.exit(10)
TRINITY_VETO
if [ "$veto_status" -eq 10 ]; then
  rewardkit "$veto_scratch/route"
  exit $?
elif [ "$veto_status" -ne 0 ]; then
  exit 1
fi
# trinity veto route end
rewardkit /tests
exit $?
