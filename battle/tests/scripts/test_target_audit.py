"""The targets the engine offers must match the filters written in the scripts (see scripts/battle_target_audit.py)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def test_offered_targets_match_script_filters():
    root = Path(__file__).resolve().parents[3]
    run = subprocess.run(
        [sys.executable, str(root / "scripts" / "battle_target_audit.py"), "--boards", "6", "--seed", "5", "-v"],
        capture_output=True, text=True, cwd=root, check=False,
    )
    bad = [line for line in run.stdout.splitlines() if line.startswith("MISMATCH")]
    assert run.returncode == 0 and not bad, "\n".join(bad) or run.stderr[-2000:]
