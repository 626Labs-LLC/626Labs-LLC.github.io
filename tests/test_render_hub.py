import importlib.util
import json
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

# render-hub.py has a hyphen (matches site-doctor.py convention) — load by path.
_spec = importlib.util.spec_from_file_location(
    "render_hub", ROOT / "scripts" / "render-hub.py"
)
render_hub = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(render_hub)


def _make_site(tmp_path):
    (tmp_path / "index.html").write_text("<html></html>", encoding="utf-8")
    for name in ("vibe-walk", "editorial", "bacon-trail"):
        d = tmp_path / name
        d.mkdir()
        (d / "index.html").write_text("<html></html>", encoding="utf-8")


def test_sitemap_includes_home_and_subpages(tmp_path):
    _make_site(tmp_path)
    xml = render_hub.render_sitemap(root=tmp_path)
    assert xml.startswith('<?xml version="1.0" encoding="utf-8"?>')
    assert "<urlset" in xml and "</urlset>" in xml
    assert "<loc>https://626labs.dev/</loc>" in xml
    assert "<loc>https://626labs.dev/vibe-walk/</loc>" in xml
    assert "<loc>https://626labs.dev/editorial/</loc>" in xml
    assert "<loc>https://626labs.dev/bacon-trail/</loc>" in xml


def test_sitemap_lists_nested_pages_but_not_aliases(tmp_path):
    # /sanduhr/windows/ (2026-10-18) is the first generated page two levels
    # down that is a page of its own. A nested index.html joins the sitemap
    # when its canonical link is its own URL; play/bacon/ canonicalizes to
    # /bacon-trail/ and stays out, and editorial/<slug>/ is the Field Notes
    # class, listed from the stories with a lastmod, not from the dir walk.
    _make_site(tmp_path)
    own = (tmp_path / "sanduhr" / "windows")
    own.mkdir(parents=True)
    own.joinpath("index.html").write_text(
        '<link rel="canonical" href="https://626labs.dev/sanduhr/windows/" />', encoding="utf-8")
    alias = (tmp_path / "play" / "bacon")
    alias.mkdir(parents=True)
    alias.joinpath("index.html").write_text(
        '<link rel="canonical" href="https://626labs.dev/bacon-trail/" />', encoding="utf-8")
    note = (tmp_path / "editorial" / "some-note")
    note.mkdir(parents=True)
    note.joinpath("index.html").write_text("<html></html>", encoding="utf-8")
    stray = (tmp_path / "tools" / "thing")  # no canonical link at all: not a page of its own
    stray.mkdir(parents=True)
    stray.joinpath("index.html").write_text("<html></html>", encoding="utf-8")
    xml = render_hub.render_sitemap(stories=[], root=tmp_path)
    assert "<loc>https://626labs.dev/sanduhr/windows/</loc>" in xml
    assert "play/bacon" not in xml
    assert "editorial/some-note" not in xml
    assert "tools/thing" not in xml


def test_sitemap_is_deterministic(tmp_path):
    _make_site(tmp_path)
    assert render_hub.render_sitemap(root=tmp_path) == render_hub.render_sitemap(root=tmp_path)


def test_sitemap_home_listed_first_with_top_priority(tmp_path):
    _make_site(tmp_path)
    xml = render_hub.render_sitemap(root=tmp_path)
    assert xml.index("<loc>https://626labs.dev/</loc>") < xml.index(
        "<loc>https://626labs.dev/bacon-trail/</loc>"
    )
    assert "<priority>1.0</priority>" in xml
    assert "<priority>0.8</priority>" in xml


def test_sitemap_subpages_sorted_alphabetically(tmp_path):
    _make_site(tmp_path)
    xml = render_hub.render_sitemap(root=tmp_path)
    order = [
        xml.index(f"<loc>https://626labs.dev/{name}/</loc>")
        for name in ("bacon-trail", "editorial", "vibe-walk")
    ]
    assert order == sorted(order)


def test_sitemap_honors_exclude(tmp_path, monkeypatch):
    _make_site(tmp_path)
    drafts = tmp_path / "drafts"
    drafts.mkdir()
    (drafts / "index.html").write_text("<html></html>", encoding="utf-8")
    monkeypatch.setattr(render_hub, "SITEMAP_EXCLUDE", frozenset({"drafts"}))
    xml = render_hub.render_sitemap(root=tmp_path)
    assert "drafts" not in xml


# conundrum.html's gallery, shop and repo links moved to render-product-pages.py
# on 2026-10-17; tests/test_render_product_pages.py pins them now.


def _products():
    mk = lambda i: {"id": i, "title": i, "description": "d", "tags": [], "status": "live"}
    return [mk("celestia-3"), mk("vibe-cartographer"), mk("vibe-doc"),
            mk("rororo"), mk("vibe-test"), mk("conundrum")]


def _family():
    return {
        "memberIds": ["vibe-cartographer", "vibe-doc", "vibe-test"],
        "card": {"id": "vibe-family", "title": "The Vibe Plugin Family",
                 "description": "One playbook.", "tags": [], "status": "live",
                 "flagship": True, "repo": "estevanhernandez-stack-ed/vibe-plugins",
                 "productPage": "plugins/", "productPageLabel": "Meet the family",
                 # The family preview renders its bullets from content (#228); none fails the render.
                 "previewBullets": [{"label": "Plan.", "text": "One chain."}]},
    }


def test_family_grouping_collapses_members_in_place():
    html = render_hub.render_products(_products(), _family())
    assert html.count('<article class="product') == 4  # 3 non-members + 1 family card
    assert "The Vibe Plugin Family" in html
    assert html.index("celestia-3") < html.index("The Vibe Plugin Family") < html.index("rororo")
    for member in ("vibe-doc", "vibe-test"):
        assert f"<h3>{member}</h3>" not in html


def test_family_grouping_absent_config_is_identity():
    prods = _products()
    assert render_hub.render_products(prods) == render_hub.render_products(prods, None)
    assert render_hub.render_products(prods).count('<article class="product') == 6


def test_family_flagship_head_links_product_page():
    html = render_hub.render_products(_products(), _family())
    assert 'href="plugins/"' in html
    assert "Meet the family" in html


# ─── founding (section 02) ───────────────────────────────────────────

def _founding():
    return {"eyebrow": "02 · The founding", "headline": "It started with a Nintendo",
            "quote": "I build tools, because care doesn't always scale",
            "paragraphs": ["<strong>First</strong> para.", "Second para."],
            "door": {"label": "Read the whole story", "href": "about.html"}}


def test_founding_renders_section_with_door():
    html = render_hub.render_founding(_founding())
    assert 'id="founding"' in html and 'href="about.html"' in html
    assert "Read the whole story" in html and "care doesn" in html


def test_founding_paragraphs_render_raw_html():
    assert "<strong>First</strong>" in render_hub.render_founding(_founding())


# ─── themes gallery (themes.html zone) ───────────────────────────────

def _make_theme(tmp_path, slug, **meta):
    d = tmp_path / "themes" / slug
    d.mkdir(parents=True)
    # render_themes_gallery only reads theme.json — tokens.css/archetypes/
    # completeness is theme_registry/theme-doctor's job, exercised in their
    # own test modules, not here.
    (d / "tokens.css").write_text("x", encoding="utf-8")
    base = {"name": slug.title(), "slug": slug, "thesis": f"{slug} thesis.", "month": "2026-08"}
    base.update(meta)
    (d / "theme.json").write_text(json.dumps(base), encoding="utf-8")


def test_themes_gallery_active_only_renders_one_live_card_linking_root(tmp_path):
    _make_theme(tmp_path, "phosphor-blueprint", name="Phosphor Blueprint",
                thesis="CRT phosphor kit.", month="2026-08")
    reg = {"active": "phosphor-blueprint", "queue": [], "archive": []}
    html = render_hub.render_themes_gallery(reg, root=tmp_path)
    assert html.count('class="theme-card ') == 1
    assert '<a class="theme-card live" href="/">' in html
    assert '<span class="theme-status live">Live</span>' in html
    assert "Phosphor Blueprint" in html and "CRT phosphor kit." in html
    assert "August 2026" in html


