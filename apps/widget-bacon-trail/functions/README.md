# Cloud Functions — `logPlay` and `tmdbProxy`

## `logPlay`

Anonymous aggregate counter for Birthday Bacon Trail rounds. Receives a single fire-and-forget POST per completed round, atomically increments counters in Firestore. Zero visitor data on the wire.

## What it does

- Accepts `POST` with JSON body `{outcome: 'found' | 'out-of-films', filmCount: number}`.
- Validates shape (rejects anything else with a 400).
- Writes to `stats/play-counters` in the `guestbuzz-cineperks` Firestore project, using `FieldValue.increment(1)` on:
  - `totalPlayed`
  - `totalFound` *or* `totalOutOfFilms` depending on outcome
  - `wins{N}` (1–6) when outcome is `found`
- Returns `204 No Content` on success.

## Deploy

One-time setup (you'll do this once):

```sh
cd apps/widget-bacon-trail/functions

# First-time install — generates package-lock.json (no `npm ci` yet because
# the lockfile hasn't been created).
npm install

# firebase.json and .firebaserc in this directory already pin the project
# to guestbuzz-cineperks, so `firebase use` + `firebase login` are the
# only interactive steps.
firebase login          # if you haven't authenticated the CLI before
firebase deploy --only functions:logPlay
```

Subsequent deploys from the same directory can use `npm ci` normally once `package-lock.json` exists.

You'll get back a URL like:

```
https://us-central1-guestbuzz-cineperks.cloudfunctions.net/logPlay
```

Save that URL as a new GitHub Actions secret named **`VITE_STATS_ENDPOINT`** on this repo. The `build-widget.yml` workflow bakes it into the widget bundle on the next push.

## Firestore security rules

The counter doc is written only by this function via the admin SDK (which bypasses rules). Client-side writes via the Firebase SDK should be disallowed. Add these rules to `firestore.rules` in the project (or merge into your existing rules):

```
match /stats/{statsDoc} {
  // Server-only writes via firebase-admin. Block all client mutation.
  allow write: if false;
  // Public reads are fine — the nightly GitHub Action reads this doc
  // via admin SDK anyway, but if any client ever needs it, readable.
  allow read: if true;
}
```

Deploy with `firebase deploy --only firestore:rules`.

## `tmdbProxy`

The server side of the widget's two TMDB lookups. The widget used to call TMDB from the browser with the key in its bundle, which published the key; now only this function holds it.

- `GET ?kind=person&id=N` → TMDB `/person/N/movie_credits`; `GET ?kind=movie&id=N` → TMDB `/movie/N/credits`. Anything else is a 400, before TMDB is asked.
- Answers `{cast: [...]}` with only the fields the widget reads, so it is no use as a general TMDB relay.
- Caches each answer for a day (in the instance, plus `Cache-Control`), limits each caller to 120 lookups a minute per instance, and runs at most three instances.
- A TMDB 404 passes through as 404; any other TMDB failure is a 502.

Deploy (you run these; the key never goes in a file):

```sh
cd apps/widget-bacon-trail/functions
npm ci
firebase functions:secrets:set TMDB_API_KEY   # paste the key at the prompt
firebase deploy --only functions:tmdbProxy
```

Then set the repo **variable** (not a secret) `VITE_TMDB_PROXY_URL` to `https://us-central1-guestbuzz-cineperks.cloudfunctions.net/tmdbProxy`. `build-widget.yml` refuses to build until that URL answers.

Tests: `npm test` (`node --test`, no emulator). The logic is in `tmdbProxyCore.js`; `index.js` only wires it to the HTTPS function.

## Source

`index.js` wires both functions; `tmdbProxyCore.js` is the proxy's logic. No dependencies beyond `firebase-admin` and `firebase-functions`.

## Observability

Cloud Function logs go to Google Cloud Logging automatically. A 400-rate spike means someone (probably a bot) is sending malformed payloads — expected, nothing to act on unless volume spikes.
