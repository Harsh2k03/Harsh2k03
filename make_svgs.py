"""Builds the animated SVGs for the GitHub profile README (assets/*.svg).

Style matches harsh2k03.github.io: dark ground, gold accent, Archivo / DM Sans / JetBrains Mono.
GitHub READMEs allow no scripts or CSS, but SVG images keep their own CSS and SMIL animation,
so every animated part of the profile is an SVG. Fonts are subset and embedded as data URIs
because an SVG shown through <img> cannot load web fonts.
Run: python make_svgs.py
"""
import base64, io, random
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
FONTS = HERE.parent / "Resume_Designed" / "fonts"
OUT = HERE / "assets"
OUT.mkdir(exist_ok=True)

BG, BG2, LINE, LINE2 = "#0A0A09", "#131311", "#2A2823", "#3A372F"
INK, INK2, MUTE = "#F3F0E8", "#C9C4B6", "#9C978A"
GOLD, SAGE, ROSE = "#F6C343", "#86B9A5", "#D98C7A"
FILES = {("A", 900): "Archivo-900.woff", ("A", 800): "Archivo-800.woff", ("D", 400): "DMSans-400.woff",
         ("D", 700): "DMSans-700.woff", ("M", 400): "JetBrainsMono-400.woff"}
_metrics = {}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def width(fam, wt, text, size, spacing=0.0):
    key = (fam, wt)
    if key not in _metrics:
        f = TTFont(FONTS / FILES[key])
        _metrics[key] = (f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    cmap, hmtx, upm = _metrics[key]
    return sum(hmtx[cmap.get(ord(c), cmap[ord("?")])][0] for c in text) * size / upm + spacing * len(text)


def faces(texts):
    """texts: {(family, weight): text used}. Returns @font-face rules with subset fonts."""
    out = []
    for (fam, wt), text in texts.items():
        f = TTFont(FONTS / FILES[(fam, wt)])
        o = subset.Options(); o.flavor = "woff"; o.layout_features = ["kern"]; o.name_IDs = []
        s = subset.Subsetter(o); s.populate(text=text + " ?"); s.subset(f)
        buf = io.BytesIO(); f.flavor = "woff"; f.save(buf)
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{wt};src:url(data:font/woff;base64,"
                   f"{base64.b64encode(buf.getvalue()).decode()}) format('woff')}}")
    return "\n".join(out)


def wrap(text, fam, wt, size, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if width(fam, wt, t, size) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + [cur]


REDUCE = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
FB = {"A": "'Arial Black',Arial,sans-serif", "D": "'Segoe UI',Helvetica,Arial,sans-serif", "M": "ui-monospace,Consolas,monospace"}


def font(fam, wt, size, fill, extra=""):
    return f"font:{wt} {size}px {fam},{FB[fam]};fill:{fill};{extra}"


def svg(w, h, title, style, body, fonts_used):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">'
            f'<title>{esc(title)}</title><defs><style>\n{faces(fonts_used)}\n{style}\n{REDUCE}\n</style></defs>'
            f'<rect width="{w}" height="{h}" rx="20" fill="{BG}"/><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="20" fill="none" stroke="{LINE}"/>'
            f'{body}</svg>\n')


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"{name:16} {len(content) / 1024:5.0f} KB")