def test_themes_gallery_queued_theme_has_no_link_and_queued_chip(tmp_path):
    _make_theme(tmp_path, "phosphor-blueprint")
    _make_theme(tmp_path, "next-up", name="Next Up", thesis="Coming soon.")
    reg = {"active": "phosphor-blueprint", "queue": ["next-up"], "archive": []}
    html = render_hub.render_themes_gallery(reg, root=tmp_path)
    assert '<div class="theme-card queued">' in html
    assert '<span class="theme-status queued">Queued</span>' in html
    assert "Next Up" in html
    # No href anywhere pointing at a queued theme — it isn't live yet.
    assert 'href="/next-up' not in html


def test_themes_gallery_archived_theme_links_registry_url_and_month(tmp_path):
    _make_theme(tmp_path, "phosphor-blueprint")
    _make_theme(tmp_path, "old-look", name="Old Look", thesis="Retired now.", month="2026-07")
    reg = {
        "active": "phosphor-blueprint",
        "queue": [],
        "archive": [{"slug": "old-look", "month": "2026-08", "url": "/themes/archive/2026-08/"}],
    }
    html = render_hub.render_themes_gallery(reg, root=tmp_path)
    assert '<a class="theme-card archived" href="/themes/archive/2026-08/">' in html
    assert '<span class="theme-status archived">Archived</span>' in html
    # Registry month (when it was actually retired) wins over theme.json's
    # original month — the registry is the authoritative record.
    assert "August 2026" in html


def test_themes_gallery_archive_renders_newest_first(tmp_path):
    _make_theme(tmp_path, "phosphor-blueprint")
    _make_theme(tmp_path, "first-out", name="First Out")
    _make_theme(tmp_path, "second-out", name="Second Out")
    reg = {
        "active": "phosphor-blueprint",
        "queue": [],
        "archive": [
            {"slug": "first-out", "month": "2026-06", "url": "/themes/archive/2026-06/"},
            {"slug": "second-out", "month": "2026-07", "url": "/themes/archive/2026-07/"},
        ],
    }
    html = render_hub.render_themes_gallery(reg, root=tmp_path)
    assert html.index("Second Out") < html.index("First Out")


def test_themes_gallery_missing_theme_json_falls_back_to_slug_name(tmp_path):
    # Active theme dir exists (with theme.json) so the registry stays valid,
    # but an archived slug's source dir is gone entirely.
    _make_theme(tmp_path, "phosphor-blueprint")
    reg = {
        "active": "phosphor-blueprint",
        "queue": [],
        "archive": [{"slug": "long-gone", "month": "2026-05", "url": "/themes/archive/2026-05/"}],
    }
    html = render_hub.render_themes_gallery(reg, root=tmp_path)
    assert "Long Gone" in html


def test_themes_gallery_always_has_at_least_the_active_card(tmp_path):
    _make_theme(tmp_path, "phosphor-blueprint")
    reg = {"active": "phosphor-blueprint", "queue": [], "archive": []}
    html = render_hub.render_themes_gallery(reg, root=tmp_path)
    assert html.count('class="theme-card ') == 1


def test_real_themes_registry_renders_at_least_one_card():
    html = render_hub.render_themes_gallery(render_hub.theme_registry.load())
    assert html.count('class="theme-card ') >= 1
    assert '<span class="theme-status live">Live</span>' in html


def test_themes_gallery_card_has_no_thumbnail_when_none_captured(tmp_path):
    # capture_theme_screenshot (scripts/freeze-theme.py) is the only writer
    # of assets/themes/<slug>.png — a theme that hasn't been through a live
    # rotation yet has no file there, and the card must render cleanly
    # without an <img>, not a broken one.
    _make_theme(tmp_path, "phosphor-blueprint")
    reg = {"active": "phosphor-blueprint", "queue": [], "archive": []}
    html = render_hub.render_themes_gallery(reg, root=tmp_path)
    assert "<img" not in html


