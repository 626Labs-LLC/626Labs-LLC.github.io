"""version-truth-lib.mjs picks which shipped release a dashboard project's version follows.

One repo can feed several dashboard projects (Sanduhr: Mac tags `-mac`, Windows
tags plain `vX.Y.Z`, Sanduhr Time tags `-time`). The bot used to skip every
shared repo, so both Sanduhr projects sat months behind. A project's
`releaseTagSuffix` now names its family; a project with no suffix owns the plain
tags only when every sibling on the repo has a suffix. Anything else stays a
judgment call and is never written.
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")


def rel(tag, published, prerelease=False, draft=False):
    return {"tag_name": tag, "published_at": published, "prerelease": prerelease, "draft": draft}


SANDUHR = [
    rel("v5.0.0", "2026-12-07T04:44:07Z"),
    rel("v2.49.0-mac", "2026-12-03T17:35:41Z"),
    rel("v2.48.0-mac", "2026-11-24T05:21:29Z"),
    rel("v0.3.1-time", "2026-11-13T13:30:06Z"),
    rel("v4.9.0", "2026-11-17T20:24:48Z"),
    rel("v5.1.0-beta", "2026-12-09T00:00:00Z", prerelease=True),
    rel("v2.50.0-mac", "2026-12-10T00:00:00Z", draft=True),
]


def pick(releases, suffix="", sibling_suffixes=None):
    js = (
        "import {pickRelease} from './scripts/version-truth-lib.mjs';"
        f"console.log(JSON.stringify(pickRelease({json.dumps(releases)}, "
        f"{{suffix: {json.dumps(suffix)}, siblingSuffixes: {json.dumps(sibling_suffixes)}}})))"
    )
    out = subprocess.run(["node", "--input-type=module", "-e", js], cwd=ROOT,
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def test_single_project_repo_takes_newest_shipped():
    r = pick([rel("v0.1.3", "2026-12-11T15:43:51Z"), rel("v0.1.2", "2026-10-14T21:41:02Z")])
    assert r["tag"] == "v0.1.3"


def test_suffixed_project_reads_only_its_family():
    r = pick(SANDUHR, suffix="-mac", sibling_suffixes=[""])
    assert r["tag"] == "v2.49.0-mac"  # the newer draft v2.50.0-mac never counts


def test_unsuffixed_project_owns_plain_tags_when_every_sibling_has_a_suffix():
    r = pick(SANDUHR, suffix="", sibling_suffixes=["-mac"])
    assert r["tag"] == "v5.0.0"  # not v2.49.0-mac, not the v5.1.0-beta prerelease


def test_unsuffixed_project_beside_another_unsuffixed_project_is_judgment():
    r = pick(SANDUHR, suffix="", sibling_suffixes=["-mac", ""])
    assert "tag" not in r and "shared" in r["skip"]


def test_two_projects_with_the_same_suffix_are_judgment():
    r = pick(SANDUHR, suffix="-mac", sibling_suffixes=["", "-mac"])
    assert "tag" not in r and "same releaseTagSuffix" in r["skip"]


def test_suffix_with_no_release_in_its_family_skips():
    r = pick(SANDUHR, suffix="-ios", sibling_suffixes=[""])
    assert "tag" not in r and "-ios" in r["skip"]


def test_product_prefixed_tag_stays_judgment_on_a_single_project_repo():
    r = pick([rel("vibe-test-v0.2.3", "2026-12-01T00:00:00Z")])
    assert "tag" not in r and "product-prefixed" in r["skip"]


def test_no_shipped_release_skips():
    r = pick([rel("v1.0.0-rc1", "2026-12-01T00:00:00Z", prerelease=True)])
    assert "tag" not in r and "no shipped" in r["skip"]
