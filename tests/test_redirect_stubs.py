"""Redirect stubs keep old public URLs from answering 404.

GitHub Pages serves no 301s, so a moved or retired page leaves a stub at its
old path: an instant meta refresh and a canonical link to the new URL, which
Google treats as a permanent redirect. scripts/archetypes.py REDIRECT_STUBS
is the list. These tests pin each stub to its target and keep stubs out of
the sitemap, so a stub can't drift into a loop, a dead end, or an advertised
page."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import archetypes  # noqa: E402

SITE = "https://626labs.dev"
STUBS = sorted(archetypes.REDIRECT_STUBS.items())


@pytest.mark.parametrize("stub,target", STUBS)
def test_stub_redirects_to_its_target(stub, target):
    html = (ROOT / stub).read_text(encoding="utf-8")
    refresh = re.search(r'<meta http-equiv="refresh" content="0; url=([^"]+)"', html)
    canonical = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    assert refresh and refresh.group(1) == target, f"{stub}: refresh must be instant and point at {target}"
    assert canonical and canonical.group(1) == SITE + target, f"{stub}: canonical must name {SITE + target}"
    assert f'location.replace("{target}"' in html
    assert 'name="robots"' not in html, f"{stub}: a noindex fights the redirect; leave robots out"


@pytest.mark.parametrize("stub,target", STUBS)
def test_target_is_a_real_page_and_not_another_stub(stub, target):
    page = target.lstrip("/") + ("index.html" if target.endswith("/") else "")
    assert (ROOT / page).is_file(), f"{stub} points at {target}, which is not on disk"
    assert page not in archetypes.REDIRECT_STUBS, f"{stub} chains into another stub"


@pytest.mark.parametrize("stub,target", STUBS)
def test_stub_is_not_advertised(stub, target):
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    old_url = SITE + "/" + stub.removesuffix("index.html")
    assert old_url not in sitemap, f"{old_url} is a redirect, never a sitemap entry"


@pytest.mark.parametrize("stub,target", STUBS)
def test_stub_still_counts_visits(stub, target):
    assert "626labs.goatcounter.com/count" in (ROOT / stub).read_text(encoding="utf-8")


def test_stubs_are_not_mapped_pages():
    mapping = archetypes.load()
    assert not set(archetypes.REDIRECT_STUBS) & set(mapping), "a stub is not a page; keep it out of page-archetypes.json"