def test_themes_gallery_card_has_thumbnail_when_captured(tmp_path):
    _make_theme(tmp_path, "phosphor-blueprint", name="Phosphor Blueprint")
    thumbs = tmp_path / "assets" / "themes"
    thumbs.mkdir(parents=True)
    (thumbs / "phosphor-blueprint.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    reg = {"active": "phosphor-blueprint", "queue": [], "archive": []}
    html = render_hub.render_themes_gallery(reg, root=tmp_path)
    assert (
        '<img class="theme-thumb" src="/assets/themes/phosphor-blueprint.png" '
        'alt="Phosphor Blueprint thumbnail" loading="lazy" width="1440" height="900">'
    ) in html
    # The thumbnail is the first thing inside the card, before the head chips.
    assert html.index("theme-thumb") < html.index("theme-card-head")


def test_theme_thumbnail_href_none_when_missing(tmp_path):
    assert render_hub._theme_thumbnail_href("nope", tmp_path) is None


def test_theme_thumbnail_href_present_when_captured(tmp_path):
    thumbs = tmp_path / "assets" / "themes"
    thumbs.mkdir(parents=True)
    (thumbs / "phosphor-blueprint.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    assert (
        render_hub._theme_thumbnail_href("phosphor-blueprint", tmp_path)
        == "/assets/themes/phosphor-blueprint.png"
    )


# ─── About easter-egg theme registry (about.html "about-theme-toggle" zone) ─
#
# render_about_theme_dresses is the render-time source of truth A7's
# client-side toggle reads (about.html's own JSON <script id=
# "about-theme-registry">) -- it has to stay in lockstep with
# content/themes.json the same way render_themes_gallery already does for
# themes.html's cards, so it gets the same kind of pure-function coverage.


def _parse_about_dresses(payload: str) -> list[dict]:
    inner = payload.split(">", 1)[1].rsplit("<", 1)[0]
    return json.loads(inner)


def test_about_theme_dresses_default_is_always_first_with_no_css(tmp_path):
    _make_theme(tmp_path, "phosphor-blueprint")
    reg = {"active": "phosphor-blueprint", "queue": [], "archive": []}
    dresses = _parse_about_dresses(render_hub.render_about_theme_dresses(reg, root=tmp_path))
    assert dresses[0] == {"slug": "default", "label": "Long Now Terminal", "css": None}


def test_about_theme_dresses_includes_live_theme_with_reading_css_url(tmp_path):
    _make_theme(tmp_path, "phosphor-blueprint", name="Phosphor Blueprint")
    reg = {"active": "phosphor-blueprint", "queue": [], "archive": []}
    dresses = _parse_about_dresses(render_hub.render_about_theme_dresses(reg, root=tmp_path))
    assert dresses[1]["slug"] == "phosphor-blueprint"
    assert dresses[1]["label"] == "Phosphor Blueprint"
    assert dresses[1]["css"] == "/themes/phosphor-blueprint/archetypes/reading.css"


def test_about_theme_dresses_archive_newest_first(tmp_path):
    _make_theme(tmp_path, "phosphor-blueprint")
    _make_theme(tmp_path, "first-out", name="First Out")
    _make_theme(tmp_path, "second-out", name="Second Out")
    reg = {
        "active": "phosphor-blueprint",
        "queue": [],
        "archive": [
            {"slug": "first-out", "month": "2026-06", "url": "/themes/archive/2026-06/"},
            {"slug": "second-out", "month": "2026-07", "url": "/themes/archive/2026-07/"},
        ],
    }
    dresses = _parse_about_dresses(render_hub.render_about_theme_dresses(reg, root=tmp_path))
    assert [d["slug"] for d in dresses] == ["default", "phosphor-blueprint", "second-out", "first-out"]


def test_about_theme_dresses_queue_is_not_offered(tmp_path):
    # The brief is explicit: archived months, the live theme, and About's
    # own default -- approved-but-not-yet-live themes aren't offered for
    # public preview ahead of their own rotation.
    _make_theme(tmp_path, "phosphor-blueprint")
    _make_theme(tmp_path, "next-up", name="Next Up")
    reg = {"active": "phosphor-blueprint", "queue": ["next-up"], "archive": []}
    dresses = _parse_about_dresses(render_hub.render_about_theme_dresses(reg, root=tmp_path))
    slugs = [d["slug"] for d in dresses]
    assert slugs == ["default", "phosphor-blueprint"]
    assert "next-up" not in slugs


def test_about_theme_dresses_payload_is_a_self_contained_script_tag():
    payload = render_hub.render_about_theme_dresses(render_hub.theme_registry.load())
    assert payload.startswith('<script type="application/json" id="about-theme-registry">')
    assert payload.endswith("</script>")
    _parse_about_dresses(payload)  # raises if the embedded JSON is malformed


def test_real_about_theme_registry_offers_default_and_the_live_theme():
    reg = render_hub.theme_registry.load()
    dresses = _parse_about_dresses(render_hub.render_about_theme_dresses(reg))
    assert dresses[0]["slug"] == "default"
    assert any(d["slug"] == render_hub.theme_registry.active_slug(reg) for d in dresses)


# ─── main() guardrails (Fix 5) ─────────────────────────────────────────────
#
# Two failure-shaped bugs the whole-branch review caught: a missing theme
# shell used to fall back to reading the LIVE index.html as its own source
# (so `--check` would compare that file against itself and stay green
# forever, and a genuinely broken theme would render as a silent no-op
# instead of an error); and `--theme` without `--out` had no guard at all,
# so a typo'd invocation would render an arbitrary theme straight over the
# live site and every other surface it touches (feed, sitemap, story pages,
# themes.html).


def test_theme_without_out_is_a_usage_error(capsys):
    # This guard fires before anything touches the registry or the
    # filesystem, so it's safe to exercise against the real repo state.
    rc = render_hub.main(["--theme", "phosphor-blueprint"])
    assert rc != 0
    err = capsys.readouterr().err
    assert "--out" in err


def test_missing_archetype_fails_loudly_instead_of_falling_back_to_live_index(tmp_path, capsys):
    # A slug with no themes/<slug>/ directory at all under the real ROOT.
    # theme+out are paired (clears the first guard above) so this isolates
    # the missing-archetype guard; nothing is written since it errors first.
    # No shell.html fallback either (A4) — a missing archetype file is
    # always a loud error, never a silent render-around.
    rc = render_hub.main([
        "--theme", "definitely-not-a-real-theme-slug",
        "--out", str(tmp_path),
    ])
    assert rc != 0
    err = capsys.readouterr().err
    assert "archetype" in err.lower()
    assert "archetypes/home.html" in err
    assert "definitely-not-a-real-theme-slug" in err
    assert not (tmp_path / "index.html").exists()


# ─── theme-css zone: the hand-authored pages' stylesheet <link> ───────────
#
# thesis.html and workflow.html used to carry a private :root token block
# and a private copy of the theme's treatment layer, so a rotation could
# not reach them — they'd have kept July's colors into September while
# every other reading page moved on. They now resolve their stylesheet the
# same renderer-owned way press.html/privacy.html/themes.html do. These
# tests pin the wiring itself: the href has to be DERIVED from whatever
# content/themes.json currently says is active, never a literal slug.


def test_theme_css_map_covers_the_converted_reading_pages():
    m = render_hub.THEME_CSS_HREFS
    # The TOKEN half, never archetypes/reading.css. That file is the Long
    # Now Terminal dress about.html's theme picker wears; a page that links
    # a dress for its palette alone inherits every element rule the dress
    # ever grows. Split before it cost anything, unlike the product pair.
    assert m[render_hub.THESIS_HTML] == "archetypes/reading-tokens.css"
    assert m[render_hub.WORKFLOW_HTML] == "archetypes/reading-tokens.css"
    assert "archetypes/reading.css" not in m.values(), (
        "no page may link the reading DRESS; about.html reaches it through "
        "its own theme picker, which is not this map"
    )
    # the pre-existing three are unchanged by the rename
    assert m[render_hub.PRESS_HTML] == "archetypes/utility.css"
    assert m[render_hub.PRIVACY_HTML] == "archetypes/utility.css"
    assert m[render_hub.THEMES_HTML] == "tokens.css"


# Values a page's --page-* alias may hold as a literal. Phosphor Blueprint's
# decorative treatment names (grid, scanline, bloom, trail) fell back to
# these; once the dead --pb-* reads were unwrapped they are what remains.
# Neither is a palette value, so neither can be a photocopy of a token.
INERT_ALIAS_VALUES = {"transparent", "none"}


def _page_style(page):
    """Every <style> block on `page`, joined. Reading only the first one is a
    silent hole: three of these pages declare their treatment in a later
    block than their base rules."""
    import re

    return "\n".join(
        re.findall(r"<style[^>]*>(.*?)</style>", page.read_text(encoding="utf-8"), re.S)
    )


def _var_reads(css):
    """(name, has_fallback) for every var() in `css`, parens balanced so
    `var(--a, var(--b))` reports --a with a fallback AND --b without one."""
    import re

    out = []
    for m in re.finditer(r"var\(\s*(--[\w-]+)", css):
        depth, i, comma = 1, m.end(), False
        while i < len(css) and depth:
            if css[i] == "(":
                depth += 1
            elif css[i] == ")":
                depth -= 1
            elif css[i] == "," and depth == 1:
                comma = True
            i += 1
        out.append((m.group(1), comma))
    return out


# Every hand-authored page that resolves its palette from a theme file. Not
# just the product four: the C1 rule below is about the whole conversion.
CONVERTED_PAGES = (
    render_hub.PRESS_HTML, render_hub.PRIVACY_HTML,
    render_hub.THESIS_HTML, render_hub.WORKFLOW_HTML,
    render_hub.CONUNDRUM_HTML,
    # October needs, piece 2: the three pages that never took a theme.
    render_hub.NOTFOUND_HTML, render_hub.BACONTRAIL_HTML, render_hub.SANDUHR_HTML,
) + tuple(
    # Every page render-product-pages.py generates (etsy-mcp.html first, #200).
    # Their <style> is scripts/product-page.css, so the rule holds for the
    # whole family at once, and a new pageSpec joins it the commit it lands.
    ROOT / rel for rel in render_hub._load_product_page_renderer().generated_pages()
)


def test_no_converted_page_renders_broken_under_a_contract_satisfying_theme():
    """THE rule the whole conversion rests on: a theme that defines
    archetypes.REQUIRED_TOKENS exactly, and nothing else, must not break any
    page that gave up its private tokens.

    It could, and did. Every one of these pages had its --pb-* treatment
    tokens moved into the theme, where they are deliberately NOT part of the
    contract. A from-scratch theme satisfying all 47 required names passed
    theme-doctor --browser --require-browser — an unresolved var() logs no
    console error and causes no horizontal scroll — and would have rotated in
    unattended. Then `body { background: <gradients>, var(--pb-field) }` goes
    invalid-at-computed-value-time and resolves to TRANSPARENT, and five
    pages render light-grey text on browser-default white.

    So: every name a page reads must either be in the contract, be declared
    by the page itself, or carry a fallback. Checked by parsing rather than
    by rendering, so it is exhaustive rather than a spot check.
    """
    required = frozenset(render_hub.archetypes.REQUIRED_TOKENS)
    for page in CONVERTED_PAGES:
        style = _page_style(page)
        declared = {n for n, _ in
                    __import__("re").findall(r"(--[\w-]+)\s*:\s*([^;{}]+)", style)}
        unguarded = sorted({
            name for name, has_fallback in _var_reads(style)
            if not has_fallback and name not in required and name not in declared
        })
        assert not unguarded, (
            f"{page.name} reads {unguarded} with no fallback. None is in "
            f"REQUIRED_TOKENS, so a theme that satisfies the contract exactly "
            f"leaves the declaration invalid — transparent backgrounds, no "
            f"borders, unstyled text."
        )


def test_no_converted_page_overrides_a_contracted_token():
    """The other half of the same finding. A page that redefines --bg-0 or
    --border-1 after the theme's <link> is a page the rotation cannot reach:
    a new theme can define those names perfectly and still not touch it.
    That is the same "a copy no rotation can reach" defect the private :root
    blocks had, one indirection deeper.

    Page-local aliases are fine and are how the treatment survives — they
    just have to be page-local NAMES, not contracted ones.
    """
    import re

    required = frozenset(render_hub.archetypes.REQUIRED_TOKENS)
    for page in CONVERTED_PAGES:
        style = re.sub(r"/\*.*?\*/", "", _page_style(page), flags=re.S)
        shadowed = sorted({n for n, _ in re.findall(r"(--[\w-]+)\s*:\s*([^;{}]+)", style)
                           if n in required})
        assert not shadowed, (
            f"{page.name} redefines contracted token(s) {shadowed} after the "
            f"theme's stylesheet link — the rotation cannot reach them"
        )


def test_no_workflow_hand_enumerates_a_renderer_owned_page():
    """I1. render-hub.py rewrites ten hand-authored pages on every run, and
    both CI workflows have to name them to commit them. Those names were
    repeated in three places across two YAML files with nothing comparing
    them to THEME_CSS_HREFS — so adding an eleventh page meant the renderer
    rewrote it, --check passed because it WAS rendered, the commit step left
    it out, and the site moved to ten pages on the new theme and one on the
    old. A8 already found exactly that for press/privacy/about, after a
    rotation had run.

    Both lists come from `--list-renderer-owned-pages` now. This asserts the
    lists are DERIVED rather than merely correct-today: a page name appearing
    literally in either workflow's commands is the drift starting again.
    """
    import re

    # Repo-relative paths, not Path.name: bacon-trail/index.html and
    # sanduhr/index.html are both named index.html, and index.html is a
    # pipeline output both workflows name on purpose.
    owned = {
        p.relative_to(render_hub.ROOT).as_posix()
        for p in (*render_hub.THEME_CSS_HREFS, render_hub.ABOUT_HTML)
    }
    for wf in ("rebuild-hub.yml", "rotate-theme.yml"):
        text = (render_hub.ROOT / ".github" / "workflows" / wf).read_text(encoding="utf-8")
        # Comments explain; command lines act. Only the latter matter.
        commands = "\n".join(
            line for line in text.splitlines() if not line.lstrip().startswith("#")
        )
        assert "--list-renderer-owned-pages" in commands, (
            f"{wf} does not ask render-hub.py which pages it owns"
        )
        named = sorted(
            n for n in owned
            if re.search(r"(?<![\w/-])" + re.escape(n) + r"\b", commands)
        )
        assert not named, (
            f"{wf} hand-enumerates renderer-owned page(s) {named} — derive them "
            f"from `render-hub.py --list-renderer-owned-pages` instead"
        )


def test_list_renderer_owned_pages_is_every_page_the_renderer_rewrites(capsys):
    """...and the command has to actually emit them, or the workflows commit
    nothing. Posix paths, LF-terminated: a trailing CR reaches git as a
    different pathspec and `git add` dies with "did not match any files"."""
    rc = render_hub.main(["--list-renderer-owned-pages"])
    assert rc == 0
    out = capsys.readouterr().out
    listed = [line for line in out.split("\n") if line]
    expected = sorted(
        {p.relative_to(render_hub.ROOT).as_posix() for p in render_hub.THEME_CSS_HREFS}
        | {render_hub.ABOUT_HTML.relative_to(render_hub.ROOT).as_posix()}
    )
    assert listed == expected
    assert "\r" not in out


def test_browser_gate_serves_the_game_feed_from_a_committed_fixture():
    """mod-launcher-games.html renders its whole body from an off-origin
    manifest, so under third-party isolation the browser gate would grade
    only its fetch-failed fallback — the page with the most complex layout of
    the six, checked in its emptiest state. One fixture buys the populated
    layout back without reopening the network dependency.

    Pins that the fixture exists, parses, and is shaped like what the page
    validates (`schemaVersion === 1` and an array of games), because a
    fixture that silently stops matching leaves the gate quietly back where
    it started.
    """
    import importlib.util
    import json

    spec = importlib.util.spec_from_file_location(
        "theme_doctor_for_fixture_test", render_hub.ROOT / "scripts" / "theme-doctor.py"
    )
    td = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td)

    assert "626-game-manifest" in td._OFF_ORIGIN_FIXTURES
    content_type, body = td._OFF_ORIGIN_FIXTURES["626-game-manifest"]
    assert content_type == "application/json"
    data = json.loads(body)
    assert data["schemaVersion"] == 1
    assert isinstance(data["games"], list) and data["games"]
    tiers = {g["tier"] for g in data["games"]}
    assert {"engine-curated", "nexus-only"} <= tiers, (
        "the fixture must exercise both game-row lists, not just one"
    )
    assert any(isinstance(g.get("featured"), int) for g in data["games"]), (
        "the fixture must populate the featured cover rail too"
    )


