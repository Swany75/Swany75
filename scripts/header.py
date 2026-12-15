#!/usr/bin/env python3
"""Generate img/header.svg: one terminal window in the style of my zsh + powerlevel10k.

    python3 scripts/header.py

Hack Nerd Font Mono (Regular + Bold) is subset to the glyphs actually used and
embedded as base64 woff2, because GitHub shows the SVG through <img>, which
cannot load external fonts. Needs fonttools + brotli and the Hack Nerd Font
installed (override the paths with HACK_REGULAR / HACK_BOLD).
"""
import base64, html, io, os, re
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "img", "header.svg")
FONTS = {
    400: os.environ.get("HACK_REGULAR", "/usr/share/fonts/Hack/HackNerdFontMono-Regular.ttf"),
    700: os.environ.get("HACK_BOLD", "/usr/share/fonts/Hack/HackNerdFontMono-Bold.ttf"),
}

# The SWANY figlet art (ANSI Shadow drawn as geometry) is kept from the current file.
m = re.search(r'(<g fill="url\(#(?:g|wave)\)">.*?</g>)\s*(<path d=.*?/>)', open(OUT).read(), re.S)
ART = m.group(1) + "\n    " + m.group(2)

e = html.escape
W, CW, LH = 900, 9, 22
# xterm-256 colours from ~/Repos/dotfiles/.p10k.zsh
BG236, F244, F246, F255 = "#303030", "#808080", "#949494", "#eeeeee"
C31, C39, C76, C180 = "#0087af", "#00afff", "#5fd700", "#d7af87"
OS_ICON, SUBSEP, BRANCH = "\uf31a", "\ue0b1", "\uf126"  # nerd font: linux-tux, powerline soft divider, branch

# Tux (Larry Ewing's Linux mascot) as pixel art: every text row holds two pixel
# rows drawn with the half-block glyphs. . empty, K body, H shine, W white,
# P pupil, Y yellow, O orange shade
TUX = """
........KKKKKK........
.......KKKKKKKK.......
......KKHHKKKKKK......
......KHKKKKKKKK......
......KWWWKKWWWK......
......KWPWKKWPWK......
......KWPWKKWPWK......
......KKWKKKKWKK......
......KKYYYYYYKK......
.....KYYYYYYYYYYK.....
.....KKOYYYYYYOKK.....
....KKKWWOOOOWWKKK....
....KKWWWWWWWWWWKK....
...KKKWWWWWWWWWWKKK...
...KKWWWWWWWWWWWWKK...
..KKKWWWWWWWWWWWWKKK..
..KKWWWWWWWWWWWWWWKK..
.KKKWWWWWWWWWWWWWWKKK.
.KHKWWWWWWWWWWWWWWKHK.
KKHKWWWWWWWWWWWWWWKHKK
KKKWWWWWWWWWWWWWWWWKKK
KKKWWWWWWWWWWWWWWWWKKK
.KKWWWWWWWWWWWWWWWWKK.
.KKWWWWWWWWWWWWWWWWKK.
YYYKWWWWWWWWWWWWWWKYYY
YYYYKWWWWWWWWWWWWKYYYY
YYYYYKKWWWWWWWWKKYYYYY
OYYYYYKKKKKKKKKKYYYYYO
.OOOOO..........OOOOO.
""".split()
TUX_C = {"K": "#3a4452", "H": "#6b7785", "W": "#e6f1ff", "P": "#0b0f14", "Y": "#f6d365", "O": "#e09b3d"}

INFO = [
    ("Name", "Juan Dalmau (aka Swany)"),
    ("Uptime", "21 years"),
    ("OS", "Arch Linux · Debian · Windows · BSD"),
    ("Role", "Systems & Network Administrator (Higher VET)"),
    ("Studying", "Computer Engineering · university, 2024 — now"),
    ("Experience", "Critical Software '23–24 · IES Manacor '21–22"),
    ("Homelab", "Proxmox VE · LXC per service · TrueNAS RAIDZ2"),
    ("AI", "Hermes, a read-only ops agent on Discord"),
    ("Focus", "ethical hacking & cybersecurity"),
    ("Interests", "self-hosting · ricing · automation"),
    ("Shell", "zsh + powerlevel10k"),
    ("WM", "bspwm · Qtile · KDE Plasma"),
    ("Location", "Mallorca, Balearic Islands"),
    ("Motto", "Automate it. Back it up. Test the restore."),
]
PALETTE = ["#ff3f5f", "#00ff99", "#f6d365", "#4c7cff", "#16b290", "#9fb1c1", "#e6f1ff"]


