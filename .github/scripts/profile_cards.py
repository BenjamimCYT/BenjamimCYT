"""Generate blue profile SVG cards (stats, languages, quote, activity graph) from the GitHub GraphQL API.

Usage: python profile_cards.py <username> <output_dir>
Needs GITHUB_TOKEN in the environment.
"""
import datetime as dt
import json
import os
import sys
import urllib.request

BG, PANEL, GRID = "#06141b", "#11212d", "#253745"
BLUE, BLUE_LIGHT, BLUE_DARK = "#3B82F6", "#93C5FD", "#1E40AF"
TEXT, MUTED = "#E6EDF3", "#8B9BB4"
FONT = "'Segoe UI', Ubuntu, 'Helvetica Neue', Sans-Serif"

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    name
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, first: 100, isFork: false) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


# Languages left out of the card.
HIDDEN_LANGUAGES = {"Java"}
LANGUAGE_COLORS = ["#3B82F6", "#93C5FD", "#1D4ED8", "#FFD27A", "#5B7DB8"]
# One per day, in turn.
QUOTES = [
    (["Talk is cheap.", "Show me the code."], "Linus Torvalds"),
    (["Simplicity is prerequisite", "for reliability."], "Edsger W. Dijkstra"),
    (["Premature optimization is", "the root of all evil."], "Donald Knuth"),
    (["Programs must be written for", "people to read, and only", "incidentally for machines", "to execute."], "Abelson and Sussman"),
]


def fetch(login):
    now = dt.datetime.now(dt.timezone.utc)
    body = json.dumps({
        "query": QUERY,
        "variables": {
            "login": login,
            "from": (now - dt.timedelta(days=365)).isoformat(),
            "to": now.isoformat(),
        },
    }).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req) as resp:
        data = json.load(resp)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def stats_svg(user, login):
    cc = user["contributionsCollection"]
    rows = [
        ("Total Stars", sum(r["stargazerCount"] for r in user["repositories"]["nodes"])),
        ("Commits (last year)", cc["totalCommitContributions"]),
        ("Pull Requests", cc["totalPullRequestContributions"]),
        ("Issues", cc["totalIssueContributions"]),
        ("Public Repositories", user["repositories"]["totalCount"]),
        ("Followers", user["followers"]["totalCount"]),
    ]
    w, h = 495, 195
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{BG}" stroke="{GRID}"/>',
        f'<text x="25" y="36" font-family="{FONT}" font-size="18" font-weight="600" fill="{BLUE}">'
        f'{esc(user["name"] or login)}\'s GitHub Stats</text>',
    ]
    for i, (label, value) in enumerate(rows):
        y = 70 + i * 22
        out.append(f'<circle cx="31" cy="{y-5}" r="4" fill="{BLUE}"/>')
        out.append(f'<text x="45" y="{y}" font-family="{FONT}" font-size="14" fill="{TEXT}">{label}:</text>')
        out.append(f'<text x="250" y="{y}" font-family="{FONT}" font-size="14" font-weight="700" fill="{BLUE_LIGHT}">{value:,}</text>')
    # contribution ring
    total = cc["contributionCalendar"]["totalContributions"]
    cx, cy, r = 405, 105, 48
    out += [
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GRID}" stroke-width="7"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{BLUE}" stroke-width="7" stroke-linecap="round"/>',
        f'<text x="{cx}" y="{cy+2}" text-anchor="middle" font-family="{FONT}" font-size="22" font-weight="700" fill="{TEXT}">{total:,}</text>',
        f'<text x="{cx}" y="{cy+20}" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{MUTED}">contributions</text>',
        "</svg>",
    ]
    return "\n".join(out)


def card(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{BG}" stroke="{GRID}"/>{body}</svg>')


def languages_svg(user):
    sizes = {}
    for repo in user["repositories"]["nodes"]:
        for edge in (repo.get("languages") or {}).get("edges", []):
            name = edge["node"]["name"]
            if name not in HIDDEN_LANGUAGES:
                sizes[name] = sizes.get(name, 0) + edge["size"]
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:5]
    body = [f'<text x="25" y="36" font-size="18" font-weight="600" fill="{BLUE}">Most used languages</text>']
    if not top:
        body.append(f'<text x="25" y="80" font-size="14" fill="{MUTED}">No code in public repositories yet.</text>')
        return card(495, 195, "".join(body))
    total, x = sum(sizes.values()), 25.0
    body.append('<clipPath id="bar"><rect x="25" y="56" width="445" height="12" rx="6"/></clipPath>'
                f'<rect x="25" y="56" width="445" height="12" rx="6" fill="{GRID}"/><g clip-path="url(#bar)">')
    for (_, size), color in zip(top, LANGUAGE_COLORS):
        w = 445 * size / total
        body.append(f'<rect x="{x:.1f}" y="56" width="{w:.1f}" height="12" fill="{color}"/>')
        x += w
    body.append("</g>")
    for i, ((name, size), color) in enumerate(zip(top, LANGUAGE_COLORS)):
        cx, cy = 31 + i % 2 * 225, 98 + i // 2 * 30
        body.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="{color}"/><text x="{cx + 14}" y="{cy + 5}" font-size="14" fill="{TEXT}">'
                    f'{esc(name)} <tspan fill="{MUTED}">{100 * size / total:.1f}%</tspan></text>')
    return card(495, 195, "".join(body))