# =====================================================================  banner
def banner():
    EYE = "OPEN TO DATA SCIENCE ROLES & INTERNSHIPS · 2027"
    NAME = "HARSH MISTRY"
    ROLES = ["Data Scientist", "Machine Learning Engineer", "Computer Vision Researcher"]
    TAG = ["Building ML and computer vision models that stay", "reliable on real-world data."]
    META = "M.Tech Data Science · MIT-WPU, Pune · 2025–2027"
    HUD = ["FEATURE SPACE · 4 CLASSES", "DOMAIN SHIFT", "ALIGNED", "training site", "unseen site"]

    # name: one <text> per letter so each can rise on its own
    x, letters = 52.0, []
    for i, ch in enumerate(NAME):
        if ch != " ":
            letters.append(f'<text class="nm" x="{x:.1f}" y="166" style="animation-delay:{.15 + i * .05:.2f}s">{ch}</text>')
        x += width("A", 900, ch, 78, .5)
    dot_x = x + 4

    # roles: typed out with a caret, using SMIL on a clip rect (works inside <img>)
    roles, defs = [], []
    for i, r in enumerate(ROLES):
        w = width("A", 800, r, 32) + 6
        begin = [-1, 2, 5][i]
        kt = "0;0.1;0.28;0.32;1"
        defs.append(f'<clipPath id="rc{i}"><rect x="56" y="180" height="46" width="0">'
                    f'<animate attributeName="width" values="0;{w:.0f};{w:.0f};0;0" keyTimes="{kt}" dur="9s" begin="{begin}s" repeatCount="indefinite"/></rect></clipPath>')
        roles.append(f'<text class="role" x="56" y="215" clip-path="url(#rc{i})">{r}</text>'
                     f'<rect class="caret" x="58" y="187" width="3" height="34" fill="{GOLD}" opacity="0">'
                     f'<animate attributeName="x" values="58;{58 + w:.0f};{58 + w:.0f};58;58" keyTimes="{kt}" dur="9s" begin="{begin}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values="1;1;1;0;0" keyTimes="0;0.1;0.28;0.33;1" calcMode="discrete" dur="9s" begin="{begin}s" repeatCount="indefinite"/></rect>')

    # feature space
    PX, PY, PW, PH = 760, 40, 400, 320
    COLORS = [GOLD, INK, SAGE, ROSE]
    CENT = [(.3, .36), (.7, .34), (.32, .7), (.7, .68)]
    SHIFT = [(.14, .1), (-.13, .13), (.14, -.12), (-.13, -.12)]
    rnd = random.Random(7)
    dots, rings, glows = [], [], []
    for c, (cx, cy) in enumerate(CENT):
        glows.append(f'<circle class="glow" style="animation-delay:{c * .7:.1f}s" cx="{PX + cx * PW:.1f}" cy="{PY + cy * PH:.1f}" r="64" fill="url(#gl{c})"/>')
        rp = []
        for k in range(34):
            x0, y0 = PX + (cx + rnd.gauss(0, .05)) * PW, PY + (cy + rnd.gauss(0, .05)) * PH
            anim = f'class="f{k % 3}" style="animation-delay:-{rnd.uniform(0, 4):.2f}s"'
            if k % 2 == 0:
                dots.append(f'<circle {anim} cx="{x0:.1f}" cy="{y0:.1f}" r="3.4" fill="{COLORS[c]}"/>')
            else:
                rp.append(f'<circle {anim} cx="{x0:.1f}" cy="{y0:.1f}" r="3.4" fill="none" stroke="{COLORS[c]}" stroke-width="1.4"/>')
        rings.append(f'<g class="u" style="--dx:{SHIFT[c][0] * PW:.1f}px;--dy:{SHIFT[c][1] * PH:.1f}px">' + "".join(rp) + "</g>")
    grid = "".join(f'<line x1="{PX + i * PW / 8:.1f}" y1="{PY}" x2="{PX + i * PW / 8:.1f}" y2="{PY + PH}"/>' for i in range(1, 8)) + \
           "".join(f'<line x1="{PX}" y1="{PY + i * PH / 8:.1f}" x2="{PX + PW}" y2="{PY + i * PH / 8:.1f}"/>' for i in range(1, 8))
    grads = "".join(f'<radialGradient id="gl{c}"><stop offset="0" stop-color="{col}" stop-opacity=".18"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
                    for c, col in enumerate(COLORS))
    grads += f'<linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity="0"/><stop offset=".85" stop-color="{GOLD}" stop-opacity=".22"/><stop offset="1" stop-color="{GOLD}" stop-opacity=".9"/></linearGradient>'

    style = f"""
.eb{{{font("M", 400, 14, GOLD, "letter-spacing:2.2px;animation:fade .8s .1s both")}}}
.eline{{transform-box:fill-box;transform-origin:left;animation:grow .8s both}}
.nm{{{font("A", 900, 78, INK)}animation:rise .9s cubic-bezier(.2,.8,.2,1) both}}
.ndot{{transform-box:fill-box;transform-origin:center;animation:pop .5s 1s both}}
.role{{{font("A", 800, 32, GOLD)}}}
.caret{{animation:blink .9s steps(1) infinite}}
.tg{{{font("D", 400, 19, INK2)}animation:fade .9s .8s both}}
.mt{{{font("D", 400, 15, MUTE)}animation:fade .9s 1s both}}
.hud{{{font("M", 400, 11, MUTE, "letter-spacing:1.6px")}}}
.ph{{{font("M", 400, 11, GOLD, "letter-spacing:1.6px")}}}
.lg{{{font("M", 400, 11, MUTE)}}}
.grid line{{stroke:{INK};stroke-opacity:.05}}
.u{{animation:adapt 8s cubic-bezier(.6,0,.3,1) infinite}}
.f0{{animation:f0 3.6s ease-in-out infinite alternate}}.f1{{animation:f1 4.4s ease-in-out infinite alternate}}.f2{{animation:f2 5s ease-in-out infinite alternate}}
.glow{{animation:pulse 4s ease-in-out infinite alternate}}
.scan{{animation:scan 8s cubic-bezier(.5,0,.5,1) infinite}}
.p0{{animation:p0 8s infinite}}.p1{{animation:p1 8s infinite}}
.panel{{animation:fade 1s .3s both}}
@keyframes rise{{from{{transform:translateY(34px);opacity:0}}to{{transform:none;opacity:1}}}}
@keyframes fade{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes pop{{0%{{transform:scale(0)}}70%{{transform:scale(1.35)}}100%{{transform:scale(1)}}}}
@keyframes blink{{50%{{fill-opacity:0}}}}
@keyframes adapt{{0%,38%{{transform:translate(var(--dx),var(--dy))}}50%,88%{{transform:none}}100%{{transform:translate(var(--dx),var(--dy))}}}}
@keyframes f0{{to{{transform:translate(3px,-2.5px)}}}}@keyframes f1{{to{{transform:translate(-2.5px,3px)}}}}@keyframes f2{{to{{transform:translate(2px,2.5px)}}}}
@keyframes pulse{{from{{opacity:.55}}to{{opacity:1}}}}
@keyframes scan{{0%,34%{{transform:translateX(-80px);opacity:0}}36%{{opacity:1}}52%{{transform:translateX({PW}px);opacity:1}}54%,100%{{transform:translateX({PW}px);opacity:0}}}}
@keyframes p0{{0%,40%{{opacity:1}}48%,90%{{opacity:0}}98%,100%{{opacity:1}}}}
@keyframes p1{{0%,40%{{opacity:0}}48%,90%{{opacity:1}}98%,100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.p1{{opacity:0}}}}"""
    body = f"""<defs>{grads}<clipPath id="pc"><rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="18"/></clipPath>{"".join(defs)}</defs>
<line class="eline" x1="56" y1="78" x2="82" y2="78" stroke="{GOLD}" stroke-width="1.5"/>
<text class="eb" x="94" y="83">{esc(EYE)}</text>
{"".join(letters)}
<rect class="ndot" x="{dot_x:.1f}" y="151" width="13" height="13" fill="{GOLD}"/>
{"".join(roles)}
<text class="tg" x="56" y="268">{TAG[0]}</text><text class="tg" x="56" y="294">{TAG[1]}</text>
<line x1="56" y1="330" x2="660" y2="330" stroke="{LINE}"/>
<text class="mt" x="56" y="358">{META}</text>
<g class="panel">
<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="18" fill="{BG2}" stroke="{LINE}"/>
<g clip-path="url(#pc)"><g class="grid">{grid}</g>{"".join(glows)}{"".join(dots)}{"".join(rings)}
<rect class="scan" x="{PX - 80}" y="{PY}" width="80" height="{PH}" fill="url(#scan)"/></g>
<text class="hud" x="{PX + 18}" y="{PY + 26}">{HUD[0]}</text>
<text class="ph p0" x="{PX + PW - 18}" y="{PY + 26}" text-anchor="end">{HUD[1]}</text>
<text class="ph p1" x="{PX + PW - 18}" y="{PY + 26}" text-anchor="end">{HUD[2]}</text>
<circle cx="{PX + 22}" cy="{PY + PH - 20}" r="4" fill="{INK2}"/><text class="lg" x="{PX + 32}" y="{PY + PH - 16}">{HUD[3]}</text>
<circle cx="{PX + 140}" cy="{PY + PH - 20}" r="4" fill="none" stroke="{INK2}" stroke-width="1.4"/><text class="lg" x="{PX + 150}" y="{PY + PH - 16}">{HUD[4]}</text>
</g>"""
    used = {("A", 900): NAME, ("A", 800): "".join(ROLES), ("D", 400): "".join(TAG) + META, ("M", 400): EYE + "".join(HUD)}
    save("banner.svg", svg(1200, 400, "Harsh Mistry: Data Scientist, Machine Learning Engineer, Computer Vision Researcher", style, body, used))


