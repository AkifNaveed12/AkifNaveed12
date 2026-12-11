"""Generate the animated SVGs used by README.md (dark + light variants).

Run from the repo root:  python tools/build_assets.py
All motion is CSS, so it switches off for visitors with prefers-reduced-motion.
"""
import base64
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

SANS = "'Inter','Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"
MONO = "'Fira Code','JetBrains Mono','Cascadia Code',Consolas,Menlo,monospace"

THEMES = {
    "dark": dict(bg0="#0B0F19", bg1="#131B36", panel="#0F1528", text="#E6EDF3", muted="#8B98B1",
                 line="#24304F", a1="#5B8BF7", a2="#8B5CF6", cyan="#22D3EE", red="#F87171",
                 redsoft="#3A1E2A", fixed="#1C2540", fixedtext="#93A1BC", dot="#1E2945"),
    "light": dict(bg0="#F8FAFD", bg1="#EDF1FF", panel="#FFFFFF", text="#0F172A", muted="#51607A",
                  line="#D3DBEA", a1="#3B63E0", a2="#7C3AED", cyan="#0E7490", red="#DC2626",
                  redsoft="#FDE8E8", fixed="#E6EBF4", fixedtext="#4B5872", dot="#DCE3F1"),
}

BASE_CSS = """
  .fade { animation: up .9s cubic-bezier(.2,.7,.2,1) both; }
  @keyframes up { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
  @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, body, css, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">\n'
            f'<title>{esc(label)}</title>\n<style>{BASE_CSS}{css}</style>\n{body}\n</svg>\n')


def grad_defs(t, gid="g"):
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{t["a1"]}"/><stop offset="1" stop-color="{t["a2"]}"/></linearGradient>')


def chip(x, y, label, t, size=15):
    w = len(label) * size * 0.56 + 28
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="34" rx="17" fill="{t["panel"]}" '
            f'fill-opacity=".6" stroke="{t["line"]}"/>'
            f'<text x="{x + 14}" y="{y + 22}" font-family="{SANS}" font-size="{size}" fill="{t["muted"]}">{esc(label)}</text>'), w


# ---------------------------------------------------------------- hero
NODES = [(780, 70), (890, 46), (1000, 92), (1120, 58), (850, 160), (1050, 196), (1080, 140), (1160, 210),
         (790, 250), (905, 268), (1025, 252), (1130, 300), (845, 356), (975, 362), (1095, 372)]


def edges():
    out = set()
    for i, (x, y) in enumerate(NODES):
        near = sorted(range(len(NODES)), key=lambda j: (NODES[j][0] - x) ** 2 + (NODES[j][1] - y) ** 2)[1:3]
        for j in near:
            out.add(tuple(sorted((i, j))))
    return sorted(out)


def hero(t, avatar_b64):
    W, H = 1200, 420
    cx, cy, r = 190, 210, 118
    css = f"""
  .node {{ animation: pulse 3.2s ease-in-out infinite; }}
  @keyframes pulse {{ 0%,100% {{ opacity: .35; }} 50% {{ opacity: 1; }} }}
  .sig {{ stroke-dasharray: 10 90; animation: travel 3.6s linear infinite; }}
  @keyframes travel {{ from {{ stroke-dashoffset: 100; }} to {{ stroke-dashoffset: 0; }} }}
  .ring {{ transform-box: fill-box; transform-origin: center; animation: spin 14s linear infinite; }}
  @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
  .glow {{ animation: breathe 5s ease-in-out infinite; }}
  @keyframes breathe {{ 0%,100% {{ opacity: .25; }} 50% {{ opacity: .5; }} }}
  .ch {{ animation: type .01s steps(1) both; }}
  @keyframes type {{ from {{ fill-opacity: 0; }} to {{ fill-opacity: 1; }} }}
  .cur {{ animation: blink 1s steps(1) infinite backwards; }}
  @keyframes blink {{ 0%,49% {{ fill-opacity: 0; }} 50%,100% {{ fill-opacity: 1; }} }}