def quote_svg(day):
    lines, author = QUOTES[day.toordinal() % len(QUOTES)]
    y = 97.5 - (len(lines) * 26 + 30) / 2 + 20
    body = [f'<text x="247.5" y="{y + i * 26:.0f}" text-anchor="middle" font-size="19" font-weight="600" fill="{TEXT}">{esc(line)}</text>'
            for i, line in enumerate(lines)]
    body.append(f'<text x="247.5" y="{y + len(lines) * 26 + 8:.0f}" text-anchor="middle" font-size="14" fill="{BLUE_LIGHT}">{author}</text>')
    return card(495, 195, "".join(body))


def activity_svg(user, login, days=31):
    all_days = [d for wk in user["contributionsCollection"]["contributionCalendar"]["weeks"]
                for d in wk["contributionDays"]]
    pts = all_days[-days:]
    counts = [d["contributionCount"] for d in pts]
    w, h = 1000, 340
    left, right, top, bottom = 60, 30, 70, 50
    pw, ph = w - left - right, h - top - bottom
    peak = max(max(counts), 4)
    step = max(1, -(-peak // 4))
    ymax = step * 4

    def xy(i, c):
        return left + pw * i / (len(counts) - 1), top + ph * (1 - c / ymax)

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        "<defs>",
        f'<linearGradient id="area" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{BLUE}" stop-opacity="0.55"/>'
        f'<stop offset="100%" stop-color="{BLUE_DARK}" stop-opacity="0.05"/></linearGradient>',
        "</defs>",
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{BG}" stroke="{GRID}"/>',
        f'<text x="{w/2}" y="40" text-anchor="middle" font-family="{FONT}" font-size="20" font-weight="600" fill="{BLUE}">'
        f'{esc(user["name"] or login)}\'s Contribution Graph</text>',
    ]
    for k in range(5):
        v = step * k
        y = top + ph * (1 - v / ymax)
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{w-right}" y2="{y:.1f}" stroke="{GRID}" stroke-dasharray="4 4"/>')
        out.append(f'<text x="{left-12}" y="{y+4:.1f}" text-anchor="end" font-family="{FONT}" font-size="12" fill="{MUTED}">{v}</text>')
    coords = [xy(i, c) for i, c in enumerate(counts)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)
    out.append(f'<polygon points="{left},{top+ph} {line} {w-right},{top+ph}" fill="url(#area)"/>')
    out.append(f'<polyline points="{line}" fill="none" stroke="{BLUE}" stroke-width="2.5" stroke-linejoin="round"/>')
    for (x, y), d in zip(coords, pts):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{BLUE_LIGHT}"><title>{d["date"]}: {d["contributionCount"]}</title></circle>')
        out.append(f'<text x="{x:.1f}" y="{top+ph+20}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{MUTED}">{int(d["date"][8:])}</text>')
    out.append(f'<text x="{w/2}" y="{h-8}" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{MUTED}">Days</text>')
    out.append(f'<text x="18" y="{top+ph/2}" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{MUTED}" transform="rotate(-90 18 {top+ph/2})">Contributions</text>')
    out.append("</svg>")
    return "\n".join(out)


def main():
    login, outdir = sys.argv[1], sys.argv[2]
    user = fetch(login) if len(sys.argv) < 4 else json.load(open(sys.argv[3]))
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "stats.svg"), "w") as f:
        f.write(stats_svg(user, login))
    with open(os.path.join(outdir, "languages.svg"), "w") as f:
        f.write(languages_svg(user))
    with open(os.path.join(outdir, "quote.svg"), "w") as f:
        f.write(quote_svg(dt.date.today()))
    with open(os.path.join(outdir, "activity-graph.svg"), "w") as f:
        f.write(activity_svg(user, login))


if __name__ == "__main__":
    main()
