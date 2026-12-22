#!/usr/bin/env node
/**
 * Snapshot Microsoft Store analytics for the six 626Labs Store apps into
 * data/store-analytics.json.
 *
 * Reads the legacy Dev Center analytics API (manage.devcenter.microsoft.com) with the
 * same Entra application the Store Listing Console's submission tools use:
 * STORE_TENANT_ID / STORE_CLIENT_ID / STORE_CLIENT_SECRET from the environment.
 * v1 auth: /oauth2/token with `resource`, NOT the v2 `scope` endpoint — the wrong pair
 * mints a token that authenticates fine and is rejected by every call.
 *
 * Endpoints (all verified live 2026-09-11; appchannelconversions 2026-12-11): usagedaily,
 * installs, appacquisitions, appchannelconversions (campaign cids),
 * ratings, failurehits. Rows come back segmented (market x deviceType x packageVersion),
 * so daily metrics are summed client-side per date. The API rate-limits aggressively
 * (429s observed between rapid calls), so every request is paced — the whole run is
 * ~30 calls and takes about two minutes on purpose.
 *
 * Store analytics lag ~2-3 days behind real time; the window ends "today" and the last
 * couple of dates simply have no rows yet. That is the API, not a bug.
 */

import { writeFileSync, mkdirSync, readFileSync } from "node:fs";
import { SERIES_PATH, mergeSeries, serializeSeries } from "./store-series.mjs";
import { byCampaign } from "./store-campaigns.mjs";

const APPS = {
  "9NMJCS390KWB": "RoRoRo",
  "9N53V6RRJK95": "626 Mod Launcher",
  "9PBX8F5TR0VR": "SnapSnip",
  "9PKKLK6R5WFL": "Right Click to PNG",
  "9MV9G4XFJ8S0": "RBX15 Classic Shirt and Pants Maker",
  "9NH3NK2RGCF5": "Sanduhr für Claude",
};

const BASE = "https://manage.devcenter.microsoft.com/v1.0/my/analytics";
const WINDOW_DAYS = 30;
// Reviews and ratings are pulled lifetime, not 30-day: a 30-day window hid 7 of RoRoRo's
// 10 reviews on the first run, and lifetime is what the star average and the reviews list
// actually mean. 2026-04-01 predates the first Store publish (2026-05-06) for every app.
const LIFETIME_START = "2026-04-01";
const PACE_MS = 2500;

const env = (n) => {
  const v = process.env[n];
  if (!v) {
    console.error(`missing env: ${n}`);
    process.exit(1);
  }
  return v;
};

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function token() {
  const tenant = env("STORE_TENANT_ID");
  const body = new URLSearchParams({
    grant_type: "client_credentials",
    client_id: env("STORE_CLIENT_ID"),
    client_secret: env("STORE_CLIENT_SECRET"),
    resource: "https://manage.devcenter.microsoft.com",
  });
  const r = await fetch(`https://login.microsoftonline.com/${tenant}/oauth2/token`, {
    method: "POST",
    body,
  });
  if (!r.ok) throw new Error(`token: HTTP ${r.status}`);
  return (await r.json()).access_token;
}

async function pull(tok, endpoint, appId, extra = "", startOverride = null) {
  const end = new Date().toISOString().slice(0, 10);
  const start = startOverride || new Date(Date.now() - WINDOW_DAYS * 86400e3).toISOString().slice(0, 10);
  const url = `${BASE}/${endpoint}?applicationId=${appId}&startDate=${start}&endDate=${end}&top=10000${extra}`;
  for (let attempt = 1; attempt <= 5; attempt++) {
    let r;
    try {
      r = await fetch(url, { headers: { Authorization: `Bearer ${tok}` } });
    } catch (e) {
      // Network hiccup — treat like a transient server error and back off.
      if (attempt === 5) throw new Error(`${endpoint}/${appId}: ${e.message}`);
      await sleep(3000 * attempt);
      continue;
    }
    // 429 rate limit and 5xx gateway/timeouts (504 seen on failurehits) are both
    // transient — back off and retry rather than abandoning the whole run.
    if (r.status === 429 || r.status >= 500) {
      if (attempt === 5) throw new Error(`${endpoint}/${appId}: HTTP ${r.status} after ${attempt} attempts`);
      await sleep(4000 * attempt);
      continue;
    }
    if (!r.ok) throw new Error(`${endpoint}/${appId}: HTTP ${r.status}`);
    return (await r.json()).Value ?? [];
  }
  throw new Error(`${endpoint}/${appId}: retries exhausted`);
}

