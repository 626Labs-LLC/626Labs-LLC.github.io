# Testers program — design

Date: 2026-12-08. Status: draft for Este's approval. Hub issue #345 (Code-Wrap) is the first customer.

## Intent

Every 626Labs app short of RoRoRo's install numbers needs real usage, and right now "we need testers" has nowhere to live except scattered READMEs and a one-off Discord ask. Este wants one public place that explains each app in plain terms, says what kind of tester it needs, and gives a person a clear next step. Code-Wrap (v0.1.0 on npm since 2026-12-08) is the immediate push: its issue says testers come before its product page.

The longer arc is a cross-developer smoke-test platform ("who wants to smoke": accounts, results, screenshots, XP, later AI-assisted automated smoke tests). That is **not** this project. This project is the hand-run version of it, and doubles as the demand test: if threads and reports fill up, the platform has evidence behind it.

## Goals

- A `/testers/` page on 626labs.dev listing every app that wants testers, Code-Wrap featured first.
- Two equal doors for a tester: **Discord** (the friendly default) and **GitHub** (for people who don't use Discord).
- **One source of truth for reports: the central `626Labs-LLC/testers` GitHub repo.** Every report, whichever door it came through, ends up there in the same shape.
- Platform-findable testers: Este can ping "everyone with an ARM64 machine" without hunting.

## Non-goals

- Accounts, XP, leaderboards, automated smoke tests, AI automation. Future platform.
- A backend on the hub. The hub stays static GitHub Pages.
- Building the Discord-to-GitHub mirror bot in phase 1 (see Phasing).
- Moving bug triage out of each app's own repo.

## Anti-goals (failure even if it technically works)

- A page that promises fast human or AI replies. Same rule as the Discord doors-open work: no answer-time promise.
- Two diverging record sets: Discord threads holding results that never reach GitHub.
- A tester report or screenshot leaking private data (real project names on a Code-Wrap card, account names in RoRoRo shots). The form and checklist must say so.
- A dead card: an app listed as wanting testers with no working thread or issue behind it.

## Constraints

- Hub is static; `content/site.json` is CRLF and hand-compacted, edited surgically only (see repo CLAUDE.md gotcha).
- The Discord invite lives once, at `community.discordInvite`; reference it, never paste it.
- Voice: `626labs-marketing/docs/banned.md` tiers A and B; no emoji on the site; brand spelled `626Labs`.
- Discord server changes are public and need Este's go before each change.
- GitHub cannot transfer issues between `estevanhernandez-stack-ed` (personal) and `626Labs-LLC` (org), so bugs get cross-linked, not moved.
- Every new public page: GoatCounter snippet, archetype mapping in `content/page-archetypes.json`, sitemap via render, GSC Request Indexing listed in the ship report.

## Approaches considered

For the GitHub side (the source of truth):

- **A. One central testers repo (chosen by Este).** `626Labs-LLC/testers`, public. One pinned "testers wanted" issue per app, a smoke-report issue form, labels per app and platform. Reaches apps whose code repos are private (Celestia, WeSeeYouAtTheMovies), one label search across everything, seed data for the future platform. Cost: real bugs cross-linked by hand to the app repo.
- **B. Each app's own repo.** Bugs sit by the code, but private repos shut testers out, there's no cross-app view, and 6+ template sets drift.
- **C. GitHub Discussions in one repo.** Closest to a Discord forum, but looser fields, weaker labels, GraphQL-only API. Dropped.

For the front door, Este chose Discord first, with GitHub as an equal second path.

## The design

### 1. The `testers` repo (`626Labs-LLC/testers`)

- **README:** what testing here means, the two doors, privacy rule (no real names, keys, account handles in reports or shots), and the app list linking to each app's pinned issue.
- **Pinned issue per app**, titled `Testers wanted: <App>`: what it is, how to get it, the smoke checklist (install, run, the 2-4 things to try, what to report), which platforms are most wanted. Labelled `app:<id>` + `call`.
- **Issue form `smoke-report.yml`:** app (dropdown), version, platform (dropdown: Windows x64, Windows ARM64, macOS Apple Silicon, macOS Intel, Linux, Other), result (Works / Works with problems / Broken), what you tried, what happened, screenshots/video (attachments), and a required privacy checkbox. Auto-labels `report` + `app:<id>`; platform labels applied by the sweep or a tiny labeler workflow (builder's call).
- **Labels:** `app:<id>` per app, `platform:<slug>` per platform, `report`, `call`, `source:discord`, `source:github`, `bug-filed` (cross-linked into the app repo).
- A Discord-sourced report is filed with `source:discord` and the thread link in its body, so the record says where it came from.

### 2. Discord (each change confirmed with Este before it's made)

- New **#testing forum** in the Products category, one post per app mirroring the pinned GitHub issue (same checklist). Forum tags per app.
- Onboarding: add **"Testing apps"** to the existing "What brings you here?" prompt (adds #testing), and a new prompt **"What can you test on?"** with the five platforms, each granting a mentionable role (`win-x64`, `win-arm64`, `mac-arm`, `mac-intel`, `linux`).
- The bot's missing thread permissions (noted in the support-bot spec) are needed for phase 2, not phase 1.

### 3. The `/testers/` page

- A new entry in `site.json`'s top-level `pages` list (id `testers`, `productPage` `/testers/`), rendered by `render-product-pages.py`, mapped `product` in `page-archetypes.json`.
- Hero: "Testers wanted" style heading, one-paragraph pitch, primary button **Join the Discord** (`@community.discordInvite`), secondary **Report on GitHub** (the testers repo).
- A **featured card** for Code-Wrap with its one-line run command (`npx @626labs/code-wrap`).
- A **card grid**, one per app: name, one-line pitch, "Needs:" line (e.g. "just run it", "Mac", "Windows on ARM"), and two links: **Discord thread** and **GitHub issue**. Link to the app's product page where it has one.
- A short "How testing works" strip: pick an app, run the checklist, post results (Discord or GitHub), what happens with your report.
- Data: a new top-level `testers` block in `site.json` holding the repo slug and an ordered `apps` list (`id`, optional `productId`, `title`, `pitch`, `needs`, `getUrl`, `featured`, `discordThread`, `githubIssue`). `getUrl` is the public way in (Store listing, live web app, npm/repo); when `productId` is set it falls back to that product's `storeUrl` / `liveUrl`. Every card needs a way in, so an app with no public `getUrl` fails the render too. Private code repos don't matter: testers install from the Store or the web, never from source. A new `testers` block type in `BLOCKS` renders it. An app with no `discordThread` and no `githubIssue` fails the render (no dead cards).
- Discoverability: a link from the home page (a hero chip is out, only four render; a nav or footer link, builder's call within the active theme) and from each listed app's product page (optional, phase 1.5).

### 4. Phasing

- **Phase 1 (this project):** testers repo, Discord forum + roles, `/testers/` page with Code-Wrap featured plus the starter lineup. Discord-to-GitHub copying is a **manual sweep** (Este or an agent files Discord reports as `source:discord` issues), with a short runbook in the testers repo.
- **Phase 2 (separate, later):** the Firebase poller from `docs/superpowers/specs/2026-12-05-discord-support-bot-design.md` gains a second job: read #testing, file or comment on the matching testers-repo issue, idempotent per message.

## Starter lineup (proposed, Este to confirm)

Code-Wrap (featured), Sanduhr (Mac + Windows on ARM), 626 Mod Launcher, Right Click PNG, SnapSnip, RBX15 Shirt & Pants, Celestia 3, WeSeeYouAtTheMovies (testers sign up at wsyatm.626labs.dev), and **Plugin canaries** for the Vibe family (below). RoRoRo excluded (past 10k installs). etsy-mcp excluded (private testing with its own shop only).

## Settled during review

- **How testers get the apps (answered):** Sanduhr, Mod Launcher, Right Click PNG, SnapSnip and RBX15 have public Microsoft Store listings in `site.json`; Celestia 3 is live at celestia.626labs.dev; Code-Wrap is on npm (`@626labs/code-wrap` 0.1.0, Node >= 20.11, verified 2026-12-08).
- **Repo rights (answered):** Este's account is an admin of `626Labs-LLC`, so the agent creates and configures the testers repo, labels and pinned issues through `gh` (pinning via GraphQL). Creating the public repo is still confirmed with Este first.
- **Discord execution (answered):** the agent makes Discord changes through the Discord MCP, asking Este before each one. The plan starts with a permission gate (Manage Channels, Manage Roles, onboarding edit rights) and hands any step the bot can't do to Este as a browser step.
- **Order (my call):** repo first, Discord second, page last, so cards launch with real issue and thread URLs. The render accepts a card with either link (at least one), so a Discord delay never blocks the page.
- **Code-Wrap card (my call):** "Needs: just run it, any OS with Node 20.11+". The checklist says to export with project names masked (the default) and never attach an unmasked card.

## Plugin canaries (Este, 2026-12-08)

The Vibe plugin card isn't a per-plugin checklist. Plugin testers are the **canary channel**: when a plugin update first lands in its own solo repo, before the vibe-plugins marketplace front door carries it, canaries install it from that repo and smoke it. Concretely:

- Discord: a `canary` role (opt-in via the "What brings you here?" onboarding prompt or the testing prompt) and one #testing post, "Plugin canaries", where each canary call is posted with the plugin, version and its install-from-repo line.
- GitHub: one pinned `Testers wanted: Plugin canaries` issue explaining the channel, a `canary` label, and the smoke-report form's app dropdown carrying a "Vibe plugin (canary)" option plus a plugin-name field.
- Page: one card, "Plugin canaries", whose "Needs:" line is "Claude Code, and a willingness to run builds before everyone else".
- Phase 1 canary calls are posted by hand when a plugin ships to its repo. Wiring the call into each plugin's release flow (the `cut-release` skill or a workflow) is a later step, out of scope here.

## Left to the builder

- Exact card markup and CSS, inside the active theme's contract tokens.
- Platform labelling mechanism in the testers repo (form-driven labeler workflow vs sweep-applied).
- Where the home page links to `/testers/` within the active theme.
- Smoke checklist wording per app, drawn from each app's README and latest release notes, then shown to Este.
