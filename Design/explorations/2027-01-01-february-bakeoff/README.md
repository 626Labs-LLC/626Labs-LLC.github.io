# February theme bake-off (2027-01-01)

Three full home pages with the real content, for choosing the February theme. Nothing here is live.

| Sample | Comes from | In one line |
|---|---|---|
| `dawn` | `../2026-12-10-january-bakeoff/sheet-dawn.html` | Night hero, a sunrise strip, then a pale morning. Light theme, Fraunces. |
| `polar` | `../2026-12-10-january-bakeoff/sheet-polar.html` | Slow aurora over a dark ridge. Dark theme, Sora. |
| `adventure` | New. No earlier sheet. | Bright country where nearly everything has a face. Bagel Fat One and Nunito. Original characters only. |

Build: `python build.py <out>` dresses the current `index.html`. `python bundle.py <out>` then makes
one self-contained file per sample. Keep `<out>` outside the repo.

**Adventure was picked on 2027-01-01** and is now `themes/adventure/`. Dawn and Polar stay here as
candidates for a later month.

Between the sample and the theme, the traffic cone and the toast were replaced by six of the lab's
own apps, drawn by `party.py`. Their look (eyes, gloves, sneakers, pose angles) is the character
kit from Este's SpriteSheet app. Their manners (walk, rest, dodge twice, tire, nap, always
clickable) are Sanduhr's Desk Launcher spec, sections 6 and 7.
