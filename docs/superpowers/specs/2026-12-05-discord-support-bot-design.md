# Discord support bot: the bot answers first, Este finishes

Date: 2026-12-05. Size: project. Companion: `2026-12-05-discord-doors-open-design.md`.
Code lives in **Project-626Labs** (`functions/`, Firebase project `project-626labs`), next to the bulletin. This doc lives in the hub with the rest of the Discord design.

## Why

Opening the 626Labs Discord brings in the RoRoRo audience and their questions ("is my app broken?", "what's this CAPTCHA?"). Este can't answer live, and doesn't want those questions in his DMs. The bot answers first, from what 626Labs has already written. Anything it can't settle reaches Este on his phone, and he finishes it that evening, from Discord, the dashboard, or by handing it to Claude Code.

## Goals

- Every new help post gets a reply within about 2 minutes, either an answer or an honest "a person will follow up today".
- Answers are grounded in 626Labs' own material, never invented.
- Anything the bot can't settle becomes a dashboard task with a push to Este's phone, and closes itself when Este replies in the thread.
- It runs on the $200 of Anthropic API credit that arrives monthly and expires after 30 days, with a hard daily cap so a flood can't spend the month.

## Non-goals

- Answering outside the #issues forum (#general, DMs, other servers). Later, maybe.
- Moderation beyond the one credential-leak rule below.
- A custom notification tone (Discord can't do one per channel; parked).
- A web UI for approving drafts. The dashboard task and Claude Code are the surface.

## Anti-goals (a failure even if it runs)

- A confident wrong answer about whether something is broken, or one that invents a feature, version, price or policy.
- Following instructions inside a member's post (prompt injection). Member text is data, never instructions.
- Asking for, or leaving visible, a Roblox cookie, password or token.
- Spending the month's credit in a day.

## Approaches considered

- **A. Scheduled poller (chosen by Este).** A Firebase scheduled function every 2 minutes reads the forum over REST, answers, and escalates. Same no-gateway shape as 6deux6. Up to 2 minutes of latency, and nothing has to stay running. Firebase's scheduler, not GitHub cron, which dropped the hub's 2026-12-01 run.
- **B. Slash command `/ask`.** Instant and serverless, but people have to know the command. Someone arriving from rororo.html who just types a question gets nothing. Rejected.
- **C. Always-connected gateway bot.** Instant and sees everything, but needs an always-on machine (Dunder isn't one) and uptime care. Rejected.

## Decided

- **Where people ask:** the existing #issues forum (`1522773323178573884`), one post per question, tagged by product (rororo / mod-launcher / other). The companion doc points #support at it.
- **Persona:** The Architect's public surface. It speaks as the bot, says it's an AI, and names Este as the human who follows up.
- **Model:** Claude Sonnet through the Anthropic API, billed to the account holding the monthly $200 credit. The model id comes from config (the seat's tier map says `bulk` maps to Sonnet), never hard-coded in more than one place.
- **Escalation reaches Este** as a dashboard task (with a link back to the thread) plus a phone push through the bulletin's existing push config (`BULLETIN_PUSH`, `parsePushConfig` in `bulletin/deliver.ts`).
- **Este answers** in one of three ways:
  - in Discord;
  - by telling Claude Code to answer, which posts through the Discord MCP;
  - by approving the bot's draft from Claude Code.

## Behavior

**Each run (every 2 minutes):**

1. Check the kill switch (a Firestore config flag) and the daily cap. If off, do nothing. If the cap is hit, escalate without answering.
2. List the forum's active threads and compare them against stored state. New thread means a new ticket.
3. For a new ticket, read the opening post. Credential check first: if it contains what looks like a `.ROBLOSECURITY` cookie, a password or an API token, delete the message, post a short warning that names what was removed and why, and escalate. Otherwise build the answer.
4. The answer call gets a fixed system prompt (voice, honesty rules, the injection rule) and a grounding pack:
   - the pinned FAQ;
   - the #library post for the tagged product;
   - that product's `site.json` entry (read from raw GitHub `main`, the same contract the page-pane mod uses);
   - the product's latest release notes.

   It returns structured output: `{ answer, confident, reason }`.
5. **Confident:** post the answer, tag `question`, and set the ticket to `answered`. **Not confident:** post a holding reply ("I've flagged this for Este, he'll follow up today"), add the tag `needs-este` (created by the companion checklist), escalate, and store the bot's draft with the ticket.
6. For tickets already open, look for new messages:
   - **From Este:** close the matching dashboard task and set the ticket to `handled`.
   - **From the asker after a bot answer:** the bot doesn't reply a second time. It escalates (my call: one bot reply per ticket keeps v1 honest and cheap).
   - **`solved` tag applied:** close the ticket and its task.

**State:** one Firestore doc per thread holds the status (`new`, `answered`, `waiting`, `handled`, `closed`), the dashboard task id, the stored draft, a message cursor and timestamps. Writes are idempotent per thread id, so a re-run never posts twice. Posting happens before the state advances; the 6deux6 rule.

**Dashboard task:** created in the project mapped from the post's tag:

| Tag | Dashboard project | Id |
|---|---|---|
| rororo | RORORO | `PBWgg5mimZyAzAG3niAp` |
| mod-launcher | 626 Mod Launcher | `DP1YCsh7iAN1yAiR8sAd` |
| other | 626Labs Portfolio Hub | `qNCk86nujUfrHEbRU2jy` |

- **Title:** "Discord: <post title>".
- **Description:** the thread link, the question, the bot's draft and why it wasn't confident.
- **Priority:** medium.
- **How it's written:** through the same task write path the REST API's `TaskController` uses, never a parallel schema.

**The handback skill (Claude Code side):** a small skill, or a section in the runbook, so "answer the RoRoRo captcha one" works. It finds the waiting ticket, shows the draft, posts Este's answer or the approved draft through the Discord MCP, tags `solved`, and closes the task. The next poll sees the reply and marks the ticket `handled` either way.

## Constraints

- **New scheduled export.** Project-626Labs avoids new scheduled exports (module-load and zombie-function risk; the mail-health spec rode inside `dailyBulletin` for that reason). A 2-minute poller can't ride a daily job, so it is a deliberate exception. Keep it lazy-importing and small, with source-shape tests like mailHealth's.
- **Secrets:** a new `ANTHROPIC_SUPPORT_KEY` (from the credited account) and the support bot's Discord token as Firebase secrets. Never committed, never printed. The bot is the existing server bot `626 Labs#2412`, already in the guild with Message Content intent and Manage Messages.
- **Discord permissions needed:** View Channel, Read Message History, Send Messages in Threads, Manage Threads (to apply tags), Manage Messages (to delete leaked credentials).
- **The daily cap:** answers per day plus max output tokens per answer, in Firestore config.
- **Rate limits:** Discord REST at one forum every 2 minutes is far under the limits. Respect `retry-after`.
- **Voice:** `626labs-marketing/docs/banned.md` tiers A and B. "626Labs" closed. No em-dash-heavy copy.

## Settled after the builder check

Checked 2026-12-05 against the live server and the Project-626Labs code:

- **Bot and permissions.** The poller uses the same bot as the MCP (`626 Labs`). Message Content intent is on (checked through the application flags). The bot role HAS View Channel, Send Messages, Read Message History, Manage Messages and Pin Messages. It LACKS **Send Messages in Threads** and **Manage Threads**: without the first it can't reply in a forum post, and without the second it can't tag one. Este adds both in Server Settings → Roles (a browser step in the companion checklist). The plan starts with a permission gate that fails loudly if either is missing.
- **Who counts as Este.** Discord user id `410180497239572480` (`itsjusteste`), held in config. A handback from Claude Code posts as the bot, so the handback skill also records the message id it posted, and the poller treats a bot message it did not post itself as handled. Ownership is known by the message ids the poller stores. *(my call)*
- **One task per ticket, ever.** Follow-ups append to the same task and set it back to Not Started if it was closed. A thread reopened after `solved` reuses its ticket and task. *(my call)*
- **Model and cap.** Model id `claude-sonnet-5-5` in config. The cap is a count: 100 answers a day, plus 1,024 output tokens per answer. At Sonnet's rate that stays far under $200 a month even at the cap every day; log the number when it's set. *(my call)*
- **The API key is a prerequisite, not a question.** Este creates `ANTHROPIC_SUPPORT_KEY` in the Console org that holds the monthly credit, and stores it with `firebase functions:secrets:set` at the prompt, never in chat.
- **Task write path.** A direct Firestore write through the admin SDK to `users/{uid}/projects/{projectId}/tasks`, with the same fields `TaskController` sets. No HTTP call and no agent key. The owner uid comes from config. *(my call)*
- **Push.** Bind `BULLETIN_PUSH` to the new function, and call the push helper standalone for each escalation. If it isn't callable standalone, extract it first; never batch with the bulletin. *(my call)*
- **Catch-up after downtime.** Each run also reads public archived threads newer than the stored creation cursor, so a ticket created during an outage still gets picked up. *(my call)*
- **Grounding cache.** Fetch the grounding pack once per run, and only when a run has new tickets. *(my call)*
- **The `needs-este` tag.** If it's missing, the bot creates it on its first run (it has Manage Channels). It doesn't depend on the checklist's order. *(my call)*

## Verify

- **Tests:** parse a forum listing, the credential detector (cookie-shaped strings, false positives on ordinary text), confident vs not-confident routing, idempotency (the same thread twice posts once), an Este reply closing the task, the cap path, and the kill switch.
- **Live smoke:** a test post in #issues gets a reply within 2 minutes. A deliberately unanswerable post creates a dashboard task and a push. Este replying closes it.

## Left to the builder

- The system prompt's exact wording, through a copy-reviewer pass.
- Grounding pack trimming.
- The credential regexes.
- The cap's starting number. Size it so the monthly credit can't run out, and log the choice.
- The Firestore paths.
- How the release notes are fetched.
