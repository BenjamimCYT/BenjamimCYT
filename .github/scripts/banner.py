"""Generate an animated futuristic profile banner with the user's avatar embedded.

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
FONT = "'Segoe UI', 'Inter', 'Helvetica Neue', Arial, sans-serif"


def avatar_data(login, path=None):
    if path:
        raw = open(path, "rb").read()
    else:
        with urllib.request.urlopen(f"https://avatars.githubusercontent.com/{login}?s=260") as r:
            raw = r.read()
    mime = "image/png" if raw[:4] == b"\x89PNG" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(raw).decode()}"


def dot_grid():
    out = []
    for y in range(20, H, 24):
        for x in range(20, W, 24):
            out.append(f'<circle cx="{x}" cy="{y}" r="1"/>')
    return "".join(out)


def build(login, avatar):
    cx, cy, av = 1000, 180, 168
    r = av / 2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#030b12"/>
    <stop offset="0.6" stop-color="#06141b"/>
    <stop offset="1" stop-color="#0b1f2e"/>
  </linearGradient>
  <radialGradient id="orb" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#3B82F6" stop-opacity="0.45"/>
    <stop offset="1" stop-color="#3B82F6" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="fadeMask" cx="0.75" cy="0.5" r="0.8">
    <stop offset="0" stop-color="#fff"/>
    <stop offset="1" stop-color="#000"/>
  </radialGradient>
  <mask id="gridmask"><rect width="{W}" height="{H}" fill="url(#fadeMask)"/></mask>
  <linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#FFFFFF"/>
    <stop offset="1" stop-color="#93C5FD"/>
  </linearGradient>
  <linearGradient id="scan" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#60A5FA" stop-opacity="0"/>
    <stop offset="0.5" stop-color="#60A5FA" stop-opacity="0.9"/>
    <stop offset="1" stop-color="#60A5FA" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="avclip"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<style>
  .fade {{ animation: fade 1s ease-out both; }}
  .fade2 {{ animation: fade 1s ease-out 0.3s both; }}
  .fade3 {{ animation: fade 1s ease-out 0.6s both; }}
  .spin {{ animation: spin 14s linear infinite; transform-origin: {cx}px {cy}px; }}
  .spinr {{ animation: spin 22s linear infinite reverse; transform-origin: {cx}px {cy}px; }}
  .pulse {{ animation: pulse 2s ease-in-out infinite; }}
  @keyframes fade {{ from {{ opacity: 0; transform: translateX(-12px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
  @keyframes pulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
</style>

<rect width="{W}" height="{H}" fill="url(#bg)"/>
<g fill="#3B82F6" opacity="0.22" mask="url(#gridmask)">{dot_grid()}</g>
<circle cx="{cx}" cy="{cy}" r="230" fill="url(#orb)"/>

<!-- scan line -->
<rect x="0" y="0" width="{W}" height="1.5" fill="url(#scan)">
  <animate attributeName="y" values="0;{H};0" dur="9s" repeatCount="indefinite"/>
</rect>

<!-- HUD corners -->
<g stroke="#3B82F6" stroke-width="2" fill="none" opacity="0.7">
  <path d="M24 56 V24 H56"/><path d="M{W-56} 24 H{W-24} V56"/>
  <path d="M24 {H-56} V{H-24} H56"/><path d="M{W-56} {H-24} H{W-24} V{H-56}"/>
</g>

<!-- avatar with rotating rings -->
<g class="spin" fill="none" stroke="#60A5FA" stroke-width="2.5" stroke-linecap="round" filter="url(#glow)">
  <circle cx="{cx}" cy="{cy}" r="{r + 16}" stroke-dasharray="120 60 30 60" />
</g>
<g class="spinr" fill="none" stroke="#253745" stroke-width="1.5">
  <circle cx="{cx}" cy="{cy}" r="{r + 32}" stroke-dasharray="4 10"/>
</g>
<circle cx="{cx}" cy="{cy}" r="{r + 4}" fill="#06141b" stroke="#3B82F6" stroke-width="2"/>
<image href="{avatar}" xlink:href="{avatar}" x="{cx - r}" y="{cy - r}" width="{av}" height="{av}" clip-path="url(#avclip)" preserveAspectRatio="xMidYMid slice"/>

<!-- text -->
<g class="fade">
  <text x="80" y="104" font-family="'JetBrains Mono', 'Fira Code', Consolas, monospace" font-size="16" letter-spacing="4" fill="#60A5FA">&lt;/&gt;  HELLO WORLD</text>
</g>
<g class="fade2">
  <text x="76" y="178" font-family="{FONT}" font-size="72" font-weight="800" letter-spacing="-1" fill="url(#name)">{NAME}</text>
</g>
<g class="fade3">
  <rect x="80" y="202" width="64" height="3" rx="1.5" fill="#3B82F6"/>
  <text x="80" y="246" font-family="'Segoe UI', Ubuntu, Arial, sans-serif" font-size="22" font-weight="500" letter-spacing="1" fill="#C9D6E3">{SUBTITLE}</text>
  <circle cx="86" cy="285" r="5" fill="#22C55E" class="pulse"/>
  <text x="100" y="291" font-family="'JetBrains Mono', 'Fira Code', Consolas, monospace" font-size="14" fill="#8B9BB4">online · github.com/{login}</text>
</g>
</svg>
'''


def main():
    login, out = sys.argv[1], sys.argv[2]
    avatar = avatar_data(login, sys.argv[3] if len(sys.argv) > 3 else None)
    with open(out, "w") as f:
        f.write(build(login, avatar))


if __name__ == "__main__":
    main()
