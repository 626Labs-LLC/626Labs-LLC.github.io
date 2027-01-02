"""Dress the real home page in each February candidate.

    python build.py <out-dir>

Reads the repo's rendered index.html, adds base.css plus one look's CSS and
scene, and writes <out>/sample-<name>.html. Serve the repo root to view them;
bundle.py makes the self-contained copies. Write <out> outside the repo.
"""
import re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
R = lambda n: (HERE / n).read_text(encoding="utf-8")
SHEETS = ROOT / "Design/explorations/2026-12-10-january-bakeoff"
def sheet_js(n):
    return re.findall(r"<script>\n\(function.*?</script>", (SHEETS / f"sheet-{n}.html").read_text(encoding="utf-8"), re.S)[-1]
src = (ROOT / "index.html").read_text(encoding="utf-8")
src = re.sub(r'<div class="vl-field".*?</canvas>', "", src, count=1, flags=re.S)
src = re.sub(r"<script>\s*// =+\s*//  VEIL: the seeded grain.*?</script>", "", src, flags=re.S)
src = re.sub(r"<script data-goatcounter.*?</script>", "", src, flags=re.S)
src = src.replace('<link rel="canonical"', '<meta name="robots" content="noindex" />\n  <link rel="canonical"')
END = '</section>\n\n<!-- =============== 01 WORK'
assert src.count(END) == 1 and src.count('<section class="hero" id="lead">') == 1
HERO = '<section class="hero" id="lead">'
G = "https://fonts.googleapis.com/css2?display=swap&family="
def dawn(h):
    h = h.replace(HERO, HERO + '<canvas id="stars" aria-hidden="true"></canvas>')
    h = h.replace(END, END.replace("</section>", '</section>\n<div class="horizon" aria-hidden="true"><canvas id="glow"></canvas></div>'))
    js = sheet_js("dawn").replace("'.mark','.nav ul','#eyebrow','#h1','#tag','#sub'", "'.lead .eyebrow','.lead h1','.hero-sub','.hero-actions','.hero-meta','.mark-chips'")
    return h, js, "Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,600;1,9..144,400"
def polar(h):
    h = h.replace(HERO, '<div class="stage" aria-hidden="true"><canvas id="sky"></canvas></div><div class="horizon" aria-hidden="true"></div>\n' + HERO)
    return h, sheet_js("polar"), "Sora:wght@300;600;700;800"
def adventure(h):
    h = h.replace(END, END.replace("</section>", '<div class="scene">' + R("adventure.svg") + "</div></section>"))
    return h, "<script>\n" + R("adventure.js") + "\n</script>", "Bagel+Fat+One&family=Nunito:wght@500;700;800;900"
for name, fn in {"dawn": dawn, "polar": polar, "adventure": adventure}.items():
    if not (HERE / f"{name}.css").exists(): continue
    h, js, fam = fn(src)
    css = f'<link rel="stylesheet" href="{G}{fam}">\n<style>\n{R("base.css")}\n{R(name + ".css")}\n</style>\n</head>'
    h = h.replace("</head>", css, 1).replace("Theme: Veil", f"Theme: {name.title()} (sample)").replace("</span> Veil <span", f"</span> {name.title()} (sample) <span")
    h = h.replace("</body>", js + "\n</body>")
    (OUT / f"sample-{name}.html").write_text(h, encoding="utf-8"); print("wrote", name, len(h))