def test_every_stylesheet_a_page_links_is_one_the_doctor_token_checks():
    """The load-bearing invariant of the whole branch, and nothing asserted
    it. render-hub.py decides which stylesheet each bespoke page LINKS;
    theme-doctor.py decides which stylesheets get checked for token
    completeness. If those two sets ever drift apart, a page links a file
    the gate never grades and ships with unresolved var()s — green suite,
    broken page. Point one page at archetypes/reading.css by mistake and
    that is exactly what happens.
    """
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "theme_doctor_for_render_hub_test", render_hub.ROOT / "scripts" / "theme-doctor.py"
    )
    td = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td)

    assert set(render_hub.THEME_CSS_HREFS.values()) == set(td.REQUIRED_TOKEN_CSS), (
        "the stylesheets bespoke pages link and the stylesheets the doctor "
        "checks for token completeness have drifted apart"
    )


# The bespoke product pages used to be listed here, each linking the theme's
# product TOKEN file through a theme-css zone. Every one of them is generated
# since 2026-10-17 (render-product-pages.py, issue #200), and
# test_render_product_pages.py pins their theme links. What stays is the rule
# below: no page links the product DRESS.


def test_no_page_links_the_product_dress():
    m = render_hub.THEME_CSS_HREFS
    # The TOKEN half, never archetypes/product.css. That file is the element
    # dress render-plugin-pages.py inlines into its own 15 generated pages;
    # its bare `body`/`a:hover`/`section.hero`/`.card`/`.btn` selectors land
    # on bespoke markup they were never written for. Pointing either page at
    # it once shipped a magenta hover underline onto 11 links across the two
    # pages that no resting-state gate could see. Measured again for the
    # second pair against their live DOM: the dress is 158 style rules
    # carrying 180 selectors, of which 31 match rororo.html and 20 match
    # mod-launcher-games.html — one `:root` (the vocabulary they want) plus
    # 30 and 19 dress selectors they do not.
    assert "archetypes/product.css" not in m.values(), (
        "no page may link the product DRESS; the dress is inlined by "
        "render-plugin-pages.py into markup it was written for"
    )


def test_theme_css_constants_agree_in_both_directions():
    # Only one direction of this pairing fails loudly. A page in
    # THEME_CSS_ONLY_PAGES but not in THEME_CSS_HREFS is a KeyError the
    # first time main() runs. The other direction is SILENT and is the one
    # that actually costs something: add a page to THEME_CSS_HREFS, forget
    # THEME_CSS_ONLY_PAGES, and main() never touches the page, --check never
    # reports it (the stale list is built from theme_css_pages, which is
    # built from THEME_CSS_ONLY_PAGES), and the page keeps whatever slug was
    # last hand-committed — the exact bug this whole zone exists to kill,
    # reintroduced by an omission no test would catch. So: set equality,
    # not membership.
    assert (
        set(render_hub.THEME_CSS_HREFS) - set(render_hub.THEME_CSS_MULTI_ZONE_PAGES)
        == set(render_hub.THEME_CSS_ONLY_PAGES)
    )
    # The exclusions are deliberate and are exactly the pages main() renders
    # in their own block, beside their other zones. A page listed in BOTH
    # tuples gets read from disk and written back by the theme-css loop
    # AFTER its own block wrote its other zones, silently reverting them —
    # so the two sets must not overlap either.
    assert not (
        set(render_hub.THEME_CSS_MULTI_ZONE_PAGES)
        & set(render_hub.THEME_CSS_ONLY_PAGES)
    )
    for page in render_hub.THEME_CSS_MULTI_ZONE_PAGES:
        assert page in render_hub.THEME_CSS_HREFS
    # Membership, not just consistency. Every assertion above stays true if
    # THESIS_HTML is moved into THEME_CSS_MULTI_ZONE_PAGES — and main()
    # then stops rendering its theme-css zone entirely, because that tuple
    # is the EXCLUSION list and thesis.html has no block of its own. The
    # exclusions are exactly the two pages main() renders in their own
    # block, and that is a fact worth stating rather than deriving.
    # conundrum.html left on 2026-10-17 (generated now), so themes.html is
    # the one page main() renders in a block of its own.
    assert render_hub.THEME_CSS_MULTI_ZONE_PAGES == (render_hub.THEMES_HTML,)


