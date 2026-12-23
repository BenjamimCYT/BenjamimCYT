"""Draw the pixel-art images of the profile README (assets/*.svg).

    pip install fonttools brotli uharfbuzz
    python .github/scripts/pixel_art.py

Text is converted to outlines because SVGs inside <img> cannot load web fonts.
Font: Jersey 10 (OFL).
"""
import io
import random
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "assets"
INK, WALL, DESK, EDGE = "#060D20", "#0B1838", "#152A5E", "#2C4F9E"
BLUE, SKY, ICE, WARM = "#3B82F6", "#8CC4FF", "#EAF3FF", "#FFD27A"
MOTION = "@media (prefers-reduced-motion:no-preference){%s}"


def load_font():
    font = TTFont(HERE / "fonts" / "jersey-10-latin-400-normal.woff2")
    font.flavor = None
    buf = io.BytesIO()
    font.save(buf)
    return hb.Font(hb.Face(buf.getvalue()))


FONT = load_font()


def text(value, x, y, size, fill, anchor="start"):
    buf = hb.Buffer()
    buf.add_str(value)
    buf.guess_segment_properties()
    hb.shape(FONT, buf)
    scale, pen, out = size / FONT.face.upem, 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        assert info.codepoint, f"missing glyph in {value!r}"
        d = []
        f = hb.DrawFuncs()
        f.set_move_to_func(lambda a, b, _: d.append(f"M{a:g} {b:g}"))
        f.set_line_to_func(lambda a, b, _: d.append(f"L{a:g} {b:g}"))
        f.set_quadratic_to_func(lambda a, b, c, e, _: d.append(f"Q{a:g} {b:g} {c:g} {e:g}"))
        f.set_cubic_to_func(lambda a, b, c, e, g, h, _: d.append(f"C{a:g} {b:g} {c:g} {e:g} {g:g} {h:g}"))
        f.set_close_path_func(lambda _: d.append("Z"))
        FONT.draw_glyph(info.codepoint, f, None)
        if d:
            out.append(f'<path transform="translate({pen})" d="{"".join(d)}"/>')
        pen += pos.x_advance
    if anchor == "middle":
        x -= pen * scale / 2
    return f'<g fill="{fill}" transform="translate({x:.2f} {y}) scale({scale:.5f} {-scale:.5f})">{"".join(out)}</g>'


class Canvas:
    def __init__(self, w, h):
        self.w, self.h, self.px = w, h, {}

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                if 0 <= i < self.w and 0 <= j < self.h:
                    self.px[i, j] = c

    def disc(self, cx, cy, rx, ry, c):
        for j in range(int(cy - ry), int(cy + ry) + 1):
            for i in range(int(cx - rx), int(cx + rx) + 1):
                if ((i - cx) / rx) ** 2 + ((j - cy) / ry) ** 2 <= 1.02:
                    self.rect(i, j, 1, 1, c)

    def sprite(self, x, y, rows, colors):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in colors:
                    self.rect(x + i, y + j, 1, 1, colors[ch])

    def paths(self):
        """One path per colour, built from horizontal runs of pixels."""
        runs = {}
        for y in range(self.h):
            x = 0
            while x < self.w:
                c, start = self.px.get((x, y)), x
                while x < self.w and self.px.get((x, y)) == c:
                    x += 1
                if c:
                    runs.setdefault(c, []).append(f"M{start} {y}h{x - start}v1H{start}z")
        return "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in runs.items())


def svg(w, h, scale, title, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * scale}" height="{h * scale}" viewBox="0 0 {w} {h}" role="img">'
            f"<title>{title}</title><style>{style}</style>"
            f'<g shape-rendering="crispEdges">{body}</g></svg>\n')


CAT = [
    "..x...x.......",
    "..xx.xx.......",
    "..xxxxx.......",
    "..xexex.......",
    "..xxxxx.......",
    "...xxxxx......",
    "...xxxxxx.....",
    "...xxxxxxx....",
    "...xxxxxxxx...",
    "...xx.xxxxx..x",
    "...xx.xxxxx..x",
    "...xx.xxxxxxxx",
]
CAR = [
    ".....xxxxxxx......",
    "....xwwwxwwwx.....",
    "...xwwwwxwwwwx....",
    ".xxxxxxxxxxxxxxxx.",
    "xxxxxxxxxxxxxxxxxl",
    "xxxxxxxxxxxxxxxxxl",
    ".xxkkkxxxxxxkkkxx.",
    "...kgk......kgk...",
]
CAR_COLORS = {"x": BLUE, "w": SKY, "l": WARM, "k": INK, "g": "#7B8BA1"}


