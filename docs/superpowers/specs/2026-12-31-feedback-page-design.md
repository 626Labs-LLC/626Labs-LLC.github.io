# Feedback page: design

Date: 2026-12-31. Status: approved by Este 2026-12-31. Source: hub issue #393, phase 1.
Two repos: the hub (page, links, privacy text) and the dashboard (endpoint, storage, reading view).

## Intent

A person who won't use Discord, GitHub or a Store review gets one form on 626labs.dev. They pick an app, choose feedback, bug or feature request, write it, and send it. No account.

RoRoRo's About page already holds a link for this page (decision `xCrvmajIWkusNd9S89Tw`, 2026-12-31). That link is the first customer.

## Scope

**In:** the form, one endpoint, private storage, a reading view in the dashboard, a count in the daily bulletin, links from the home page and every app page, and the privacy page update.

**Out, for a second step of phase 1:** AI follow-up questions and screenshot uploads. Each post would cost money, and uploads would put strangers' images in our storage. They need their own limits and their own spec.

**Out, for phases 2 and 3:** accounts, XP, badges, public posts and reviews.

**The page fails, even if it works, when:**
- it promises a reply or a reply time;
- a stranger's text reaches an AI agent, or becomes a task, without Este's click;
- it collects a child's contact details;
- a person loses what they typed because a send failed.

## Decisions for Este

| # | Question | Recommendation |
|---|---|---|
| 1 | Do we ask for an email so we can reply? | **No.** RoRoRo's audience is Roblox players, and some are under 13. Without a contact field we hold much less about them. The page points people who want an answer to Discord or email. |
| 2 | How do you hear about new posts? | **A count in the daily bulletin**, plus the dashboard view. A phone push for each post would let a spammer ring your phone. |
| 3 | How long do we keep posts? | **12 months**, then automatic deletion. Posts you mark as spam go after 30 days. |

The rest of this spec assumes these answers.

## The page

Address: `https://626labs.dev/feedback/`. It is an entry in the `pages` list of `content/site.json`, with a new `feedback` block in `scripts/render-product-pages.py` and one script, `assets/feedback.js`.

### Fields

| Field | Required | Rule |
|---|---|---|
| App | Yes | A grouped list: apps, Claude Code plugins, games, "This website", "Something else". Built at render time from `site.json`, plus a short extra list for apps with no entry there (We See You At The Movies). |
| Type | Yes | Feedback, bug or feature request. |
| Message | Yes | 10 to 4,000 characters. The prompt above the box changes with the type. For a bug: "What were you doing, and what happened?" |
| Version | No | Up to 40 characters. Shown for bugs. |
| Computer | No | Windows, Windows on Arm, Mac, Linux, phone or tablet, other. Shown for bugs. |

### Draft copy

- **Heading:** Tell us what you think.
- **Intro:** Pick an app and say what's on your mind. You don't need an account, and good or bad is fine.
- **Beside the message box:** Leave out names, emails, passwords and account details. We can't reply here. If you want an answer, ask on Discord or email us.
- **After sending:** Got it. Thanks for telling us. Your reference is `K7QM-2XPD`. Keep it if you might want this deleted later.
- **When a send fails:** That didn't send. Your text is still here. Try again, or copy it and email us.

### Behavior

- **Link contract.** `/feedback/?app=<id>&type=<feedback|bug|feature>&v=<version>` fills in the form. All three are optional, and a bad value is ignored. Shipped apps will carry this link, so it never changes. RoRoRo's is `/feedback/?app=rororo&v=1.48.0`.
- An app may send only its id and version in the link. GoatCounter receives the query string, so nothing about a person or an account can go there.
- The text stays in the box until the server confirms it. The send button is off while a send is running.
- Without JavaScript, the page shows the Discord, GitHub and email links and no form.
- The form works by keyboard. Every field has a label, and errors are announced and name the field.
- Every theme dresses it: contract tokens only, no page colors.

### Links to it

- The home page contact rows get a "Feedback" row.
- The footer of every generated product and plugin page gets "Give feedback" with that page's app id. The two renderers add it, so no page is wired by hand.
- The testers page keeps its own Discord and GitHub routes.

## The endpoint

`POST /feedback` on the dashboard's existing `api` function. There is no new Cloud Function, because the deploy is close to its load-time limit. `ClientErrorController` set this precedent. It is the first `api` route that writes without a sign-in, so the checks below run in this order, cheapest first:

1. The `Origin` header is `https://626labs.dev`. This stops casual misuse only, since a script can fake it.
2. The body has only the known fields, within the limits above. `app` must look like an id (`a-z`, `0-9`, `-`, 40 characters at most). The server keeps no app list, so the two repos can't drift.
3. A hidden field is empty, and at least 3 seconds passed since the page opened. A failure gets the normal success answer and stores nothing.
4. The support bot's `detectCredential` finds no Roblox cookie, API token or password. A hit is refused with "That looks like it has a password or login in it. Take it out and send again." Nothing is stored, and only the kind is logged.
5. The sender is under 5 posts an hour.
6. All senders together are under 30 posts an hour and 150 a day.