def test_preview_covers_every_theme_css_page_except_themes_html():
    # Derived, not enumerated — so a page added to THEME_CSS_HREFS is
    # previewable in the same commit rather than silently un-gateable
    # against a queued theme.
    assert (
        set(render_hub.PREVIEWABLE_THEME_CSS_PAGES)
        == set(render_hub.THEME_CSS_HREFS) - {render_hub.THEMES_HTML}
    )


def test_reading_pages_href_follows_the_active_slug_not_a_hardcoded_theme():
    for slug in ("phosphor-blueprint", "some-future-theme"):
        for page in (render_hub.THESIS_HTML, render_hub.WORKFLOW_HTML):
            link = render_hub.render_theme_css_link(
                slug, render_hub.THEME_CSS_HREFS[page]
            )
            assert link == (
                f'<link rel="stylesheet" '
                f'href="/themes/{slug}/archetypes/reading-tokens.css">'
            )


def test_reading_pages_carry_the_zone_and_track_the_registry_on_disk():
    slug = render_hub.theme_registry.load()["active"]
    expected = render_hub.render_theme_css_link(slug, "archetypes/reading-tokens.css")
    for page in (render_hub.THESIS_HTML, render_hub.WORKFLOW_HTML):
        html = page.read_text(encoding="utf-8")
        assert "<!-- SITE_JSON:theme-css:start -->" in html
        assert "<!-- SITE_JSON:theme-css:end -->" in html
        assert expected in html
        # substitute_zone is what main() runs; on a rendered tree it is a
        # no-op, which is exactly what render-hub.py --check asserts.
        assert render_hub.substitute_zone(html, "theme-css", expected) == html


def test_reading_pages_define_no_tokens_of_their_own():
    # The point of the conversion: the dress comes from the theme file, so
    # a page re-growing a private :root would silently opt back out of the
    # rotation while still passing every other check.
    import re

    for page in (render_hub.THESIS_HTML, render_hub.WORKFLOW_HTML):
        style = "\n".join(
            re.findall(r"<style[^>]*>(.*?)</style>", page.read_text(encoding="utf-8"), re.S)
        )
        assert not re.search(r":root\s*\{", style), f"{page.name} re-grew a :root block"


def test_no_public_page_carries_the_scanline_overlay():
    # History: Phosphor Blueprint (August/September) painted CRT scanlines on
    # a `<div class="pb-scanlines">` every page shipped, and each page that
    # stopped linking the dress had to declare the overlay rule itself. Slate
    # Broadsheet and Cyan Fade paint nothing on it, so the element and its
    # page-local rules were removed in the October cleanup (zero pixels
    # moved). themes/archive/2026-09/ keeps its frozen copy, and
    # themes/phosphor-blueprint/ stays as that archive's source; nothing else
    # may regrow it. Pinned on every mapped public page AND on the registered
    # themes' archetype shells, which are where index.html and the generated
    # product pages get their markup.
    #
    # Three deliberate exceptions, where the transparent fixed overlay still
    # changes paint because it is a z-index 60 compositing layer. Removing it
    # moved pixels reproducibly, under both themes: bacon-trail/ (87 / 63
    # antialiased pixels on the widget's card corners, which a z-index 61
    # lift composites over it) and the <video> frames on rororo.html and
    # mod-launcher-games.html (up to 49,641 pixels, max delta 110). Each one
    # goes when its page's stacking and video layers are reworked and
    # re-measured in the same change.
    import re

    # rororo.html and mod-launcher-games.html left this set on 2026-10-17:
    # generated now, re-dressed by product-page.css with no overlay at all.
    kept = {"bacon-trail/index.html"}

    reg = render_hub.theme_registry.load()
    slugs = [render_hub.theme_registry.active_slug(reg), *reg.get("queue", [])]
    pages = [
        p for p in json.loads(
            (ROOT / "content" / "page-archetypes.json").read_text(encoding="utf-8")
        ) if not p.startswith("$")
    ]
    shells = [
        f"themes/{s}/archetypes/{a}.html"
        for s in slugs for a in ("home", "product", "reading", "utility")
    ]
    for rel in pages + shells:
        path = ROOT / rel
        if not path.exists() or rel in kept:
            continue
        html = path.read_text(encoding="utf-8")
        assert not re.search(r'class="[^"]*\bpb-scanlines\b', html), (
            f"{rel} carries a pb-scanlines element; no registered theme paints "
            "it, and only the frozen archive may keep one"
        )


def _unguarded_reads(text: str) -> set:
    """Every `var(--x)` in `text` that carries NO fallback.

    A read with a fallback cannot break a page: that is the whole point of the
    page-scoped `--page-*` aliases, which are written `var(--pb-x,
    var(--contracted))` so a theme without the private name still renders.
    Requiring those to resolve made both callers fail any theme whose private
    namespace was spelled differently — `--sx-*` instead of `--pb-*` — which
    is a taste in prefixes, not a defect, and pytest is a rotation gate.

    Balanced-paren scan, matching `check_theme_reads_only_what_it_defines`'s
    semantics in scripts/theme-doctor.py so the two cannot drift apart.
    """
    import re as _re

    body = _re.sub(r"/\*.*?\*/", "", text, flags=_re.S)
    out = set()
    for m in _re.finditer(r"var\(\s*(--[\w-]+)", body):
        depth, i, has_fallback = 1, m.end(), False
        while i < len(body) and depth:
            if body[i] == "(":
                depth += 1
            elif body[i] == ")":
                depth -= 1
            elif body[i] == "," and depth == 1:
                has_fallback = True
            i += 1
        if not has_fallback:
            out.add(m.group(1))
    return out



def test_a_guarded_var_read_is_not_required_to_resolve():
    """The property the two `resolve_every_var_they_read` tests rest on, tested
    directly — because against the LIVE theme those two pass either way. The
    mutation that matters (requiring guarded reads to resolve) only bites a
    theme whose private namespace is spelled differently, which is exactly the
    theme they were false-rejecting.

    `var(--a, var(--b))` guards `--a` and leaves `--b` unguarded in its own
    right; that is `check_theme_reads_only_what_it_defines`'s rule, mirrored
    here so the two cannot drift.
    """
    assert _unguarded_reads("x{color: var(--a, var(--b))}") == {"--b"}
    assert _unguarded_reads("x{color: var(--c)}") == {"--c"}
    assert _unguarded_reads("x{color: var(--d, #fff)}") == set()
    assert _unguarded_reads("/* var(--commented) */ x{color: var(--e)}") == {"--e"}

def test_reading_pages_resolve_every_var_they_read():
    # Their tokens now live in the theme, with no page-local fallback — so
    # an unresolved var() is a straight rendering break, not a stale value.
    #
    # The theme graded is whatever content/themes.json says is ACTIVE, never
    # a hardcoded slug. That is what makes this a rotation gate rather than
    # a museum piece: pytest runs inside rotate-theme.yml's gate stack AFTER
    # the registry flips to the incoming theme, so on the 1st this asserts
    # against the dress about to go live. Hardcoding "phosphor-blueprint"
    # would keep re-verifying the OUTGOING theme forever, passing happily
    # while the incoming one breaks both pages.
    import re

    slug = render_hub.theme_registry.active_slug(render_hub.theme_registry.load())
    css = (
        render_hub.ROOT / "themes" / slug / "archetypes" / "reading-tokens.css"
    ).read_text(encoding="utf-8")
    defined = set(re.findall(r"(--[\w-]+)\s*:", css))
    for page in (render_hub.THESIS_HTML, render_hub.WORKFLOW_HTML):
        # UNGUARDED reads only — a read with a fallback resolves by
        # construction. See _unguarded_reads.
        used = _unguarded_reads(page.read_text(encoding="utf-8"))
        assert not used - defined, (
            f"{page.name} reads {sorted(used - defined)}, undefined in "
            f"themes/{slug}/archetypes/reading-tokens.css"
        )