# =====================================================================  section headers
def header(name, label, title):
    tw = width("A", 800, title, 44) + 10
    style = f"""
.eb{{{font("M", 400, 14, GOLD, "letter-spacing:2.4px;animation:fade .7s .3s both")}}}
.eline{{transform-box:fill-box;transform-origin:left;animation:grow .7s both}}
.tt{{{font("A", 800, 44, INK, "letter-spacing:-.6px")}animation:wipe 1s .35s cubic-bezier(.2,.8,.2,1) both}}
@keyframes wipe{{from{{clip-path:inset(-20px 100% -20px 0);transform:translateX(-10px)}}to{{clip-path:inset(-20px -20px -20px 0);transform:none}}}}
.rule{{transform-box:fill-box;transform-origin:left;animation:grow 1.4s .6s cubic-bezier(.2,.8,.2,1) both}}
.shine{{animation:shine 6s 2s ease-in-out infinite}}
@keyframes fade{{from{{opacity:0;transform:translateX(-8px)}}to{{opacity:1;transform:none}}}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes shine{{0%{{transform:translateX(-140px)}}40%,100%{{transform:translateX(1200px)}}}}"""
    body = f"""<defs>
<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity="0"/><stop offset=".5" stop-color="{GOLD}" stop-opacity=".9"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>
<clipPath id="rl"><rect x="40" y="128" width="1120" height="2"/></clipPath></defs>
<line class="eline" x1="40" y1="40" x2="66" y2="40" stroke="{GOLD}" stroke-width="1.5"/>
<text class="eb" x="78" y="45">{esc(label)}</text>
<text class="tt" x="38" y="104">{esc(title)}</text>
<rect class="rule" x="40" y="128" width="1120" height="1" fill="{LINE2}"/>
<g clip-path="url(#rl)"><rect class="shine" x="0" y="127" width="140" height="3" fill="url(#sh)"/></g>"""
    save(f"h-{name}.svg", svg(1200, 150, f"{label}: {title}", style, body, {("M", 400): label, ("A", 800): title}))


