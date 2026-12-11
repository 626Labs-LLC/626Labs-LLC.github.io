#!/usr/bin/env python3
"""Tell Bing (and the other IndexNow engines) which pages just changed.

IndexNow is a push protocol: one POST names the URLs that changed, and the
engines that share the protocol (Bing, Yandex, Seznam, Naver) crawl them
without waiting for their own schedule. Bing sends this site several times the
search traffic Google does, so this replaces the by-hand "URL Inspection ->
Request indexing" step for every new or edited page. Google does not take
IndexNow; new pages still get a Search Console request by hand.

Ownership is proven by a key file: https://626labs.dev/<KEY>.txt, committed at
the repo root, whose body is the key itself. The key is public by design (any
crawler can read it); it is not a secret and needs no Actions secret.

What gets submitted: the pages whose HTML changed between two commits, kept
only if sitemap.xml advertises them. The sitemap filter is the whole policy:
frozen theme archives, the admin page, 404 and preview pages are already left
out of the sitemap by render-hub.py, so they are never pushed here either.

    python scripts/indexnow.py --since <sha>          # pages changed since <sha>
    python scripts/indexnow.py --all                  # every sitemap URL
    python scripts/indexnow.py --since <sha> --dry-run

Exit codes: 0 submitted (or nothing to submit), 1 the endpoint refused the
batch after retries, 2 bad invocation.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOST = "626labs.dev"
SITE_URL = f"https://{HOST}"
KEY = "f2b11532864883b31d1ae118fce0f6d6"
ENDPOINT = "https://api.indexnow.org/indexnow"
MAX_URLS = 10_000  # the protocol's per-request cap
# 403 right after a push usually means Pages hasn't served the key file yet;
# 429 and 5xx are the endpoint's own weather. Everything else is final.
RETRY_STATUSES = {403, 429, 500, 502, 503, 504}
RETRY_WAITS = (60, 120, 240)


def path_to_url(path: str) -> str | None:
    """Map a repo path to the URL GitHub Pages serves it at, or None if it is
    not an HTML page."""
    path = path.replace("\\", "/").lstrip("/")
    if not path.endswith(".html"):
        return None
    if path == "index.html":
        return f"{SITE_URL}/"
    if path.endswith("/index.html"):
        return f"{SITE_URL}/{path[: -len('index.html')]}"
    return f"{SITE_URL}/{path}"


def sitemap_urls(xml: str) -> set[str]:
    return set(re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml))


def urls_to_submit(changed_paths: list[str], advertised: set[str]) -> list[str]:
    urls = {path_to_url(p) for p in changed_paths}
    return sorted(u for u in urls if u and u in advertised)


def payload(urls: list[str], key: str = KEY) -> str:
    return json.dumps(
        {"host": HOST, "key": key, "keyLocation": f"{SITE_URL}/{key}.txt", "urlList": urls}
    )


def changed_since(base: str) -> list[str]:
    out = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=AMR", base, "HEAD"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    ).stdout
    return [line for line in out.splitlines() if line]


def submit(urls: list[str]) -> int:
    body = payload(urls).encode("utf-8")
    for attempt, wait in enumerate((0, *RETRY_WAITS)):
        if wait:
            print(f"  retrying in {wait}s")
            time.sleep(wait)
        req = urllib.request.Request(
            ENDPOINT, data=body, method="POST",
            headers={"Content-Type": "application/json; charset=utf-8"},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                print(f"IndexNow accepted {len(urls)} URL(s): HTTP {resp.status}")
                return 0
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:300]
            print(f"IndexNow HTTP {e.code} (attempt {attempt + 1}): {detail}")
            if e.code not in RETRY_STATUSES:
                return 1
        except urllib.error.URLError as e:
            print(f"IndexNow unreachable (attempt {attempt + 1}): {e.reason}")
    return 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    which = ap.add_mutually_exclusive_group(required=True)
    which.add_argument("--since", metavar="SHA", help="submit pages changed since this commit")
    which.add_argument("--all", action="store_true", help="submit every sitemap URL")
    ap.add_argument("--dry-run", action="store_true", help="list the URLs, send nothing")
    args = ap.parse_args(argv)

    advertised = sitemap_urls((ROOT / "sitemap.xml").read_text(encoding="utf-8"))
    urls = sorted(advertised) if args.all else urls_to_submit(changed_since(args.since), advertised)
    urls = urls[:MAX_URLS]

    if not urls:
        print("No advertised page changed; nothing to submit.")
        return 0
    print(f"{len(urls)} URL(s):")
    for u in urls:
        print(f"  {u}")
    if args.dry_run:
        print("Dry run: nothing sent.")
        return 0
    return submit(urls)


if __name__ == "__main__":
    sys.exit(main())
