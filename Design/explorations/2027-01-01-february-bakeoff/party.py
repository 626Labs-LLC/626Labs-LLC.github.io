"""Turn six of the lab's apps into characters, as SVG: python party.py > party.svg

The kit is Este's. Eyes, gloves, sneakers, proportions and the pose angles come
from the SpriteSheet app (CharacterKit.kt: one picture in, sixteen poses out).
How they behave (walk, dodge, tire, nap, always catchable) comes from
Sanduhr's Desk Launcher spec, sections 6 and 7. This draws them as vectors so
they stay sharp at any size; the poses are CSS classes in the theme's home shell.

Feet stand on y=0. u is one pixel of a 48 px cell.
"""
I = "#231A4D"; u = 2.5
K = f'stroke="{I}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"'
KITS = {  # limb, hand, shoe, sole, eyes, iris
    "hose": ("#15161a", "#fff", "#e0323c", "#fff", "googly", None),
    "626": ("#22d3ee", "#22d3ee", "#ec4899", "#fff", "googly", None),
    "iris": ("#f4f4f6", "#fff", "#22d3ee", "#fff", "iris", "#14b8a6"),
    "bean": ("#26304a", "#26304a", "#ec4899", "#831843", "bean", "#7c3aed"),
    "boots": ("#f1f1f1", "#f1f1f1", "#7a4a2a", "#3b2414", "googly", None),
    "minimal": ("#1d2230", "#fff", "#f5b301", "#fff", "googly", None),
}
# id, name, page, kit, half width, body height, face y (from the body's top), art (drawn from 0,0 = body top center)
PARTY = [
    ("rororo", "RoRoRo", "/rororo.html", "hose", 36, 74, .58,
     f'<path d="M0 0L36 15V59L0 74L-36 59V15z" fill="#17D4FA" {K}/><path d="M-36 30L0 45L36 30V45L0 60L-36 45z" fill="#F22F89"/><path d="M0 0L36 15L0 30L-36 15z" fill="#7FEBFF" {K}/><path d="M-36 15V59L0 74L36 59V15" fill="none" {K}/>'),
    ("sanduhr", "Sanduhr Desk", "/sanduhr/", "iris", 33, 78, .5,
     f'<path d="M-26 6H26C26 28 9 30 9 39S26 50 26 72H-26C-26 50-9 48-9 39S-26 28-26 6z" fill="#fff" {K}/><path d="M-20 16H20C17 27 6 30 0 35C-6 30-17 27-20 16z" fill="#17D4FA"/><path d="M-22 69C-19 56-8 55 0 48C8 55 19 56 22 69z" fill="#F22F89"/><rect x="-33" y="-2" width="66" height="11" rx="5.5" fill="#FFD83D" {K}/><rect x="-33" y="69" width="66" height="11" rx="5.5" fill="#FFD83D" {K}/>'),
    ("rtclickpng", "Right Click PNG", "/rtclickpng.html", "626", 29, 74, .5,
     f'<path d="M-23 0H11L29 18V68q0 6-6 6H-23q-6 0-6-6V6q0-6 6-6z" fill="#fff" {K}/><path d="M11 0V18H29z" fill="#F22F89" {K}/>'),
    ("terminal-626", "Terminal 626", "/terminal-626/", "minimal", 43, 62, .6,
     f'<rect x="-43" y="0" width="86" height="62" rx="9" fill="#3A2E7A" {K}/><path d="M-43 15V9q0-9 9-9H34q9 0 9 9v6z" fill="#FFF1B8" {K}/><circle cx="-33" cy="8" r="2.6" fill="#F22F89"/><circle cx="-24" cy="8" r="2.6" fill="#FFB020"/><circle cx="-15" cy="8" r="2.6" fill="#2E9E52"/>'),
    ("mod-launcher", "626 Mod Launcher", "/mod-launcher.html", "boots", 42, 48, .5,
     f'<rect x="-42" y="0" width="84" height="48" rx="24" fill="#FF8A3D" {K}/><path d="M-22 7H22" stroke="#FFC79B" stroke-width="5" stroke-linecap="round"/>'),
    ("celestia", "Celestia 3", "https://celestia.626labs.dev", "bean", 40, 76, .52,
     f'<path d="M0 0L12 24L40 30L20 48L25 76L0 62L-25 76L-20 48L-40 30L-12 24z" fill="#FFD83D" {K}/>'),
]
def character(pid, name, href, kit, hw, bh, fy, art):
    limb, hand, shoe, sole, eyes, iris = KITS[kit]; leg = 9 * u; top = -(leg + bh) + 3; o = []
    def line(y2, w): return f'<path d="M0 0V{y2:g}" stroke="{I}" stroke-width="{w+4.5:g}" stroke-linecap="round"/><path d="M0 0V{y2:g}" stroke="{limb}" stroke-width="{w:g}" stroke-linecap="round"/>'
    for side, x in (("l", -hw * .38), ("r", hw * .38)):
        s = -1 if side == "l" else 1
        o.append(f'<g transform="translate({x:.1f} {-leg:g})"><g class="leg {side}">{line(leg-5, 5.5)}<path d="M{s*3-9:g} {leg:g}v-3a9 6.5 0 0 1 18 0v3z" fill="{shoe}" {K}/><path d="M{s*3-8:g} {leg-.6:g}h16" stroke="{sole}" stroke-width="2.6"/></g></g>')
    for side, x in (("l", -hw + 4), ("r", hw - 4)):
        o.append(f'<g transform="translate({x:g} {top+bh*.55:g})"><g class="arm {side}">{line(7.5*u, 5)}<circle cy="{7.5*u+2:g}" r="6" fill="{hand}" {K}/></g></g>')
    o.append(f'<g transform="translate(0 {top:g})">{art}</g>')
    er = 9.2; gap = 10.6; cy = top + bh * fy; my = cy + er + 7.5; f = []
    f.append('<g class="open">' + "".join(
        (f'<ellipse cx="{s*gap}" cy="{cy:g}" rx="{er-1.2}" ry="{er+1.6}" fill="#fff" stroke="{I}" stroke-width="2.6"/><ellipse class="pupil" cx="{s*gap}" cy="{cy+1:g}" rx="5" ry="7.4" fill="{iris}"/><circle class="pupil" cx="{s*gap-1.6}" cy="{cy-2.4:g}" r="2.1" fill="#fff"/>' if eyes == "bean" else
         f'<circle cx="{s*gap}" cy="{cy:g}" r="{er}" fill="#fff" stroke="{I}" stroke-width="2.6"/>' + (f'<circle class="pupil" cx="{s*gap}" cy="{cy+1:g}" r="6" fill="{iris}"/>' if iris else "") + f'<circle class="pupil" cx="{s*gap}" cy="{cy+1:g}" r="{3.2 if iris else 4.3}" fill="#15161a"/><circle class="pupil" cx="{s*gap-1.8}" cy="{cy-1:g}" r="1.5" fill="#fff"/>')
        for s in (-1, 1)) + "</g>")
    halo = lambda d, w=3.4: f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w+4}" stroke-linecap="round" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="{I}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    f.append('<g class="shut">' + halo(" ".join(f"M{s*gap-6:g} {cy:g}q6 6 12 0" for s in (-1, 1))) + "</g>")
    f.append('<g class="glad">' + halo(" ".join(f"M{s*gap-6:g} {cy+3:g}q6-8 12 0" for s in (-1, 1))) + "</g>")
    f.append('<g class="smile">' + halo(f"M-5.5 {my:g}q5.5 5.5 11 0", 3) + "</g>")
    f.append(f'<path class="grin" d="M-8 {my-1:g}h16q-1.5 9-8 9t-8-9z" fill="#F22F89" stroke="{I}" stroke-width="3" stroke-linejoin="round"/>')
    f.append('<g class="wobble">' + halo(f"M-7 {my+2:g}q3.5-4 7 0t7 0", 3) + "</g>")
    o.append("".join(f)); ty = top - 15
    return (f'<a class="spr" href="{href}" aria-label="{name}" data-hw="{hw}"><g class="body"><g class="sway">{"".join(o)}</g></g>'
            f'<text class="tag" y="{ty:g}" aria-hidden="true">{name}</text><text class="zzz" x="{hw-4}" y="{top+6:g}" aria-hidden="true">z z</text>'
            f'<rect x="{-hw-14}" y="{top-6:g}" width="{2*hw+28}" height="{-top+10:g}" fill="transparent"/></a>')
if __name__ == "__main__":
    print('<g class="party">\n' + "\n".join(f'<g class="at" transform="translate({x} 624)">{character(*p)}</g>' for x, p in zip((90, 330, 500, 940, 1130, 1340), PARTY)) + "\n</g>")
