"""Make one self-contained file per sample: python bundle.py <out-dir>. Needs Pillow.
An optional <out-dir>/banner.svg is drawn into the adventure sky; it stays out of the repo."""
import base64, io, json, mimetypes, re, sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; OUT = Path(sys.argv[1]); SITE = "https://626labs.dev/"
def uri(path):
    f = ROOT / path.split("?")[0].split("#")[0].lstrip("/")
    if f.suffix in (".png", ".jpg", ".jpeg") and f.stat().st_size > 30000:
        im = Image.open(f); im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB"); im.thumbnail((1100, 1100)); b = io.BytesIO(); im.save(b, "WEBP", quality=80)
        return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
    m = {".woff2": "font/woff2", ".ttf": "font/ttf", ".svg": "image/svg+xml"}.get(f.suffix) or mimetypes.guess_type(f.name)[0]
    return f"data:{m};base64," + base64.b64encode(f.read_bytes()).decode()
def fonts():
    t = (ROOT / "fonts/fonts.css").read_text(encoding="utf-8")
    keep = [f for f in re.findall(r"@font-face\s*{.*?}", t, re.S) if re.search(r"Inter-Variable|EsteFontPro|JetBrainsMono", f)]
    return re.sub(r"url\((['\"]?)(?!/|data:|https?:)([^)'\"]+)\1\)", r'url("/fonts/\2")', "\n".join(keep))
def css(t):
    t = re.sub(r"@import\s+(?:url\()?['\"]?/fonts/fonts\.css['\"]?\)?\s*;", lambda m: fonts(), t)
    # one woff2 per face is enough; drop the ttf fallbacks
    t = re.sub(r",\s*url\([^)]*\.ttf[^)]*\)\s*format\([^)]*\)", "", t)
    return re.sub(r"url\((['\"]?)(/[^)'\"]+)\1\)", lambda m: f'url("{uri(m[2])}")', t)
for f in sorted(OUT.glob("sample-*.html")):
    name = f.stem[7:]; h = f.read_text(encoding="utf-8")
    h = re.sub(r'<link rel="(?:preload|canonical|icon|alternate)"[^>]*>\s*', "", h)
    h = re.sub(r'<link rel="stylesheet" href="(/[^"]+)"\s*/?>', lambda m: "<style>" + css((ROOT / m[1].lstrip("/")).read_text(encoding="utf-8")) + "</style>", h)
    h = re.sub(r'<link[^>]*href="/fonts/fonts\.css"[^>]*>', "<style>@import url('/fonts/fonts.css');</style>", h)
    h = re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda m: m[1] + css(m[2]) + m[3], h, flags=re.S)
    data = {k: json.loads((ROOT / "data" / k).read_text(encoding="utf-8")) for k in ("bench.json", "repo-activity.json", "plugin-versions.json")}
    app = json.loads((ROOT / "data/store-analytics.json").read_text(encoding="utf-8")); data["store-analytics.json"] = app
    shim = "<script>addEventListener('error',function(e){if(e.target.tagName==='IMG')e.target.style.visibility='hidden'},true);(function(D){window.fetch=function(u){var k=String(u).split('?')[0].split('/').pop();return k in D?Promise.resolve(new Response(JSON.stringify(D[k]),{headers:{'Content-Type':'application/json'}})):Promise.reject(new Error('sample'))}})(" + json.dumps(data, separators=(",", ":")).replace("</", "<\\/") + ")</script>"
    h = re.sub(r'<script src="(/[^"]+)" defer></script>', lambda m: "<script>document.addEventListener('DOMContentLoaded',function(){" + (ROOT / m[1].lstrip("/")).read_text(encoding="utf-8").replace("</script", "<\\/script") + "\n})</script>", h)
    h = re.sub(r'<img [^>]*img\.shields\.io[^>]*>', "", h)  # remote badges can't load in a sample
    cache = {}
    def im(m): cache.setdefault(m[1], uri(m[1])); return cache[m[1]]
    h = re.sub(r'(?<=src=")(assets/[^"]+)', im, h)
    h = re.sub(r'(?<=")(/?assets/[^"]+?\.(?:png|jpe?g|webp))(?=")', lambda m: im(m) if (ROOT / m[1].lstrip("/")).exists() else m[1], h)
    h = re.sub(r'href="(?!https?:|#|mailto:|data:)/?([^"]*)"', lambda m: f'href="{SITE}{m[1]}"', h)
    b = OUT / "banner.svg"
    if name == "adventure" and b.exists(): h = h.replace("<!-- BANNER -->", b.read_text(encoding="utf-8"))
    h = re.sub(r"<title>.*?</title>", f"<title>February sample: {name.title()}</title>\n<meta name=\"claude:search\" content=\"626Labs home page sample, {name} theme candidate for February\">\n" , h, count=1, flags=re.S)
    h = h.replace("</title>", "</title>" , 1).replace("<body>", "<body>\n" + shim, 1)
    o = OUT / f"bundle-{name}"; o.mkdir(exist_ok=True); (o / "index.html").write_text(h, encoding="utf-8")
    print(name, round(len(h) / 1e6, 1), "MB; leftovers:", sorted(set(re.findall(r'(?:src=|url\()["\']?(/[^"\')]{1,60})', h)))[:8], sorted(set(re.findall(r'src="(https?://[^"]{1,60})', h))))
