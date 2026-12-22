"""Draw the profile README images (assets/*.svg).

The header is a Stream Deck whose keys are Benjamim's tools and interests.
Edit KEYS or the copy below, then run:

    pip install fonttools brotli uharfbuzz
    python .github/scripts/deck.py

Text is converted to outlines because SVGs inside <img> cannot load web fonts.
Icons: Simple Icons (CC0) and Tabler Icons (MIT). Fonts: Unbounded, Rubik (OFL).
"""
import io
import json
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "assets"
ICONS = json.loads((HERE / "icons.json").read_text())

COBALT, NAVY, SHELL = "#1549D6", "#10244A", "#0A1530"
SIGNAL, STEEL, SKY, ICE = "#3B7BFF", "#24468F", "#9CCBFF", "#F2F7FF"

# One row per kind of thing: languages, tools, interests.
ROWS = [
    (SIGNAL, ICE, [("java", "Java"), ("javascript", "JavaScript"), ("python", "Python"), ("html", "HTML"), ("css", "CSS")]),
    (STEEL, ICE, [("git", "Git"), ("github", "GitHub"), ("vscode", "VS Code"), ("intellij", "IntelliJ"), ("youtube", "YouTube")]),
    (SKY, SHELL, [("block", "Minecraft"), ("gamepad", "Games"), ("cat", "Cats"), ("car", "Cars"), ("ball", "Flamengo")]),
]


def load(name):
    font = TTFont(HERE / "fonts" / name)
    font.flavor = None
    buf = io.BytesIO()
    font.save(buf)
    return hb.Font(hb.Face(buf.getvalue()))


DISPLAY = load("unbounded-latin-600-normal.woff2")
BODY = load("rubik-latin-400-normal.woff2")
MEDIUM = load("rubik-latin-500-normal.woff2")