"""
    lines, sigs = [], []
    for k, (i, j) in enumerate(edges()):
        (x1, y1), (x2, y2) = NODES[i], NODES[j]
        lines.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{t["line"]}" stroke-width="1.2"/>')
        if k % 3 == 0:
            sigs.append(f'<path class="sig" d="M{x1} {y1}L{x2} {y2}" pathLength="100" stroke="url(#g)" '
                        f'stroke-width="2.4" stroke-linecap="round" fill="none" style="animation-delay:{k * .37 % 3.6:.2f}s"/>')
    nodes = "".join(
        f'<circle class="node" cx="{x}" cy="{y}" r="{3.6 if k % 4 else 5}" fill="{t["a1"] if k % 3 else t["a2"]}" '
        f'style="animation-delay:{k * .41 % 3.2:.2f}s"/>' for k, (x, y) in enumerate(NODES))

    typed = "> now building Kairon · Flutter + Python"
    chars = "".join(f'<tspan class="ch" style="animation-delay:{1.2 + k * .045:.3f}s">{esc(c)}</tspan>'
                    for k, c in enumerate(typed))
    c1, w1 = chip(372, 338, "COMSATS Wah · Class of 2028", t)
    c2, _ = chip(372 + w1 + 12, 338, "Open to internships & research", t)

    body = f"""<defs>
  {grad_defs(t)}
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg0"]}"/><stop offset="1" stop-color="{t["bg1"]}"/></linearGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{t["dot"]}"/></pattern>
  <linearGradient id="fadeL" x1="0" y1="0" x2="1" y2="0"><stop offset=".7" stop-color="#fff" stop-opacity="0"/><stop offset=".9" stop-color="#fff"/></linearGradient>
  <mask id="netMask"><rect width="{W}" height="{H}" fill="url(#fadeL)"/></mask>
  <clipPath id="clip"><rect width="{W}" height="{H}" rx="24"/></clipPath>
  <clipPath id="face"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
  <radialGradient id="halo"><stop offset="0" stop-color="{t["a1"]}"/><stop offset="1" stop-color="{t["a2"]}" stop-opacity="0"/></radialGradient>
