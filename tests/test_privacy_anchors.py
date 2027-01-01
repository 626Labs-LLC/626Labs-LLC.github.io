"""The privacy page's per-app anchors are links other systems depend on.

Microsoft Store listings link straight to a section of
https://626labs.dev/privacy.html: store-listing-console points RBX15's and
Right Click to PNG's listings at #privacy-rbx15 and #privacy-rtclickpng, and
release handoffs from the app repos name the section they edit by its anchor.
Renaming or dropping one breaks a Store listing's privacy link with no signal
in this repo. Roadmap Now 1 (docs/roadmap.md).

Adding an app's section: add its anchor here in the same commit.
Removing one: only after no Store listing or handoff points at it.
"""
import re
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PRIVACY = ROOT / "privacy.html"

ANCHORS = [
    "privacy-rororo",
    "privacy-rbx15",
    "privacy-rtclickpng",
    "privacy-sanduhr",
    "privacy-snapsnip",
    "privacy-mod-launcher",
    "privacy-code-wrap",
    "privacy-terminal-626",
]


def _ids(html: str) -> Counter:
    return Counter(re.findall(r'\bid="([^"]+)"', html))


@pytest.mark.parametrize("anchor", ANCHORS)
def test_anchor_is_present_exactly_once(anchor):
    ids = _ids(PRIVACY.read_text(encoding="utf-8"))
    assert ids[anchor] == 1, (
        f'privacy.html must carry id="{anchor}" exactly once (found {ids[anchor]}). '
        "A Store listing or a release handoff links to it."
    )


@pytest.mark.parametrize("anchor", ANCHORS)
def test_anchor_heads_its_own_section(anchor):
    html = PRIVACY.read_text(encoding="utf-8")
    assert re.search(rf'<h[23][^>]*\bid="{anchor}"', html), (
        f"#{anchor} must sit on the section's heading, so the link lands on the heading."
    )


def test_every_privacy_anchor_is_pinned():
    """A new app section without a pin here would be unguarded."""
    ids = _ids(PRIVACY.read_text(encoding="utf-8"))
    on_page = {i for i in ids if i.startswith("privacy-")}
    assert on_page == set(ANCHORS), (
        f"unpinned: {sorted(on_page - set(ANCHORS))}; missing: {sorted(set(ANCHORS) - on_page)}"
    )