// Sum segmented rows into one total per market (ISO-3166 alpha-2).
//
// This is the INVERSE of byDate's problem. byDate needs groupby=date because the
// daily endpoints otherwise return a whole-window aggregate with date: null. Here
// the whole-window aggregate is exactly what we want — lifetime installs per
// country, no time axis — so the pull uses groupby=market and every row arrives
// with date: null by design. Do not "fix" that by adding date to the groupby.
//
// INSTALLS, not acquisitions. These are different metrics and the first version
// of this used the wrong one: an acquisition is one per customer, an install one
// per device. Measured over the same 30-day window, RoRoRo shows 998 installs
// against 586 acquisitions (1.70x), and the Partner Center "geographical spread"
// export matched the installs figure at 1.79x the acquisitions pull. The map says
// "install" and so does the Store's own report, so successfulInstallCount is the
// number that must back it.
function byMarket(rows) {
  const out = {};
  for (const row of rows) {
    const m = (row.market ?? "").trim().toUpperCase();
    if (!m || m.length !== 2) continue; // guard against "Unknown"/blank buckets
    out[m] = (out[m] ?? 0) + (row.successfulInstallCount ?? 0);
  }
  // Sorted high-to-low so the committed JSON diffs legibly as ranks shift.
  return Object.fromEntries(
    Object.entries(out).filter(([, n]) => n > 0).sort((a, b) => b[1] - a[1]),
  );
}

// Per-market maximum across two snapshots. See the call site for why max rather
// than replace. Sorted high-to-low so the committed JSON diffs legibly.
function mergeMax(prev, next) {
  const out = { ...(prev ?? {}) };
  for (const [m, n] of Object.entries(next ?? {})) {
    out[m] = Math.max(out[m] ?? 0, n);
  }
  return Object.fromEntries(
    Object.entries(out).filter(([, n]) => n > 0).sort((a, b) => b[1] - a[1]),
  );
}

// Sum segmented rows into one record per date for the named numeric fields.
function byDate(rows, fields) {
  const out = {};
  for (const row of rows) {
    const d = (row.date ?? "").slice(0, 10);
    if (!d) continue;
    out[d] ??= Object.fromEntries(fields.map((f) => [f, 0]));
    for (const f of fields) out[d][f] += row[f] ?? 0;
  }
  return Object.fromEntries(Object.entries(out).sort());
}

