# Testers Program Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Stand up the testers program: a central `626Labs-LLC/testers` GitHub repo as the record, a Discord #testing forum with platform roles as the front door, and a generated `/testers/` page on 626labs.dev linking both.

**Architecture:** Each app's call (pitch, how to get it, smoke checklist, wanted platforms) is written once as `calls/<id>.md` in the testers repo and posted verbatim to both its GitHub issue and its Discord forum post, so the two doors never drift. The hub page is a `pages[]` entry rendered by `render-product-pages.py` through a new `testers` block reading a top-level `testers` object in `site.json`.

**Tech Stack:** `gh` CLI + GitHub issue forms (YAML), Discord MCP (`mcp__discord__*`), Python renderer + pytest, the active theme's contract tokens.

**Spec:** `docs/superpowers/specs/2026-12-08-testers-program-design.md`

## Global Constraints

- Ask Este before each outward action: creating the public repo, each Discord change, opening the hub PR. Merge only on his explicit "merge".
- Brand spelled `626Labs`. Voice: `626labs-marketing/docs/banned.md` tiers A and B. No emoji on the site or in the repo; Discord posts may use sparing emoji.
- `content/site.json` is CRLF and hand-compacted: edit surgically, never round-trip through `json.dumps`.
- Discord invite referenced only as `@community.discordInvite`; never a second `discord.gg` literal.
- Bot token stays in `$DISCORD_TOKEN`; never printed or committed.
- Fetch `origin` before any hub branch work; branch is `feat/testers-program`.
- Lineup ids, in page order: `code-wrap` (featured), `sanduhr`, `mod-launcher`, `rtclickpng`, `snapsnip`, `rbx15-shirt-pants`, `celestia-3`, `wsyatm`, `plugin-canaries`.
- Platform slugs: `win-x64`, `win-arm64`, `mac-arm`, `mac-intel`, `linux`. Plus `canary`.
- Code-Wrap: `npx @626labs/code-wrap`, Node 20.11+, "Needs: just run it, any OS with Node 20.11+". Checklist says export with names masked (the default) and never attach an unmasked card.
- WeSeeYouAtTheMovies get-in URL: `https://wsyatm.626labs.dev`.
- No promise of reply times anywhere (page, README, Discord).

## Review Focus

1. A card with a GitHub issue but no Discord thread yet (Discord late) renders with one link and no empty `href`. Test in Task 3.
2. A `productId` naming a product that doesn't exist fails the render loudly, not a silent card with no way in. Test in Task 3.
3. Two apps marked `featured` fail the render; zero featured renders the grid only. Test in Task 3.
4. A pitch containing `&` or `<` is escaped (pitches are plain text, unlike pageSpec body copy). Test in Task 3.
5. GitHub caps pinned issues at 3 per repo, so 9 calls can't all be pinned: pin Code-Wrap, Plugin canaries and a "Start here" index issue; the README and the index list every call. Verified in Task 1.

---

### Task 1: The testers repo

**Files (new repo `626Labs-LLC/testers`, cloned to `C:\Users\estev\Projects\626labs-testers`):**
- Create: `README.md`, `RUNBOOK.md`, `calls/<id>.md` (9 files), `.github/ISSUE_TEMPLATE/smoke-report.yml`, `.github/ISSUE_TEMPLATE/config.yml`, `scripts/labels.sh`

**Interfaces:**
- Produces: `https://github.com/626Labs-LLC/testers/issues/<n>` per app id, recorded in `calls/index.json` as `{ "<id>": { "githubIssue": "<url>" } }` for Tasks 2 and 4.

