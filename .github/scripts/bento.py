"""Generate the animated "bento" SVG cards used in the profile README.

Usage: python .github/scripts/bento.py   (writes into assets/)
Logo paths in icons.json come from Simple Icons (CC0).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "assets")
ICONS = json.load(open(os.path.join(HERE, "icons.json")))

BG = "#070d14"
BORDER = "#16232f"
TEXT = "#F1F5F9"
MUTED = "#7B8BA1"
SANS = "'Inter', 'Segoe UI', -apple-system, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Fira Code', Consolas, monospace"
# blue palette for the drifting light orbs
ORBS = ["#2563EB", "#06B6D4", "#4F46E5", "#0EA5E9", "#1D4ED8"]


def svg(w, h, body, defs="", style=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
<defs>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="55"/></filter>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2"/></filter>
  <clipPath id="card"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="22"/></clipPath>
  {defs}
</defs>
<style>
  text {{ font-family: {SANS}; }}
  .mono {{ font-family: {MONO}; }}
  .in {{ animation: in 1.1s cubic-bezier(.2,.7,.2,1) both; }}
  .in2 {{ animation: in 1.1s cubic-bezier(.2,.7,.2,1) .25s both; }}
  .in3 {{ animation: in 1.1s cubic-bezier(.2,.7,.2,1) .5s both; }}
  .blink {{ animation: blink 1s steps(1) infinite; }}
  @keyframes in {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  {style}
</style>
<g clip-path="url(#card)">
<rect width="{w}" height="{h}" fill="{BG}"/>
{body}
</g>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="22" stroke="{BORDER}" stroke-width="1.5"/>
</svg>
'''


def orbs(w, h, specs):
    """specs: (x, y, r, color, dx, dy, dur, opacity)"""
    out = []
    for x, y, r, c, dx, dy, dur, op in specs:
        out.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="{op}" filter="url(#blur)">'
            f'<animate attributeName="cx" values="{x};{x+dx};{x}" dur="{dur}s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
            f'<animate attributeName="cy" values="{y};{y+dy};{y}" dur="{dur*1.3:.1f}s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
            "</circle>"
        )
    # fine noise-like vignette to keep it subtle
    out.append(f'<rect width="{w}" height="{h}" fill="url(#vig)"/>')
    return "\n".join(out)


VIG = '''<radialGradient id="vig" cx="0.5" cy="0.5" r="0.75">
    <stop offset="0.4" stop-color="#070d14" stop-opacity="0"/>
    <stop offset="1" stop-color="#070d14" stop-opacity="0.85"/>
  </radialGradient>'''


def pill(x, y, label, size=15, pad=18, h=34, mono=False):
    w = len(label) * size * 0.58 + pad * 2
    cls = ' class="mono"' if mono else ""
    return (w, f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h}" rx="{h/2}" fill="#ffffff" fill-opacity="0.04" stroke="#ffffff" stroke-opacity="0.10"/>'
               f'<text{cls} x="{x + w/2:.0f}" y="{y + h/2 + size*0.36:.0f}" text-anchor="middle" font-size="{size}" fill="#A8B6C8">{label}</text>')


def pill_row(cx, y, labels, gap=12, **kw):
    widths = [pill(0, 0, l, **kw)[0] for l in labels]
    total = sum(widths) + gap * (len(labels) - 1)
    x = cx - total / 2
    parts = []
    for l, w in zip(labels, widths):
        parts.append(pill(x, y, l, **kw)[1])
        x += w + gap
    return "\n".join(parts)


def hero():
    w, h = 1000, 420
    body = orbs(w, h, [
        (160, 330, 170, ORBS[0], 90, -60, 14, 0.55),
        (820, 110, 180, ORBS[2], -110, 70, 17, 0.55),
        (520, 210, 140, ORBS[1], 80, 50, 12, 0.30),
        (880, 360, 150, ORBS[3], -70, -50, 15, 0.40),
        (200, 60, 120, ORBS[4], 60, 40, 19, 0.35),
    ])
    rings = (
        f'<g stroke="#ffffff" stroke-opacity="0.06">'
        f'<circle cx="500" cy="200" r="90"/><circle cx="500" cy="200" r="150"/><circle cx="500" cy="200" r="215"/></g>'
        f'<circle cx="500" cy="200" r="150" stroke="#60A5FA" stroke-opacity="0.5" stroke-width="1.5" stroke-dasharray="60 880">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 500 200" to="360 500 200" dur="12s" repeatCount="indefinite"/></circle>'
    )
    text = f'''
<g class="in"><text x="500" y="200" text-anchor="middle" font-size="76" font-weight="700" letter-spacing="-2" fill="{TEXT}">Benjamim Coelho</text></g>
<g class="in2"><text x="500" y="246" text-anchor="middle" font-size="15" letter-spacing="7" fill="{MUTED}">CODE · PLAY · CREATE</text></g>
<g class="in3">{pill_row(500, 280, ["java", "stream deck", "minecraft"], size=14)}</g>'''
    return svg(w, h, body + rings + text, defs=VIG)


def about():
    w, h = 660, 250
    body = orbs(w, h, [
        (120, 220, 150, ORBS[0], 60, -40, 13, 0.55),
        (520, 60, 160, ORBS[1], -60, 40, 16, 0.35),
        (600, 240, 120, ORBS[2], -40, -30, 11, 0.45),
    ])
    waves = []
    for i in range(7):
        y = 120 + i * 16
        amp = 18 + i * 3
        d1 = f"M-40 {y} C 120 {y-amp}, 260 {y+amp}, 420 {y} S 640 {y-amp}, 720 {y}"
        d2 = f"M-40 {y} C 120 {y+amp}, 260 {y-amp}, 420 {y} S 640 {y+amp}, 720 {y}"
        waves.append(
            f'<path d="{d1}" stroke="#60A5FA" stroke-opacity="{0.10 + i*0.03:.2f}" stroke-width="1.2">'
            f'<animate attributeName="d" values="{d1};{d2};{d1}" dur="{7 + i}s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/></path>'
        )
    text = f'''
<g class="in"><text x="40" y="78" font-size="13" letter-spacing="4" fill="{MUTED}">ABOUT</text></g>
<g class="in2">
  <text x="40" y="122" font-size="32" font-weight="700" fill="{TEXT}">Building cool stuff,</text>
  <text x="40" y="160" font-size="32" font-weight="700" fill="{TEXT}">one line at a time.</text>
</g>
<g class="in3">
  <text class="mono" x="40" y="200" font-size="14" fill="#93C5FD">&gt; building a stream deck software<tspan class="blink">_</tspan></text>
</g>'''
    return svg(w, h, body + "\n".join(waves) + text, defs=VIG)


def small(label, icon, colors):
    w, h = 320, 115
    body = orbs(w, h, [
        (60, 90, 90, colors[0], 40, -20, 10, 0.6),
        (260, 30, 90, colors[1], -40, 20, 12, 0.5),
    ])
    lines = "".join(
        f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#ffffff" stroke-opacity="0.04"/>' for x in range(0, w, 16)
    )
    text = f'''
<g class="in">{icon}</g>
<g class="in2"><text x="160" y="92" text-anchor="middle" font-size="12" letter-spacing="4" fill="#C7D2E0">{label}</text></g>'''
    return svg(w, h, body + lines + text, defs=VIG)


TARGET = '''<g transform="translate(160 48)">
  <circle r="22" fill="#1E40AF" stroke="#93C5FD" stroke-width="2"/>
  <circle r="14" fill="#0B1220" stroke="#60A5FA" stroke-width="2"/>
  <circle r="6" fill="#60A5FA"><animate attributeName="r" values="5;7;5" dur="2s" repeatCount="indefinite"/></circle>
</g>'''

CUBE = '''<g transform="translate(160 48)">
  <animateTransform attributeName="transform" type="translate" values="160 48;160 44;160 48" dur="3s" repeatCount="indefinite"/>
  <path d="M0 -22 L20 -11 L0 0 L-20 -11 Z" fill="#60A5FA"/>
  <path d="M-20 -11 L0 0 L0 23 L-20 12 Z" fill="#1D4ED8"/>
  <path d="M20 -11 L0 0 L0 23 L20 12 Z" fill="#2563EB"/>
</g>'''


def stack():
    w, h = 1000, 230
    body = orbs(w, h, [
        (150, 200, 150, ORBS[0], 80, -40, 15, 0.40),
        (850, 40, 160, ORBS[2], -90, 40, 18, 0.40),
        (520, 230, 120, ORBS[1], 60, -30, 13, 0.25),
    ])
    text = f'''
<g class="in"><text x="500" y="62" text-anchor="middle" font-size="13" letter-spacing="6" fill="{MUTED}">STACK</text></g>
<g class="in2">{pill_row(500, 92, ["Java", "JavaScript", "Python", "HTML", "CSS"], size=15)}</g>
<g class="in3">{pill_row(500, 142, ["Git", "GitHub", "VS Code", "IntelliJ"], size=15)}</g>'''
    return svg(w, h, body + text, defs=VIG)


def button(name, label, icon, color, w):
    h = 44
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="{color}" stop-opacity="0.22"/><stop offset="1" stop-color="{color}" stop-opacity="0.04"/>
</linearGradient></defs>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="21" fill="#0B1220"/>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="21" fill="url(#g)" stroke="{color}" stroke-opacity="0.55" stroke-width="1.5"/>
<g transform="translate(18 13) scale(0.75)"><path d="{ICONS[icon]}" fill="{'#ffffff' if icon == 'github' else color}"/></g>
<text x="{44 + (w - 62) / 2}" y="28" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="600" fill="#F1F5F9">{label}</text>
</svg>
'''


def prefixed(content, prefix):
    """Rename ids so several cards can be nested inside one SVG."""
    for i in ("blur", "soft", "card", "vig", "g"):
        content = content.replace(f'id="{i}"', f'id="{prefix}{i}"').replace(f"url(#{i})", f"url(#{prefix}{i})")
    return content


def nest(content, prefix, x, y):
    inner = prefixed(content, prefix).split("\n", 1)[1]  # drop the outer <svg ...> line
    inner = inner.rsplit("</svg>", 1)[0]
    w = content.split('width="', 1)[1].split('"', 1)[0]
    h = content.split('height="', 1)[1].split('"', 1)[0]
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{inner}</svg>'


def row():
    parts = [
        nest(about(), "a-", 0, 0),
        nest(small("ALWAYS LEARNING", TARGET, [ORBS[2], ORBS[1]]), "l-", 680, 0),
        nest(small("MINECRAFT CREATOR", CUBE, [ORBS[0], ORBS[3]]), "c-", 680, 135),
    ]
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="250" viewBox="0 0 1000 250" fill="none">\n' + "\n".join(parts) + "\n</svg>\n"


def main():
    os.makedirs(OUT, exist_ok=True)
    files = {
        "hero.svg": hero(),
        "about-row.svg": row(),
        "stack.svg": stack(),
        "btn-github.svg": button("github", "GitHub", "github", "#E5E7EB", 130),
        "btn-instagram.svg": button("instagram", "Instagram", "instagram", "#E1306C", 148),
        "btn-youtube.svg": button("youtube", "YouTube", "youtube", "#FF3B3B", 140),
        "btn-discord.svg": button("discord", "Discord", "discord", "#5865F2", 135),
        "btn-email.svg": button("email", "Email", "gmail", "#3B82F6", 118),
    }
    for name, content in files.items():
        with open(os.path.join(OUT, name), "w") as f:
            f.write(content)


if __name__ == "__main__":
    main()
