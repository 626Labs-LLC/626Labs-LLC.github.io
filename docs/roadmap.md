# 626labs.dev roadmap

Drafted 2026-12-11 on `main` at `dfdf4a4`. A forward plan, not a record: the git log and the
dashboard decisions say what shipped, `CLAUDE.md` says how the site works. This file says what
comes next and in what order. **Este ratified the Now list on 2026-12-11 as written: all five,
in this order.** Each is a dashboard task named "Roadmap Now N".

Sizes: **S** is a day or less, **M** is a few sessions, **L** is its own project.

## The verdict

The site is not a portfolio that happens to sell RoRoRo. It is RoRoRo's front door with a
portfolio behind it. In the 30 days to 12-10, `rororo.html` took 1,520 of 2,405 visits (63%), the
home page 52. Bing and its partners sent about 1,700 visits against Google's 426. Partner Center
credits the RoRoRo page's Store button (`cid=site-product`) with 451 installs in a month, about
12% of RoRoRo's Store installs.

The hub's other cost is upkeep, not features. Ten privacy handoffs in five weeks (#304 to #359),
each applied by hand, two of them corrupting the file's line endings on the way. Release review
ran 24 and then 6 releases behind. Every product that ships on the Store makes work here, and the
loop that catches it is a person reading an issue.

So Now is two things: keep the promises the site already makes true without a person in the loop,
and give the one page that gets the traffic a path into the rest of the lab. No new surface is in
Now.

## Now

### 1. The privacy page cannot fall behind a Store release silently (S)

**Shipped 2026-12-11 in #362.**

- Apply #359 (RoRoRo 1.44.0.0, the client-log read) when 1.44 publishes, in the same pass as the
  first RoRoRo "What's next" card moving to "What it does" (Roadmap Now 1 ships in 1.44).
- Pin every `privacy-<app>` anchor with a test (`privacy-rororo`, `-rbx15`, `-rtclickpng`,
  `-sanduhr`, `-snapsnip`, `-mod-launcher`, `-code-wrap`). The Store listing console now points
  RBX15's and Right Click to PNG's listings at those anchors, so renaming one breaks a Store
  listing with no signal here.

Why now: the Store reviewer reads the hosted page. A paragraph that lands after the submission is
a policy that does not describe the app it ships with.

### 2. Release review sees what shipped on the Store (S)

**Shipped 2026-12-11.** RTClickPng `v0.1.3` is cut and the page is reviewed against it. The
Sanduhr skip turned out to be the shared-repo guard, not the branch check: both projects link
`main`. The bot now follows each project's `releaseTagSuffix` (`scripts/version-truth-lib.mjs`).

- Cut Right Click to PNG's GitHub `v0.1.3` release (live on the Store since 12-10 21:14 UTC, no
  GitHub release), then move its page marker. Closes the `[pollinator]` App extensions task.
- Teach `scripts/reconcile-dashboard-versions.mjs` to read the dashboard project's tag suffix for
  branch-linked projects instead of skipping them. Both Sanduhr projects are skipped today and the
  dashboard shows Mac 0.1.0 and Windows 3.6.0 while v2.49.0-mac and v5.0.0 are live.

Why now: release review and the version-truth bot only see GitHub releases. A Store-only ship is
invisible to both, which is how a page goes stale with every gate green.

### 3. A lab strip on the RoRoRo page, for Roblox players (S to M)

**Mostly shipped before this file was written, corrected 2026-12-21.** The strip went live
2026-11-17 in #319 as "More from the same bench", right after "Get it": RBX15, the Mod Launcher and
the movie games, each with its own GoatCounter click event (`lab-rbx15`, `lab-mod-launcher`,
`lab-play`). The text below is wrong to call it unshipped. What is left: a RoRoRo plugins card, and
a `cid` per card, which only applies if a card links to the Store and not to the product's page.

"More from the lab for Roblox players" right after "Get it": RBX15 first, then the Mod Launcher
and the RoRoRo plugins. The 11-17 audit's finding 1, the only one of its first four not shipped.
A `pageSpec` edit in `content/site.json`, plus one block type in `render-product-pages.py` if
`panel` plus `cta` cannot carry cards. Give each card's link its own `cid` so the strip can be
judged in Partner Center.

Why now: RBX15 got 10 visits in 30 days while 1,520 Roblox players read the page next to it. This
is the cheapest reach the hub has.

### 4. The testers page (M)

`/testers/` from a `testers` block in `site.json`, as planned on 12-08: one card per app under
about 10k installs, each linking its call in `626Labs-LLC/testers` and its Discord thread, with
the canary card for the Vibe plugins. Copy shown to Este before it is written. The repo, the nine
calls and the Discord forum are already live; the page is the missing door.

Why now: the calls exist and nothing on the site points at them. Code-Wrap's issue said testers
come first.

### 5. Read the Bing query report and act on it (S)

**Report read 2026-12-21** (`docs/bing-queries-2026-12-21.md`); the sitemap reads Success. The page
copy it calls for is still to do.

Bing Webmaster Tools has held query data since about 11-19 and nobody has read it. Read the
queries and pages, compare with the 11-17 Search Console findings, confirm the sitemap moved to
Success, and turn anything actionable into page copy. Closes the open task.

Why now: Bing's index sends about four times Google's traffic here, and its queries are the
largest unread signal the site has.

## Next

### 6. One source per app for the privacy page (M)

Render `privacy.html`'s per-app sections from one file per app (or a `privacy` block per product),
so a handoff becomes replacing one file and a test can hold each section to its app's own
`PRIVACY.md`. Removes the hand edit that two sessions have already broken.

