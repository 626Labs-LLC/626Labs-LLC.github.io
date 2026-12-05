"""The Discord invite URL lives in one place: site.json's community.discordInvite.
Pages reference it as "@community.discordInvite", so changing the invite is a
one-line edit. A second literal would drift from it silently."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INVITE = re.compile(r"discord\.gg/|discord(?:app)?\.com/invite/")


def test_invite_literal_lives_only_in_community():
    lines = (ROOT / "content" / "site.json").read_text(encoding="utf-8").splitlines()
    strays = [n for n, line in enumerate(lines, 1)
              if INVITE.search(line) and '"discordInvite"' not in line]
    assert not strays, f"invite URL outside community.discordInvite on lines {strays}"
