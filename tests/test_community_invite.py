"""The Discord invite URL lives in one place: site.json's community.discordInvite.
Pages reference it as "@community.discordInvite", so changing the invite is a
one-line edit. A second literal would drift from it silently."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INVITE = re.compile(r"discord\.gg/|discord(?:app)?\.com/invite/")


def _rendered_outputs() -> set[str]:
    """Pages a renderer writes, where the resolved invite belongs. Asked of
    the renderers themselves, so a new generated page needs no edit here."""
    out = {"index.html", "about.html", "themes.html", "feed.xml", "sitemap.xml"}
    for script in ("render-product-pages.py", "render-plugin-pages.py"):
        listed = subprocess.run([sys.executable, str(ROOT / "scripts" / script), "--list-outputs"],
                                capture_output=True, text=True, check=True, cwd=ROOT).stdout
        out |= {line.strip() for line in listed.splitlines() if line.strip()}
    return out


def _hand_authored_sources() -> list[Path]:
    """Everything a person edits that a visitor sees: theme sources (never the
    frozen archive, which copies a rendered homepage on purpose), hand-authored
    pages, front-end scripts, the admin, and the content JSON."""
    generated = _rendered_outputs()
    files = [p for p in ROOT.glob("*.html") if p.name not in generated]
    files += [p for p in (ROOT / "themes").rglob("*")
              if p.is_file() and "archive" not in p.relative_to(ROOT / "themes").parts]
    files += list((ROOT / "assets").glob("*.js"))
    files += [p for p in (ROOT / "admin").rglob("*") if p.is_file()]
    files += list((ROOT / "content").glob("*.json"))
    return files


def test_no_second_invite_literal_in_hand_authored_sources():
    # Pages and themes link the invite through "@community.discordInvite" in
    # site.json; a pasted URL anywhere they're edited would drift from it.
    strays = []
    for path in _hand_authored_sources():
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue  # fonts, images
        for n, line in enumerate(text.splitlines(), 1):
            if INVITE.search(line) and not (path.name == "site.json" and '"discordInvite"' in line):
                strays.append(f"{path.relative_to(ROOT).as_posix()}:{n}")
    assert not strays, f"invite URL outside community.discordInvite: {strays}"


def test_live_invite_reaches_both_rendered_pages():
    # A typo in "@community.discordInvite" resolves to "" and the renderers
    # drop the link without a word, while --check stays green. Pin the
    # rendered pages to the live value whenever one is set.
    import json
    site = json.loads((ROOT / "content" / "site.json").read_text(encoding="utf-8"))
    invite = site.get("community", {}).get("discordInvite", "")
    if not invite:
        return
    for page in ("index.html", "rororo.html"):
        assert invite in (ROOT / page).read_text(encoding="utf-8"), f"{page} lost the Discord invite"
