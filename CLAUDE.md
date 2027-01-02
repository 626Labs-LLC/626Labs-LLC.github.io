# 626Labs Portfolio Hub — repo guide

The marketing site at **626labs.dev**, hosted on GitHub Pages. Plus the
status page, image pipeline, bot workflows, and side-tools that grew up
around it.

> **Persona:** This repo inherits The Architect from `~/.claude/CLAUDE.md`.
> No need to re-establish — just adds project context below.

---

## Tech Stack & Voice

- **Site shell:** Hand-written HTML + vanilla JS + inline CSS. No framework
  on the marketing surface, no build step. `index.html` is a generated
  artifact of the active theme — chrome/layout edits belong in
  `themes/<active-slug>/archetypes/home.html` (see **Theme rotation** below;
  there is no `shell.html`, and no theme in this repo has ever had one); a direct
  `index.html` edit gets silently reverted by the next render.
- **Widget app:** `apps/widget-bacon-trail/` — Vite + TypeScript. The only
  build pipeline in the repo. Output committed to `widget-bacon-trail/`
  (root) so GitHub Pages serves it directly at `/widget-bacon-trail/`.
- **Status page:** `admin-dashboard.html` + `admin/app.jsx`, Babel-in-browser
  React, no build step. Read-only, and it holds no key.