def text(x, y, s, fill, bold=False, cls=""):
    b = ' font-weight="bold"' if bold else ""
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x}" y="{y}" fill="{fill}"{b}{c}>{e(s)}</text>'


def arrow(x, y):
    """p10k prompt_char ❯ in green (76), drawn so no viewer can drop it"""
    return (f'<polyline points="{x+1},{y-12} {x+7},{y-5.5} {x+1},{y+1}" fill="none" stroke="{C76}" '
            f'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')


def transient(y, cmd, delay):
    """what p10k leaves behind once a command has run (TRANSIENT_PROMPT=always)"""
    return (f'<g class="f" style="animation-delay:{delay}s">'
            + arrow(40, y) + text(58, y, cmd, "#e6f1ff") + "</g>")


def full_prompt(y, delay):
    """the live prompt: os_icon › dir › vcs › context, then the cursor, all on one line"""
    top, bot = y - 16, y + 6
    x0 = 40
    x = x0 + 11
    parts = []

    def put(s, fill, bold=False, pad=0):
        nonlocal x
        parts.append(text(x, y, s, fill, bold))
        x += len(s) * CW + pad

    x += 3
    parts.append(f'<text x="{x}" y="{y+4.5}" fill="{F255}" style="font-size:25px">{OS_ICON}</text>')
    x += 16 + 9
    put(SUBSEP, F244, pad=8)
    put("~/", C31); put("Swany75", C39, bold=True, pad=8)
    put(SUBSEP, F244, pad=8)
    put("on ", F246); put(BRANCH + " ", C76); put("main", C76, pad=8)
    put(SUBSEP, F244, pad=8)
    put("with ", F246); put("swany@github", C180, pad=6)
    g = [f'<g class="f" style="animation-delay:{delay}s">',
         f'<polygon points="{x0},{bot} {x0+11},{top} {x0+11},{bot}" fill="{BG236}"/>',
         f'<rect x="{x0+11}" y="{top}" width="{x-x0-11}" height="{bot-top}" fill="{BG236}"/>',
         f'<polygon points="{x},{top} {x+11},{(top+bot)/2} {x},{bot}" fill="{BG236}"/>']
    g += parts
    x += 11 + 12
    g.append(f'<rect class="cur" x="{x}" y="{y-14}" width="9" height="18" fill="#00ff99"/>')
    g.append("</g>")
    return "\n  ".join(g)