def test_product_pages_define_no_token_of_their_own():
    # Same point as the reading pair, one shade weaker by necessity. A
    # product page may declare --page-* aliases (the Phosphor Blueprint
    # treatment REPOINTS base tokens through them), but every value has to
    # resolve through a theme-owned name, never a literal. A literal is a photocopy re-growing, and a photocopy is what
    # no rotation can reach.
    #
    # Scanned by DECLARATION, not by `:root {`. An earlier cut of this test
    # matched `:root\s*\{` alone, so a page re-growing its tokens under
    # `html {`, `body {`, or `[data-theme] {` passed clean while being just
    # as unreachable — a token is unreachable because it is page-local, not
    # because of which selector happens to hold it.
    import re

    def declarations(page):
        style = "\n".join(
            re.findall(r"<style[^>]*>(.*?)</style>", page.read_text(encoding="utf-8"), re.S)
        )
        style = re.sub(r"/\*.*?\*/", "", style, flags=re.S)
        return re.findall(r"(--[\w-]+)\s*:\s*([^;{}]+)", style)

    # Each keeps a :root that REPOINTS --bg-0/--border-1/--border-2 at
    # treatment names; a literal there would be the photocopy growing back.
    # Every generated page shares scripts/product-page.css, so the whole
    # family is checked at once.
    generated = [ROOT / rel for rel in render_hub._load_product_page_renderer().generated_pages()]
    for page in (render_hub.CONUNDRUM_HTML, render_hub.BACONTRAIL_HTML, *generated):
        for name, value in declarations(page):
            assert value.strip().startswith("var(--") or value.strip() in INERT_ALIAS_VALUES, (
                f"{page.name} defines {name} as the literal {value.strip()!r} — "
                "a private copy the rotation cannot reach"
            )

    # sanduhr/index.html is the one product page whose palette is the
    # PRODUCT's, not the design system's: #3bb4d9 is the Sanduhr app's cyan,
    # #e13aa0 its magenta, and its navy trio is a hair off the brand's. None
    # of those values matches a token, and the conversion is 0-pixel by
    # contract, so they stay literals — under page-owned --sd-* names, never
    # contracted ones, so the theme's --bg-0/--fg-1 chains resolve through
    # the theme's own --navy-deep/--text and not through the product's.
    # Everything else it declares is a --page-* alias reading the theme.
    for name, value in declarations(render_hub.SANDUHR_HTML):
        if name.startswith("--sd-"):
            continue
        assert name.startswith("--page-") and (
            value.strip().startswith("var(--") or value.strip() in INERT_ALIAS_VALUES
        ), (
            f"sanduhr/index.html defines {name} as {value.strip()!r} — only "
            "--sd-* product colors may be literals here, and only --page-* "
            "aliases may read the theme"
        )


def test_hand_authored_pages_read_no_dead_pb_name():
    # History: these pages wrote their treatment as `var(--pb-x, fallback)`
    # so Phosphor Blueprint's --pb-* names drove them in August/September and
    # any other theme fell through to the fallback. With Phosphor Blueprint
    # archived, a --pb-* read that neither registered theme (active + queue)
    # defines in the stylesheet the page loads is dead weight, so the October
    # cleanup unwrapped every one to its fallback. press.html keeps its
    # `--pb-field` read because cyan-fade's archetypes/utility.css defines it.
    import re

    reg = render_hub.theme_registry.load()
    slugs = [render_hub.theme_registry.active_slug(reg), *reg.get("queue", [])]
    for page, href in render_hub.THEME_CSS_HREFS.items():
        style = re.sub(r"/\*.*?\*/", "", _page_style(page), flags=re.S)
        reads = set(re.findall(r"var\(\s*(--pb-[\w-]+)", style))
        if not reads:
            continue
        defined = set()
        for slug in slugs:
            css = ROOT / "themes" / slug / href
            if css.exists():
                defined |= set(re.findall(
                    r"(--pb-[\w-]+)\s*:", css.read_text(encoding="utf-8")))
        assert not reads - defined, (
            f"{page.name} reads {sorted(reads - defined)}, which no registered "
            f"theme defines in {href} — unwrap to the fallback"
        )


def test_product_pages_resolve_every_var_they_read():
    # Their tokens now live in the theme, with no page-local fallback — so
    # an unresolved var() is a straight rendering break, not a stale value.
    # Graded against whatever content/themes.json says is ACTIVE, so inside
    # rotate-theme.yml's gate stack (which runs pytest AFTER the registry
    # flips) this asserts against the dress about to go live.
    import re

    slug = render_hub.theme_registry.active_slug(render_hub.theme_registry.load())
    css = (
        render_hub.ROOT / "themes" / slug / "archetypes" / "product-tokens.css"
    ).read_text(encoding="utf-8")
    defined = set(re.findall(r"(--[\w-]+)\s*:", css))
    # Every generated product page (all of them since 2026-10-17, #200).
    for page in [ROOT / rel for rel in render_hub._load_product_page_renderer().generated_pages()]:
        html = page.read_text(encoding="utf-8")
        used = _unguarded_reads(html)
        # A page may declare its own --page-* aliases (see the C1 fix); those
        # resolve locally by definition. Everything else has to come from the
        # theme.
        local = set(re.findall(r"(--[\w-]+)\s*:", _page_style(page)))
        assert not used - defined - local, (
            f"{page.name} reads {sorted(used - defined - local)}, undefined in "
            f"themes/{slug}/archetypes/product-tokens.css and not declared locally"
        )


# 404.html — the utility archetype's third live page, and the one with no
# chrome for archetypes/utility.css to dress: a centered <main>, its own
# layout, served by name by GitHub Pages. It links tokens.css, the base layer
# themes.html takes, for its palette alone — the same treatment-alias pattern
# as the product pages, against a different token file.
def test_theme_css_map_covers_the_404_page():
    assert render_hub.THEME_CSS_HREFS[render_hub.NOTFOUND_HTML] == "tokens.css"
    assert render_hub.NOTFOUND_HTML in render_hub.THEME_CSS_ONLY_PAGES


def test_404_page_carries_the_zone_and_tracks_the_registry_on_disk():
    slug = render_hub.theme_registry.load()["active"]
    expected = render_hub.render_theme_css_link(slug, "tokens.css")
    html = render_hub.NOTFOUND_HTML.read_text(encoding="utf-8")
    assert "<!-- SITE_JSON:theme-css:start -->" in html
    assert "<!-- SITE_JSON:theme-css:end -->" in html
    assert expected in html
    assert render_hub.substitute_zone(html, "theme-css", expected) == html
    # Still a working 404: GitHub Pages serves it by name, and it stays out
    # of the index.
    assert 'name="robots" content="noindex"' in html
    assert 'href="/"' in html


def test_404_page_defines_no_token_of_its_own():
    import re

    style = re.sub(r"/\*.*?\*/", "", _page_style(render_hub.NOTFOUND_HTML), flags=re.S)
    for name, value in re.findall(r"(--[\w-]+)\s*:\s*([^;{}]+)", style):
        assert name.startswith("--page-") and (
            value.strip().startswith("var(--") or value.strip() in INERT_ALIAS_VALUES
        ), (
            f"404.html defines {name} as {value.strip()!r} — a private copy "
            "the rotation cannot reach"
        )


def test_404_page_resolves_every_var_it_reads():
    # Graded against whatever content/themes.json says is ACTIVE, like the
    # reading and product twins, so inside rotate-theme.yml's gate stack
    # this asserts against the dress about to go live.
    import re

    slug = render_hub.theme_registry.active_slug(render_hub.theme_registry.load())
    css = (render_hub.ROOT / "themes" / slug / "tokens.css").read_text(encoding="utf-8")
    defined = set(re.findall(r"(--[\w-]+)\s*:", css))
    html = render_hub.NOTFOUND_HTML.read_text(encoding="utf-8")
    used = _unguarded_reads(html)
    local = set(re.findall(r"(--[\w-]+)\s*:", _page_style(render_hub.NOTFOUND_HTML)))
    assert not used - defined - local, (
        f"404.html reads {sorted(used - defined - local)}, undefined in "
        f"themes/{slug}/tokens.css and not declared locally"
    )


