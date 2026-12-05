# Opening the 626Labs Discord: polish pass and invite links

Date: 2026-12-05. Size: small change. Companion: `2026-12-05-discord-support-bot-design.md`.
Prior design: `2026-07-03-626-discord-design.md`. Runbook: `docs/626-discord-runbook.md`.

## Why

The 626Labs server (`1522751947130798130`) has been live but deliberately unlisted since 2026-07. Este wants to start sending people there: the gaming audience that lands on rororo.html (about 84% of site visits) lives on Discord, not GitHub. This doc covers getting the server presentable and putting the invite on the site. The support bot ships separately, so the doors open first with honest copy and the bot arrives after.

## Goals

- A repeatable checklist, kept as a repo-local skill, that audits the server and polishes it. The agent does the work. Este steps in only for logins and confirmations.
- An honest server: no copy promises what nothing delivers.
- Invite links on the site, aimed at the pages where the audience already is.

## Non-goals

- The support bot (companion doc).
- A custom notification tone for the Architect's channel. Discord has no per-channel sounds; parked.
- Growth tactics beyond the links and one announcement.

## Anti-goals

- Opening while the welcome pin still says "I answer support". The promise has to match the bot.
- Client mods or self-bots. Bot API first, the browser only where the API cannot reach.

## Approach

One sensible way: the Discord MCP (`@quadslab.io/discord-mcp`, the server bot `626 Labs#2412`) does everything the bot API allows. Claude in Chrome covers the screens only a person can reach: server settings, the developer portal, invite settings. Este signs in and confirms. Alternatives ruled out: doing it all by hand, which is slow and doesn't repeat; and doing it all in the browser, which is brittle when the API already covers most of it.

## The checklist

Audit, read-only, through the MCP or the REST API. Baseline taken 2026-12-05:

- **Members:** 5. Community is on, onboarding is off, there is no welcome screen, no vanity URL, and boost tier 1.
- **Channels:** #releases (news), #general, #support (text), #ideas, #driver-updates, #rules, #moderator-only, the forums #issues (tags rororo, mod-launcher, other, bug, question, solved) and #library, and the rooms #rororo, #mod-launcher, #vibe-plugins.
- **Stale copy:**
  - "626 Labs" is spaced in the server description, the welcome pin, the FAQ title and the bot's display name. The canon is `626Labs`.
  - The FAQ says "update RoRoRo to 1.8 or later". RoRoRo is on 1.42.
  - The welcome pin promises live support.
  - #support and #issues overlap.

Polish, through the MCP:

1. Rewrite the welcome, FAQ and rules pins to match the canon and today's versions. The welcome says the bot answers first and Este follows up the same day. Emoji stay allowed in Discord copy (the launch-post exception); the voice rules in `626labs-marketing/docs/banned.md` still apply.
2. One door for help. Point #support at #issues: set its topic, lock sending, and pin a pointer. Keep the channel so old links still resolve.
3. Server description and bot display name to `626Labs`.
4. Check #library against site.json products: add missing ones (the Sanduhr pair) and refresh stale ones.
5. Restart #mod-launcher's featured-game posts, or mark them retired. Decide while running the checklist, and log it.

Polish, in the browser (Este signs in):

6. Onboarding: a welcome question that maps to roles (RoRoRo player, mod launcher, Claude Code plugins). Plus a welcome screen that points at #issues, #releases and #library.
7. The bot role gains **Send Messages in Threads** and **Manage Threads** (Server Settings → Roles → 626 Labs). The support bot needs both, and the role lacked them on 2026-12-05.
8. A permanent invite: never expires, unlimited uses, landing in #general.

Open the doors, in the repo:

9. Add the invite link (from `site.json`, never hard-coded in more than one place):
   - rororo.html's support area
   - the contact zone
   - the footer or support block, where a theme has one
10. Ship report with the GSC Request Indexing list (rule) and one announcement through `/announce`.
11. Sync both runbook copies (`docs/626-discord-runbook.md` and the `~/Projects/626-DISCORD-RUNBOOK.md` mirror) to the current server.

## Constraints

- The MCP caches channels at boot. Restart the session after any channel is created or renamed, before posting to it (runbook gotcha 8).
- Pins need the Pin Messages permission on the bot role (runbook gotcha 6).
- The bot token never touches a committed file or the chat.

## Left to the builder

The exact pin copy, through a copy-reviewer pass. Onboarding question wording. Where the invite sits in each theme's layout.
