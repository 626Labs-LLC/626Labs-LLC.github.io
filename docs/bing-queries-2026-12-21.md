# Bing queries, read 2026-12-21

Source: Bing Webmaster Tools, Search Performance, all data since about 2026-11-18 (229 keywords),
and the 7-day view. Bing rounds large numbers. Three live result pages were also read, signed in
on Este's machine, so their order can differ for other people.

## What it says

RoRoRo's page is losing its place for the searches that matter, and clicks fell with it.

| Query | Impressions, whole period | Click rate | Position | Position, 7-day view | Click rate, 7-day view |
|---|---|---|---|---|---|
| multiple roblox | 2.8K | 2.51% | 5.43 | 7.48 | 1.17% |
| multi roblox | 1.9K | 4.37% | 5.71 | 7.90 | 0.63% |
| rororo | 1.4K | 19.03% | 2.94 | 3.44 | 11.55% |
| multiple roblox instances | 651 | 7.22% | 3.37 | 5.31 | 2.99% |
| roblox multi instance | 349 | 7.16% | 4.40 | 6.72 | 1.45% |
| All queries | 20K | 5.72% | | | 3.6% |

- Clicks went from about 50 a day in late November to about 18 a day over 12-15 to 12-20.
- `rororo.html` takes 18.8K of about 20K impressions. `rororo-plugins.html` has 979, `rbx15.html`
  26, the home page 16. No other 626Labs product appears in Bing in a measurable way.
- Desktop is 19.6K impressions, mobile 373. The United States is 6.8K and "Rest of World" 9.3K.
- Nearly every query is English. The localized-pages idea gets no support from this report, though
  the page is only indexed in English, so it could not show much.
- The sitemap reads Success: 56 URLs, last crawled 2026-12-19.

## Why, as far as the evidence goes

- People type "multiple", "multi", "instance" and "instances". The page title says "multi-launcher
  for Roblox", and almost nobody searches "launcher" with "multi".
- For "multiple roblox instances", Bing prints "Missing: instances" under our result.
  It is right: the word appears 0 times in the page's body copy ("instance" appears 4 times).
- Our page was not in the first page of results for "multiple roblox" on 12-21. RoRoRo's Store
  listing, titled "Multi-Instance Launcher", was. Some lost clicks may land there instead.
- Results above us carry the searched words in their names: MultiRoblox, MultipleRobloxInstances,
  Multi-Instance for Roblox.
- What caused the slide is not known. New competing pages and videos and the page edits of
  December both fit the dates.

## What to change

1. Title: `RoRoRo: run multiple Roblox instances at once | 626Labs`, and the same phrase in the
   description. Edit the rororo `pageSpec` meta in `content/site.json`.
2. Use "multiple Roblox instances" and "multiple accounts" in body copy where it reads naturally.
3. Compare the 7-day view again about two weeks after it goes live.