# =====================================================================  stats (odometer)
def stats():
    S = [("33,800+", ["images in my cross-facility", "waste-sorting benchmark"]),
         ("54,305", ["leaf images curated", "from 14 crops"]),
         ("0.917", ["Dice for crack segmentation", "on unseen source photos"]),
         ("47", ["Google Cloud skill badges,", "including BigQuery ML"])]
    W, H, gap, cw = 1200, 200, 16, (1200 - 2 * 24 - 3 * 16) / 4
    size, lh = 50, 58
    dw = max(width("A", 900, d, size) for d in "0123456789")
    body, style_rules, still = [], [], []
    col = 0
    for i, (num, lab) in enumerate(S):
        x0 = 24 + i * (cw + gap)
        body.append(f'<g class="card" style="animation-delay:{i * .12:.2f}s"><rect x="{x0:.1f}" y="24" width="{cw:.1f}" height="152" rx="16" fill="{BG2}" stroke="{LINE}"/>')
        x = x0 + 22
        for j, ch in enumerate(num):
            if ch.isdigit():
                d = int(ch)
                strip = "".join(f'<text class="num" x="{x + dw / 2:.1f}" y="{88 + k * lh}" text-anchor="middle">{k % 10}</text>' for k in range(20))
                target = (10 + d) * lh
                body.append(f'<g clip-path="url(#sc{i})"><g class="od c{col}">{strip}</g></g>')
                style_rules.append(f".c{col}{{animation:od{col} 12s {.2 + i * .15 + j * .08:.2f}s cubic-bezier(.2,.8,.2,1) infinite}}"
                                   f"@keyframes od{col}{{0%{{transform:translateY(0)}}18%,90%{{transform:translateY(-{target}px)}}100%{{transform:translateY(-{target}px);opacity:0}}}}")
                still.append(f".c{col}{{transform:translateY(-{target}px)}}")
                col += 1
                x += dw
            else:
                body.append(f'<text class="num" x="{x:.1f}" y="88">{esc(ch)}</text>')
                x += width("A", 900, ch, size)
        body.append(f'<defs><clipPath id="sc{i}"><rect x="{x0 + 10:.1f}" y="40" width="{cw - 20:.1f}" height="60"/></clipPath></defs>')
        body.append("".join(f'<text class="lab" x="{x0 + 22:.1f}" y="{130 + n * 22}">{esc(t)}</text>' for n, t in enumerate(lab)) + "</g>")
    style = f"""
.num{{{font("A", 900, size, GOLD)}}}
.lab{{{font("D", 400, 16, INK2)}}}
.card{{animation:up .8s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
""" + "\n".join(style_rules) + "@media (prefers-reduced-motion:reduce){" + "".join(still) + "}"
    used = {("A", 900): "0123456789,.+", ("D", 400): "".join("".join(l) for _, l in S)}
    save("stats.svg", svg(W, H, "33,800+ images benchmarked; 54,305 leaf images; 0.917 Dice; 47 Google Cloud skill badges", style, "".join(body), used))