def skyline(c, rnd, x0, x1, base, low, high, wall, lit):
    """Draw buildings; return a few windows to switch on and off."""
    blink, x = [], x0
    while x < x1:
        w, h = rnd.randint(8, 15), rnd.randint(low, high)
        w = min(w, x1 - x)
        c.rect(x, base - h, w, h, wall)
        if rnd.random() < 0.4 and w > 7:
            c.rect(x + w // 2, base - h - 4, 1, 4, wall)
        if lit:
            for wy in range(base - h + 3, base - 2, 4):
                for wx in range(x + 2, x + w - 2, 3):
                    r = rnd.random()
                    if r < 0.34:
                        c.rect(wx, wy, 1, 2, WARM if r < 0.22 else SKY)
                    elif r < 0.38:
                        blink.append((wx, wy))
        x += w
    return blink


def night(c, rnd, x, y, w, h):
    bands = ["#081236", "#0C1B4C", "#122864", "#1B3A84", "#2850A6"]
    for j in range(h):
        c.rect(x, y + j, w, 1, bands[min(4, j * 5 // h)])
    for _ in range(w // 4):
        c.rect(x + rnd.randrange(w), y + rnd.randrange(h // 2), 1, 1, rnd.choice([ICE, SKY, "#4F78C8"]))


def windows(blink):
    return "".join(f'<rect class="b" style="animation-delay:{-i * 2.3:.1f}s" x="{x}" y="{y}" width="1" height="2" fill="{WARM}"/>'
                   for i, (x, y) in enumerate(blink))


BLINK = ".b{animation:b 9s steps(1) infinite}@keyframes b{0%{opacity:1}55%{opacity:0}}"


def banner():
    c, rnd = Canvas(240, 84), random.Random(11)
    c.rect(0, 0, 240, 84, WALL)
    # window on the city
    night(c, rnd, 10, 6, 140, 52)
    c.disc(126, 17, 6, 6, ICE)
    c.disc(124, 15, 1.5, 1.5, "#C4DAF8")
    c.disc(128, 19, 1, 1, "#C4DAF8")
    skyline(c, rnd, 10, 150, 58, 14, 30, "#1A3678", False)
    blink = skyline(c, rnd, 10, 150, 58, 8, 24, "#0A1738", True)
    for x, y, w, h in [(8, 4, 144, 2), (8, 4, 2, 56), (150, 4, 2, 56), (79, 6, 2, 52)]:
        c.rect(x, y, w, h, EDGE)
    c.rect(5, 58, 150, 3, "#3A62B8")
    c.rect(5, 61, 150, 1, INK)
    c.sprite(22, 46, CAT, {"x": ICE, "e": INK})
    # desk
    c.rect(0, 69, 240, 15, DESK)
    c.rect(0, 69, 240, 1, EDGE)
    c.sprite(46, 65, CAR, CAR_COLORS)
    # stream deck
    c.rect(108, 54, 29, 19, INK)
    c.rect(110, 73, 25, 1, "#0C1A40")
    faces = [BLUE, SKY, "#24468F", WARM, BLUE, "#24468F", BLUE, ICE, "#24468F", SKY, SKY, "#24468F", BLUE, BLUE, ICE]
    for i, face in enumerate(faces):
        c.rect(110 + i % 5 * 5, 56 + i // 5 * 5, 4, 4, face)
    # monitor, keyboard
    c.rect(164, 8, 68, 48, INK)
    c.rect(166, 10, 64, 43, "#0D2255")
    c.rect(194, 56, 8, 11, INK)
    c.rect(184, 67, 28, 3, INK)
    c.rect(172, 74, 50, 6, INK)
    for r in range(2):
        for k in range(23):
            c.rect(174 + k * 2, 75 + r * 2, 1, 1, SKY if (k * 7 + r) % 11 == 0 else "#3A5CA8")
    code = [("const me = {", 0, SKY), ("name: 'Benjamim',", 4, ICE), ("likes: ['code',", 4, ICE), ("'games', 'cats']", 8, WARM), ("}", 0, SKY)]
    lines = "".join(text(t, 169 + dx, 18.5 + i * 7, 8.6, col) for i, (t, dx, col) in enumerate(code))
    cursor = '<rect class="c" x="174" y="41" width="3" height="5" fill="#EAF3FF"/>'
    style = MOTION % (BLINK + ".c{animation:c 1.1s steps(1) infinite}@keyframes c{50%{opacity:0}}")
    return svg(240, 84, 5, "Pixel-art desk at night with a cat on the window sill", c.paths() + windows(blink) + lines + cursor, style)


def coder():
    c, rnd = Canvas(120, 92), random.Random(4)
    for x, y, w, h in [(4, 10, 52, 36), (62, 10, 54, 36)]:
        c.rect(x, y, w, h, INK)
        c.rect(x + 2, y + 2, w - 4, h - 5, "#12307A")
        c.rect(x + w // 2 - 3, y + h, 6, 12, INK)
    for j in range(8):  # code on the left screen
        x = 9 + [0, 3, 3, 6, 6, 3, 0, 0][j]
        for _ in range(2 if j % 3 else 1):
            n = rnd.randint(6, 13)
            c.rect(x, 15 + j * 3, n, 1, rnd.choice([SKY, ICE, WARM, BLUE]))
            x += n + 2
    for i, bar in enumerate([6, 10, 8, 15, 12, 19]):  # chart on the right one
        c.rect(84 + i * 5, 39 - bar, 3, bar, SKY if i % 2 else BLUE)
    c.rect(0, 58, 120, 4, EDGE)
    c.rect(0, 62, 120, 2, DESK)
    c.rect(6, 64, 4, 28, DESK)
    c.rect(110, 64, 4, 28, DESK)
    # person, seen from behind
    skin, hair, hood = "#8F5E40", "#17110F", BLUE
    c.rect(55, 46, 11, 9, skin)
    c.disc(60, 72, 24, 20, hood)
    c.rect(36, 72, 49, 20, hood)
    c.disc(60, 56, 11, 4, "#2563C9")
    c.disc(60, 36, 12, 13, hair)
    for x, y in [(50, 24), (54, 22), (59, 21), (64, 22), (69, 24), (47, 29), (72, 29)]:
        c.disc(x, y, 2.4, 2.4, hair)
    c.disc(60, 20, 7, 1.5, ICE)  # headphones
    for i in range(14):
        c.rect(52 - i // 2, 20 + i, 2, 1, ICE)
        c.rect(67 + i // 2, 20 + i, 2, 1, ICE)
    for x in (44, 71):
        c.rect(x, 33, 5, 11, ICE)
        c.rect(x + 1, 35, 3, 7, SKY)
    c.rect(42, 74, 37, 18, INK)
    c.rect(44, 72, 33, 2, INK)
    c.rect(46, 76, 29, 1, EDGE)
    return svg(120, 92, 5, "Pixel-art programmer with headphones at two monitors", c.paths())


def footer():
    c, rnd = Canvas(240, 36), random.Random(23)
    night(c, rnd, 0, 0, 240, 28)
    skyline(c, rnd, 0, 240, 28, 10, 20, "#1A3678", False)
    blink = skyline(c, rnd, 0, 240, 28, 5, 15, "#0A1738", True)
    c.rect(0, 28, 240, 8, INK)
    for x in range(4, 240, 16):
        c.rect(x, 33, 8, 1, EDGE)
    car = Canvas(18, 8)
    car.sprite(0, 0, CAR, CAR_COLORS)
    style = ".car{transform:translate(150px,23px)}" + MOTION % (
        BLINK + ".car{animation:d 16s linear infinite}@keyframes d{from{transform:translate(-20px,23px)}to{transform:translate(242px,23px)}}")
    return svg(240, 36, 5, "Pixel-art city at night with a car driving by", c.paths() + windows(blink) + f'<g class="car">{car.paths()}</g>', style)


def title():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="560" height="70" viewBox="0 0 560 70" role="img"><title>Benjamim Coelho</title>'
            + text("Benjamim Coelho", 280, 54, 76, BLUE, "middle") + "</svg>\n")


if __name__ == "__main__":
    for name, content in {"banner.svg": banner(), "title.svg": title(), "coder.svg": coder(), "footer.svg": footer()}.items():
        (OUT / name).write_text(content)
        print(name, f"{len(content) / 1024:.0f} KB")
