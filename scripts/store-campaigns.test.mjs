// Run: node --test scripts/store-campaigns.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { byCampaign } from "./store-campaigns.mjs";

const row = (cid, clicks, conv, channelType = "CustomCampaignId") =>
  ({ customCampaignId: cid, channelType, clickCount: clicks, conversionCount: conv });

test("sums segmented rows per campaign id", () => {
  const out = byCampaign([row("site-product", 100, 40), row("site-product", 18, 10), row("github-readme", 4, 2)]);
  assert.deepEqual(out, {
    "site-product": { clicks: 118, conversions: 50 },
    "github-readme": { clicks: 4, conversions: 2 },
  });
});

test("drops the empty-id Store Traffic bucket, which is not a campaign", () => {
  const out = byCampaign([row("", 4534, 0, "Store Traffic"), row("  ", 3, 1, "Other"), row("site-home", 1, 0)]);
  assert.deepEqual(out, { "site-home": { clicks: 1, conversions: 0 } });
});

test("orders by conversions, then clicks, so the JSON diffs as ranks", () => {
  const out = byCampaign([row("b", 50, 1), row("a", 10, 5), row("c", 90, 1)]);
  assert.deepEqual(Object.keys(out), ["a", "c", "b"]);
});

test("trims ids and treats missing counts as zero", () => {
  const out = byCampaign([{ customCampaignId: " site-trailer " }, row("site-trailer", 2, null)]);
  assert.deepEqual(out, { "site-trailer": { clicks: 2, conversions: 0 } });
});

test("no rows is an empty object, not null", () => {
  assert.deepEqual(byCampaign([]), {});
});