def test_preview_mode_emits_the_theme_css_pages_too(tmp_path):
    # --theme/--out used to write index.html and nothing else, which left a
    # queued theme's effect on the hand-authored pages impossible to see or
    # gate before the 1st: their only theme-derived seam is the theme-css
    # <link>, and preview mode skipped the loop that rewrites it. Now every
    # PREVIEWABLE_THEME_CSS_PAGES member lands in out_dir with its zone
    # repointed — including conundrum.html, whose other zones preview mode
    # deliberately leaves alone (it previews a DRESS, not content).
    slug = render_hub.theme_registry.active_slug(render_hub.theme_registry.load())

    # Snapshot the LIVE pages before the run. Preview writes copies into
    # out_dir; if it ever also writes through to the repo tree, a preview of
    # a QUEUED theme would stamp that theme's slug into the live thesis.html
    # — shipping an unrotated dress from a command whose whole contract is
    # "touches nothing." Comparing bytes is the only assertion that catches
    # it; checking out_dir's contents cannot, and neither can the absence of
    # feed.xml/sitemap.xml below.
    before = {p: p.read_bytes() for p in render_hub.PREVIEWABLE_THEME_CSS_PAGES}
    before[render_hub.INDEX_HTML] = render_hub.INDEX_HTML.read_bytes()
    before[render_hub.THEMES_HTML] = render_hub.THEMES_HTML.read_bytes()

    rc = render_hub.main(["--theme", slug, "--out", str(tmp_path)])
    assert rc == 0
    assert (tmp_path / "index.html").exists()
    for page in render_hub.PREVIEWABLE_THEME_CSS_PAGES:
        # Repo-relative, not Path.name: bacon-trail/index.html and
        # sanduhr/index.html are both named index.html, and so is the home
        # preview. Keyed on the name the three would overwrite one another.
        written = tmp_path / page.relative_to(render_hub.ROOT)
        assert written.exists(), f"preview did not emit {page.relative_to(render_hub.ROOT)}"
        expected = render_hub.render_theme_css_link(
            slug, render_hub.THEME_CSS_HREFS[page]
        )
        assert expected in written.read_text(encoding="utf-8")
    home = (tmp_path / "index.html").read_text(encoding="utf-8")
    for nested in (render_hub.BACONTRAIL_HTML, render_hub.SANDUHR_HTML):
        assert home != (tmp_path / nested.relative_to(render_hub.ROOT)).read_text(
            encoding="utf-8"
        ), f"the home preview was overwritten by {nested.relative_to(render_hub.ROOT)}"

    for page, original in before.items():
        assert page.read_bytes() == original, (
            f"preview mode wrote back over the live {page.name} in the repo tree"
        )
    # And it renders only the page set, not the rest of the pipeline.
    assert not (tmp_path / "feed.xml").exists()
    assert not (tmp_path / "sitemap.xml").exists()


# ─── theme.json render opt-ins: railLimit + foundingBody ─────────────
# Both run unattended inside rotate-theme.yml on the 1st. The contract:
# a theme without the keys (phosphor-blueprint) renders exactly the
# pre-opt-in output; a theme with them gets the rail fold / body wrapper.

def _stories(n):
    return [{"title": f"Note {i}", "published": f"2026-0{1 + i // 9}-{1 + i % 9:02d}",
             "_filename": f"note-{i}.md"} for i in range(n)]


def test_render_opts_default_off_and_reject_bad_values(tmp_path):
    _make_theme(tmp_path, "plain")
    assert render_hub._theme_render_opts("plain", tmp_path) == {"railLimit": None, "foundingBody": False}
    _make_theme(tmp_path, "slate", railLimit=4, foundingBody=True)
    assert render_hub._theme_render_opts("slate", tmp_path) == {"railLimit": 4, "foundingBody": True}
    # bools, zero, negatives and strings are not a limit; a truthy non-True is not an opt-in
    for bad in (True, 0, -3, "4"):
        _make_theme(tmp_path, f"bad-{bad!r}".replace("'", ""), railLimit=bad, foundingBody="yes")
        opts = render_hub._theme_render_opts(f"bad-{bad!r}".replace("'", ""), tmp_path)
        assert opts == {"railLimit": None, "foundingBody": False}, bad
    assert render_hub._theme_render_opts("missing", tmp_path) == {"railLimit": None, "foundingBody": False}


def test_field_notes_rail_limit_folds_overflow_into_details_with_every_link():
    html = render_hub.render_field_notes(_stories(10), rail_limit=4)
    assert html.count('<article class="field-note">') == 10
    assert html.count('<details class="field-notes-more">') == 1
    assert "<summary>More Field Notes (6)</summary>" in html
    assert 'href="/editorial/"' not in html          # an expander, not a door out
    before, after = html.split("<details", 1)
    assert before.count('<article class="field-note">') == 4
    assert after.count('<article class="field-note">') == 6
    for i in range(10):
        assert f'href="https://626labs.dev/editorial/note-{i}/"' in html


def test_field_notes_without_rail_limit_emits_no_details():
    for html in (render_hub.render_field_notes(_stories(10)),
                 render_hub.render_field_notes(_stories(10), rail_limit=None),
                 render_hub.render_field_notes(_stories(3), rail_limit=4)):
        assert html.count('<article class="field-note">') in (10, 3)
        assert "<details" not in html and "More Field Notes" not in html


def test_founding_body_wrapper_is_opt_in():
    bare = render_hub.render_founding(_founding())
    assert "founding-body" not in bare
    assert bare == render_hub.render_founding(_founding(), {"foundingBody": False})
    wrapped = render_hub.render_founding(_founding(), {"foundingBody": True})
    assert '<div class="founding-body">' in wrapped
    assert wrapped.count("<p>") == bare.count("<p>") == 2
    assert wrapped.index("founding-body") < wrapped.index("<strong>First</strong>")
    assert wrapped.index("</div>") < wrapped.index('class="thinking-link"')


# ─── Field Note analytics ───────────────────────────────────────────────
# Every Field Note page shipped without the GoatCounter script from May to
# September 2026: the reading.html shell never carried it, and theme-doctor's
# `reading` chrome check reads about.html's markup, not this shell, so no
# gate noticed. Seven articles published with zero read data. These two
# tests pin the shell (every theme) and the committed pages on disk.

def test_every_theme_reading_shell_counts_field_note_reads():
    shells = sorted((ROOT / "themes").glob("*/archetypes/reading.html"))
    assert shells, "no reading archetype shells found"
    story = {"title": "T", "published": "2026-09-27", "_body": "x", "slug": "t"}
    for shell_path in shells:
        html = render_hub.render_story_page(
            story, "<p>x</p>", shell_path.read_text(encoding="utf-8"))
        assert 'data-goatcounter="https://626labs.goatcounter.com/count"' in html, (
            f"{shell_path.relative_to(ROOT).as_posix()} renders Field Notes "
            "without the GoatCounter script, so their reads go uncounted")


def test_committed_field_note_pages_carry_goatcounter():
    pages = sorted((ROOT / "editorial").glob("*/index.html"))
    assert pages, "no Field Note pages on disk"
    missing = [p.parent.name for p in pages
               if "data-goatcounter" not in p.read_text(encoding="utf-8")]
    assert not missing, f"Field Note pages without analytics: {missing}"