- [ ] **Step 1: Draft the nine `calls/<id>.md`** from each app's README and latest release notes (repos from `site.json` `products[].repo`; Code-Wrap `estevanhernandez-stack-ed/code-wrap`; WeSeeYou from its sign-up page). Each has: one-line pitch, **How to get it** (Store / web / npm / install-from-repo for canaries), **Smoke checklist** (install, run, 2-4 things to try), **What to report**, **Most wanted platforms**, and the privacy line (no real project names, keys or account handles in text or screenshots). Plugin canaries follows the spec's canary section.
- [ ] **Step 2: Show Este all nine drafts in one message and apply his edits.** Gate: no repo is created before this.
- [ ] **Step 3: Write `smoke-report.yml`:** fields `app` (dropdown of the nine titles, "Vibe plugin (canary)" for canaries), `plugin` (input, optional), `version` (input, required), `platform` (dropdown: Windows x64, Windows ARM64, macOS Apple Silicon, macOS Intel, Linux, Other), `result` (dropdown: Works / Works with problems / Broken), `tried` and `happened` (textareas, required), `media` (textarea for attachments), `privacy` (checkbox, required). Auto labels: `report`, `source:github`. `config.yml`: `blank_issues_enabled: false`, contact link to the Discord invite.
- [ ] **Step 4: Validate the form:** `python -c "import yaml,sys;yaml.safe_load(open(sys.argv[1]))" .github/ISSUE_TEMPLATE/smoke-report.yml` exits 0.
- [ ] **Step 5: Write `scripts/labels.sh`** creating `report`, `call`, `source:discord`, `source:github`, `bug-filed`, `canary`, `app:<id>` x9, `platform:<slug>` x5 with `gh label create --force`. Write `README.md` (what testing means, the two doors, privacy rule, call list linking each issue) and `RUNBOOK.md` (the manual Discord-to-GitHub sweep: file each #testing result as an issue with the form's fields, `source:discord`, `app:`, `platform:` labels and the thread link; cross-link real bugs into the app repo and add `bug-filed`).
- [ ] **Step 6: Ask Este, then create the repo:** `gh repo create 626Labs-LLC/testers --public --description "Testers wanted: 626Labs apps"`, push, run `scripts/labels.sh`.
- [ ] **Step 7: Open the calls:** one issue per `calls/<id>.md`, titled `Testers wanted: <Title>`, labels `call` + `app:<id>` (+ `canary`), plus a `Start here` index issue. Pin `Start here`, Code-Wrap and Plugin canaries via `gh issue pin`. Write `calls/index.json`, update README links, commit, push.
- [ ] **Step 8: Verify:** `gh issue list -R 626Labs-LLC/testers --label call --json number | python -c "import json,sys;print(len(json.load(sys.stdin)))"` prints `9`; `gh label list -R 626Labs-LLC/testers | wc -l` is at least 20; opening "New issue" in a browser shows only the smoke-report form.

### Task 2: Discord #testing and roles

**Interfaces:**
- Consumes: `calls/<id>.md`, `calls/index.json` (Task 1).
- Produces: `calls/index.json` gains `"discordThread": "https://discord.com/channels/1522751947130798130/<threadId>"` per id.

Guild `1522751947130798130`, Products category `1522773038842773546`, onboarding prompt "What brings you here?" `1578815935303647545`. Each step below is one change Este approves before it runs.

- [ ] **Step 1: Permission gate:** `mcp__discord__check_permissions` for the bot: Manage Channels, Manage Roles, Manage Guild (onboarding), Send Messages in Threads, Manage Threads. Anything missing becomes a browser step for Este, listed before going on.
- [ ] **Step 2: Create roles** `win-x64`, `win-arm64`, `mac-arm`, `mac-intel`, `linux`, `canary`, all mentionable, no permissions.
- [ ] **Step 3: Create the #testing forum** in Products, topic "Pick an app, run its checklist, post what happened. Reports are also filed at github.com/626Labs-LLC/testers.", tags one per app id.
- [ ] **Step 4: Onboarding:** add option "Testing apps" (channel #testing) to prompt `1578815935303647545`; add prompt "What can you test on?" (multi-select, optional) with the five platforms plus "Plugin canary builds", each granting its role. Add #testing to default channels. Preserve every existing option and default channel exactly (read with `get_onboarding` first, diff after).
- [ ] **Step 5: Post the nine forum posts** from `calls/<id>.md` (each ending with its GitHub issue link), tagged by app. Record thread URLs in `calls/index.json`, edit each GitHub call issue to link back to its thread, commit, push.
- [ ] **Step 6: Verify:** `get_onboarding` shows the original four options plus "Testing apps" and the new prompt; `list_channels` shows #testing with 9 active threads; every `calls/index.json` entry has both URLs.

### Task 3: The `testers` block (hub, TDD)

**Files:**
- Modify: `scripts/render-product-pages.py` (new `block_testers`, registered in `BLOCKS`)
- Modify: `scripts/product-page.css` (`.testers`, `.tester-card`, `.tester-card.featured`, `.tester-links`)
- Test: `tests/test_render_product_pages.py`

**Interfaces:**
- Produces: `block_testers(b: dict, product: dict) -> str`. `b = {"type": "testers", "source": "@testers.apps"}`. Each app: `id`, `title`, `pitch`, `needs`, optional `productId`, `getUrl`, `getLabel`, `command`, `featured`, `discordThread`, `githubIssue`. `getUrl` falls back to the product's `productPage`, then `storeUrl`, then `liveUrl` when `productId` is set. Output: an optional `<div class="tester-card featured">` first, then `<div class="testers">` holding one `<div class="tester-card" id="<id>">` each.

- [ ] **Step 1: Write failing tests** with a fixture `_content` holding `products` and `testers.apps`:
  - `test_testers_renders_every_app_in_order`: ids appear in source order; each card has its `title`, `needs`, and links labelled `Discord thread` and `GitHub issue` with the given hrefs.
  - `test_testers_featured_comes_first`: the featured app renders inside `class="tester-card featured"` before `class="testers"`, and shows its `command` in `<code>`.
  - `test_testers_two_featured_raises`: `pytest.raises(ValueError, match="featured")`.
  - `test_testers_github_only_card`: no `discordThread` gives exactly one link, and `href=""` does not appear.
  - `test_testers_no_links_raises`: neither link, `pytest.raises(ValueError, match="no Discord thread or GitHub issue")`.
  - `test_testers_get_url_falls_back_to_product`: `productId` with `storeUrl` only and no `getUrl` gives the store URL in the get link.
  - `test_testers_unknown_product_raises`: `productId: "nope"`, `pytest.raises(ValueError, match="nope")`.
  - `test_testers_no_way_in_raises`: no `getUrl`, no `productId`, `pytest.raises(ValueError, match="no way in")`.
  - `test_testers_escapes_pitch`: pitch `"Fast & <small>"` renders `Fast &amp; &lt;small&gt;`.
- [ ] **Step 2: Run** `pytest tests/test_render_product_pages.py -k testers -q`. Expected: 9 failures (`unknown block type 'testers'` or attribute error).
- [ ] **Step 3: Implement `block_testers`.** Read apps through `resolve(product, b["source"])`; products from `product["_content"]["products"]`; escape every field with `e()`; external links get `target="_blank" rel="noopener"`; `data-track` values `tester-discord`, `tester-github`, `tester-get`. Add the CSS using contract tokens only (copy the token names `.card` uses); grid collapses to one column under 640px.
- [ ] **Step 4: Run** `pytest tests/test_render_product_pages.py -q`. Expected: all pass.
- [ ] **Step 5: Commit** `feat(testers): testers block for generated pages`.

### Task 4: The `/testers/` page and home link

**Files:**
- Modify: `content/site.json` (top-level `testers` object after `community`; a `pages[]` entry `testers`)
- Modify: `content/page-archetypes.json` (`"testers/index.html": "product"`)
- Modify: `themes/solstice-countdown/archetypes/home.html` (one footer or nav link to `/testers/`; re-check `content/themes.json` active first, the theme rotates 2027-01-01)
- Generated: `testers/index.html`, `index.html`, `sitemap.xml`
- Test: `tests/test_render_product_pages.py`

**Interfaces:**
- Consumes: `block_testers` (Task 3), `calls/index.json` URLs (Tasks 1-2), the nine pitches/needs from `calls/<id>.md`.

- [ ] **Step 1: Write failing tests:**
  - `test_testers_page_is_generated`: `"testers/index.html" in rpp.generated_pages()`.
  - `test_testers_page_canonical_is_its_own_url`: rendered HTML contains `<link rel="canonical" href="https://626labs.dev/testers/" />`.
  - `test_testers_page_links_discord_through_the_ref`: the page's hero CTA href equals `SITE["community"]["discordInvite"]`, and `content/site.json` has exactly one `discord.gg/` literal.
  - `test_home_links_testers`: `index.html` contains `href="/testers/"`.
- [ ] **Step 2: Run** `pytest tests/test_render_product_pages.py -k "testers_page or home_links" -q`. Expected: FAIL.
- [ ] **Step 3: Add the data surgically.** `testers`: `{"repo": "626Labs-LLC/testers", "apps": [...]}` in Global Constraints order, URLs from `calls/index.json`, `productId` on the six apps that have products, `getUrl` on `code-wrap` (`https://www.npmjs.com/package/@626labs/code-wrap`), `wsyatm`, `plugin-canaries` (the testers repo canary issue). `pages[]` entry: `id` `testers`, `title` `Testers wanted`, `productPage` `/testers/`, `pageSpec` with meta (canonical `/testers/`, og image `assets/brand/banner-1200x630.png`), hero (heading, one-paragraph pitch, `get` links: **Join the Discord** `@community.discordInvite` primary, **Report on GitHub** the repo URL), a section with the `testers` block, and a "How testing works" section using the existing `steps` block (pick an app, run its checklist, post what happened in Discord or GitHub, every report is filed in the testers repo and read). Copy shown to Este before render.
- [ ] **Step 4: Map the archetype, add the home link, render:** `python scripts/render-product-pages.py && python scripts/render-hub.py`.
- [ ] **Step 5: Run the gates:** `pytest tests/ -q`, `python scripts/render-product-pages.py --check`, `python scripts/render-hub.py --check`, `python scripts/site-doctor.py --report` (no failures), `python scripts/theme-doctor.py <active-slug> --browser` (PASS; covers 1440/768/390 horizontal scroll on the new page). Byte-check the `site.json` diff touches only the new blocks (`git diff --stat content/site.json`).
- [ ] **Step 6: Commit** `feat(testers): /testers/ page and home link`.

### Task 5: Ship

- [ ] **Step 1:** Push `feat/testers-program`; ask Este, then open the PR with the summary, the gate output, and the new public URL `https://626labs.dev/testers/` for GSC Request Indexing. Add `/testers/` to the dashboard task "GSC Request Indexing queue".
- [ ] **Step 2:** After Este says "merge" and it merges: confirm `rebuild-hub.yml` went green in the Actions tab, load `https://626labs.dev/testers/`, click one Discord and one GitHub link.
- [ ] **Step 3:** Log the ship decision to the dashboard; comment on hub issue #345 that Code-Wrap's tester call is live (the product page itself stays #345's work); add a project memory line for the testers program.
