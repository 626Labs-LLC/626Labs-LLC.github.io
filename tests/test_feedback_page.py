"""/feedback/: the form, the links to it, and what the privacy page says.

The endpoint lives in the dashboard repo. The contract between the two is the
app-id rule, the field names and the link shape; the browser tests drive the
real page against a fake endpoint, one per answer it can give."""
import importlib.util
import json
import mimetypes
import re
from pathlib import Path
from urllib.parse import urlsplit

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("rpp_feedback", ROOT / "scripts" / "render-product-pages.py")
rpp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rpp)

SITE = json.loads((ROOT / "content" / "site.json").read_text(encoding="utf-8"))
PAGE = (ROOT / "feedback" / "index.html").read_text(encoding="utf-8")
BLOCK = next(b for p in SITE["pages"] if p["id"] == "feedback"
             for s in p["pageSpec"]["sections"] for b in s.get("blocks", []))
IDS = [i for _, apps in rpp.feedback_apps(SITE, BLOCK["extraApps"]) for i, _ in apps]


def _read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def test_every_product_and_game_is_in_the_list_once():
    want = {p["id"] for p in SITE["products"]} | {w["id"] for w in SITE["play"]["widgets"]}
    assert want <= set(IDS) and {"website", "other"} <= set(IDS)
    assert len(IDS) == len(set(IDS))
    for i in IDS:
        assert rpp.FEEDBACK_APP_ID.match(i), i
        assert f'<option value="{i}">' in PAGE


def test_an_id_the_endpoint_would_refuse_fails_the_render():
    with pytest.raises(ValueError):
        rpp.feedback_apps(SITE, [{"id": "Not An Id", "title": "x"}])
    with pytest.raises(ValueError):
        rpp.feedback_apps(SITE, [{"id": "rororo", "title": "twice"}])


def test_every_footer_link_opens_the_form_on_an_app_it_knows():
    pages = {rpp.output_rel(p): rpp.feedback_app(p, src) for src, p in rpp._page_sources(SITE)}
    plugins = json.loads(_read("content/plugin-pages.json"))["plugins"]
    pages.update({f"{pid}/index.html": pid for pid in plugins})
    pages["plugins/index.html"] = "website"
    for rel, app in pages.items():
        html = _read(rel)
        footer = html[html.rindex("<footer"):html.rindex("</footer>")]
        if app is None:
            assert "/feedback/" not in footer, rel
            continue
        assert app in IDS, f"{rel}: {app}"
        assert footer.count(f'href="/feedback/?app={app}">Give feedback</a>') == 1, rel
    assert [r for r, a in pages.items() if a is None] == ["feedback/index.html", "testers/index.html"]


def test_home_contact_links_the_form():
    assert 'class="contact-row" href="/feedback/"' in _read("index.html")


def test_without_javascript_there_is_no_form_but_there_are_ways_in():
    assert re.search(r'<form class="feedback"[^>]* hidden>', PAGE)
    ways = PAGE[PAGE.index('class="feedback-ways"'):]
    assert SITE["community"]["discordInvite"] in ways
    assert "https://github.com/626Labs-LLC" in ways and "mailto:" in ways


def test_privacy_describes_the_form_and_nothing_denies_it():
    html = _read("privacy.html")
    assert 'id="feedback-form"' in html and "/privacy.html#feedback-form" in PAGE
    for rel in [p.name for p in ROOT.glob("*.html")] + list(rpp.generated_pages()):
        assert not re.search(r"no (contact )?forms|not run any forms|embedded forms", _read(rel), re.I), rel


# ---- the form in a browser ----

ORIGIN = "https://626labs.dev"


@pytest.fixture(scope="module")
def browser():
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as pw:
        try:
            b = pw.chromium.launch()
        except sync_api.Error as err:
            pytest.skip(f"no chromium: {err}")
        yield b
        b.close()


class Form:
    """The page served from disk at its real origin, with a fake endpoint."""

    def __init__(self, browser, query="", answer=(201, {"reference": "K7QM-2XPD"}), **ctx):
        self.sent, self.answer, self.errors = [], answer, []
        self.context = browser.new_context(**ctx)
        self.page = self.context.new_page()
        self.page.on("pageerror", lambda err: self.errors.append(str(err)))
        self.context.route("**/*", self._serve)
        self.page.goto(f"{ORIGIN}/feedback/{query}")

    def _serve(self, route):
        req = route.request
        if req.url == BLOCK["endpoint"]:
            if req.method == "POST":
                self.sent.append(json.loads(req.post_data))
            if self.answer is None:
                return route.abort()
            status, body = self.answer
            return route.fulfill(status=status, body=json.dumps(body), headers={
                "access-control-allow-origin": ORIGIN, "access-control-allow-headers": "content-type",
                "content-type": "application/json"})
        path = urlsplit(req.url).path
        file = ROOT / (path.lstrip("/") + ("index.html" if path.endswith("/") else ""))
        if not req.url.startswith(ORIGIN) or not file.is_file():
            return route.abort()
        return route.fulfill(body=file.read_bytes(),
                             content_type=mimetypes.guess_type(file.name)[0] or "application/octet-stream")

    def send(self, text="The window list jumps when I resize."):
        self.page.fill("#fb-message", text)
        self.page.click("button[type=submit]")
        self.page.wait_for_function(
            "() => !document.querySelector('.feedback-sent').hidden || document.querySelector('.problem').textContent")

    def problem(self):
        return self.page.text_content(".problem")


