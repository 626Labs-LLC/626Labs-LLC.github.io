"""Pins the two fixes from the missed 2026-12-01 rotation.

1. rotate-theme.yml's archive month must not depend on the day the job runs.
   `date -d yesterday` froze Cyan Fade as 2026-12 when a late dispatch ran on
   the 2nd; a write-once archive month would then have failed January too.
2. theme-watchdog.yml must fire AFTER the 1st, re-dispatch the rotation, and
   never commit.

Also pins the second-run guard: tools/rotation-start and the late cron both
start rotate-theme.yml, so a run that finds this month already rotated must
end without an issue, a rotation or a commit.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

WF = Path(__file__).resolve().parent.parent / ".github" / "workflows"


def _load(name):
    text = (WF / name).read_text(encoding="utf-8")
    # PyYAML reads the bare `on:` key as boolean True.
    data = yaml.safe_load(text)
    return text, data, data.get("on", data.get(True))


def test_archive_month_is_not_computed_from_yesterday():
    text, data, _ = _load("rotate-theme.yml")
    steps = data["jobs"]["rotate"]["steps"]
    month_step = next(s for s in steps if s.get("name") == "Compute rotation month")
    code = "\n".join(
        line for line in month_step["run"].splitlines() if not line.strip().startswith("#")
    )
    assert "archive_month=" in code
    assert "yesterday" not in code
    assert "+%Y-%m-01" in code

def test_dry_run_archives_the_current_month():
    """A dry run rehearses the coming 1st, whose archive month is the current
    month. Using the month before collides with the previous rotation's
    write-once archive (run 48697650752 failed that way on 2026-12-11)."""
    text, data, _ = _load("rotate-theme.yml")
    steps = data["jobs"]["rotate"]["steps"]
    run = next(s for s in steps if s.get("name") == "Compute rotation month")["run"]
    assert "inputs.dry_run" in run
    branch = run.split("inputs.dry_run", 1)[1].split("else", 1)[0]
    assert "archive_month=$(date -u +%Y-%m)" in branch


def test_watchdog_runs_after_the_first_and_can_dispatch():
    text, data, on = _load("theme-watchdog.yml")
    crons = [c["cron"] for c in on["schedule"]]
    assert crons, "watchdog needs a schedule"
    for cron in crons:
        day = cron.split()[2]
        assert day not in ("1", "*"), f"{cron} would fire before the rotation is due"
    assert "workflow_dispatch" in on
    assert data["permissions"].get("actions") == "write"
    assert data["permissions"].get("contents") in (None, "read")
    assert "gh workflow run rotate-theme.yml" in text
    assert "git push" not in text


@pytest.mark.parametrize("queue, archived, expected", [
    (["next"], False, "false"),
    ([], False, "true"),
    (["next"], True, "rotated"),
    ([], True, "rotated"),
])
def test_registry_step_detects_a_finished_rotation(tmp_path, queue, archived, expected):
    """Runs the step's own Python, so the workflow text is what gets tested."""
    _, data, _ = _load("rotate-theme.yml")
    step = next(s for s in data["jobs"]["rotate"]["steps"] if s.get("id") == "queue")
    assert "steps.month.outputs.archive_month" in step["env"]["ARCHIVE"]
    code = step["run"].split("<<'PY'", 1)[1].split("\n", 1)[1].rsplit("PY", 1)[0]
    (tmp_path / "content").mkdir()
    (tmp_path / "content" / "themes.json").write_text(
        json.dumps({"active": "now", "queue": queue}), encoding="utf-8")
    archive = tmp_path / "themes" / "archive" / "2027-01" / "index.html"
    if archived:
        archive.parent.mkdir(parents=True)
        archive.write_text("x", encoding="utf-8")
    out = subprocess.run(
        [sys.executable, "-c", code], cwd=tmp_path, check=True, text=True,
        capture_output=True,
        env={**os.environ, "ARCHIVE": "themes/archive/2027-01/index.html"}).stdout
    assert f"empty={expected}\n" in out


def test_every_step_after_the_registry_is_skipped_when_already_rotated():
    """A step with no `empty` condition would still run on a second run."""
    _, data, _ = _load("rotate-theme.yml")
    steps = data["jobs"]["rotate"]["steps"]
    after = steps[next(i for i, s in enumerate(steps) if s.get("id") == "queue") + 1:]
    assert after
    for step in after:
        cond = step.get("if", "")
        assert "steps.queue.outputs.empty ==" in cond or cond.startswith("failure()"), step["name"]
