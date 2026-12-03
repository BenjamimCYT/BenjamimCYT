"""Generate an animated synthwave profile banner with the user's avatar embedded.

Usage: python banner.py <username> <output.svg> [avatar_file]
SVGs shown through <img> cannot load external images, so the avatar is
embedded as base64.
"""
import base64
import sys
import urllib.request

NAME = "Benjamim Coelho"
SUBTITLE = "Developer  •  Gamer  •  Content Creator"
W, H = 1200, 360
HORIZON = 228
FONT = "'Segoe UI Black', 'Arial Black', 'Helvetica Neue', Arial, sans-serif"


def avatar_data(login, path=None):
    if path:
        raw = open(path, "rb").read()
    else:
        with urllib.request.urlopen(f"https://avatars.githubusercontent.com/{login}?s=260") as r:
            raw = r.read()
    mime = "image/png" if raw[:4] == b"\x89PNG" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(raw).decode()}"


def stars():
    import random
    rnd = random.Random(7)
    out = []
    for i in range(70):
        x, y = rnd.uniform(0, W), rnd.uniform(0, HORIZON - 20)
        r = rnd.choice([0.6, 0.8, 1.0, 1.4])
        dur = rnd.uniform(2, 5)
        out.append(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff">'
            f'<animate attributeName="opacity" values="0.2;1;0.2" dur="{dur:.1f}s" '
            f'begin="{rnd.uniform(0, 4):.1f}s" repeatCount="indefinite"/></circle>'
        )
    return "\n".join(out)


def grid():
    out = []
    vx = W * 0.5
    # vertical lines converging to the vanishing point
    for i in range(-24, 25):
        x_bottom = vx + i * 90
        out.append(f'<line x1="{vx + i * 6:.0f}" y1="{HORIZON}" x2="{x_bottom:.0f}" y2="{H}"/>')
    # horizontal lines scrolling towards the viewer
    for k in range(8):
        begin = -k * 0.5
        out.append(
            f'<line x1="0" x2="{W}" y1="{HORIZON}" y2="{HORIZON}">'
            f'<animate attributeName="y1" values="{HORIZON};{H + 10}" keyTimes="0;1" keySplines="0.55 0 1 1" calcMode="spline" dur="4s" begin="{begin}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{HORIZON};{H + 10}" keyTimes="0;1" keySplines="0.55 0 1 1" calcMode="spline" dur="4s" begin="{begin}s" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke-opacity" values="0.2;1" dur="4s" begin="{begin}s" repeatCount="indefinite"/>'
            "</line>"
        )
    return "\n".join(out)


def build(login, avatar):
    sun_cx, sun_cy, sun_r = 1000, 175, 118
    stripes = "".join(
        f'<rect x="{sun_cx - sun_r}" y="{sun_cy + 10 + i * 18}" width="{sun_r * 2}" height="{3 + i * 2}" fill="#000"/>'
        for i in range(6)
    )
    av = 150
    ax, ay = sun_cx - av / 2, sun_cy - av / 2 - 12
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#05010f"/>
    <stop offset="0.55" stop-color="#1a0638"/>
    <stop offset="1" stop-color="#4a0a5e"/>
  </linearGradient>
  <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#2b0540"/>
    <stop offset="1" stop-color="#05010f"/>
  </linearGradient>
  <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffd23f"/>
    <stop offset="0.5" stop-color="#ff6b6b"/>
    <stop offset="1" stop-color="#ff2e97"/>
  </linearGradient>
  <linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ff4fd8"/>
    <stop offset="0.5" stop-color="#b98cff"/>
    <stop offset="1" stop-color="#4fc3ff"/>
  </linearGradient>
  <mask id="sunmask"><rect width="{W}" height="{H}" fill="#fff"/>{stripes.replace('fill="#000"', 'fill="#000"')}</mask>
  <clipPath id="floorclip"><rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}"/></clipPath>
  <clipPath id="avclip"><rect x="{ax}" y="{ay}" width="{av}" height="{av}" rx="18"/></clipPath>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="4" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="softglow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="14"/>
  </filter>
</defs>
<style>
  .fade {{ animation: fade 1.2s ease-out both; }}
  .fade2 {{ animation: fade 1.2s ease-out 0.4s both; }}
  .float {{ animation: float 6s ease-in-out infinite; transform-box: fill-box; }}
  @keyframes fade {{ from {{ opacity: 0; transform: translateY(12px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes float {{ 0%,100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-6px); }} }}
</style>

<rect width="{W}" height="{H}" fill="url(#sky)"/>
<g>{stars()}</g>

<!-- sun -->
<circle cx="{sun_cx}" cy="{sun_cy}" r="{sun_r + 20}" fill="#ff2e97" opacity="0.35" filter="url(#softglow)"/>
<circle cx="{sun_cx}" cy="{sun_cy}" r="{sun_r}" fill="url(#sun)" mask="url(#sunmask)"/>

<!-- floor + grid -->
<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#floor)"/>
<g clip-path="url(#floorclip)" stroke="#ff2e97" stroke-width="1.6" filter="url(#glow)">
{grid()}
</g>
<line x1="0" y1="{HORIZON}" x2="{W}" y2="{HORIZON}" stroke="#ff7ae0" stroke-width="2.5" filter="url(#glow)"/>

<!-- avatar -->
<g class="float">
  <rect x="{ax - 5}" y="{ay - 5}" width="{av + 10}" height="{av + 10}" rx="22" fill="#0b0221" stroke="#4fc3ff" stroke-width="3" filter="url(#glow)"/>
  <image href="{avatar}" xlink:href="{avatar}" x="{ax}" y="{ay}" width="{av}" height="{av}" clip-path="url(#avclip)" preserveAspectRatio="xMidYMid slice"/>
</g>

<!-- text -->
<g class="fade">
  <text x="70" y="140" font-family="{FONT}" font-size="76" font-weight="900" font-style="italic" fill="#ff2e97" opacity="0.55" filter="url(#softglow)">{NAME}</text>
  <text x="70" y="140" font-family="{FONT}" font-size="76" font-weight="900" font-style="italic" fill="url(#name)" stroke="#ffffff" stroke-opacity="0.25" stroke-width="1">{NAME}</text>
</g>
<g class="fade2">
  <rect x="72" y="160" width="430" height="2" fill="#4fc3ff" opacity="0.8"/>
  <text x="72" y="192" font-family="'Segoe UI', Ubuntu, Arial, sans-serif" font-size="22" font-weight="600" letter-spacing="1" fill="#e9d8ff">{SUBTITLE}</text>
</g>
<text x="{W - 24}" y="{H - 16}" text-anchor="end" font-family="'Segoe UI', Ubuntu, Arial, sans-serif" font-size="14" fill="#ffffff" opacity="0.7">github.com/{login}</text>
</svg>
'''


def main():
    login, out = sys.argv[1], sys.argv[2]
    avatar = avatar_data(login, sys.argv[3] if len(sys.argv) > 3 else None)
    with open(out, "w") as f:
        f.write(build(login, avatar))


if __name__ == "__main__":
    main()
