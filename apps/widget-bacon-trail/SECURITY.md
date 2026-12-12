# Security

## Posture

The Birthday Bacon Trail widget is designed to leak nothing. Two deliberate architectural choices uphold that:

1. **Zero user-data collection at runtime.** The widget does not write to Firestore, does not set cookies, does not use `localStorage` or `sessionStorage`, and does not issue any analytics beacons. No PII touches the wire; there is no wire that would receive it.
2. **Zero Firestore traffic at runtime.** The widget reads only the public static shard at `/widget-bacon-trail/data/birthdays/MM-DD.json`, which is regenerated nightly by a server-side GitHub Action. Firestore credentials exist only in the Action's runtime environment, never in the widget bundle.

## External calls the widget makes

1. **Shard fetch**: `GET /widget-bacon-trail/data/birthdays/{MM-DD}.json` from the same origin as the embedding page. Static JSON; cacheable; public.
2. **Stats snapshot**: `GET /widget-bacon-trail/data/stats.json` from same origin — nightly-regenerated lifetime counters for ambient display.
3. **`tmdbProxy?kind=person&id={id}`** (TMDB `/person/{id}/movie_credits`): triggered only when a visitor picks an actor.
4. **`tmdbProxy?kind=movie&id={id}`** (TMDB `/movie/{id}/credits`): triggered only when a visitor picks a film.

Both go to the `tmdbProxy` Cloud Function (`functions/`), never to TMDB directly.
5. **TMDB image CDN (`image.tmdb.org`)**: for actor and movie posters as they render.
6. **Anonymous beacon** (v0.2.0+): `POST` to the `logPlay` Cloud Function on round end. Body is literally `{outcome, filmCount}` — no visitor data. Function validates shape and rejects anything else with a 400. See [`PRIVACY.md`](./PRIVACY.md) for the full story.

No authenticated requests, and no key leaves the server (see below). Every outbound origin is explicit and public.

## Secrets in the widget bundle

None. Until 2026-12-12 the bundle carried the TMDB key (`VITE_TMDB_API_KEY`) and called TMDB from the browser, which published the key to anyone who opened the page. The same key also serves We See You at the Movies, and TMDB's settings page cannot regenerate a legacy key, so a leak could not be undone by rotating.

The key now lives in Secret Manager (`TMDB_API_KEY` in `guestbuzz-cineperks`) and only `tmdbProxy` reads it. The proxy answers the two lookups above for integer ids, returns only the fields the widget reads, caches each answer for a day, and is capped at three instances. `build-widget.yml` fails if `api_key` or `api.themoviedb.org` appears in `widget.js`.

If the key is ever suspected compromised: ask TMDB support to rotate it (the settings page cannot), run `firebase functions:secrets:set TMDB_API_KEY --project guestbuzz-cineperks`, redeploy `tmdbProxy`, and update the CI-only `VITE_TMDB_API_KEY` repo secret that `refresh-game-data.yml` and `refresh-hub-reach.yml` read server-side.

## Secrets outside the widget bundle

- `FIREBASE_SA_JSON` — Firebase service account for the `guestbuzz-cineperks` project, scoped to `Cloud Datastore User` (read-only). Used only by the nightly shard-refresh Action. Never baked into the widget bundle. Rotate via Firebase console → Service accounts → new key, then update the GitHub secret. As of v0.2.0 the same action reads `stats/play-counters` and writes `widget-bacon-trail/data/stats.json` — same read-only scope.
- `VITE_STATS_ENDPOINT` (v0.2.0+) — URL of the `logPlay` Cloud Function. Baked into the widget bundle at build time, same pattern as `VITE_TMDB_PROXY_URL`. A POST-only URL is acceptable to expose client-side because the function rejects anything but the fixed `{outcome, filmCount}` shape; rotation means redeploying the function under a new URL and swapping the secret.

All secrets live in GitHub Actions repository secrets and are never printed to logs (the workflows echo presence checks without surfacing contents).

## Content Security Policy

The hub (`626labs.dev`) does not currently set a CSP. If one is ever added, it needs to permit:

- `connect-src`: `https://api.themoviedb.org`, plus the hub's own origin for the shard fetch.
- `img-src`: `https://image.tmdb.org`, plus the hub's own origin.
- `script-src`: the hub's own origin (widget script is self-hosted).

## Reporting a vulnerability

Email **security@626labs.dev** with the subject line `SECURITY — widget-bacon-trail`. Please include:

- A description of the vulnerability and its impact.
- Steps to reproduce.
- Any suggested remediation.

We'll respond within 5 business days. Responsible disclosure is welcomed — please don't file the issue publicly before we've had a chance to respond.

## Threat model snapshot

| Threat | Exposure |
|---|---|
| PII exfiltration | None — widget collects no PII |
| Session hijacking | None — widget has no session |
| XSS via user input | None — widget has no user input fields that render unescaped |
| CSRF | None — no authenticated state-changing requests |
| TMDB key abuse | Read-only scope; rate-limited per IP; rotatable |
| Firestore credential abuse | Server-side only; scoped to read-only Cloud Datastore User on one project |
| Supply-chain attack on dependencies | Mitigated by `npm audit --prod` gate + small dep tree (react, react-dom, lucide-react — no runtime Firebase) |
| Beacon abuse (v0.2.0+) | Cloud Function validates `{outcome, filmCount}` strictly; all other shapes rejected with 400. Firestore write is atomic `FieldValue.increment(1)` scoped to one doc. No per-visitor fields are accepted or stored. Rate-limited by GCP's built-in per-IP throttling on Cloud Functions. |

## Dependencies

Runtime dependencies are intentionally minimal:

- `react@^19.2.1`
- `react-dom@^19.2.1`
- `lucide-react@^0.555.0`

No runtime Firebase SDK, no axios, no `node-fetch`. The build toolchain has more (Vite, TypeScript, vitest, Tailwind 4) but none ships in the bundle served to visitors.

Audit run via `npm audit --prod`. Results documented in the [CHANGELOG](./CHANGELOG.md).
