"""scripts/report-ship.mjs: the rotation's ship report to the 626 dashboard.

The script must never fail the workflow that calls it, and must send nothing
without its key. These run it with --dry-run (prints the body) or without the
key (skips), so no test touches the network.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "report-ship.mjs"
NODE = shutil.which("node")

pytestmark = pytest.mark.skipif(NODE is None, reason="node is not installed")


def run(*args, key=None):
    env = {k: v for k, v in os.environ.items() if k != "SHIP_REPORTER_KEY"}
    if key:
        env["SHIP_REPORTER_KEY"] = key
    return subprocess.run([NODE, str(SCRIPT), *args], capture_output=True, text=True, env=env, timeout=60)


def test_shipped_body():
    r = run("--state", "shipped", "--month", "2027-01", "--title", "Veil theme for January 2027",
            "--url", "https://626labs.dev/", "--dry-run")
    assert r.returncode == 0
    body = json.loads(r.stdout)
    assert body == {
        "action": "report",
        "id": "rotation:626labs-hub@2027-01",
        "projectId": "qNCk86nujUfrHEbRU2jy",
        "kind": "rotation",
        "state": "shipped",
        "title": "Veil theme for January 2027",
        "url": "https://626labs.dev/",
    }


def test_stalled_waits_on_retry_by_default():
    r = run("--state", "stalled", "--month", "2027-01", "--title", "January rotation",
            "--detail", "A gate failed", "--dry-run")
    body = json.loads(r.stdout)
    assert body["waitingOn"] == "retry"
    assert body["waitingDetail"] == "A gate failed"


def test_bad_input_warns_and_exits_zero():
    r = run("--state", "gone", "--month", "2027-01", "--title", "x")
    assert r.returncode == 0
    assert "::warning::" in r.stdout


def test_no_key_skips_without_sending():
    r = run("--state", "shipped", "--month", "2027-01", "--title", "x")
    assert r.returncode == 0
    assert "skipping" in r.stdout


def test_unreachable_api_warns_and_exits_zero():
    env_base = "http://127.0.0.1:9"  # discard port: the connection is refused
    env = {**os.environ, "SHIP_REPORTER_KEY": "sekret-key-xyz", "SHIP_REPORTER_BASE": env_base}
    r = subprocess.run([NODE, str(SCRIPT), "--state", "shipped", "--month", "2027-01", "--title", "x"],
                       capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 0
    assert "::warning::" in r.stdout
    assert "sekret-key-xyz" not in r.stdout + r.stderr