### 7. Release review reads Store versions (M)

Feed `release-review.py` the Store version log 6deux6 already keeps (`store-versions.json`), so a
Store-only release shows up in the rolling issue the same way a GitHub release does.

### 8. "What's next" on each product page as its roadmap ratifies (S each)

The pattern #358 built for RoRoRo: a public translation of a ratified `docs/roadmap.md`, no
dates, cards that move to "What it does" at release review. Mod Launcher first (most traffic after
RoRoRo, page shipped 12-11, screenshots being recaptured in mod-launcher #456). Content only; the
existing blocks fit. Gate: the product's roadmap is ratified and public.

**Mod Launcher and Sanduhr Mac added 2026-12-21**, with `roadmap.html`, which collects every
product's `next` section. A new product joins that page by gaining the section; nothing else is wired.

### 9. Measure what the site sends to the Store (S to M)

- Give every Store link its own `cid` per page and placement (today `site-home`, `site-product`
  and `site-trailer` cover everything, and four of six apps read empty in `campaignsWindow`).
- Settle which number the site quotes (see Open calls).

### 10. Debts the gates do not cover (S each)

- Add a Field Note and `editorial/index.html` to theme-doctor's sideways-scroll sweep. Editorial
  pages link no theme, so no theme gate opens them; two phone overflows shipped there in December.
- Restore the font subsetter so `scripts/build-fonts.py` is safe to run whole (a full run takes
  Inter from 251 KB to 350 KB).

## Later

- **Localized RoRoRo pages (L).** Static `/rororo/<lang>/` pages from the same `pageSpec`, with
  `hreflang`. The Philippines is the second country by visits and the app is translated into
  eight languages; one client-side-swapped URL gets English indexed only.
- **A page per Mod Launcher game (L).** The supported-games list drew 403 impressions in the 28
  days to 11-15 for long-tail queries like "sons of the forest vr mod". The manifest holds 149 games and
  regenerates daily. Could carry the weekly featured game 6deux6 posts to Discord, same ranks.
- **The seasons theme (L).** Dawn as one shell with four palettes, picked per visitor from the
  hemisphere of their time zone and the local date. Needs a shell that can swap palettes at
  runtime without breaking theme-doctor's grading.
- **Release notes gain a "Withdrawn" section (M).** Release review grades a page by what a release
  added, never what it took back (the vibe-sec page kept a retracted claim through #339). Needs
  the plugin family to adopt the convention first.
- **A hosted portfolio MCP (L).** The May horizon scan's top bet: wrap `mcp-portfolio-server/` as a
  remote endpoint. Its signals are seven months old; re-run `/vibe-iterate:horizon` before
  building.
- **Rides release review, no work until the trigger:** the Mac Sanduhr page gains the Streamer mode
  card when the Mac port ships; WeSeeYouAtTheMovies' LineUp gets a play-shelf row when it
  announces; the support bot's copy on the site once a live answer is on record.

## Open calls (Este's)

- **Which install number the site quotes.** Partner Center's campaign panel (451, by hand, dated),
  the API's `campaignsWindow` (50 conversions, internal trend line only), or GitHub `installers`.
  Recommendation: Partner Center's, quoted by hand with a date; the API field stays internal.
- **Build work as an offer.** The contact lead implies it at the bottom of the home page; the
  proof (Safety Assistant, Lobby Engagement Suite, L.A.D.D.E.R.) sits in the Notices page. Say it
  plainly in its own section, or stop implying it. (Audit 11-17, finding 6.)

## Lines that do not move

- The site stays static. Anything that needs accounts or a backend is its own project (the testers
  platform was split out on 12-08 for this reason).
- A theme goes live only through the gate stack, unattended or not.
- A product's privacy paragraph is live before its Store submission.
- Public roadmap sections carry no dates and no internal process.
- API conversions are never called installs.
- Marcus is not on this site and not in this file.

## Housekeeping the sweep turned up

- Close the hub task "Land hub #327": #327 closed 12-06 via #339. Third brief to say so.
- Close issue #332 ("Theme queue is empty"): Veil has been queued since 12-11 and the dry run
  passed.
- The Discord CAPTCHA task is the question Roadmap Now 1 in RoRoRo answers; close it with a
  pointer when 1.44 ships.
- Code-Wrap's dashboard project still says Not Started while `/code-wrap/` is live.

## How this was built

Sources: GoatCounter (`data/site-stats.json`, 11-11 to 12-10), the 11-17 site audit
(`docs/site-audit-2026-11-17.md`), Partner Center's campaign panel (read 12-11), open and recently
closed hub issues, the hub's dashboard tasks and its 40 newest decisions, the vibe-iterate horizon
map (2026-05-25, stale), and a cross-pollinator sweep scoped to the hub
(`docs/pollination/2026-12-11-hub-roadmap-brief.md`, kept on Dunder only: pollination briefs
are excluded from the repo). Claims about the tree were checked against
`dfdf4a4` on the day: Right Click to PNG's newest GitHub release is v0.1.2, the version-truth bot
skips branch-linked projects, no test names a `privacy-` anchor, and the lab strip, testers page
and localized pages are not in `site.json`.

Limits. The sweep reached 15 dashboard boards for about 12-02 to 12-11, 4 to 10 decisions each.
Discord, the Bing query report and the 43-repo release-lag sweep were out of reach. No
`/vibe-iterate:radar` ran; its cache is from May.

Revisit when a Now item ships, when Veil takes over on 2027-01-01, and when the Bing report is
read.
