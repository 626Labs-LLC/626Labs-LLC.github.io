# Discord Doors Open Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Polish the 626Labs Discord so its copy is true and current, then link it from 626labs.dev.

**Architecture:**
- **The invite URL lives once in `site.json`** (`community.discordInvite`). Pages reference it as `@community.discordInvite`; an empty value drops every link, so the site work can merge before the invite exists.
- **Server work goes through the bot API** (the Discord MCP, or REST with `$DISCORD_TOKEN`) wherever the bot's permissions reach. Claude in Chrome covers only the one step the bot can't do for itself (granting its own role permissions), with Este signed in.
- **A repo-local skill** records the checklist so it can be run again.

**Tech Stack:** Python renderers (`scripts/render-hub.py`, `scripts/render-product-pages.py`), pytest, Discord REST v10 / `@quadslab.io/discord-mcp`, Claude in Chrome.

**Spec:** `docs/superpowers/specs/2026-12-05-discord-doors-open-design.md`

## Global Constraints

- Guild `1522751947130798130`. Forum #issues `1522773323178573884`. #support `1522754214236000318`. #general `1522754088801009815`. #rules `1522772570880086197`. #mod-launcher `1522773197626409131`.
- **Spelling:** the brand is `626Labs`, closed, everywhere new copy is written. Voice rules: `626labs-marketing/docs/banned.md` tiers A and B. Emoji are allowed in Discord copy only, never on the site.
- **Editing site.json:** edit `content/site.json` surgically. It is CRLF with hand-compacted regions; never round-trip it through `json.dumps`.
- **Secrets:** the bot token stays in `$DISCORD_TOKEN`. Never print it, commit it or paste it.
- **Branching:** fetch `origin` before branching; bots push to main daily. Branch name `feat/discord-doors-open`.
- **Merging:** merge only on Este's explicit "merge".

## Review Focus

- **The invite isn't set yet.** No empty `href`, no dangling "Join" text anywhere. Every link block disappears.
- **The invite is pasted twice.** A second `discord.gg/...` literal in site.json (a contact row, a pageSpec block) drifts from the canonical one. A test refuses any literal outside `community.discordInvite`.
- **The invite changes later.** Changing `community.discordInvite` alone must update every page on the next render.
- **The pins are stale when someone lands.** Every pin a newcomer reads must name current versions (RoRoRo 1.42.x, not 1.8) and must not promise live human support.
- **Old links into #support.** The channel must stay reachable and point at #issues, not vanish.

---

### Task 1: Invite link plumbing on the site

**Files:**
- Modify: `content/site.json`
  - add a top-level `"community": {"discordInvite": "", "discordLabel": "626Labs Discord"}`;
  - add a contact row `{"label": "community", "value": "626Labs Discord", "href": "@community.discordInvite"}` after the email row;
  - add a `cta` block to the rororo `pageSpec` "Is RoRoRo safe?" section (`id: safe`), after the `trust` block: `{"type": "cta", "text": "Questions the page doesn't answer? Ask in the 626Labs Discord. The bot answers first and Este follows up the same day.", "label": "Join the Discord", "href": "@community.discordInvite", "external": true, "track": "discord-join"}`.
- Modify: `scripts/render-hub.py` (`render_contact`, about line 1622)
- Test: `tests/test_render_hub.py`, `tests/test_render_product_pages.py`, new `tests/test_community_invite.py`

**Interfaces:**
- Produces: `site.json` key `community.discordInvite` (string, `""` until Task 4 sets it). The contact row and the rororo block read it via `@community.discordInvite`.
- Consumes: `render-product-pages.py`'s existing `resolve()`. The `cta` block already drops itself when the href resolves empty.

- [ ] **Step 1: Write failing tests.**

  In `tests/test_render_hub.py`:
  - `test_contact_row_resolves_site_reference`: `render_contact(contact, site)`, where a row's href is `"@community.discordInvite"` and site has `{"community": {"discordInvite": "https://discord.gg/abc"}}`. Assert `'href="https://discord.gg/abc"'` is in the output.
  - `test_contact_row_with_empty_reference_is_dropped`: same, with `discordInvite: ""`. Assert neither `"626Labs Discord"` nor `'href=""'` is in the output.

  In `tests/test_render_product_pages.py`:
  - `test_rororo_discord_cta_absent_until_invite_set`: render rororo with `community.discordInvite = ""`. Assert `discord-join` is not in the HTML.
  - Its pair with `"https://discord.gg/abc"`: assert `data-track="discord-join"` and the URL are present.

  New `tests/test_community_invite.py`:
  - `test_invite_literal_lives_only_in_community`: walk `content/site.json` as text. Every match of `discord\.gg/|discord\.com/invite/` must sit on the line holding `"discordInvite"`. Zero matches is a pass.