# =====================================================================  generalization-gap chart
def gap():
    panels = [
        ("PLANT DISEASE · WEIGHTED F1 · 14 CROPS", [
            ("Random train/test split", "EfficientNet-B4, ResNet-50, VGG-16", .948, .998, INK2, "0.948–0.998"),
            ("Species held out of training", "same three models", .347, .459, ROSE, "0.347–0.459"),
            ("50-shot fine-tuning", "ResNet-50", 0, .905, GOLD, "0.905")],
         ["Lesion-crop classification added +12.6 F1 points", "(p = 0.004, 3 seeds)."]),
        ("WASTESORTBENCH · MACRO-F1 AT UNSEEN PLANT", [
            ("Baseline at the unseen plant", "DINOv2-B", 0, .33, ROSE, "0.33"),
            ("Appearance-robust recipe", "zero labels from the plant", 0, .46, GOLD, "0.46")],
         ["Across held-out sites, 7 baselines lose 9–48 macro-F1", "points; the recipe improves every site by 9.0–13.7."]),
    ]
    W, H = 1200, 470
    pw = (W - 3 * 24) / 2
    body, txt_d, txt_m, n = [], "", "", 0
    for p, (title, rows, note) in enumerate(panels):
        x0 = 24 + p * (pw + 24)
        bx, bw = x0 + 26, pw - 52
        body.append(f'<rect x="{x0:.1f}" y="24" width="{pw:.1f}" height="{H - 48}" rx="16" fill="{BG2}" stroke="{LINE}"/>')
        body.append(f'<text class="hd" x="{x0 + 26:.1f}" y="62">{esc(title)}</text>')
        txt_m += title
        top, step = 92, 84
        gy0, gy1 = top + 4, top + step * 3 - 10
        for t in range(5):
            gx = bx + bw * t / 4
            body.append(f'<line x1="{gx:.1f}" y1="{gy0}" x2="{gx:.1f}" y2="{gy1}" stroke="{LINE}" />')
            lab = ["0", "0.25", "0.50", "0.75", "1.0"][t]
            anchor = "start" if t == 0 else "end" if t == 4 else "middle"
            body.append(f'<text class="ax" x="{gx:.1f}" y="{gy1 + 18}" text-anchor="{anchor}">{lab}</text>')
            txt_m += lab
        for r, (lab, sub, lo, hi, colr, val) in enumerate(rows):
            y = top + r * step
            body.append(f'<text class="rl" x="{bx:.1f}" y="{y + 16}">{esc(lab)}</text><text class="rs" x="{bx + width("D", 700, lab, 15) + 10:.1f}" y="{y + 16}">{esc(sub)}</text>')
            txt_d += lab + sub
            x1, x2 = bx + bw * lo, bx + bw * hi
            delay = .3 + n * .25
            body.append(f'<rect class="bar" style="animation-delay:{delay:.2f}s" x="{x1:.1f}" y="{y + 28}" width="{max(x2 - x1, 6):.1f}" height="22" rx="{11 if lo else 5}" fill="{colr}"/>')
            if hi > .8 and lo == 0:
                body.append(f'<text class="vl in" style="animation-delay:{delay + .8:.2f}s" x="{x2 - 10:.1f}" y="{y + 44}" text-anchor="end">{val}</text>')
            elif hi > .8:
                body.append(f'<text class="vl" style="animation-delay:{delay + .8:.2f}s" x="{x1 - 10:.1f}" y="{y + 44}" text-anchor="end">{val}</text>')
            else:
                body.append(f'<text class="vl" style="animation-delay:{delay + .8:.2f}s" x="{x2 + 10:.1f}" y="{y + 44}">{val}</text>')
            txt_m += val
            n += 1
        for k, line in enumerate(note):
            body.append(f'<text class="nt" x="{bx:.1f}" y="{H - 70 + k * 20}">{esc(line)}</text>')
            txt_d += line
    style = f"""
.hd{{{font("M", 400, 12, GOLD, "letter-spacing:1.8px")}}}
.ax{{{font("M", 400, 11, MUTE)}}}
.rl{{{font("D", 700, 15, INK)}}}
.rs{{{font("D", 400, 14, MUTE)}}}
.nt{{{font("D", 400, 14, MUTE)}}}
.vl{{{font("M", 400, 13, INK)}animation:vl 10s infinite}}
.vl.in{{fill:{BG}}}
.bar{{transform-box:fill-box;transform-origin:left;animation:bar 10s cubic-bezier(.2,.8,.2,1) infinite}}
@keyframes bar{{0%{{transform:scaleX(0)}}12%,92%{{transform:scaleX(1);opacity:1}}100%{{transform:scaleX(1);opacity:0}}}}
@keyframes vl{{0%,4%{{opacity:0}}10%,92%{{opacity:1}}100%{{opacity:0}}}}"""
    used = {("M", 400): txt_m, ("D", 700): "".join(r[0] for _, rows, _ in panels for r in rows), ("D", 400): txt_d}
    save("gap.svg", svg(W, H, "Generalization gap: plant disease weighted F1 falls from 0.948–0.998 to 0.347–0.459 on held-out species and recovers to 0.905 with 50-shot fine-tuning; WasteSortBench plant macro-F1 rises from 0.33 to 0.46 with zero plant labels",
                        style, "".join(body), used))


