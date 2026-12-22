<!-- SPECIMEN: real site copy from content/site.json and content/stories as of 2026-12-10. Do not edit wording. -->
# January bake-off: brief and specimen pack (2026-12-10)

## The brief

- **Aurora is the overall concept.** (Este, 2026-12-10.)
- January 2027: the first theme of a new year. December (Solstice Countdown) counted down to it.

Calls made from that (Claude's, not Este's; he can overrule any):

- "Aurora" carries two readings and both are fair game: the polar lights (seen in both hemispheres: borealis and australis) and the Latin word for dawn (the first light of the year). Three sheets, three readings:
  - **Polar**: the lights themselves. Polar night, curtains of light over the hero, a story told top to bottom.
  - **Dawn**: aurora as daybreak. The site's first light theme since September: pre-dawn sky warming to a pale morning ground.
  - **Veil**: aurora as a material, no horizon and no landscape. A slow iridescent field behind frosted panels.
- No snow, no winter-only imagery: January is summer in Brazil and Australia. No new-year fireworks or single-culture symbols.
- It must still read as a studio that ships. A mood, not a costume.
- Brand pair stays: cyan `#17d4fa` and magenta `#f22f89` are present on every sheet, as light in the sky or field, never as body type unless they clear AA on their ground. On a light ground the precedent is accent INKS (`#087088` cyan ink, `#C21F6C` magenta ink).
- Each sheet must differ from December in more than color: December was dark night over earth in Archivo. A dark sheet earns its place through structure, motion and type.

Every sheet renders THIS content and nothing else. The variable across sheets is treatment: type, color, motif, structure. Judge the treatment, not the words.

## 0. Wayfinding sentence (required, present at every width)

> Theme: January 2027 · this site changes monthly · [see all themes](/themes.html)

## 1. Nav

Work · Field Notes · Play · About · Contact

## 2. Hero

- eyebrow: 626Labs LLC · Fort Worth, TX
- headline: Software you leave running.
- accent (tagline, part of the mark, keep the period): Imagine Something Else.
- subhead: RoRoRo, the free Windows multi-launcher for Roblox, has 200+ daily users from the Microsoft Store. The same bench ships Sanduhr, which puts your claude.ai limits on the desktop; Celestia 3, an astrology app built on real astronomy; and 18 open-source Claude Code plugins. One builder.

## 3. Work (render these ten, in this order; the first is the flagship)

- **RoRoRo**: Run multiple Roblox clients side by side, each signed in as a different saved account. Free on the Microsoft Store.
- **Sanduhr für Claude**: Your claude.ai usage meters on the desktop: session and weekly limits with a pace mark and reset times.
- **Celestia 3**: NASA-grade astrology AI.
- **Vibe Cartographer**: Find your direction no matter where you start.
- **Vibe Iterate**: Maintain your Atlas.
- **Vibe Insights**: The /insights you wish you had.
- **Vibe Keystone**: Map the repo before the agent starts.
- **Vibe Doc**: Point it at your codebase and it finds the docs you're missing.
- **Vibe Test**: Put your code to the test before somebody else does.
- **Vibe Thesis**: Long-form research, drafted with discipline.

## 4. The founding (section 02)

- eyebrow: 02 · The founding
- headline: 626Labs builds exact-fit software.
- pull quote (Este's own words): I build tools, because care doesn't always scale.
  **Set in EsteFont Pro** (Este's handwriting), upright, never below 24px, about 1.2x the surrounding size. Load it with
  `@font-face{font-family:'EsteFont Pro';src:url('../../../fonts/EsteFontPro-Regular.woff2') format('woff2');font-display:swap}`.
  The site's brand test fails any theme that drops it here.

> 626Labs builds exact-fit software. The founding argument is simple: it has never been easier to have the exact tools we need, and too much money has been going to too many companies for tools that only half fit. So we build and maintain our own, at a quality that rivals enterprise software, made to enhance the work people do instead of taking their jobs. We are here to make great products, even if only a handful of people need them. That's ok.

- door: Read the whole story -> about.html

## 5. Field Notes (these four, newest first)

- **Ten thousand strangers took a chance** (2026-12-06): RoRoRo passed 10,000 installs on the Microsoft Store, in 141 countries and regions.
- **Right Click PNG 0.1.2 gets one tidy menu entry and stops overwriting your originals** (2026-10-30)
- **Sanduhr for Mac now reads your Claude Code folders, not just your Claude limits** (2026-10-16)
- **Containment for Frontier AI** (2026-09-28): Containment is an architecture, not a sandbox setting. Revised after a summer of real escapes.

## 6. Play (the games follow the theme)

- Birthday Bacon Trail: Who's born today? Find Kevin Bacon within six films.
- Box Office Heads Up: Two movies. Which opened bigger?
- Tag That Line: A classic tagline, four posters. Tap the one it belongs to.

Render as three small game cards in the sheet's own dress.

## 7. Footer

626Labs LLC · Fort Worth, TX · Imagine Something Else.

## Constraints every sheet inherits

- **AA everywhere.** Every text/ground pair at 4.5:1 or better, graded against the tone the text actually sits on. On a gradient or moving field, grade against the worst tone that can pass under that text (the brightest band of light on a dark sheet, the darkest on a light one). Document every pair with its ratio in the sheet's top comment, the way `themes/cyan-fade/tokens.css` does. Text never sits directly on a moving aurora band unless the worst case still clears 4.5.
- **Phone first.** It must read well at 390px wide with no horizontal scroll. Este reviews these on his phone.
- **Motion** is ambient and optional: respect `prefers-reduced-motion`, and the page is complete at rest with no motion at all.
- **Generated light**: draw the aurora with canvas or CSS, never long hand-written SVG paths. Seed any randomness so a reload looks the same.
- Self-contained single HTML file. Google Fonts links are fine for a sheet (the built theme self-hosts).
- Brand: "626Labs" with no space, everywhere. Tagline "Imagine Something Else." keeps its period.
- No emoji. Em dashes minimal.