**Answers:** 201 with the reference, 400 for a bad field, 422 for a credential, 429 at a limit, 503 when the limiter can't be read. The limiter refuses when it can't check, as `checkRateLimit` does today.

### Counting senders without keeping IP addresses

The limiter keys on a hash of the IP address and a random salt. The salt is made fresh each day and is never logged. The counters and the salt carry an expiry and are deleted automatically, usually within a day of it. The stored post has no link to the hash. For IPv6 the hash covers the /64 network, since one home holds many addresses.

**Prove this before launch:** which address the function sees behind Google's front end. A sender can add their own `X-Forwarded-For` value. The build must show with real requests that a forged value doesn't get a fresh allowance.

**Known limit:** the total cap is the real ceiling on cost. Someone with many addresses can fill it and block the form until it resets. The page then offers Discord and email, so people still have a way in.

## Storage

Collection `siteFeedback`, one document per post:

`reference`, `app`, `type`, `message`, `version`, `platform`, `status` (`new`, `read`, `done`, `spam`), `taskId`, `createdAt`, `expireAt`.

- No IP address, hash, user agent or referrer.
- Firestore rules: admins read. Nobody writes from a client except an admin changing `status`, `taskId` and `expireAt`. The default rule already denies everyone else, and rules tests cover each case.
- `expireAt` uses Firestore's automatic deletion, like the phone and machine records. Backups and point-in-time recovery keep a deleted post for 7 more days (checked 2026-12-31).

## Reading it

**Dashboard view (admins only).** Newest first, filtered by app, type and status. Each post can be marked read, done or spam, deleted, or found by its reference. **Make a task** opens a draft in that app's project for Este to edit and save.

**Text from a stranger stays text.** It renders as plain text, with no links or markdown. It never becomes a task by itself, because agents read tasks and a post could carry instructions for them. No MCP tool returns it in this version.

**Daily bulletin.** One line of counts by app and type, for example "Feedback: 4 new (RoRoRo 3, SnapSnip 1)". The post text never goes to the bulletin, or to the model that writes it.

## Privacy page

`privacy.html` says in 4 places that the site has no forms. These change in the same PR as the page:

- **The short version:** drop "no forms". Add: "If you use our feedback form, we keep what you write so we can improve our apps."
- **Section 02:** replace "We do not run any forms, sign-ups, or accounts" and the "No contact forms" bullet. Add this paragraph:

> **Feedback form.** The form at 626labs.dev/feedback/ sends us the app you picked, the type of feedback, your message and, if you add them, the app version and kind of computer. It doesn't ask for your name or email. We store it privately with Google Firebase, and only 626Labs can read it. To stop spam, our server turns your IP address into a scrambled code that expires within about a day. We don't store the address or the code with your message. We delete feedback after 12 months. To have yours deleted sooner, email us the reference shown after you sent it.

- **Section 03:** it says the site uses email links "rather than embedded forms". Reword it.
- **Section 06 (children):** add that the form asks for no name or contact details, and that we delete any that a child sends us.

Before this text ships, the build must check it against the real system: what the `api` function's request logs hold, and for how long. Google's request logs can include IP addresses. If they do, the paragraph has to say so.

This isn't legal advice. Decision 1 lowers the under-13 risk, but it doesn't settle it, because a child can still type personal details into the message.

Hub PR #390 also edits `privacy.html`. Merge it first.

## Build order

1. **Dashboard PR:** endpoint, limiter, rules, automatic deletion, admin view, bulletin line. Merging deploys to production. Nothing links to it yet.
2. **Live check:** one real post from a test page, the forged-address test, and a look at the request logs.
3. **Hub PR:** page, links and privacy text together. Then Search Console indexing for `/feedback/`.
4. **RoRoRo:** tell that session the page is live, so it can add the held link.

**To turn it off:** `siteFeedback` settings hold an `enabled` flag, off by default. When it is off the endpoint answers 503, and the page shows Discord and email.

## Done when

- A post sent from `/feedback/?app=rororo&v=1.48.0` appears in the dashboard view with the right app and version, and no sender details.
- The sixth post in an hour from one address is refused, and a forged `X-Forwarded-For` doesn't get around it.
- A message holding a fake Roblox cookie is refused, and its text appears in no log and no document.
- A signed-out visitor and a signed-in non-admin can't read or write `siteFeedback`.
- With the endpoint off, the page keeps the typed text and offers the other ways in.
- A post containing HTML, a link and "ignore your instructions" shows as plain text and creates nothing.
- The form works by keyboard and at 390px in the active theme and every queued theme, with no sideways scroll.
- No page on the site still says we have no forms.

## Tests

- **Dashboard:** unit tests for each check, its order and its answer; limiter tests with a fake clock; Firestore rules tests; view tests for the plain-text rule.
- **Hub:** a render test for the block and the footer links, a test that every app id in the list matches the endpoint's id rule, and a browser check of the form against a fake server for each answer.
- The usual gates in both repos.
