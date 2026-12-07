"""deploy/optcgassistant/battle_switch.sh flips BATTLE_ENABLED and restarts the API."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "deploy" / "optcgassistant" / "battle_switch.sh"


def _run(tmp_path: Path, action: str) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["OPCG_ENV_FILE"] = str(tmp_path / ".env")
    env["OPCG_RESTART_CMD"] = f"touch {tmp_path / 'restarted'}"
    return subprocess.run(["bash", str(SCRIPT), action], env=env, capture_output=True, text=True)


def test_off_keeps_other_lines_and_restarts(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("OPENAI_API_KEY=x\nBATTLE_ENABLED=1\nSMTP_FROM=a@b.c\n")
    result = _run(tmp_path, "off")
    assert result.returncode == 0, result.stderr
    lines = (tmp_path / ".env").read_text().splitlines()
    assert "OPENAI_API_KEY=x" in lines
    assert "SMTP_FROM=a@b.c" in lines
    assert [line for line in lines if line.startswith("BATTLE_ENABLED=")] == ["BATTLE_ENABLED=0"]
    assert (tmp_path / "restarted").exists()


def test_on_adds_flag_when_missing(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("OPENAI_API_KEY=x\n")
    assert _run(tmp_path, "on").returncode == 0
    assert "BATTLE_ENABLED=1" in (tmp_path / ".env").read_text().splitlines()


@pytest.mark.parametrize(("content", "expected"), [("BATTLE_ENABLED=1\n", "ON"), ("BATTLE_ENABLED=0\n", "OFF"), ("", "OFF")])
def test_status_does_not_restart(tmp_path: Path, content: str, expected: str) -> None:
    (tmp_path / ".env").write_text(content)
    result = _run(tmp_path, "status")
    assert result.returncode == 0
    assert f"Battle is {expected}" in result.stdout
    assert not (tmp_path / "restarted").exists()


def test_unknown_action_fails(tmp_path: Path) -> None:
    assert _run(tmp_path, "maybe").returncode == 2