- **Brand:** Cyan `#17d4fa` + magenta `#f22f89` — always paired. Dark navy
  `#0f1f31` field. Space Grotesk display, Inter body, JetBrains Mono code
  + small UPPERCASE meta labels with +0.12em tracking.
  **EsteFont Pro** (Este's handwriting, `/fonts/`) sets Este's own words
  only: the homepage founding quote, About's pull quotes, Field Note
  sign-offs, the Sanduhr Desk heading. Upright, never below 24px, about 1.2x
  the surrounding size. Every live or queued theme must keep it on the
  first two; `tests/test_brand_hand.py` fails one that drops it.
- **Voice:** Builder-to-builder, second person, sentence case. Em-dashes
  minimal; commas, periods, colons by default. No emoji in UI copy or marketing
  surfaces. Tagline: *Imagine Something Else.* (with the period, it is part of
  the mark). **Banned words live in one place:**
  `626labs-marketing/docs/banned.md` — tiers A and B apply to everything here.
  Do not re-inline the list; it drifted four ways before it was consolidated on
  2026-08-22.

## Design system

The canonical brand spec lives at `~/.claude-personal/skills/626labs-design/`
(globally available — same skill applies across every 626Labs repo).
Use `colors_and_type.css` as the token source and `ui_kits/` as the
pattern reference. The local `Design/` folder is for repo-specific
references and one-off design artifacts.

---

## What's where

| Path | What it is |
|---|---|
| `index.html` | The live site. Hand-written shell with `SITE_JSON:<zone>:start/end` markers that get filled by render-hub.py. The About star map's CSS + JS live in the static shell; its markup + data blob are emitted by `render_about()` (config: `about.starMap` in site.json — remove the block to disable the panel). Versions in star tooltips come from a runtime fetch of `data/plugin-versions.json`, never from the render. |
| `content/site.json` | Source of truth for everything editorial — hero, products, pluginFamily, lab, play, about, support, contact, labRuns. |
| `content/stories/*.md` | Long-form case studies. Managed with `scripts/site.py story`. |
| `products[].pageSpec` in `content/site.json` | A product page as data: ordered sections and blocks, copy included. `scripts/render-product-pages.py` renders it to the path the product's `productPage` URL names, dressed by `scripts/product-page.css` plus the active theme's `archetypes/product-tokens.css`. Generated pages (`render-product-pages.py --list-outputs`) are never hand-edited. `productPage` stays a URL string: the home row and the page-pane mod read it. **Games too:** a `play.widgets[]` entry with a `pageSpec` and `productPage` renders the same way (Bacon Trail since 2026-10-17); its `widget` block mounts the game from the entry's own `script`/`stylesheet`/`initFn`/`config`, and `pageSpec.aliases` renders duplicate URLs (`/play/bacon/`) that canonicalize to `productPage`. **Pages that are not products** (the RoRoRo plugin marketplace, the two trailer watch pages, and the Sanduhr Windows page at `/sanduhr/windows/`) live in a top-level `pages` list with the same `id`/`productPage`/`repo`/`pageSpec` shape; nothing else reads it. **`/sanduhr/` is the Mac build's page** (since 2026-10-18, the cask's homepage and the one URL GitHub, Homebrew and the hub share); Windows split off to `/sanduhr/windows/` until it catches up, and a nested page like it joins `sitemap.xml` only when its canonical link is its own URL. Issue #200 is done: every product page is generated except `year-in-review.html`, a one-off report. |
| `admin/` + `admin-dashboard.html` | The status page (read-only since 2026-12-31, before that a PAT-gated editor): every workflow's recent runs, Store, GoatCounter and repo traffic, from `data/` and GitHub's keyless API (60 reads an hour per network; a load costs about 7 and is kept 10 minutes). It is public and noindexed, so never add a key, a write, or reviewer names and text. |
| `apps/widget-bacon-trail/` | The embedded Birthday Bacon Trail widget. Bundle output lives at `widget-bacon-trail/` (root) so GH Pages serves it at `/widget-bacon-trail/`. The `functions/` subdir is a separate Firebase Cloud Functions project (`logPlay` and `tmdbProxy`, deployed to `guestbuzz-cineperks`) — see its own README. **The widget holds no TMDB key** (since 2026-12-12): its two lookups go through `tmdbProxy`, which keeps the key in Secret Manager. Never add a TMDB call or a key to `src/`; `build-widget.yml` fails the build if `api_key` or `api.themoviedb.org` reaches `widget.js`. |
| `assets/` | Screenshots, OG images, favicons, brand exports. `assets/brand/` has the canonical icon + banners (built by `scripts/export-brand.py`). `assets/screenshots/<product>/` is where `scripts/site.py upload-shot` writes. |
| `Design/` | Brand reference + the design skill's UI kit. |
| `scripts/` | Site pipeline. `.py` for the renderer + image work (render-hub, build-thumbnails, export-brand, build-admin-favicon); `.mjs` for the bot data jobs (refresh-bacon-shards, track-traffic). |
| `tools/bgremove/` | Standalone CV background remover with a Claude-vision agent loop. See *Tools* below. |
| `tools/rotation-start/` | Starts the theme rotation on time from Este's PC, because GitHub runs this repo's crons hours late. See **Rotation** under **Theme rotation**. |
| `repo-meter/` | The repo meter: `meter.css` + `meter.js`, a 26-week commit grid on every showcased project (home rows, the 15 plugin pages, the generated product pages). Renderers emit an empty `<div class="repo-meter" data-repo="owner/repo">`; the script fills it from `data/repo-activity.json` at runtime. The stylesheet reads contract tokens only, so every theme dresses it. Spec: `docs/superpowers/specs/2026-10-01-repo-meter-design.md`. **On the bench** lives here too (`bench.css` + `bench.js`, since 2026-11-17): the strip that opens the home page's products zone, the public repos with the most commits in the last 14 days. Same pattern: `render-hub.py` emits an empty `<div class="bench" data-bench>` when `site.json`'s `bench.enabled` is true, and the script fills it from `data/bench.json`. Count, window, commit floor and the `exclude` list are in that `bench` block. A repo the site doesn't show yet appears on its own, marked "Not on the site yet". |
| `mcp-portfolio-server/` | Local stdio MCP server exposing portfolio content (resume, projects, Field Notes) to AI assistants. Read tools hit `site.json`/`content/stories`; write tools wrap the guarded `scripts/site.py`. See its README. |
| `.github/workflows/` | 21 files: 14 bot workflows that push to main, plus 7 that never commit here — 1 dashboard API bot, 1 link checker, 1 content-health run, 1 release review, 1 on-demand visual-diff sweep, 1 theme-rotation watchdog, and 1 IndexNow push. All push-to-main workflows have retry+rebase loops. |
| `fonts/` | Variable TTFs for the brand (Space Grotesk, Inter, Inter Italic, JetBrains Mono). SIL OFL. |
| `themes/`, `content/themes.json`, `themes.html` | The monthly theme rotation: theme source dirs, the active/queue/archive registry, and the gallery page rendered from it. See **Theme rotation** below. |

---

## How the site rebuilds

- Edit `content/site.json` → push.
- `rebuild-hub.yml` runs `scripts/render-product-pages.py` (product pages
  from `pageSpec` blocks; first, because the sitemap is drawn from the page
  tree), then `scripts/render-hub.py` → rewrites `index.html`.
- GitHub Pages redeploys.
- `python3 scripts/render-hub.py --check` is idempotent; CI uses it to detect drift.

## CI workflows

The 14 bot workflows that push to main:

| Workflow | Trigger | Notes |
|---|---|---|
| `build-widget.yml` | Push to `apps/widget-bacon-trail/src/**` | Vite-builds the widget, commits the bundle to `widget-bacon-trail/`. Refuses to build unless the `VITE_TMDB_PROXY_URL` repo variable is set and the proxy answers. Bakes that URL and `VITE_STATS_ENDPOINT` (optional — widget degrades to no play counts if unset) into the IIFE bundle, then fails if a TMDB key or direct TMDB call is in `widget.js`. |
| `build-movie-games.yml` | Push to `apps/widget-movie-games/src/**` | Vite-builds Box Office Heads Up + Tag That Line (one app, two IIFE bundles), commits them to `widget-box-office/` and `widget-tag-that-line/`. No secrets — both games are fully client-side. |
| `refresh-game-data.yml` | Weekly Tue 07:30 UTC | Regenerates the movie-game runtime datasets from `apps/widget-movie-games/data/roster.json` (the hand-verified source of truth): resolves TMDB poster paths for new roster entries, writes `widget-box-office/data/movies.json`, and rebuilds the Tag That Line pool (curated classics + TMDB popular/top-rated sweep) at `widget-tag-that-line/data/pool.json`. Reuses `VITE_TMDB_API_KEY`. Data commits only — never rebuilds bundles. Opening-weekend numbers are never fetched; TMDB doesn't carry them. |
| `refresh-bacon-shards.yml` | Daily 06:00 UTC | Pulls bacon shard data from Firestore (uses `FIREBASE_SA_JSON` secret). |
| `refresh-hub-reach.yml` | Weekly Sun 08:30 UTC | Reads the birthday shards, then asks TMDB whether the hub's own ranking rules (top 45 films by popularity*ln(1+votes), top 27 cast) can walk a route as short as each actor's stored Bacon number → `apps/widget-bacon-trail/data/hub-reach.json`. Reuses `VITE_TMDB_API_KEY`, no new secret. Budgeted (`--max-minutes`, default 330) and resumable: an actor it can't answer keeps its prior entry or stays unknown, never false. A `false` older than 28 days merges as unknown. An actor that trips the per-actor call cap with no usable prior answer is written as a `reachable: null` gave-up marker (no claim, rechecked last, oldest first). |
| `rebuild-hub.yml` | Push to `content/site.json` or `content/stories/**` | Builds Field Note social cards (`build-og-cards.py` → `assets/og/`) then re-runs render-hub.py and commits drift. Needs `Pillow`+`numpy` (in `requirements.txt`). |
| `track-traffic.yml` | Daily 06:00 UTC | Auto-discovers all public, non-fork, non-archived repos under `estevanhernandez-stack-ed` (user) and `626Labs-LLC` (org), then pulls GitHub traffic metrics for each. Uses `TRAFFIC_PAT` (user-scope, needs Administration:Read on every tracked repo) and `TRAFFIC_PAT_ORG` (optional org-scope override — without it, org repos fall back to GH_TOKEN and 403 on the Traffic API). |
| `track-downloads.yml` | Daily 06:15 UTC | Snapshots release-asset `download_count` for every repo in `data/repos.json` that ships release assets → `data/download-stats.json` (current detail) + `data/downloads.csv` (`date,repo,downloads,installers`). **`downloads` is not an audience number:** installed apps fetch manifests from their own release (ROROROblox on 2026-09-29: ~50,300 of ~50,800 counts were polling, 384 were installers). Quote `installers` (people getting the app), classified by `scripts/asset-kind.mjs`; Store installs and daily users are the other real signals. History before 2026-09-29 has no `installers` value. Public data — implicit `GITHUB_TOKEN` only. |
| `fetch-site-stats.yml` | Daily 06:30 UTC | Pulls GoatCounter visit stats for `626labs.dev` and writes `data/site-stats.json` (uses `GOATCOUNTER_TOKEN` secret). |
| `track-store-analytics.yml` | Daily 06:53 UTC | Pulls Microsoft Store analytics (usagedaily, installs, acquisitions, ratings, failurehits, and per-app `campaignsWindow`: 30-day clicks and conversions per Store-link `cid` from `appchannelconversions`, which run well below Partner Center's campaign installs, so never quote one as the other) for all six Store apps via the legacy Dev Center API → `data/store-analytics.json`. Uses the `STORE_TENANT_ID`/`STORE_CLIENT_ID`/`STORE_CLIENT_SECRET` secrets (the Store Listing Console's Entra app, Manager role). v1 auth (`resource=`, not `scope=`); requests paced because the API 429s readily; deliberately no pull_request trigger (credential exfil guard). Store data lags ~2-3 days — empty latest dates are the API, not a failure. |
| `refresh-rororo-plugins.yml` | Daily 06:45 UTC | Reads the same `plugins-catalog.json` the RoRoRo app reads (off ROROROblox's latest release), enriches each entry with live release version/date/installs → `data/rororo-plugins.json`. `rororo-plugins.html` and the plugins section of `rororo.html` render from it client-side (`assets/rororo-plugins.js`); warns on catalog-vs-release drift. |
| `refresh-repo-activity.yml` | Daily 06:40 UTC | Per-repo commit activity for the **repo meters**: every `repo` in `site.json` products, every entry in `plugin-repos.json`, and every `data-repo=` attribute in the root HTML, via `GET /repos/{r}/commits?since=<182 days>`, bots excluded → `data/repo-activity.json`. No render step: the meters (`repo-meter/meter.js`) fetch the file in the browser, so the write never dirties a `--check`. Private repos 404 into the file's `missing` list and render no meter (Celestia3 is private by design). The same run writes `data/bench.json` for the home page's **on the bench** strip: commits rank, summed unique visitors from `data/traffic.csv` only break ties, and only repos in `data/repos.json` (the public list `track-traffic.yml` writes at 06:00) can rank. Implicit `GITHUB_TOKEN` only. |
| `refresh-plugin-versions.yml` | Daily 07:00 UTC | Reads each plugin repo's latest tag (`content/plugin-repos.json` → GitHub API), writes `data/plugin-versions.json`, re-renders plugin pages so version chips can't drift. Default `GITHUB_TOKEN` reads public tags — no extra secret. |
| `rotate-theme.yml` | Monthly, 12:00 UTC on the 1st + `workflow_dispatch` (past midnight in every zone, so a countdown theme reaches zero first) | Promotes `content/themes.json`'s `queue[0]` to active, unattended. See **Theme rotation** below for the full contract — this row is just the CI-table entry. Reports the month to the 626 dashboard as a `rotation` ship (`scripts/report-ship.mjs`): shipped after the push, stalled on a failure or an empty queue. The report uses `SHIP_REPORTER_KEY` (a scoped agent key, `manage_ships` only), never fails the job, and is skipped when the secret is absent. |

**Full secrets inventory:** `FIREBASE_SA_JSON`, `TRAFFIC_PAT`, `TRAFFIC_PAT_ORG`, `GOATCOUNTER_TOKEN`, `VITE_TMDB_API_KEY` (CI-only now: read server-side by `refresh-game-data` and `refresh-hub-reach`, never baked into a bundle), `VITE_STATS_ENDPOINT`, `MCP_VERSION_TRUTH_KEY`, `STORE_TENANT_ID`, `STORE_CLIENT_ID`, `STORE_CLIENT_SECRET`, `SHIP_REPORTER_KEY` (optional: a 626 dashboard agent key with `manage_ships` only, for the rotation's ship reports). Plus the implicit `GITHUB_TOKEN` that GH Actions injects per-job.

All fourteen use a retry+rebase loop on `git push` to handle the race where two
bots try to push to main simultaneously.

Plus seven that never commit to this repo:

| Workflow | Trigger | Notes |
|---|---|---|
| `version-truth-reconcile.yml` | Daily 08:00 UTC (~3am Chicago) | Corrects drifted 626 dashboard project versions to the latest shipped (non-prerelease) GitHub release per linked repo, via the MCP REST API with the scoped `version-truth-bot` agent key (`MCP_VERSION_TRUTH_KEY`, manage_projects only). On a repo shared by several projects, each follows its own tag family by the project's `releaseTagSuffix` (Sanduhr Mac `-mac`; the one project without a suffix owns the plain `vX.Y.Z` tags); two projects that can't be told apart are never written (`scripts/version-truth-lib.mjs`). Refuses to write past 8 drifts in one run (systemic-change fuse). Dispatch with `dry_run` to preview. |
| `link-check.yml` | Push to `**/*.html` or `**/*.md`, weekly Mon 13:00 UTC | Lychee link-check. Opens an issue on broken links during scheduled runs only. Excludes `themes/archive` — frozen months aren't maintained pages. |
| `content-health.yml` | PRs touching content, weekly | Runs `site-doctor.py` over prose-vs-facts, dangling local assets and render drift. Reports; never commits. |
| `release-review.yml` | Daily 07:15 UTC + `workflow_dispatch` | Runs `scripts/release-review.py`: every product page tied to a repo carries `<meta name="release-reviewed" content="owner/repo@tag">`, the release its claims were last read against, and every published non-prerelease release since then is listed in one rolling issue (label `release-review`, fixes-only releases flagged), closed automatically once nothing is behind. **The release notes are the feature log**; there is no separate one. To clear a page: read the notes, fix what changed, move the tag in the same commit. A marker naming a tag the repo lacks fails the run (exit 2). Store-only releases never appear. The plugin pages joined on 2026-10-30, each baselined at the version its copy names (vibe-iterate and vibe-wrap at their first published release, since the version they name was never published). A marker's tag family is its suffix: a page marked `@v2.27.0-mac` sees only `-mac` releases, a page marked `@v3.4.3` only unsuffixed ones, so two pages can review one repo (Sanduhr Mac and Windows, since 2026-10-18). A name prefix is part of the family too: vibe-sec tags `vibe-sec-v0.10.1` and its CLI `vibe-sec-cli-v0.1.1`, two families, so a page marked on one never lists the other. A release in a family none of a repo's markers watch (a Windows build tagged `-windows` again, say) is listed under its own heading rather than ignored, so a page can't go stale silently. A tag in a page's family above its marker that has no GitHub release (Sanduhr v4.0.0, shipped with a changelog entry only) is listed too, pointing at the changelog, since moving the marker past it would mark it reviewed unread. Implicit `GITHUB_TOKEN` only. |
| `visual-diff.yml` | `workflow_dispatch`, or the `visual-diff` label on a PR | Runs `scripts/visual-diff.py` against a base ref. **Never on push, never inside `rotate-theme.yml`** — see *Two-tree visual diff* under **Tools**. Routes the harness's three exit codes to three different outcomes: 0 posts a summary and passes, 1 lists every finding and fails, 2 fails saying nothing was compared. Artifacts (`report.json`, base/head PNGs, console log) upload on a PASS too. |
| `theme-watchdog.yml` | 14:00 UTC on the 2nd and 3rd + `workflow_dispatch` | Catches a rotation that never STARTED (GitHub drops crons silently; it happened 2026-12-01). If `rotate-theme.yml` has no run of any kind since 00:00 UTC on the 1st, it dispatches the rotation once and opens an issue. Any existing run, success or failure, means it stands down (a failed rotation files its own issue). Two crons because it can be dropped too. A dispatch is also reported as a stalled `rotation` ship (`SHIP_REPORTER_KEY`, skipped when absent). `actions: write` + `issues: write` + `contents: read`. |
| `indexnow.yml` | Push to `main` touching `**.html`/`sitemap.xml`, `workflow_run` after Rebuild hub / Rotate theme / Refresh Plugin Versions, daily 09:30 UTC, `workflow_dispatch` (`all`, `dry_run`) | Runs `scripts/indexnow.py`: every page whose HTML changed in the commit range AND that `sitemap.xml` advertises is POSTed to `api.indexnow.org`, so Bing (several times Google's search traffic here) crawls it now. The sitemap is the whole filter: archives, admin and 404 never go. `workflow_run` is load-bearing: bot commits use `GITHUB_TOKEN`, which starts no push run. Google does not take IndexNow; new pages still get a GSC request by hand. Retries 403/429/5xx (a 403 right after a push is usually Pages not serving the key yet). Implicit `GITHUB_TOKEN` only. |

---

## Theme rotation

626labs.dev's design rotates monthly: a new theme queues, gets gated, and
takes over on the 1st — unattended. Retired themes freeze at a permanent,
dated URL instead of disappearing, so the rotation becomes its own
portfolio piece. `/themes.html` is the indexed gallery (rendered straight
from the registry, so it can never disagree with what's actually live);
`content/themes.json` is the single switch that decides what's live.

**What a theme is** — `themes/<slug>/` containing **eleven** files, all
of which `theme-doctor` requires and will name if absent. Two at the root:

| File | What it is |
|---|---|
| `tokens.css` | The base token layer `themes.html` and `index.html` link: palette, texture, motion, and any layout CSS the theme needs (grid density, card anatomy). Must define every `archetypes.REQUIRED_TOKENS` name. |
| `theme.json` | `{name, slug, thesis, month, status, contrastPairs}` — `contrastPairs` is a list of `[fg-var, bg-var]` pairs `theme-doctor` checks against WCAG AA. `status` is informational only; the gallery and rotation never read it — `content/themes.json` (the registry) is what actually decides. |

…and nine under `themes/<slug>/archetypes/`: the four archetype shells
`home.html`, `product.html`, `reading.html`, `utility.html` (each one the
page skeleton for its archetype — nav, footer, skip link, section
order/presence, and for `home.html` the twelve `SITE_JSON:<zone>:start/end`
markers `render-hub.py` fills), and the five stylesheets `product.css`,
`product-tokens.css`, `utility.css`, `reading.css`, `reading-tokens.css`.

> **There is no `shell.html`.** This section used to name one as the first
> of "exactly three files", and steps 1, 4 and the queueing note repeated
> it. No theme in the repo has ever had that file — A2/A3 accepted a legacy
> `shell.html` OR `archetypes/home.html`, and A4 removed the fallback when
> it extracted the last two archetypes. An author following the old step 1
> literally built a theme missing nine of its eleven required files and
> found out from `theme-doctor`.

Two of
those pair up: **`product.css` is the element dress** (`body`, `a:hover`,
`section.hero`, `.card`, `.btn`) that `render-plugin-pages.py` inlines into
its 15 generated pages, while **`product-tokens.css` is custom-property
definitions and nothing else** — that is a gate, not a convention. The
generated product pages (`render-product-pages.py`) link
the token half so they take the palette without inheriting a dress written
for someone else's markup. `tokens.css`, `product-tokens.css`,
`utility.css` and `reading-tokens.css` must each define every
`archetypes.REQUIRED_TOKENS` name — the TOKEN file, not `reading.css`, which
is about.html's dress. `REQUIRED_TOKEN_CSS` in `scripts/theme-doctor.py` is
the record.

**The borrowed dress — `utility.css`, `press.html` and `privacy.html`.**
Those two pages borrow **100% of their chrome** from the active theme.
Measured against the live DOM, not inferred: 49 of `utility.css`'s 50
selectors match `press.html`, 48 match `privacy.html`, and the overlap with
each page's own `<style>` is **exactly zero**. Their own styles dress their
CONTENT (the asset grid, the policy prose); nav, hero, footer, links, field
and type all arrive from the theme, with nothing page-side to fall back on.
So a theme that satisfies the token contract and skips the dress renders
both pages on the browser's blank default, in Times New Roman, with blue
underlined links — and before this gate existed, `theme-doctor` passed
exactly that theme at exit 0, unattended, on the 1st.

`theme-doctor --browser` now grades both pages by **outcome, never by
selector manifest**. A manifest would fail a theme that puts the field on
`html` instead of `body`, or on `body::before`, or on the page's own
full-bleed overlay div — all correct designs. Instead each page is rendered
twice in one load, with its theme stylesheet enabled and disabled, and every
page-owned region (`html, body, body > div`, `nav.nav`, `header.page-hero`,
`main`, `footer`) must render **differently** between the two. The DIFFERENTIAL parses no
color at all: fingerprints are compared as opaque strings, so `oklch()`,
`lab()` and `color-mix()` pass it whatever they contain. That is a statement
about the differential and NOT about the module — an earlier version of this
sentence said "nothing in `theme-doctor.py` parses a color", which was false
and expensive: the CONTRAST gate resolves `contrastPairs` to channel values
and understood hex and `rgb()` only, so a correct `oklch()` palette failed
four archetypes and aborted the rotation. `scripts/css_color.py` now resolves
the CSS Color 4 function set (verified against Chromium, 50 cases), and
`tests/test_css_color.py` pins its numbers to the browser's. Three element
assertions ride alongside, for the things a differential structurally cannot
see: body type is not the browser's own, `h1.page-title` outscales a bare UA
heading, and every `a.inline-link` is distinguishable from the prose it sits
in. What each of those does NOT constrain is in
`check_page_renders_dressed`'s docstring — read it before assuming a failure
is your theme's fault.

The custom-property reads-check is scoped the same way: a `var()` read is
graded against what **that page's own resolution group** loads, not against
every definition anywhere in the theme directory. `tokens.css` defining a
`--pb-*` name no longer satisfies a read in `archetypes/utility.css`, which
`press.html` and `privacy.html` are the only consumers of. Groups are
derived from the code that serves the pages (`render-hub.py`'s
`THEME_CSS_HREFS`, `render-plugin-pages.py`'s inlined concatenation,
`about.html`'s dress picker, and the theme's own `archetypes/home.html`), so
repointing a page's stylesheet moves its group in the same commit.

**Building one:**

1. Branch, create `themes/<slug>/` with all eleven files above — `tokens.css` and `theme.json` at the root, the nine archetype shells and stylesheets under `archetypes/`. Mirror `themes/phosphor-blueprint/` as the reference extraction; copying its directory and re-tokenizing is the intended path, and is also how a theme inherits the `--pb-*` treatment names the hand-authored pages fall back from.
2. `python scripts/theme-doctor.py <slug>` must PASS before anything else. This is the ONLY gate standing between a theme and unattended monthly rotation, so it has to fail honestly: zone markers present, chrome intact (skip-link/nav/footer/analytics), every internal link resolves, and every declared `contrastPairs` clears AA (>= 4.5). Add `--browser` (needs `playwright` installed) for horizontal-scroll (1440/768/390px), zero-console-error/pageerror, and — on `press.html` and `privacy.html`, the two pages that own no chrome of their own — the dress differential (`check_page_renders_dressed`). Without playwright installed those checks skip with a one-line note, the local convenience path. The scheduled rotation installs playwright and runs `--browser --require-browser`, which turns that same skip into a gate FAILURE — the one unattended run of this gate can't be allowed to rubber-stamp a rotation because the browser path silently didn't run.
3. Preview it against real content: `python scripts/render-hub.py --theme <slug> --out <dir>` renders that theme's shell to `<dir>/index.html`, plus copies of the hand-authored `theme-css` pages (`press.html`, `privacy.html`, `thesis.html`, `workflow.html`, `play/index.html`, `404.html`, `year-in-review.html`) with their stylesheet `<link>` repointed at `<slug>`, plus every generated product page (`render-product-pages.py`) rendered for `<slug>`. Everything lands in `<dir>` and nothing else is touched — no feed, sitemap, story pages, or `themes.html`, and nothing is written back into the repo tree. Those pages keep root-relative asset paths, so serve them from the **repo root** with `<dir>`'s copies laid over the top; opening one straight off disk resolves no CSS. **Write the preview outside the tree**: a `<dir>` inside the repo root is a directory with an `index.html` in it, and the next `render-hub.py` run lists it in `sitemap.xml`.
4. PR the eleven files, `theme-doctor` output pasted in. **`theme-doctor` is not wired into a PR-triggered CI check** — run it locally before requesting review; the only automated run today is inside `rotate-theme.yml`, gating the theme that's about to go live.
5. Merge. Merging changes NOTHING live — a theme only takes effect once its slug lands in `content/themes.json`'s `queue`.

**Queueing:** append the slug to `"queue"` in `content/themes.json` (a normal PR to `main`). Queue order is FIFO — position in the list is rotation order, not a date. `scripts/theme_registry.validate()` enforces basic sanity (no dupes, the active theme never also sitting in the queue, every queued theme's required files present).

**Rotation** (`.github/workflows/rotate-theme.yml`, cron `0 12 1 * *` UTC + `workflow_dispatch`):

**What starts it.** GitHub runs this repo's crons late (7 to 11 hours in late December 2026) or drops them. A Windows scheduled task on Dunder, `626Labs Theme Rotation Start`, dispatches the workflow at 12:00 UTC on the 1st (6 AM Central, 7 AM in summer). Install or update it with `pwsh tools/rotation-start/install.ps1`; the task runs a copy under `%LOCALAPPDATA%\626labs\rotation-start`, so re-run the installer after editing the script. It needs Este signed in to Windows (asleep or locked is fine). The cron is the backup, and the watchdog backs up both. Whichever run comes second finds this month's archive on main and ends green without changing anything.

1. Empty queue → open a "Theme queue is empty" issue, change nothing, exit. (`dry_run: true` skips even the issue — just logs it.)
2. Freeze the outgoing theme (`scripts/freeze-theme.py <month>`) — see **Archives** below.
3. `active = queue.shift()`; append the outgoing theme to `archive[]`.
4. Re-render the site (`render-hub.py`, no flags) — this also re-renders `themes.html`'s gallery against the new registry state. Then regenerate the rasters in the new theme: `export-brand.py`, `export-medium-header.py`, `export-vibe-plugins-logo.py`, `build-og-cards.py` (they read the `raster` block from the now-active theme; see **Brand exports** under **Tools**). Before the gates, so a drawing failure aborts the rotation rather than shipping half a set.
5. Gate stack, in order: `theme-doctor.py <new-active> --browser --require-browser` (the `--require-browser` half is load-bearing: without it an environment that cannot launch chromium SKIPS the browser checks and the gate rubber-stamps the rotation), `render-hub.py --check`, `render-plugin-pages.py --check`, `render-product-pages.py --check`, `pytest tests/ -q`, `site-doctor.py --check`.
6. Any gate failure → nothing committed. Every step downstream chains off the prior step's implicit success, so one failure stops the whole tail; an issue opens with the failed run's link. The site stays at its last verified state — **the site can only ever move from one verified state to another.**
7. `dry_run: true` runs every gate and stages the diff (`git add -A && git diff --stat --cached`) but commits and pushes nothing — use it to sanity-check a queued theme before the 1st actually arrives.
8. Success → one commit (`content/themes.json`, `index.html`, `feed.xml`, `sitemap.xml`, `conundrum.html`, `themes.html`, `editorial/`, `themes/archive/`, `assets/brand/`, `assets/og/`, `favicon-626.png`), pushed with the same retry+rebase loop every other bot workflow in this repo uses.

**The archive shares `/assets/*`** (see **Archives** below), so a frozen September page shows October's banner wherever it references one. Accepted and recorded, same as fonts and the widget CSS.

**Archives:** frozen at rotation time to `themes/archive/<YYYY-MM>/index.html` — a COPY of the already-rendered homepage, never re-rendered again. Two injections: `<meta name="robots" content="noindex">`, and a banner reading "the site as it looked in \<Month Year\>." It carries local copies of every linked stylesheet it needs, so a later retokenize of `tokens.css` or the base `/Design/*.css` layer can't silently repaint it — except fonts, the Bacon Trail widget CSS, and `/assets/*` images, an accepted and documented sharing boundary (see `scripts/freeze-theme.py`'s module docstring for the exact rationale on each). `freeze()` refuses to overwrite an existing archive month — write-once, never re-frozen. Archives are excluded from `sitemap.xml` and from `link-check.yml`'s lychee scan — they're history, not maintained pages.

**Rollback:** `content/themes.json` is the ONLY switch. `git revert` the rotation commit and the previous `active`/`queue`/`archive` state comes right back — no script needed. The frozen archive written during that rotation already exists on disk either way (freeze is a one-way, additive action; reverting the registry commit doesn't and shouldn't delete it).

---

## Tools

Repo-local utilities that aren't the site itself but ship from this repo:

### Image background removal — `tools/bgremove/`

For any image cut: logos, banners, ad assets, screenshots, social posts.
Two entry points:

- **`tools/bgremove/bgremove.py`** — pure CV. Six modes: color-key, contour,
  grabcut, matting, ai (rembg), auto. Batch mode via directory input.
- **`tools/bgremove/agent.py`** — Claude vision wraps the CLI. Picks the
  best mode, runs it, evaluates the result, retries up to N attempts,
  returns the best one. Needs `ANTHROPIC_API_KEY_SCRIPTS` in env (plain
  `ANTHROPIC_API_KEY` also works). **Never set `ANTHROPIC_API_KEY`
  machine-wide:** Claude Code reads that name too and can switch from the
  Max plan login to billing the key per use. The Field Note drafter reads
  the same `_SCRIPTS` name.

For most work, use the agent:

```
python3 tools/bgremove/agent.py path/to/image.png -o cut.png
```

Tracks per-attempt sidecars (`<output>.attempt1.png`, `.attempt2.png`)
and copies the best to your `-o` path. See the file's docstring for the
full mode rundown and tradeoffs.

### Brand exports — `scripts/export-brand.py` (+ the Medium and Vibe Plugins exporters)

Regenerates `assets/brand/` (transparent icon at 256/512/1024, the three
banners, the Discord splash, `icon-animated-512.gif`, the lockup and
portrait) plus the root `favicon-626.png`. `export-medium-header.py` and
`export-vibe-plugins-logo.py` draw the six Medium headers and the six Vibe
Plugins banners + square from the same primitives (they read
`icon-transparent-1024.png`, so run `export-brand.py` first).
No `--check` flag — verify visually by opening `icon-transparent-512.png`
and one banner.

**The rasters follow the theme.** Every field these draw comes from the
ACTIVE theme's `raster` block in `themes/<slug>/theme.json`, read through
`scripts/raster_theme.py`: `field`, `ink`, `dim` (any CSS color),
`texture` (`grain` | `grid` | `none`), `glow`, `colorBar`, and the optional
`bodyFace` (`sans` | `serif`, the OG-card dek's face). A theme with no
block draws Phosphor Blueprint's (`raster_theme.RASTER_DEFAULTS`, pinned
to PB's own block by a test). `theme-doctor <slug>` validates the block of
the theme it is invoked on and names the key on a malformed one; the
pytest parametrization over `content/themes.json` is what covers every
registered theme. `--theme <slug>
--out <dir>` builds a queued theme's set outside the tree for a look;
`rotate-theme.yml` regenerates all of it, plus the OG cards, in the
incoming theme on the 1st (after the render, before the gates, so a
drawing failure aborts the rotation). Field-free outputs (the transparent
icons, the lockup, the portrait) are byte-identical across themes. The
grain is seeded, so a rebuild is byte-stable on one platform.
`assets/favicon-admin.png` (`build-admin-favicon.py`) is never themed.

`export-plugin-icons.py` follows the theme too (since 2026-10-03): each
plugin's two banners and square in `assets/brand/plugins/` take the active
theme's field, texture, glow, ink and color bar, and the rotation rebuilds
them after the flip. The 1280x640 banner is each plugin page's `og:image`,
so it is what a shared plugin link shows. The glyphs and the transparent
512 icon are theme-invariant. A run on Windows re-encodes every file it
touches, so after adding one plugin, stage only that plugin's files.
`export-app-icons.py` (`assets/brand/apps/`) still draws the old navy field
and can't run in CI: it loads icons from sibling repos on Este's machine.

### Field Note social cards — `scripts/build-og-cards.py`

Generates a branded 1200x630 OG/social card per local Field Note into
`assets/og/<slug>.png` in the ACTIVE theme's raster treatment (see
**Brand exports** above: the field, texture and glows from the `raster`
block; the title in Space Grotesk, the rule under it as the cyan-to-magenta
hairline or the printer's color bar, the dek in Inter italic or Source
Serif 4 per `bodyFace`, a mono dateline, a footer). `render-hub.py` points each story page's
`og:image` and BlogPosting `image` at the card when it exists, else falls
back to `assets/brand/medium-header-1500x600.png`. **CI owns `assets/og/`**
— `rebuild-hub.yml` (ubuntu) builds the cards before rendering on any push
to `content/stories/**`, so a new or retitled story gets its card without a
manual step. Run `python scripts/build-og-cards.py` only for a local
preview, and **don't commit cards regenerated on a non-Linux box** — a
pinned Pillow is byte-stable run-to-run on one OS but its bundled FreeType
rasterizes a few bytes differently across platforms, so a local Windows
`--check` will show a harmless diff against the ubuntu-committed cards. Let
rebuild-hub regenerate them. (`--check` byte-compares and exits nonzero on
any missing/stale card, like `render-hub.py --check`.)

### Product page renderer — `scripts/render-product-pages.py`

Renders every product that carries a `pageSpec` block in `content/site.json`
(issue #200). `--check` for drift, `--list-outputs` for the workflows'
commit lists, `--theme <slug> --out <dir>` for a preview. Sections are
`hero` and `section`; a `section` holds ordered `blocks`, one partial each
(the `BLOCKS` table in the script). Labels and headings are escaped, body
copy is raw HTML. Every generated page gets the theme token link,
GoatCounter, the footer signature, its `releaseReviewed` markers, and the
repo meter whenever the product has a `repo`, with no per-page wiring:
theme-doctor's browser list and resolution groups, render-hub's preview and
the pinned tests all ask the renderer for its page list. A block with
nothing to show (no screenshots yet) renders nothing, and a section left
empty is dropped whole. A block that needs runtime behavior (language
pills, the phone nudge, the RoRoRo plugin data, the Mod Launcher game feed)
names its script in `BLOCK_SCRIPTS`; each lives in `assets/` beside
`reach-map.js`, reads only data- attributes and ids, and only ever upgrades
the static page. **Repo meters a script builds later go in a `<template>`
in the page, never in the script:** `refresh-repo-activity.mjs` finds the
repos it tracks by scanning root HTML for `data-repo=`. Watch pages carry
`meta.ogType`, `meta.video` (og:video) and `jsonLd` (the VideoObject).
**`roadmap.html` holds no roadmap copy of its own:** its `roadmaps` block
collects the section with `"id": "next"` from every product's `pageSpec`, so
an item is added, moved or dropped on the product's page only, and a product
joins by gaining that section. Public roadmap copy carries no dates.
**`/testers/` reads the top-level `testers.apps` list** through its
`testers` block. Each app's Discord thread and GitHub issue come from
`calls/index.json` in the `626Labs-LLC/testers` repo; a card with no way in
or no report link fails the render. Promise no reply times there.
**`/feedback/` is the site's one form** (`feedback` block +
`assets/feedback.js`). It posts to the dashboard's `api` function
(`Project-626Labs`, `functions/src/domains/siteFeedback/`), which owns the
checks, the limits and the on/off switch at `dash.626labs.dev/site-feedback`.
Its link, `/feedback/?app=<id>&type=<feedback|bug|feature>&v=<version>`, is
inside shipped apps, so never change its shape or rename a product id without
keeping the old one working. Products, plugins and games join the app list by
being in site.json; a `pages` entry names its app in `feedbackApp` (`false`
drops its "Give feedback" footer link). If what the form sends or how long we
keep it changes, change `privacy.html#feedback-form` in the same PR.
The page still needs its line in
`content/page-archetypes.json` (`product`); five readers parse that file
directly. Run it BEFORE `render-hub.py`: the sitemap is drawn from the page
tree.

### Site renderer — `scripts/render-hub.py`

Rebuilds `index.html` from `content/site.json`. `--check` for drift detection.
Counts/lists in prose can use `{{fact:KEY}}` tokens — they resolve at render
time from `scripts/site_facts.py` (e.g. `{{fact:claude_plugins}}`,
`{{fact:live_plugin_names}}`, `{{fact:cmd_vibe-cartographer_word}}`). An unknown
token fails the render loudly, so a typo never ships.
Hero copy (headline, subhead, meta values, chips) can also use `{{live:KEY}}`,
for a number that moves daily: it renders `hero.live[KEY].fallback` inside a
`<span data-live>` that `assets/live-stats.js` refreshes in the browser from
the bot-written data file (`store-dau`: a 7-day floor of Store daily users,
read from `data/store-analytics.json`). Never derive a daily number at render
time; the morning bot write would dirty `--check` every day. Re-read the
fallback now and then; it is what shows if the fetch fails.

### Agent management CLI — `scripts/site.py`

The way content gets changed. `facts`/`get`/`doctor`/`render`/`ops`
to inspect; `set-status` to mutate with validate-before-commit guardrails (the
edit auto-reverts if it would fail the doctor). See `AGENTS.md`.

Field Notes: `story new <slug>` scaffolds a draft; `story publish <slug>` flips
it live AND maps its page (`editorial/<slug>/index.html` → `reading`) in
`content/page-archetypes.json`, as a text edit that keeps the file's CRLF.
Publish that way, never by hand-flipping `draft:`: an unmapped page fails
`archetypes.validate()`, and `rebuild-hub.yml` re-runs on the map.

Analytics: every public page carries the GoatCounter snippet, and every
archetype's chrome profile in `theme-doctor.py` (`ARCHETYPE_CHROME`) requires
it. A new hand-authored page copies the snippet from a sibling;
`tests/test_analytics.py` fails on any public page without it.

### Content health — `scripts/site-doctor.py`

The checkup + CI gate. `--report` for an on-demand health printout (derived
facts, supplement reminders, drift); `--check` exits nonzero on any failure (CI
uses this). Validates prose-vs-facts (a curated registry), dangling local-asset
references, and render drift. Facts derive via `scripts/site_facts.py`; truths
that can't be derived locally (Microsoft Store releases, a plugin's command
count) live in `content/facts-supplement.json` — re-confirm those periodically.
The `content-health.yml` workflow runs the doctor on PRs and weekly.

### Asset roundup — `scripts/refresh-roundup.py`

Re-harvests `assets/roundup/` (raw icons, logos, screenshots from the sibling
repos) and writes `assets/roundup/index.json`, the manifest consumers read
instead of hand-typing paths. Default is a dry run (new / changed / gone per
product); `--apply` copies, `--prune` deletes. Both read `C:\Users\estev\Projects`,
so they are **this box only** and refuse in CI; `--index-only` is the CI-safe
half. Sources per product are the script's `PRODUCTS` mapping, never Marcus\ or
the work-adjacent repos. site-doctor fails on a stale index or a non-image in
the tree. See `assets/roundup/README.md`.

### Two-tree visual diff — `scripts/visual-diff.py`

Answers one question: **did this branch move anything a visitor can see?**
Serves a base git ref and the working tree on two local ports, renders both
in the same Chromium, and compares three channels — full-frame pixels,
computed styles (80 properties per element plus `::before`/`::after`), and
hover states. No golden images, no threshold, no masking: a single differing
pixel is a finding. Golden PNGs were rejected for the reason
`build-og-cards.py` already documents — FreeType rasterizes differently
across platforms, so references committed from the ubuntu runner would diff
against every Windows run forever.

```
python scripts/visual-diff.py origin/main
python scripts/visual-diff.py origin/main --pages press.html privacy.html
python scripts/visual-diff.py origin/main --widths 1440,390 --channels pixel,computed
python scripts/visual-diff.py origin/main --self-check   # base vs base
```

- **The base ref is positional and must come FIRST.** `--pages` is
  `nargs="+"`, so a trailing ref gets swallowed into the page list.
- **Exit codes: 0** nothing moved, **1** at least one channel reported a
  difference, **2** the run could not be made (bad ref, no playwright, a
  browser that would not launch, a bug in the harness). Never conflate 1 and
  2 — 2 means nothing was compared, which is not a pass.
- **Run `--self-check` before believing a non-zero result.** It points both
  servers at the base tree; anything it reports is capture noise, not a
  regression. It is how five harness defects were found before this shipped.
- The page list derives from `content/page-archetypes.json`, so a new page
  joins the sweep the commit it is mapped to an archetype. 39 today.
- **A full sweep is 17.5 minutes** (39 pages × 3 widths × 3 channels).
  `--widths 1440,390` is the cheaper shape; `--channels pixel,computed`
  cheaper still. That cost is why it is on-demand only.
- **Read the module docstring's non-coverage list before trusting a green
  run.** `:focus`, `:active`, print styles, later animation keyframes, the
  4th element of a hover signature, and anything semantic are all unsampled.
  A test pins that list so it cannot quietly erode.

CI wiring is `.github/workflows/visual-diff.yml` — `workflow_dispatch` or
the `visual-diff` PR label. It is deliberately **not** on push (the runtime)
and deliberately **not** in `rotate-theme.yml` (on the 1st every pixel is
supposed to move, so a pixel gate there is meaningless). Both prohibitions
are pinned by a test against the module docstring.

### Admin favicon — `scripts/build-admin-favicon.py`

Regenerates `assets/favicon-admin.png` — the gradient-square browser-tab
icon for the status page so it reads distinctly from the main site
favicon. Re-run if the brand cyan/magenta tokens change.

### Local widget dev — `apps/widget-bacon-trail/`

For local iteration on the Bacon Trail widget: `cd apps/widget-bacon-trail
&& npm run dev` runs Vite's dev server. Push to `main` (any change under
`src/`) lets `build-widget.yml` rebuild and commit the bundle. Don't
hand-edit the bundle output at `widget-bacon-trail/`.

---

## Common tasks

| You want to… | Path |
|---|---|
| Edit a site section (hero, products, etc.) | Edit `content/site.json` by hand (surgically, see Gotchas), then `python3 scripts/render-hub.py` |
| Edit a story | Edit `content/stories/<slug>.md`; `scripts/site.py story` creates and publishes |
| Add a new product screenshot | `python3 scripts/site.py upload-shot` |
| Cut a background from an image | `python3 tools/bgremove/agent.py <img>` |
| Update the brand palette / typography | Edit `Design/colors_and_type.css` (and the `626labs-design` skill if global), then `python3 scripts/export-brand.py` |
| Regenerate a brand banner / icon | `python3 scripts/export-brand.py` |
| Check why the site looks stale | `python3 scripts/render-hub.py --check` |
| Edit a generated product page | Its product's `pageSpec` in `content/site.json`, then `python3 scripts/render-product-pages.py` |
| See bot run status | `/admin-dashboard.html`, or `python3 scripts/site.py ops` |
| Preview a theme without touching the live site | `python3 scripts/render-hub.py --theme <slug> --out <dir>` |
| Gate a theme before opening its PR | `python3 scripts/theme-doctor.py <slug> --browser` |
| Check whether a branch moved any pixels | `python3 scripts/visual-diff.py origin/main` (base ref FIRST), or put the `visual-diff` label on the PR |
| Queue a theme for the next rotation | Append its slug to `"queue"` in `content/themes.json` |
| Roll back a bad rotation | `git revert` the `chore(themes): rotate to ...` commit |
| Update a product page after a release | Open the `release-review` issue, read each listed release's notes, fix the page's claims, and move its `release-reviewed` marker to the newest tag in the same commit. **On a generated page** (`render-product-pages.py --list-outputs`: every product page now, rororo and mod-launcher-games included) both live in `content/site.json` (the entry's `pageSpec`, marker under `releaseReviewed`); an HTML edit is overwritten on the next render, and the issue says so per page. **On a plugin page** (the 18 `vibe-*/` pages and the thesis pair, since 2026-10-30) the marker is the entry's `releaseReviewed` in `content/plugin-pages.json`, beside the `heroMeta` version the copy names; re-render with `render-plugin-pages.py`. A new product page tied to a repo gets a marker when it ships. |
| Ship a new top-level page | Merge (the sitemap updates itself) → then GSC: URL Inspection → Request Indexing for the new URL at search.google.com/search-console. Agents: list the new public URL(s) in every ship report — this step is part of the workflow, not optional polish. Google usually re-reads the sitemap on its own, but not always: on 2026-10-17 GSC's Sitemaps page showed it last read 2026-07-12 (34 of 51 URLs known). If "Last read" there is weeks old, resubmit it. The property is `sc-domain:626labs.dev`, which includes the celestia. and dash. subdomains, so its indexing totals are not hub-only. |
| Rename, retire or move a public page | Leave a redirect stub at the old path (instant meta refresh + canonical to the new URL; Pages has no 301s) and list it in `REDIRECT_STUBS` in `scripts/archetypes.py`, which keeps it out of the page mapping and `tests/test_redirect_stubs.py` pins its target. An old story slug needs one by hand: `render-hub.py` deletes only pages it wrote. Without a stub Google reports the old URL as "Not found (404)" (it did on 2026-12-13 for two Field Note slugs). |

---

## Conventions

- **Commits:** Conventional commits — `feat`, `fix`, `chore`, `ci`, `docs`,
  `refactor`. Inferred from the recent log; no hard policy.
- **No build artifacts in repo, except the widget bundles:**
  `widget-bacon-trail/`, `widget-box-office/` and `widget-tag-that-line/`
  (Vite bundle outputs) ARE checked in — GitHub Pages serves them directly,
  so the build artifacts have to be in the tree.
- **Image filenames:** `scripts/site.py upload-shot` generates them
  automatically (`<timestamp>-<slug>.<ext>` under
  `assets/screenshots/<product-id>/`). Don't bypass it.
- **Brand assets in `assets/brand/`** are read-only outputs of
  `scripts/export-brand.py`. Don't hand-edit; re-run the script.

---

## Decisions log

Significant decisions log to the **626Labs Dashboard** via MCP
(`mcp__626Labs__manage_decisions` — action `log`). Search past decisions
for this repo with action `search`, filtering by project ID. Tag every new
entry with the bound project ID.

Project binding happens automatically on session start via
`mcp__626Labs__manage_projects findByRepo` against `git config --get
remote.origin.url`. The Architect handles this without ceremony.

---

## What NOT to do

- Don't hand-edit `index.html` — it's a generated artifact of the active
  theme's `archetypes/home.html`. Content edits (SITE_JSON zones) go in
  `content/site.json`; chrome/layout edits go in
  `themes/<active-slug>/archetypes/home.html`. (There is no `shell.html`; see
  the note under **Theme rotation**.) Either way, render-hub.py rewrites
  `index.html` and silently reverts a direct edit.
- Don't put secrets in the system prompt or any committed file. Tools use
  `os.environ` (`ANTHROPIC_API_KEY_SCRIPTS` for the bgremove agent and the
  Field Note drafter, repo PATs for
  bot workflows via `secrets.*`).
- Don't `git push --force` to main — bot workflows assume linear history.
- Don't write a new file under `assets/brand/` — that directory is
  generated. Write to a different folder under `assets/`.
- Don't edit the widget bundle at `widget-bacon-trail/` directly — edit
  `apps/widget-bacon-trail/src/`, push, and let `build-widget.yml` rebuild.

## Gotchas

Each of these cost real measurement time to find, and would again.

- **Anything a bot writes under the repo-root `widget-bacon-trail/` gets deleted.** `build-widget.yml` builds with Vite `emptyOutDir`, so the next widget rebuild wipes the directory unless `apps/widget-bacon-trail/scripts/copy-shards.mjs` restores it. Commit 92963c7f lost `stats.json` that way. Bot-written data lives under `apps/widget-bacon-trail/data/`.
- **Edit `content/site.json` surgically, never through `json.dumps`.** The
  file is CRLF and carries hand-compacted regions (etsy-mcp's tags, one
  object per line) that no `json.dumps` setting reproduces. A round-trip
  rewrites 1,172 lines and buries the real change; the PR #134 products
  reorder, done right, came out at 63 insertions and 62 deletions. Move text
  blocks verbatim, and gate any single block you re-serialize on a byte-exact
  round-trip first. `site.py set-status` already edits this way; copy it.
- **Adventure (2027-02) is the first LIGHT theme, and the pages were written for
  dark ones.** A hardcoded near-black panel renders dark ink on dark, and
  `theme-doctor` does not see it. The hand-written pages now read
  `--page-scrim` (bars and panels), `--page-ghost-line` and `--page-logo-plate`,
  each falling back to its old dark value, so a dark theme defines none of them
  and a light theme must define all three. Before queueing a light theme, set it
  active in a throwaway worktree, render, and look at every page type.
- **Zone-marker order is not vertical order.** A theme decides where each
  `SITE_JSON` zone sits in its layout, and can nest one inside another. The
  Slate Broadsheet nests the whole stories zone inside the hero's `.rail`,
  which reads as a front page at desktop and stacks into a ~1,750px block
  ahead of the portfolio on phones: at 390px the products started at y=3015
  under slate against y=1737 under Phosphor Blueprint. Measure vertical
  position in a browser at 390px, per theme, before assuming marker order is
  layout order. (The fix there was capping the rail to a two-note teaser
  under 960px; moving the marker pulled the products into the hero.)
- **Only four hero chips ever render.** `render_chips` slices to `[:4]`, so a
  fifth chip in `site.json`'s `hero` block has never shown, and nothing warns.
- **`site.json` and `data/plugin-versions.json` have a reader outside this
  repo.** The page-pane Claude Code mod (in Este's `~/.claude-personal/mods/`)
  reads both from raw GitHub `main`: `products[]`'s `id`, `title`, `tagline`,
  `description`, `status`, `tags[].label`, `meta`, the link from
  `productPage` then `liveUrl` then `storeUrl`, `banner` (else
  `assets/brand/plugins/<id>-banner-1280x640.png`), and the versions file as
  `{ id: "vX.Y.Z" }`. Renaming any of those breaks it with no signal here.
- **Never commit a full local run of `refresh-repo-activity.mjs`.** Run with
  your own token (`gh auth token`) it can read private repos the CI token
  404s, and writes their commit counts into `data/repo-activity.json`: on
  2026-11-17 a local run put Celestia3's there and in the bench strip. To
  refresh the strip locally use `--bench-only`, which rebuilds
  `data/bench.json` from the committed activity file and can only rank repos
  in the public list. Let the bot own `data/repo-activity.json`.
- **`f2b11532864883b31d1ae118fce0f6d6.txt` at the repo root is not a stray either.** It is the IndexNow key file: the endpoint fetches `https://626labs.dev/<key>.txt` and compares its body to the key in `scripts/indexnow.py`. Rename, move or edit it and every submission 403s. The key is public by design, not a secret. `tests/test_indexnow.py` pins the pair.
- **`BingSiteAuth.xml` at the repo root is not a stray.** It is the Bing
  Webmaster Tools verification for `https://626labs.dev/` (added 2026-11-17).
  Delete or move it and Bing unverifies the site, and Bing's index sends
  several times the search traffic Google does.
- **`data/site-stats.json` and `data/downloads.csv` have a reader outside
  this repo too.** The 626 dashboard's bulletin (Project-626Labs,
  `functions/src/domains/bulletin/reachSection.ts`, since 2026-10-16)
  fetches both from raw GitHub `main` for its Reach section: from the JSON,
  `total.stats[].day/.daily` and `hits.hits[].path` with each page's
  `stats[].day/.daily`; from the CSV, the `date,repo,downloads,installers`
  header order, reading `installers` only and never `downloads`. A read
  failure degrades the section with a `console.warn` over there and nothing
  here, so renaming a file, a key, or a CSV column empties the dashboard's
  daily and weekly Reach with no signal in this repo.

<!-- gitnexus:start -->

## GitNexus index

Indexed as **626labs-hub** — 2424 symbols, 5028 relationships, 138 execution flows. Resources are under `gitnexus://repo/626labs-hub/`.
How to use the tools is in the global `gitnexus` skill. If a tool reports the
index stale, run `npx gitnexus analyze`.

<!-- gitnexus:end -->