# =====================================================================  skills
def skills():
    G = [("Machine learning & analysis", ["Python", "SQL", "Regression", "Classification", "Feature engineering", "Model evaluation", "EDA", "Significance testing", "Tableau"]),
         ("Deep learning, CV & NLP", ["CNNs", "Vision Transformers", "DINOv2", "Transfer learning", "Segmentation", "Domain adaptation", "Grad-CAM", "LLMs", "LangChain", "Hugging Face", "Speech recognition"]),
         ("Libraries, tools & cloud", ["PyTorch", "TensorFlow / Keras", "scikit-learn", "pandas", "NumPy", "OpenCV", "Matplotlib", "Seaborn", "MLflow", "Flask", "Gradio", "Git", "Google Cloud"])]
    W, pad, colgap = 1200, 24, 18
    cw = (W - 2 * pad - 2 * colgap) / 3
    body, idx, maxy = [], 0, 0
    total = sum(len(c) for _, c in G)
    period = total * .32
    for gi, (title, chips) in enumerate(G):
        x0 = pad + gi * (cw + colgap)
        body.append(f'<text class="gt" x="{x0 + 22:.1f}" y="{pad + 44}">{esc(title)}</text>')
        x, y = x0 + 22, pad + 66
        for c in chips:
            w = width("D", 400, c, 15) + 26
            if x + w > x0 + cw - 18:
                x, y = x0 + 22, y + 44
            d_in = .2 + idx * .045
            body.append(f'<g class="chip" style="animation-delay:{d_in:.2f}s">'
                        f'<rect class="cr" style="animation-delay:{1.5 + idx * .32:.2f}s" x="{x:.1f}" y="{y}" width="{w:.1f}" height="34" rx="9"/>'
                        f'<text class="ct" style="animation-delay:{1.5 + idx * .32:.2f}s" x="{x + 13:.1f}" y="{y + 22}">{esc(c)}</text></g>')
            x += w + 9
            idx += 1
        maxy = max(maxy, y + 34)
    H = maxy + pad + 22
    cards = "".join(f'<rect x="{pad + g * (cw + colgap):.1f}" y="{pad}" width="{cw:.1f}" height="{H - 2 * pad}" rx="16" fill="{BG2}" stroke="{LINE}"/>' for g in range(3))
    style = f"""
.gt{{{font("A", 800, 21, INK)}}}
.ct{{{font("D", 400, 15, INK)}animation:ct {period:.1f}s infinite}}
.cr{{fill:{BG2};stroke:{LINE2};animation:cr {period:.1f}s infinite}}
.chip{{animation:pop .5s cubic-bezier(.2,.8,.2,1.4) both}}
@keyframes pop{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
@keyframes cr{{0%,{100 * 1.6 / period:.1f}%{{stroke:{GOLD};fill:#2a2412}}{100 * 3.2 / period:.1f}%,100%{{stroke:{LINE2};fill:{BG2}}}}}
@keyframes ct{{0%,{100 * 1.6 / period:.1f}%{{fill:{GOLD}}}{100 * 3.2 / period:.1f}%,100%{{fill:{INK}}}}}"""
    used = {("A", 800): "".join(t for t, _ in G), ("D", 400): "".join("".join(c) for _, c in G)}
    save("skills.svg", svg(W, int(H), "Skills: " + "; ".join(t + ": " + ", ".join(c) for t, c in G), style, cards + "".join(body), used))


banner()
header("about", "ABOUT", "Models that hold up outside the lab")
header("research", "RESEARCH", "The generalization gap, measured")
header("work", "PROJECTS", "Selected work")
header("skills", "SKILLS", "What I work with")
header("contact", "CONTACT", "Let's talk")
stats()
gap()
skills()