@pytest.fixture
def open_form(browser):
    forms = []

    def make(*a, **k):
        forms.append(Form(browser, *a, **k))
        return forms[-1]
    yield make
    for f in forms:
        f.context.close()
        assert f.errors == []


def test_rororos_link_fills_the_form_and_sends_what_it_shows(open_form):
    f = open_form("?app=rororo&v=1.48.0")
    assert f.page.input_value("#fb-app") == "rororo"
    assert f.page.is_visible("#fb-version") and f.page.input_value("#fb-version") == "1.48.0"
    f.send()
    body = f.sent[0]
    assert body.pop("elapsedMs") >= 3000
    assert body == {"app": "rororo", "type": "feedback", "version": "1.48.0", "leaveEmpty": "",
                    "message": "The window list jumps when I resize."}
    assert f.page.text_content(".feedback-sent code") == "K7QM-2XPD"
    assert f.page.evaluate("document.activeElement.className") == "feedback-sent"
    assert not f.page.is_visible("form.feedback")


def test_changing_the_app_drops_the_links_version(open_form):
    f = open_form("?app=rororo&v=1.48.0")
    f.page.select_option("#fb-app", "snapsnip")
    f.send()
    assert "version" not in f.sent[0] and f.sent[0]["app"] == "snapsnip"


def test_a_bad_link_is_ignored(open_form):
    f = open_form("?app=<b>x</b>&type=constructor&v=" + "9" * 60)
    assert f.page.input_value("#fb-app") == ""
    assert f.page.input_value("#fb-version") == ""
    assert f.page.is_checked("input[value=feedback]")


def test_a_bug_asks_for_the_version_and_computer(open_form):
    f = open_form("?app=sanduhr&type=bug")
    assert f.page.text_content("label[for=fb-message]") == "What were you doing, and what happened?"
    f.page.select_option("#fb-platform", "windows-arm")
    f.send()
    assert f.sent[0]["platform"] == "windows-arm" and "version" not in f.sent[0]


def test_an_empty_form_names_the_fields_and_sends_nothing(open_form):
    f = open_form()
    f.page.click("button[type=submit]")
    assert f.problem() == "Check this first: app, message."
    assert f.page.evaluate("document.activeElement.id") == "fb-app"
    assert f.page.get_attribute("#fb-app", "aria-invalid") == "true"
    assert f.sent == []


@pytest.mark.parametrize("answer,says", [
    ((422, {"code": "credential", "message": "Take it out and send again."}), "Take it out and send again."),
    ((429, {"code": "rate_limited", "message": "Try again a bit later."}), "Try again a bit later."),
    ((400, {"code": "bad_request", "message": "Check this field: body"}), "That didn't send."),
    ((503, {"code": "unavailable", "message": "off"}), "That didn't send."),
    (None, "That didn't send."),
])
def test_a_refused_send_keeps_the_text(open_form, answer, says):
    f = open_form("?app=rororo", answer=answer)
    f.send("Please keep these words.")
    assert says in f.problem()
    assert f.page.input_value("#fb-message") == "Please keep these words."
    assert f.page.is_enabled("button[type=submit]") and f.page.is_visible(".feedback-ways a")


def test_the_form_works_by_keyboard(open_form):
    f = open_form()
    f.page.focus("#fb-app")
    f.page.keyboard.type("SnapSnip")
    f.page.keyboard.press("Tab")
    f.page.keyboard.press("ArrowRight")
    f.page.keyboard.press("Tab")
    f.page.keyboard.type("It froze when I saved.")
    for _ in range(3):
        f.page.keyboard.press("Tab")  # version, computer, Send: the trap is skipped
    assert f.page.evaluate("document.activeElement.type") == "submit"
    f.page.keyboard.press("Enter")
    f.page.wait_for_selector(".feedback-sent:not([hidden])")
    assert (f.sent[0]["app"], f.sent[0]["type"], f.sent[0]["leaveEmpty"]) == ("snapsnip", "bug", "")


def test_no_sideways_scroll_on_a_phone(open_form):
    f = open_form("?app=rororo&type=bug", viewport={"width": 390, "height": 800})
    assert f.page.evaluate("document.documentElement.scrollWidth") <= 390


def test_no_javascript_shows_no_form(open_form):
    f = open_form(java_script_enabled=False)
    assert not f.page.is_visible("form.feedback") and f.page.is_visible(".feedback-ways")
