"""The "@a.b" reference rule, shared by render-hub and render-product-pages.
One rule in one module, so the two renderers can't drift on what a
reference means."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from site_ref import resolve_ref  # noqa: E402

SITE = {"community": {"discordInvite": "https://discord.gg/abc"},
        "conundrum": {"products": [{"id": "a"}], "empty": ""}}


def test_dotted_reference_walks_the_content():
    assert resolve_ref(SITE, "@community.discordInvite") == "https://discord.gg/abc"


def test_plain_value_is_returned_as_written():
    assert resolve_ref(SITE, "https://example.com") == "https://example.com"


def test_non_string_value_is_returned_as_written():
    assert resolve_ref(SITE, ["x"]) == ["x"]
    assert resolve_ref(SITE, None) is None


def test_reference_to_a_list_returns_the_list():
    # The Conundrum gallery block resolves "@conundrum.products" to a list.
    assert resolve_ref(SITE, "@conundrum.products") == [{"id": "a"}]


def test_dead_reference_is_empty_string():
    assert resolve_ref(SITE, "@community.discrodInvite") == ""
    assert resolve_ref(SITE, "@community.discordInvite.deeper") == ""
    assert resolve_ref(None, "@community.discordInvite") == ""


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_both_renderers_resolve_through_the_shared_rule(monkeypatch):
    # Swap the shared rule for a marker; both renderers must follow it.
    import site_ref
    monkeypatch.setattr(site_ref, "resolve_ref", lambda content, value: "MARKER")
    hub = _load("render_hub_ref", ROOT / "scripts" / "render-hub.py")
    rpp = _load("rpp_ref", ROOT / "scripts" / "render-product-pages.py")
    assert hub._site_ref(SITE, "@community.discordInvite") == "MARKER"
    assert rpp.resolve({"_content": SITE}, "@community.discordInvite") == "MARKER"
