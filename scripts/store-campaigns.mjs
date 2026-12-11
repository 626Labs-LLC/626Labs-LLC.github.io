/**
 * Store conversions by custom campaign id: the `cid` on every Store link the
 * hub and the READMEs carry (site-home, site-product, site-trailer,
 * github-readme). Source is the `appchannelconversions` endpoint grouped by
 * customCampaignId; `appacquisitions` cannot break down by campaign.
 *
 * These are the API's numbers, named as the API names them: clicks on the
 * listing link and conversions. They are NOT installs, and they run well
 * below the Partner Center "Custom campaign performance" panel, which counts
 * installs and page views (2026-12-11, RoRoRo, 30 days: API 118 clicks / 50
 * conversions for site-product; the panel 451 installs). Never quote one as
 * the other.
 */

// Sum segmented rows into { cid: { clicks, conversions } }. The row with an
// empty id is the "Store Traffic" bucket, everything that arrived without a
// cid, and is dropped: it is not a campaign.
export function byCampaign(rows) {
  const out = {};
  for (const row of rows ?? []) {
    const cid = (row.customCampaignId ?? "").trim();
    if (!cid) continue;
    out[cid] ??= { clicks: 0, conversions: 0 };
    out[cid].clicks += row.clickCount ?? 0;
    out[cid].conversions += row.conversionCount ?? 0;
  }
  // Ranked so the committed JSON diffs legibly as campaigns move.
  return Object.fromEntries(
    Object.entries(out).sort(
      ([, a], [, b]) => b.conversions - a.conversions || b.clicks - a.clicks,
    ),
  );
}