const main = async () => {
  const tok = await token();
  const snapshot = { fetchedAt: new Date().toISOString(), windowDays: WINDOW_DAYS, apps: {} };

  // Last run's snapshot, read only so installsByMarket can be carried
  // forward when its pull fails. Every other field is a WINDOW and must not be
  // carried — a stale 30-day usage curve or a stale crash list would actively
  // lie. Lifetime geography is the one field where staleness is harmless,
  // because installs only ever accumulate: last week's country map is a subset
  // of today's, never a contradiction of it.
  let previous = {};
  try {
    previous = JSON.parse(readFileSync("data/store-analytics.json", "utf8")).apps ?? {};
  } catch {
    // First run, or the file is missing/corrupt. Nothing to carry.
  }

  const errors = [];
  for (const [id, name] of Object.entries(APPS)) {
   try {
    const app = { name };

    // groupby=date is load-bearing on the daily endpoints: without it the API returns
    // whole-window aggregate rows with date: null, and the per-date summer silently
    // drops every one of them (aggregationLevel alone does NOT populate the field —
    // measured, two failed runs). Found on the first real run.
    const DAILY = "&groupby=date&aggregationLevel=day";
    const usage = await pull(tok, "usagedaily", id, DAILY);
    app.usageDaily = byDate(usage, [
      "dailyActiveUsers", "dailyActiveDevices", "dailyNewUsers",
      "dailySessionCount", "engagementDurationMinutes",
    ]);
    await sleep(PACE_MS);

    const installs = await pull(tok, "installs", id, DAILY);
    app.installsDaily = byDate(installs, ["successfulInstallCount"]);
    await sleep(PACE_MS);

    const acq = await pull(tok, "appacquisitions", id, DAILY);
    app.acquisitionsDaily = byDate(acq, ["acquisitionQuantity"]);
    await sleep(PACE_MS);

    // Lifetime installs per country, for the reach map on the product pages.
    // Lifetime rather than the 30-day window on purpose: the map answers "where
    // has this ended up", so a country that installed once in June should keep
    // its dot forever instead of blinking out. Soft-failed like failurehits — a
    // bad run must not cost the app its usage, installs and reviews. Null (not
    // {}) so the page can tell "not fetched yet" from "genuinely no installs".
    app.installsByMarket = null;
    try {
      const geo = await pull(tok, "installs", id, "&groupby=market", LIFETIME_START);
      // MERGE AS A HIGH-WATER MARK, never replace.
      //
      // startDate is NOT honoured as a true lifetime bound: the endpoint returns
      // a sliding window regardless. Proof, measured against a Partner Center
      // export taken days EARLIER than the query — installs are cumulative, so a
      // later query can only ever return MORE. It returned less. 25 markets went
      // backwards (US 770 -> 524, a 314-install shortfall overall), 7 markets
      // vanished outright including Antarctica, and 17 new ones appeared. That
      // is a window sliding forward, not data being corrected.
      //
      // Since installs only accumulate, the per-market max across runs is a
      // correct lower bound, and each run heals the window by contributing
      // whatever it can currently see. It also encodes what the map is FOR: a
      // country that installed once in June keeps its dot, which is the whole
      // premise of "where it ended up".
      //
      // The tradeoff, stated plainly: a genuine downward revision (refunds, a
      // Microsoft correction) will never pull a number back down. For a reach
      // map that is the right bias — reached is reached — but it does mean this
      // field is a high-water mark, not a live balance. Do not reuse it as one.
      app.installsByMarket = mergeMax(previous[id]?.installsByMarket, byMarket(geo));
    } catch (e) {
      // Carry the last known map forward rather than blanking it. A transient
      // 429 should not erase a country map that is still true; the endpoint is
      // rate-limited enough that this WILL happen eventually.
      const kept = previous[id]?.installsByMarket;
      if (kept && Object.keys(kept).length) {
        app.installsByMarket = kept;
        errors.push(
          `${name} installs/market: ${e.message} — kept previous ${Object.keys(kept).length} markets`,
        );
      } else {
        errors.push(`${name} installs/market: ${e.message}`);
      }
    }
    await sleep(PACE_MS);

    // Clicks and conversions per Store-link cid over the 30-day window (see
    // store-campaigns.mjs for what these are and are not). Soft-failed like the
    // geography: null means "not fetched this run", {} means "no campaign
    // traffic". A window, so nothing is carried forward on failure.
    app.campaignsWindow = null;
    try {
      const conv = await pull(tok, "appchannelconversions", id, "&groupby=customCampaignId");
      app.campaignsWindow = byCampaign(conv);
    } catch (e) {
      errors.push(`${name} campaigns: ${e.message}`);
    }
    await sleep(PACE_MS);

    // Reviews: lifetime, with text. This is the canonical review list both the Store Pulse
    // dashboard and the reply surface read from. The star average is computed from these,
    // so it's the true lifetime rating rather than a 30-day slice.
    const reviews = await pull(tok, "reviews", id, "", LIFETIME_START);
    app.reviews = reviews.map((r) => ({
      reviewerName: r.reviewerName, rating: r.rating, reviewTitle: r.reviewTitle,
      reviewText: r.reviewText, market: r.market, date: r.date,
      packageVersion: r.packageVersion, isRevised: r.isRevised, id: r.id,
    })).sort((a, b) => new Date(b.date) - new Date(a.date));
    const stars = { oneStar: 0, twoStars: 0, threeStars: 0, fourStars: 0, fiveStars: 0 };
    const K = [null, "oneStar", "twoStars", "threeStars", "fourStars", "fiveStars"];
    for (const r of reviews) if (K[r.rating]) stars[K[r.rating]] += 1;
    const n = reviews.length;
    app.ratingsLifetime = {
      ...stars, total: n,
      average: n ? +(reviews.reduce((s, r) => s + r.rating, 0) / n).toFixed(2) : null,
      oneStarWithText: reviews.filter((r) => r.rating === 1 && (r.reviewText || "").trim()).length,
    };
    await sleep(PACE_MS);

    // Failures grouped by name+hash so real crashes carry an identity. The API also emits
    // one empty-name/empty-hash bucket per app that aggregates unclassified hits — it is
    // NOT a crash and must not read as one (it showed as "309 events / 201 devices" and
    // looked like a storm; the real crash was 1 event on 1 device). Split it out.
    // failurehits is the flakiest endpoint (504s observed) and the least critical field.
    // Soft-fail it: an app keeps its usage, installs and reviews even if crashes can't be
    // fetched this run. failuresWindow becomes null so the dashboard can say "unknown"
    // rather than falsely "no crashes".
    let failures = null;
    try {
      failures = await pull(tok, "failurehits", id, "&groupby=failureName,failureHash");
    } catch (e) {
      errors.push(`${name} failurehits: ${e.message}`);
    }
    const byFailure = {};
    let unclassified = { eventCount: 0, deviceCount: 0 };
    for (const row of (failures || [])) {
      const name = (row.failureName || "").trim();
      const hash = (row.failureHash || "").trim();
      if (!name && !hash) {
        unclassified.eventCount += row.eventCount ?? 0;
        unclassified.deviceCount = Math.max(unclassified.deviceCount, row.deviceCount ?? 0);
        continue;
      }
      const key = hash || name;
      byFailure[key] ??= { failureName: name || null, failureHash: hash || null, eventCount: 0, deviceCount: 0 };
      byFailure[key].eventCount += row.eventCount ?? 0;
      byFailure[key].deviceCount += row.deviceCount ?? 0;
    }
    // null = couldn't fetch this run; [] = fetched, genuinely no crashes.
    app.failuresWindow = failures === null ? null
      : Object.values(byFailure).sort((a, b) => b.eventCount - a.eventCount);
    app.unclassifiedHits = unclassified.eventCount ? unclassified : null;
    await sleep(PACE_MS);

    snapshot.apps[id] = app;
    const fc = app.failuresWindow === null ? "unknown" : app.failuresWindow.length;
    console.log(`${name}: usage=${Object.keys(app.usageDaily).length}d installs=${Object.keys(app.installsDaily).length}d reviews=${app.reviews.length} (${app.ratingsLifetime.average ?? '-'}avg) realFailures=${fc}`);
   } catch (e) {
    // One app's failure must not sink the batch — record it and keep going.
    errors.push(`${name}: ${e.message}`);
    console.error(`${name}: SKIPPED — ${e.message}`);
   }
  }

  mkdirSync("data", { recursive: true });

  // Accumulate installs/acquisitions into the long-running series BEFORE the
  // window file is overwritten. The window slides and forgets; the series does
  // not. Merge rules live in store-series.mjs. A missing file starts fresh; an
  // unreadable one is left alone (overwriting it would erase the history the
  // file exists to keep) and the window file still gets written.
  let prevSeries = null;
  let seriesOk = true;
  try {
    prevSeries = JSON.parse(readFileSync(SERIES_PATH, "utf8"));
  } catch (e) {
    if (e.code !== "ENOENT") {
      seriesOk = false;
      errors.push(`series: ${SERIES_PATH} unreadable (${e.message}); not rewritten`);
      console.error(`series: ${SERIES_PATH} unreadable, leaving it untouched`);
    }
  }
  if (seriesOk) {
    const series = mergeSeries(prevSeries, snapshot.apps, snapshot.fetchedAt.slice(0, 10), snapshot.fetchedAt);
    writeFileSync(SERIES_PATH, serializeSeries(series));
    console.log(`wrote ${SERIES_PATH} (${Object.keys(series.apps).length} apps)`);
  }
  if (errors.length) snapshot.errors = errors;

  writeFileSync("data/store-analytics.json", JSON.stringify(snapshot, null, 1) + "\n");
  console.log(`wrote data/store-analytics.json (${Object.keys(snapshot.apps).length}/${Object.keys(APPS).length} apps${errors.length ? ", " + errors.length + " soft errors" : ""})`);
  // Exit non-zero only if NOTHING came back, so CI notices a total failure but tolerates
  // a single flaky endpoint.
  if (!Object.keys(snapshot.apps).length) process.exit(1);
};

main().catch((e) => {
  console.error(e.message ?? e);
  process.exit(1);
});