def shape(font, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    assert all(i.codepoint for i in buf.glyph_infos), f"missing glyph in {text!r}"
    return buf


def width(font, text, size):
    return sum(p.x_advance for p in shape(font, text).glyph_positions) * size / font.face.upem


def text(font, value, x, y, size, fill, anchor="start"):
    if anchor == "middle":
        x -= width(font, value, size) / 2
    buf, scale, pen, glyphs = shape(font, value), size / font.face.upem, 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        d = outline(font, info.codepoint)
        if d:
            glyphs.append(f'<path transform="translate({pen + pos.x_offset})" d="{d}"/>')
        pen += pos.x_advance
    return f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({scale:.5f} {-scale:.5f})">{"".join(glyphs)}</g>'


def outline(font, gid):
    out = []
    f = hb.DrawFuncs()
    f.set_move_to_func(lambda x, y, _: out.append(f"M{x:g} {y:g}"))
    f.set_line_to_func(lambda x, y, _: out.append(f"L{x:g} {y:g}"))
    f.set_quadratic_to_func(lambda a, b, x, y, _: out.append(f"Q{a:g} {b:g} {x:g} {y:g}"))
    f.set_cubic_to_func(lambda a, b, c, d, x, y, _: out.append(f"C{a:g} {b:g} {c:g} {d:g} {x:g} {y:g}"))
    f.set_close_path_func(lambda _: out.append("Z"))
    font.draw_glyph(gid, f, None)
    return "".join(out)


def icon(name, cx, cy, size, color):
    if name == "block":  # grass block: the only green in the whole set
        s = size / 24
        return (f'<g transform="translate({cx} {cy}) scale({s:.3f})">'
                '<path d="M0-12 11-6 0 0-11-6Z" fill="#4FA83D"/>'
                '<path d="M-11-6 0 0V12L-11 6Z" fill="#6B4A32"/><path d="M11-6 0 0V12L11 6Z" fill="#54382A"/>'
                '<path d="M-11-6 0 0V4L-3.7 2V4L-7.3 2V0L-11-2Z" fill="#3F8F30"/>'
                '<path d="M11-6 0 0V4L3.7 2V4L7.3 2V0L11-2Z" fill="#347A28"/></g>')
    data = ICONS[name]
    style = f'fill="{color}"' if "fill" in data else (
        f'fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"')
    paths = "".join(f'<path d="{d}"/>' for d in data.get("fill") or data["stroke"])
    return f'<g {style} transform="translate({cx - size / 2:.1f} {cy - size / 2:.1f}) scale({size / 24:.3f})">{paths}</g>'


def svg(w, h, title, body, style=""):
    style = f"<style>{style}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f"<title>{title}</title>{style}{body}</svg>\n")


def header():
    w, h, key, gap, pad = 1000, 440, 90, 12, 24
    dw, dh = 5 * key + 4 * gap + 2 * pad, 3 * key + 2 * gap + 2 * pad
    dx, dy = w - dw - 44, (h - dh) / 2
    body = [
        f'<rect width="{w}" height="{h}" rx="28" fill="{COBALT}"/>',
        text(DISPLAY, "Benjamim", 44, 186, 54, ICE),
        text(DISPLAY, "Coelho", 44, 248, 54, ICE),
        text(BODY, "I'm building software", 46, 302, 24, "#D3E3FF"),
        text(BODY, "for the Stream Deck.", 46, 334, 24, "#D3E3FF"),
        f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" rx="30" fill="{SHELL}"/>',
    ]
    for r, (face, ink, keys) in enumerate(ROWS):
        for c, (name, label) in enumerate(keys):
            x, y = dx + pad + c * (key + gap), dy + pad + r * (key + gap)
            body.append(
                f'<rect x="{x}" y="{y}" width="{key}" height="{key}" rx="14" fill="#16264A"/>'
                f'<g class="k" style="animation-delay:{0.25 + (r + c) * 0.11:.2f}s">'
                f'<rect x="{x}" y="{y}" width="{key}" height="{key}" rx="14" fill="{face}"/>'
                + icon(name, x + key / 2, y + 37, 38, ink)
                + text(MEDIUM, label, x + key / 2, y + 77, 14, ink, "middle") + "</g>")
    # The deck powers on once, corner to corner, then stays still.
    style = ("@media (prefers-reduced-motion:no-preference){.k{animation:on .45s ease-out both}}"
             "@keyframes on{from{opacity:0}60%{opacity:1}75%{opacity:.6}to{opacity:1}}")
    return svg(w, h, "Benjamim Coelho", "".join(body), style)


def about():
    w, h = 1000, 230
    body = [
        f'<rect width="640" height="{h}" rx="28" fill="{NAVY}"/>',
        text(DISPLAY, "From Rio, living in the", 40, 68, 27, ICE),
        text(DISPLAY, "interior of São Paulo", 40, 106, 27, ICE),
        text(BODY, "I'm learning Java, JavaScript, HTML and CSS.", 40, 156, 22, "#BCD3F7"),
        text(BODY, "Ask me about games, especially Minecraft.", 40, 188, 22, "#BCD3F7"),
        f'<rect x="656" width="344" height="107" rx="24" fill="{SKY}"/>',
        icon("block", 706, 54, 48, SHELL),
        text(MEDIUM, "Minecraft videos", 750, 49, 22, SHELL),
        text(BODY, "on my channel, B_Craft", 750, 76, 19, "#17335F"),
        f'<rect x="656" y="123" width="344" height="107" rx="24" fill="{STEEL}"/>',
        icon("ball", 706, 176, 46, ICE),
        text(MEDIUM, "Flamengo fan", 750, 172, 22, ICE),
        text(BODY, "and into cats and cars", 750, 199, 19, "#D3E3FF"),
    ]
    return svg(w, h, "About Benjamim", "".join(body))


def button(name, label):
    h, size = 48, 18
    w = round(18 + 22 + 10 + width(MEDIUM, label, size) + 20)
    return svg(w, h, label, f'<rect width="{w}" height="{h}" rx="14" fill="{NAVY}"/>'
               + icon(name, 29, h / 2, 22, SKY) + text(MEDIUM, label, 50, 30.5, size, ICE))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    files = {"header.svg": header(), "about.svg": about()}
    for name, label in [("youtube", "YouTube"), ("instagram", "Instagram"), ("discord", "Discord"), ("gmail", "Email")]:
        files[f"btn-{label.lower()}.svg"] = button(name, label)
    for name, content in files.items():
        (OUT / name).write_text(content)
        print(name, f"{len(content) / 1024:.0f} KB")