- [ ] **Step 2: Run them.**

  Run: `python -m pytest tests/test_render_hub.py tests/test_render_product_pages.py tests/test_community_invite.py -q`

  Expected: the four renderer tests FAIL (`render_contact` takes one argument, and the rororo block isn't there yet). The literal test passes.

- [ ] **Step 3: Implement `render_contact(contact: dict, site: dict | None = None) -> str`.**
  - A row href starting with `@` resolves a dotted path in `site`, the same rule as `render-product-pages.resolve`.
  - A row that resolves to `""` is skipped.
  - Update its one call site to pass the loaded site.
  - Then make the three surgical site.json edits above.

- [ ] **Step 4: Render and verify.**

  Run: `python scripts/render-product-pages.py && python scripts/render-hub.py && python -m pytest tests -q && python scripts/site-doctor.py --report`

  Expected:
  - all tests pass;
  - `git diff --stat` shows only `content/site.json`, `scripts/render-hub.py`, the tests, and possibly `index.html`, which should be byte-identical while the invite is empty;
  - `rororo.html` unchanged.

- [ ] **Step 5: Commit.**

  ```bash
  git add content/site.json scripts/render-hub.py tests/test_render_hub.py tests/test_render_product_pages.py tests/test_community_invite.py
  git commit -m "feat(community): one site.json home for the Discord invite, linked from contact and the RoRoRo page"
  ```

### Task 2: The repeatable checklist as a skill

**Files:**
- Create: `.claude/skills/discord-server/SKILL.md`
- Modify: `docs/626-discord-runbook.md`, a pointer to the skill under "What this is"

**Interfaces:**
- Produces: the `discord-server` skill, which Tasks 3 and 4 follow and future runs reuse.

- [ ] **Step 1: Write `SKILL.md`.**
  - **Frontmatter:** `name: discord-server`, plus a description that triggers on "polish the discord", "discord audit", "open the discord", "/discord-server".
  - **Body, three phases with exact gates:**
    - **Audit**, read-only. Guild with counts, channels, roles, pins in #general/#support/#rules, onboarding, welcome screen, and the #issues tags. Then the stale-copy checks: spaced `626 Labs`, any RoRoRo version older than `site.json`'s, and any promise of live support. Output is a findings list.
    - **Polish via the bot API.**
    - **Browser-only steps**, with Este signed in. The rule: the bot API first; the browser only for what the bot can't do to itself. Each browser step stops for Este's confirmation.
  - **Close with:**
    - the MCP boot-cache gotcha (restart after creating channels);
    - the Pin Messages gotcha;
    - "never print `$DISCORD_TOKEN`";
    - log a decision for every fork.

- [ ] **Step 2: Verify.**

  Run: `python -m pytest tests -q`. Expected: pass; no test reads skills, so this is the regression check.

  Read the file once for the voice rules (`626Labs` closed).

- [ ] **Step 3: Commit.**

  ```bash
  git add .claude/skills/discord-server/SKILL.md docs/626-discord-runbook.md
  git commit -m "docs(discord): discord-server skill, the audit-polish-open checklist"
  ```

### Task 3: Polish the server through the bot API

No repo files. Server state changes, logged as dashboard decisions.

**Interfaces:**
- Consumes: the Task 2 skill's audit phase.
- Produces: true copy on the server, the `needs-este` forum tag (used by the bot plan), and #support pointing at #issues.

- [ ] **Step 1: Run the audit phase.** Save the findings to the scratchpad. Expected: matches the spec's 2026-12-05 baseline, or names what changed since.

- [ ] **Step 2: Rewrite the three pins.** Edit the existing messages rather than reposting them, so pins and links stay put.
  - **Welcome (#general):**
    - `626Labs` closed;
    - the rooms list with #issues as the place for help;
    - "I'm The Architect, 626Labs' AI. I answer first in #issues, and Este follows up the same day."
  - **FAQ (#support):**
    - "Update RoRoRo to the latest version (1.42 or later)". Read the current version from `data/plugin-versions.json` or the rororo page's release marker; don't trust memory.
    - point to #issues for anything else.
  - **Rules:** rule 3 already routes bugs to #issues; just close the `626Labs` spelling there.

  Run each draft past the `copy-reviewer` agent before posting.

- [ ] **Step 3: Make #issues the one door.**
  - Set #support's topic to "Help moved to #issues: one post per question, tag the product."
  - Deny `@everyone` Send Messages on #support, with an allow overwrite for the bot role (runbook gotcha 7).
  - Add the `needs-este` tag to #issues.

- [ ] **Step 4: Server description to `626Labs`.**
  - Set it to: `626Labs: native Windows apps, Claude Code plugins, and Roblox tools. Releases, support, and ideas. Imagine Something Else.`
  - Set the bot's guild nickname to `626Labs`.

- [ ] **Step 5: Bring #library level with `site.json`.**
  - Add posts for the products that lack one: Sanduhr Mac and Sanduhr Windows at minimum.
  - Refresh any post whose description no longer matches its `site.json` entry.

- [ ] **Step 6: Decide #mod-launcher's featured-game posts.** Either restart the cadence (source: the 626-game-manifest repo) or post a retirement note. Ask Este in one line, then log it.

- [ ] **Step 7: Verify through REST and log.**
  - Re-run the audit.
  - Expected: no spaced `626 Labs` in the description, pins or nickname; no RoRoRo version older than current; no live-support promise; the `needs-este` tag present.
  - Log one dashboard decision with the before/after summary.

### Task 4: Onboarding, invite, and the bot's missing permissions

**Interfaces:**
- Produces: the permanent invite URL, which goes into `community.discordInvite` in Task 5.

- [ ] **Step 1: Browser step, with Este signed in.**
  - Open discord.com in Claude in Chrome.
  - Go to Server Settings → Roles → `626 Labs`.
  - Este confirms, then tick **Send Messages in Threads**, **Manage Threads** and **Create Invite**, and save.
  - Verify through REST: the role's permission bits 38, 34 and 0 are set.

- [ ] **Step 2: Onboarding through the bot API.**
  - `PUT /guilds/{id}/onboarding`: enabled, default channels #general, #releases, #issues and #library.
  - One prompt: "What brings you here?" with options:
    - RoRoRo, which grants a new `rororo` role and shows #rororo;
    - Mod Launcher, which shows #mod-launcher;
    - Claude Code plugins, which shows #vibe-plugins;
    - Just looking.
  - Create the `rororo` role first if it doesn't exist.
  - Expected: `GET .../onboarding` returns `enabled: true` with one prompt.

- [ ] **Step 3: Welcome screen through the bot API.**
  - `PATCH /guilds/{id}/welcome-screen`: enabled.
  - Description: "Releases, support and ideas for everything 626Labs ships."
  - Channels: #issues ("Ask for help"), #releases ("Every ship"), #library ("The catalog").
  - Expected: GET returns those three.

- [ ] **Step 4: The permanent invite.**
  - `POST /channels/1522754088801009815/invites` with `max_age: 0, max_uses: 0, unique: false`.
  - Record the `https://discord.gg/<code>` URL.
  - Check in Chrome that it opens the server, then the welcome screen.

### Task 5: Open the doors

**Files:**
- Modify: `content/site.json` (`community.discordInvite`)
- Modify: `docs/626-discord-runbook.md` and the mirror at `C:\Users\estev\Projects\626-DISCORD-RUNBOOK.md`. Absolute path; it lives outside the repo.

- [ ] **Step 1: Set the invite.** Edit the `discordInvite` line surgically with the Task 4 URL.

- [ ] **Step 2: Render and verify.**

  Run: `python scripts/render-product-pages.py && python scripts/render-hub.py && python -m pytest tests -q && python scripts/render-hub.py --check && python scripts/render-product-pages.py --check`

  Expected: all pass; `grep -c "discord-join" rororo.html` is 1; `index.html` holds the contact row.

- [ ] **Step 3: Sync the runbook mirrors.**
  - Rewrite the Status section to the current server: 12+ channels, onboarding, the invite, and "doors open 2026-12-xx".
  - Update the memory note `project-discord-release-channel.md` from "dark launch" to open.

- [ ] **Step 4: Commit, push, PR.**

  ```bash
  git add content/site.json index.html rororo.html docs/626-discord-runbook.md
  git commit -m "feat(community): open the 626Labs Discord, invite on contact and the RoRoRo page"
  git push -u origin feat/discord-doors-open
  gh pr create --title "feat(community): open the 626Labs Discord" --body "<summary + test output + the GSC note>"
  ```

  Stop for Este's "merge".

- [ ] **Step 5: After merge.**
  - Ship report: no new URLs, so no GSC indexing request is needed. Say so explicitly.
  - Draft the announcement with `/announce`: X and Discord drafts only, posted by Este.
  - Log the decision.