def test_flagship_head_carries_classes_not_inline_styles():
    """The flagship head's lead, tags and category line were inline styles
    until 2026-10-03, so a light theme (cyan-fade) could only restyle them with
    a `div[style]` selector and `!important`. They are classes now, and every
    registered theme's home shell styles them."""
    import json
    import re
    html = render_hub.render_product({
        "id": "vibe-family", "title": "Family", "description": "d", "tags": [],
        "flagship": True, "productPage": "plugins/", "status": "live",
        "previewBullets": [{"label": "Plan.", "text": "One chain."}],
    })
    head = html.split('<div class="product-head">', 1)[1].split("<h3>", 1)[0]
    assert "style=" not in head
    for cls in ("product-head-lead", "product-category"):
        assert f'class="{cls}"' in head
    reg = json.loads((ROOT / "content" / "themes.json").read_text(encoding="utf-8"))
    for slug in [reg["active"], *reg.get("queue", [])]:
        shell = (ROOT / "themes" / slug / "archetypes" / "home.html").read_text(encoding="utf-8")
        for cls in ("product-head-lead", "product-category"):
            assert re.search(r"\." + cls + r"\b", shell), f"{slug} home shell never styles .{cls}"
        assert "div[style]" not in shell, f"{slug} still targets the old inline-styled divs"


# ─── #84: the retired Thinking section stays retired ─────────────────
def test_status_page_holds_no_key_and_writes_nothing():
    """The PAT-gated admin became a read-only status page (2026-12-31). Anyone can
    open it, so it must never ask for a key, send a write, or print a reviewer."""
    assert [p.name for p in (ROOT / "admin").iterdir()] == ["app.jsx"]
    app = (ROOT / "admin" / "app.jsx").read_text(encoding="utf-8")
    for banned in ("Authorization", "Bearer", "method:", "reviewerName", "reviewText"):
        assert banned not in app, banned
    assert "noindex" in (ROOT / "admin-dashboard.html").read_text(encoding="utf-8")


def test_the_removed_thinking_key_stays_removed():
    site = json.loads((ROOT / "content" / "site.json").read_text(encoding="utf-8"))
    assert "thinking" not in site


def test_plugin_family_without_a_card_fails_by_name():
    with pytest.raises(SystemExit, match='pluginFamily has no "card"'):
        render_hub.render_products([{"id": "a"}], {"memberIds": ["a"]})


# ─── #81: the Etsy shop URL is renderer-owned ────────────────────────
def test_lab_runs_cta_renders_a_door_under_the_caption():
    html = render_hub.render_lab_runs({
        "headline": "How the lab runs.",
        "caption": ["One paragraph."],
        "cta": {"label": "See what the dashboard does", "href": "https://dash.626labs.dev/examples/"},
    })
    assert '<div class="lab-runs-link">' in html
    assert 'href="https://dash.626labs.dev/examples/"' in html
    assert html.index('class="caption"') < html.index('class="lab-runs-link"')


def test_lab_runs_cta_is_omitted_when_incomplete_and_escapes_label():
    assert "lab-runs-link" not in render_hub.render_lab_runs({"caption": []})
    assert "lab-runs-link" not in render_hub.render_lab_runs({"cta": {"label": "x"}})
    html = render_hub.render_lab_runs({"cta": {"label": "<b>x</b>", "href": "/e/"}})
    assert "<b>x</b>" not in html and "&lt;b&gt;x&lt;/b&gt;" in html


# Issue #228: the family card's bullets live in site.json, not the renderer.
def _family_card():
    site = json.loads((Path(__file__).resolve().parent.parent / "content" / "site.json").read_text(encoding="utf-8"))
    return site["pluginFamily"]["card"]


def test_family_preview_bullets_come_from_site_json():
    card = _family_card()
    html = render_hub.render_flagship_preview(card)
    assert render_hub.PREVIEW_BULLETS_MARKER not in html
    for i, b in enumerate(card["previewBullets"], 1):
        assert f'<div class="num">{i:02d}</div>' in html
        assert f"<b>{b['label']}</b> {b['text']}" in html


def test_family_preview_escapes_labels_and_fails_without_bullets():
    card = dict(_family_card(), previewBullets=[{"label": "A<b>", "text": "<code>x</code>"}])
    html = render_hub.render_flagship_preview(card)
    assert "<b>A&lt;b&gt;</b> <code>x</code>" in html
    with pytest.raises(SystemExit, match="previewBullets"):
        render_hub.render_flagship_preview(dict(card, previewBullets=[]))


def test_preview_without_marker_is_returned_verbatim():
    assert render_hub.render_flagship_preview({"id": "vibe-cartographer"}) == render_hub.FLAGSHIP_PREVIEWS["vibe-cartographer"]

# ─── {{live:}} hero tokens ──────────────────────────────────────────
LIVE_HERO = {
    "headline": "h",
    "subhead": "RoRoRo has {{live:rororo-dau}} daily users & more.",
    "meta": [{"label": "Deployed", "value": "{{live:rororo-dau}} a day"}],
    "chips": [{"label": "rororo · {{live:rororo-dau}} daily", "tone": "cyan"}],
    "live": {"rororo-dau": {"source": "store-dau", "app": "9NMJCS390KWB", "fallback": "200+"}},
}
LIVE_SPAN = '<span data-live="store-dau" data-app="9NMJCS390KWB">200+</span>'


def test_live_token_renders_the_static_fallback_in_a_refreshable_span():
    out = render_hub.render_hero(LIVE_HERO)
    assert f"RoRoRo has {LIVE_SPAN} daily users &amp; more." in out
    assert f"<b>{LIVE_SPAN} a day</b>" in out
    assert out.count(render_hub.LIVE_SCRIPT) == 1
    chips = render_hub.render_chips(LIVE_HERO["chips"], LIVE_HERO)
    assert f"rororo · {LIVE_SPAN} daily" in chips


def test_no_live_config_emits_no_script():
    hero = {"headline": "h", "subhead": "s"}
    assert render_hub.LIVE_SCRIPT not in render_hub.render_hero(hero)


def test_unknown_live_token_fails_the_render():
    with pytest.raises(KeyError, match="live:nope"):
        render_hub.render_hero({**LIVE_HERO, "subhead": "{{live:nope}}"})


def test_live_stats_script_reads_the_data_file_the_bot_writes():
    """The span's source name must exist in assets/live-stats.js, and the file
    it fetches must be one a daily bot writes, or the number never refreshes."""
    js = (ROOT / "assets" / "live-stats.js").read_text(encoding="utf-8")
    assert '"store-dau": "/data/store-analytics.json"' in js
    assert (ROOT / "data" / "store-analytics.json").exists()


# ---- Contact rows may reference site.json (the Discord invite) -------------
def _contact_with_invite_row():
    return {
        "eyebrow": "07", "headline": "h", "lead": "l",
        "primaryCta": {"label": "mail", "href": "mailto:x@y.z"},
        "rows": [{"label": "community", "value": "626Labs Discord",
                  "href": "@community.discordInvite"}],
    }


def test_contact_row_resolves_site_reference():
    site = {"community": {"discordInvite": "https://discord.gg/abc"}}
    out = render_hub.render_contact(_contact_with_invite_row(), site)
    assert 'href="https://discord.gg/abc"' in out


def test_contact_row_with_empty_reference_is_dropped():
    site = {"community": {"discordInvite": ""}}
    out = render_hub.render_contact(_contact_with_invite_row(), site)
    assert "626Labs Discord" not in out
    assert 'href=""' not in out


def test_install_line_defaults_to_claude_code_and_takes_an_installLabel():
    """The install line was written for plugins; Code-Wrap (2026-12-10) is an
    npx CLI, and "Install in Claude Code" above `npx @626labs/code-wrap` is
    false. A product names its own label; plugins keep the default."""
    plugin = render_hub.render_install({"install": "/plugin install vibe-doc"})
    assert "Install in Claude Code" in plugin
    cli = render_hub.render_install({"install": "npx @626labs/code-wrap", "installLabel": "Run it"})
    assert '<span class="label">Run it</span>' in cli
    assert "Claude Code" not in cli
def test_hero_renders_an_optional_third_button():
    # 2026-12-29: "Watch PS99 live" in the home hero, pointing at /live/.
    base = {"headline": "H", "primaryCta": {"label": "A", "href": "#a"},
            "secondaryCta": {"label": "B", "href": "#b"}}
    assert render_hub.render_hero(base).count('class="btn ') == 2
    out = render_hub.render_hero({**base, "tertiaryCta": {"label": "Watch PS99 live", "href": "/live/"}})
    assert '<a class="btn btn-ghost" href="/live/">Watch PS99 live</a>' in out
    assert out.index('href="#b"') < out.index('href="/live/"')