</defs>
<g clip-path="url(#clip)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" fill="url(#dots)" opacity=".6"/>
  <g mask="url(#netMask)">{"".join(lines)}{"".join(sigs)}{nodes}</g>
  <circle class="glow" cx="{cx}" cy="{cy}" r="{r + 46}" fill="url(#halo)"/>
  <circle cx="{cx}" cy="{cy}" r="{r + 12}" fill="none" stroke="{t["line"]}" stroke-width="1.5"/>
  <circle class="ring" cx="{cx}" cy="{cy}" r="{r + 12}" fill="none" stroke="url(#g)" stroke-width="4" stroke-linecap="round" stroke-dasharray="230 560"/>
  <circle class="ring" cx="{cx}" cy="{cy}" r="{r + 12}" fill="none" stroke="{t["cyan"]}" stroke-width="4" stroke-linecap="round" stroke-dasharray="40 750" stroke-dashoffset="-400" style="animation-duration:9s"/>
  <image href="data:image/jpeg;base64,{avatar_b64}" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" clip-path="url(#face)" preserveAspectRatio="xMidYMid slice"/>
  <text class="fade" x="372" y="118" font-family="{MONO}" font-size="16" letter-spacing="1.5" fill="{t["a1"]}">SOFTWARE ENGINEER · APPLIED AI · RESEARCH</text>
  <text class="fade" style="animation-delay:.15s" x="370" y="186" font-family="{SANS}" font-size="56" font-weight="700" letter-spacing="-1" fill="{t["text"]}">Muhammad Akif Naveed</text>
  <text class="fade" style="animation-delay:.3s" x="372" y="236" font-family="{SANS}" font-size="25" font-weight="600" fill="url(#g)">Python backends · full-stack apps · applied AI systems</text>
  <text x="372" y="296" font-family="{MONO}" font-size="18" fill="{t["muted"]}">{chars}<tspan class="cur" fill="{t["cyan"]}" style="animation-delay:{1.2 + len(typed) * .045:.2f}s"> ▌</tspan></text>
  <g class="fade" style="animation-delay:.5s">{c1}{c2}</g>
  <rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="23.5" fill="none" stroke="{t["line"]}" stroke-width="1.5"/>
</g>"""
    return svg(W, H, body, css, "Muhammad Akif Naveed — Software engineer building Python backends, full-stack apps, and applied AI systems")


# ---------------------------------------------------------------- kairon demo
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
FIXED = {0: [(100, 60, "Class")], 1: [(100, 40, "Class"), (205, 70, "Work")], 2: [(115, 65, "Class")],
         3: [(100, 50, "Work"), (230, 55, "Class")], 4: [(100, 55, "Class")], 5: [(100, 50, "Work")],
         6: [(240, 50, "Family")]}
STUDY = {0: (172, 46), 1: (152, 42), 2: (192, 46), 3: (162, 56)}
MISSED = (4, 168, 50)
MAKEUP = (5, 172, 52)


def kairon(t):
    W, H = 1200, 350
    X0, CW, GAP = 496, 90, 6
    cyc = "9s"
    css = f"""
  .missed {{ animation: miss {cyc} ease-in-out infinite; }}
  @keyframes miss {{ 0%,18% {{ fill: url(#g); stroke-opacity: 0; }} 26%,92% {{ fill: {t["redsoft"]}; stroke-opacity: 1; }} 100% {{ fill: url(#g); stroke-opacity: 0; }} }}
  .tFast {{ animation: showEarly {cyc} infinite; }}
  @keyframes showEarly {{ 0%,18% {{ opacity: 1; }} 26%,92% {{ opacity: 0; }} 100% {{ opacity: 1; }} }}
  .tMiss {{ animation: showLate {cyc} infinite; }}
  @keyframes showLate {{ 0%,18% {{ opacity: 0; }} 26%,92% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
  .sweep {{ animation: sweep {cyc} ease-in-out infinite; }}
  @keyframes sweep {{ 0%,30% {{ opacity: 0; transform: translateX(0); }} 33% {{ opacity: .9; transform: translateX(0); }}
                     50% {{ opacity: .9; transform: translateX({2 * (CW + GAP)}px); }} 54%,100% {{ opacity: 0; transform: translateX({2 * (CW + GAP)}px); }} }}
  .slot {{ animation: slot {cyc} infinite; }}
  @keyframes slot {{ 0%,48% {{ opacity: 0; }} 52%,60% {{ opacity: 1; }} 64%,100% {{ opacity: 0; }} }}
  .makeup {{ transform-box: fill-box; transform-origin: center; animation: pop {cyc} cubic-bezier(.2,.8,.3,1.2) infinite; }}
  @keyframes pop {{ 0%,58% {{ opacity: 0; transform: scale(.85); }} 66%,92% {{ opacity: 1; transform: none; }} 100% {{ opacity: 0; transform: none; }} }}
  .bar {{ transform-box: fill-box; transform-origin: left center; animation: bar {cyc} ease-out infinite; }}
  @keyframes bar {{ 0%,60% {{ transform: scaleX(.8); }} 68%,92% {{ transform: none; }} 100% {{ transform: scaleX(.8); }} }}
"""

    def col_x(d):
        return X0 + d * (CW + GAP)

    def block(d, y, h, fill, label, lc, cls="", extra=""):
        x = col_x(d)
        return (f'<g class="{cls}"><rect x="{x}" y="{y}" width="{CW}" height="{h}" rx="8" fill="{fill}" {extra}/>'
                f'<text x="{x + 9}" y="{y + 19}" font-family="{MONO}" font-size="12.5" fill="{lc}">{label}</text></g>')

    parts = []
    for d, name in enumerate(DAYS):
        x = col_x(d)
        parts.append(f'<rect x="{x}" y="96" width="{CW}" height="214" rx="10" fill="{t["bg0"]}" fill-opacity=".55"/>')
        parts.append(f'<text x="{x + CW / 2}" y="86" text-anchor="middle" font-family="{SANS}" font-size="14" '
                     f'font-weight="600" fill="{t["muted"]}">{name}</text>')
    for d, blocks in FIXED.items():
        for y, h, lab in blocks:
            parts.append(block(d, y, h, t["fixed"], lab, t["fixedtext"]))
    for d, (y, h) in STUDY.items():
        parts.append(block(d, y, h, "url(#g)", "FastAPI", "#FFFFFF"))
    d, y, h = MISSED
    x = col_x(d)
    parts.append(f'<rect class="missed" x="{x}" y="{y}" width="{CW}" height="{h}" rx="8" fill="{t["redsoft"]}" '
                 f'stroke="{t["red"]}" stroke-width="1.6" stroke-dasharray="5 4"/>'
                 f'<text class="tFast" opacity="0" x="{x + 9}" y="{y + 19}" font-family="{MONO}" font-size="12.5" fill="#FFFFFF">FastAPI</text>'
                 f'<text class="tMiss" x="{x + 9}" y="{y + 19}" font-family="{MONO}" font-size="12.5" fill="{t["red"]}">missed</text>')
    parts.append(f'<rect class="sweep" opacity="0" x="{col_x(4) + CW + GAP / 2 - 2}" y="96" width="4" height="214" rx="2" fill="{t["cyan"]}"/>')
    d, y, h = MAKEUP
    x = col_x(d)
    parts.append(f'<rect class="slot" opacity="0" x="{x}" y="{y}" width="{CW}" height="{h}" rx="8" fill="none" '
                 f'stroke="{t["cyan"]}" stroke-width="1.8" stroke-dasharray="5 4"/>')
    parts.append(f'<g class="makeup"><rect x="{x}" y="{y}" width="{CW}" height="{h}" rx="8" fill="url(#g)"/>'
                 f'<rect x="{x}" y="{y}" width="{CW}" height="{h}" rx="8" fill="none" stroke="{t["cyan"]}" stroke-width="2"/>'
                 f'<text x="{x + 9}" y="{y + 19}" font-family="{MONO}" font-size="12.5" fill="#FFFFFF">FastAPI</text>'
                 f'<text x="{x + 9}" y="{y + 36}" font-family="{MONO}" font-size="11" fill="#FFFFFF" fill-opacity=".85">make-up</text></g>')

    # weekly goal meter
    parts.append(f'<text x="{X0}" y="56" font-family="{MONO}" font-size="13" fill="{t["muted"]}">goal · FastAPI 10 h / week</text>'
                 f'<rect x="900" y="47" width="170" height="9" rx="4.5" fill="{t["fixed"]}"/>'
                 f'<rect class="bar" x="900" y="47" width="170" height="9" rx="4.5" fill="url(#g)"/>'
                 f'<text x="1084" y="56" font-family="{MONO}" font-size="13" fill="{t["text"]}">on track</text>')

    body = f"""<defs>{grad_defs(t)}
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg0"]}"/><stop offset="1" stop-color="{t["bg1"]}"/></linearGradient>
</defs>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="url(#bg)" stroke="{t["line"]}" stroke-width="1.5"/>
<rect x="474" y="24" width="702" height="302" rx="16" fill="{t["panel"]}" fill-opacity=".7" stroke="{t["line"]}"/>
<g class="fade">
  <text x="48" y="78" font-family="{MONO}" font-size="14" letter-spacing="2" fill="{t["cyan"]}">NOW BUILDING</text>
  <text x="46" y="140" font-family="{SANS}" font-size="56" font-weight="700" letter-spacing="-1" fill="{t["text"]}">Kairon</text>
  <text x="48" y="184" font-family="{SANS}" font-size="20" fill="{t["muted"]}">Plans your week, then re-plans it</text>
  <text x="48" y="212" font-family="{SANS}" font-size="20" fill="{t["muted"]}">when life gets in the way.</text>
</g>
<g class="fade" style="animation-delay:.25s">{chip(48, 248, "Flutter", t)[0]}{chip(48 + 92, 248, "Python", t)[0]}{chip(48 + 184, 248, "Excel · PDF · image · voice", t, 13)[0]}</g>
{"".join(parts)}"""
    return svg(W, H, body, css, "Kairon demo: a missed Friday FastAPI session is moved into a free Saturday gap while classes and work stay fixed")


# ---------------------------------------------------------------- section headers
SECTIONS = [("building", "01", "What I'm building"), ("projects", "02", "Selected projects"),
            ("semester", "03", "This semester"), ("research", "04", "Research"),
            ("experience", "05", "Experience"), ("stack", "06", "Stack"), ("activity", "07", "Activity")]


def header(t, num, title):
    W, H = 900, 64
    tw = len(title) * 15.6
    lx = 84 + tw + 22
    css = """
  .pulse { stroke-dasharray: 8 92; animation: travel 4s linear infinite; }
  @keyframes travel { from { stroke-dashoffset: 100; } to { stroke-dashoffset: 0; } }
"""
    body = f"""<defs>{grad_defs(t)}
  <linearGradient id="ln" gradientUnits="userSpaceOnUse" x1="{lx:.0f}" y1="0" x2="{W}" y2="0"><stop offset="0" stop-color="{t["a1"]}" stop-opacity=".7"/><stop offset="1" stop-color="{t["a2"]}" stop-opacity="0"/></linearGradient>
</defs>
<g class="fade">
  <text x="4" y="42" font-family="{MONO}" font-size="20" fill="url(#g)">{num}</text>
  <text x="44" y="42" font-family="{MONO}" font-size="20" fill="{t["line"]}">/</text>
  <text x="80" y="44" font-family="{SANS}" font-size="32" font-weight="700" letter-spacing="-.5" fill="{t["text"]}">{esc(title)}</text>
</g>
<line x1="{lx:.0f}" y1="34" x2="{W - 4}" y2="34" stroke="url(#ln)" stroke-width="1.5"/>
<path class="pulse" d="M{lx:.0f} 34H{W - 4}" pathLength="100" stroke="{t["cyan"]}" stroke-width="3" stroke-linecap="round" fill="none"/>
<circle cx="{lx:.0f}" cy="34" r="4" fill="{t["a1"]}"/>"""
    return svg(W, H, body, css, title)


# ---------------------------------------------------------------- footer
def footer(t):
    W, H = 1200, 170
    pts = [(x, 122 + 16 * math.sin(x / 95)) for x in range(0, W + 1, 20)]
    d = "M" + " L".join(f"{x} {y:.1f}" for x, y in pts)
    nodes = "".join(f'<circle class="node" cx="{x}" cy="{y:.1f}" r="3.5" fill="{t["a1"] if i % 2 else t["a2"]}" '
                    f'style="animation-delay:{i * .3:.1f}s"/>' for i, (x, y) in enumerate(pts[3::6]))
    css = """
  .sig { stroke-dasharray: 12 88; animation: travel 6s linear infinite; }
  @keyframes travel { from { stroke-dashoffset: 100; } to { stroke-dashoffset: 0; } }
  .node { animation: pulse 3s ease-in-out infinite; }
  @keyframes pulse { 0%,100% { opacity: .35; } 50% { opacity: 1; } }
"""
    body = f"""<defs>{grad_defs(t)}</defs>
<text class="fade" x="{W / 2}" y="62" text-anchor="middle" font-family="{SANS}" font-size="28" font-weight="600" fill="url(#g)">Don't just study software. Engineer intelligence.</text>
<path d="{d}" stroke="{t["line"]}" stroke-width="1.5" fill="none"/>
<path class="sig" d="{d}" pathLength="100" stroke="url(#g)" stroke-width="3" stroke-linecap="round" fill="none"/>
{nodes}"""
    return svg(W, H, body, css, "Don't just study software. Engineer intelligence.")


def main():
    avatar = base64.b64encode((ASSETS / "avatar.jpg").read_bytes()).decode()
    for mode, t in THEMES.items():
        files = {f"hero-{mode}.svg": hero(t, avatar), f"kairon-{mode}.svg": kairon(t), f"footer-{mode}.svg": footer(t)}
        for slug, num, title in SECTIONS:
            files[f"h-{slug}-{mode}.svg"] = header(t, num, title)
        for name, content in files.items():
            (ASSETS / name).write_text(content, encoding="utf-8")
    print("wrote", len(list(ASSETS.glob("*.svg"))), "svgs")


if __name__ == "__main__":
    main()
