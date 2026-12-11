"""Pins scripts/indexnow.py: which changed files become submitted URLs, and
that the key file the protocol needs is actually served from the site root."""
import importlib.util
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("indexnow", ROOT / "scripts" / "indexnow.py")
indexnow = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(indexnow)

SITEMAP = """<?xml version="1.0" encoding="utf-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://626labs.dev/</loc></url>
  <url><loc>https://626labs.dev/vibe-doc/</loc></url>
  <url><loc>https://626labs.dev/sanduhr/windows/</loc></url>
  <url><loc>https://626labs.dev/mod-launcher.html</loc></url>
  <url><loc>https://626labs.dev/editorial/2026-12-06-ten-thousand-strangers/</loc></url>
</urlset>
"""


def test_path_to_url_covers_every_sitemap_page_class():
    assert indexnow.path_to_url("index.html") == "https://626labs.dev/"
    assert indexnow.path_to_url("vibe-doc/index.html") == "https://626labs.dev/vibe-doc/"
    assert indexnow.path_to_url("sanduhr/windows/index.html") == "https://626labs.dev/sanduhr/windows/"
    assert indexnow.path_to_url("mod-launcher.html") == "https://626labs.dev/mod-launcher.html"
    assert indexnow.path_to_url("assets/live-stats.js") is None
    assert indexnow.path_to_url("content/site.json") is None


def test_sitemap_urls_reads_every_loc():
    urls = indexnow.sitemap_urls(SITEMAP)
    assert len(urls) == 5
    assert "https://626labs.dev/mod-launcher.html" in urls


def test_only_changed_pages_the_sitemap_advertises_are_submitted():
    changed = [
        "mod-launcher.html",
        "editorial/2026-12-06-ten-thousand-strangers/index.html",
        "themes/archive/2026-11/index.html",  # frozen, noindex: never advertised
        "admin-dashboard.html",               # PAT-gated admin surface
        "404.html",
        "content/site.json",
        "assets/live-stats.js",
    ]
    assert indexnow.urls_to_submit(changed, indexnow.sitemap_urls(SITEMAP)) == [
        "https://626labs.dev/editorial/2026-12-06-ten-thousand-strangers/",
        "https://626labs.dev/mod-launcher.html",
    ]


def test_urls_to_submit_dedupes_and_sorts():
    urls = indexnow.urls_to_submit(
        ["index.html", "index.html", "vibe-doc/index.html"], indexnow.sitemap_urls(SITEMAP)
    )
    assert urls == ["https://626labs.dev/", "https://626labs.dev/vibe-doc/"]


def test_payload_names_the_served_key_file():
    body = json.loads(indexnow.payload(["https://626labs.dev/"], key="abc123"))
    assert body == {
        "host": "626labs.dev",
        "key": "abc123",
        "keyLocation": "https://626labs.dev/abc123.txt",
        "urlList": ["https://626labs.dev/"],
    }


def test_key_file_is_committed_at_the_root_and_holds_its_own_name():
    """The protocol proves ownership by fetching https://<host>/<key>.txt and
    comparing its body to the key. Rename or edit the file and every
    submission 403s."""
    key = indexnow.KEY
    assert len(key) == 32 and all(c in "0123456789abcdef" for c in key)
    key_file = ROOT / f"{key}.txt"
    assert key_file.exists(), f"{key_file.name} must sit at the repo root"
    assert key_file.read_text(encoding="utf-8").strip() == key


def test_workflow_never_commits_and_catches_bot_rendered_pages():
    data = yaml.safe_load((ROOT / ".github" / "workflows" / "indexnow.yml").read_text(encoding="utf-8"))
    on = data.get("on", data.get(True))
    assert "push" in on and "workflow_dispatch" in on and "schedule" in on
    # Pages that rebuild-hub.yml renders are pushed with GITHUB_TOKEN, which
    # starts no push run; workflow_run is how this job hears about them.
    assert set(on["workflow_run"]["workflows"]) >= {
        "Rebuild hub", "Rotate theme", "Refresh Plugin Versions",
    }
    assert on["workflow_run"]["types"] == ["completed"]
    assert data["permissions"] == {"contents": "read", "actions": "read"}
    text = (ROOT / ".github" / "workflows" / "indexnow.yml").read_text(encoding="utf-8")
    assert "git push" not in text and "git commit" not in text