def build(font_css):
    P = []
    NY = 378
    lines = 2 + len(INFO) + 2
    CY = NY + (len(INFO) + 3) * LH
    PY = CY + 50
    H = PY + 30
    P.append(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" xml:space="preserve" role="img" aria-label="Swany, Juan Dalmau. Systems and network administrator, computer engineering student, homelab and offensive security.">
  <defs>
    <linearGradient id="g" gradientUnits="userSpaceOnUse" x1="90.0" y1="0" x2="810.0" y2="0">
      <stop offset="0" stop-color="#16b290"/><stop offset=".5" stop-color="#00ff99"/><stop offset="1" stop-color="#4c7cff"/>
    </linearGradient>
    <linearGradient id="wave" gradientUnits="userSpaceOnUse" x1="90" y1="0" x2="450" y2="0" spreadMethod="repeat">
      <stop offset="0" stop-color="#16b290"/><stop offset=".33" stop-color="#00ff99"/><stop offset=".66" stop-color="#4c7cff"/><stop offset="1" stop-color="#16b290"/>
      <animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="360 0" dur="4s" repeatCount="indefinite"/>
    </linearGradient>
    <radialGradient id="glow" cx=".5" cy=".18" r=".6">
      <stop offset="0" stop-color="#16b290" stop-opacity=".10"/><stop offset="1" stop-color="#0b0f14" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="win"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16"/></clipPath>
  </defs>
  <style>
{font_css}
    text {{ font-family: 'SwanyHack','Hack Nerd Font Mono','Hack Nerd Font','Hack',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size: 15px; }}
    .k {{ fill: #00ff99; font-weight: bold; }} .v {{ fill: #e6f1ff; }} .m {{ fill: #9fb1c1; }}
    .f {{ animation: in .4s ease backwards; }}
    @keyframes in {{ from {{ opacity: 0; }} }}
    .cur {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{ .f, .cur {{ animation: none; }} }}
  </style>
  <g clip-path="url(#win)">
    <rect width="{W}" height="{H}" fill="#0b0f14"/><rect width="{W}" height="{H}" fill="url(#glow)"/>
    <rect width="{W}" height="38" fill="#121a22"/><rect y="38" width="{W}" height="1" fill="#18212b"/>
    <circle cx="24" cy="19" r="6" fill="#ff3f5f"/><circle cx="44" cy="19" r="6" fill="#f6d365"/><circle cx="64" cy="19" r="6" fill="#00ff99"/>
    <text x="{W/2}" y="24" text-anchor="middle" fill="#9fb1c1" style="font-size:13px">swany@github: ~/Swany75 — zsh</text>
  </g>
  <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="#18212b"/>
''')
    P.append("  " + transient(76, 'figlet -f "ANSI Shadow" swany', 0))
    P.append(f'  <g class="f" style="animation-delay:.5s">\n    {ART.replace("url(#g)", "url(#wave)")}\n  </g>')
    P.append(f'  <text x="{W/2}" y="282" text-anchor="middle" class="f" fill="#e6f1ff" style="font-size:22px;letter-spacing:6px;animation-delay:1s">JUAN DALMAU</text>')
    P.append(f'  <rect x="{W/2-60}" y="296" width="120" height="2" fill="url(#wave)" class="f" style="animation-delay:1s"/>')
    P.append("  " + transient(342, "neofetch", 1.4))
    # Tux, one <text> per glyph so it lines up in any renderer. At 15px the
    # Hack block glyphs are 9 wide and 18 tall: one cell = two square pixels.
    tlh = 18
    rows = [(TUX[i], TUX[i + 1] if i + 1 < len(TUX) else "." * len(TUX[i])) for i in range(0, len(TUX), 2)]
    ty = NY - 8 + (lines * LH - len(rows) * tlh) // 2
    tx = 60 + (230 - len(TUX[0]) * CW) // 2
    P.append('  <g class="f" style="animation-delay:1.8s" stroke-width=".7">')
    for r, (top, bot) in enumerate(rows):
        for i, (t, b) in enumerate(zip(top, bot)):
            x, y = tx + i * CW, ty + r * tlh
            if t == b != ".":
                P.append("    " + text(x, y, "\u2588", TUX_C[t]).replace(" fill=", f' stroke="{TUX_C[t]}" fill='))
                continue
            if t != ".":
                P.append("    " + text(x, y, "\u2580", TUX_C[t]).replace(" fill=", f' stroke="{TUX_C[t]}" fill='))
            if b != ".":
                P.append("    " + text(x, y, "\u2584", TUX_C[b]).replace(" fill=", f' stroke="{TUX_C[b]}" fill='))
    P.append("  </g>")
    X = 300
    P.append(f'  <text x="{X}" y="{NY}" class="f" style="animation-delay:1.9s"><tspan class="k">swany</tspan><tspan class="m">@</tspan><tspan class="k">github</tspan></text>')
    P.append(f'  <text x="{X}" y="{NY+LH}" class="f m" style="animation-delay:1.9s">------------</text>')
    for i, (k, v) in enumerate(INFO):
        P.append(f'  <text x="{X}" y="{NY+(i+2)*LH}" class="f" style="animation-delay:{2+i*.05:.2f}s"><tspan class="k">{e(k)}</tspan><tspan class="m">:</tspan><tspan class="v"> {e(v)}</tspan></text>')
    P.append('  <g class="f" style="animation-delay:2.8s">' + "".join(
        f'<rect x="{X+j*27}" y="{CY-14}" width="27" height="18" fill="{c}"/>' for j, c in enumerate(PALETTE)) + "</g>")
    P.append("  " + full_prompt(PY, 3.1))
    P.append("</svg>\n")
    return "\n".join(P)


def font_face(svg):
    chars = set(html.unescape("".join(re.findall(r">([^<]+)<", svg))))
    chars.discard("\n")
    css = []
    for weight, path in FONTS.items():
        font = TTFont(path)
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = []
        opts.name_IDs = []
        opts.notdef_outline = True
        sub = subset.Subsetter(opts)
        sub.populate(text="".join(sorted(chars)))
        sub.subset(font)
        buf = io.BytesIO()
        font.flavor = "woff2"
        font.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        css.append(f"    @font-face {{ font-family: 'SwanyHack'; font-weight: {weight}; "
                   f"src: url(data:font/woff2;base64,{b64}) format('woff2'); }}")
    return "\n".join(css)


svg = build("")
svg = build(font_face(svg))
open(OUT, "w").write(svg)
print(f"wrote {OUT} ({len(svg)//1024} KiB)")
