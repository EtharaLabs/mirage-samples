"""The read-only check: the checkout diff Harbor collected after the agent ran is empty."""

from pathlib import Path

import rewardkit as rk
from rewardkit import criterion

PATCH = Path("/logs/artifacts/agent.patch")


@criterion(description="{item}")
def unchanged(workspace: Path, item: str) -> float:
    try:
        data = PATCH.read_bytes()
    except OSError:
        return 0.0
    return 1.0 if not data.strip() else 0.0


rk.unchanged("modified_code_penalty", name="modified_code_penalty", weight=1)
