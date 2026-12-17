#!/usr/bin/env python3
"""
Builds assets/hero.svg, assets/terminal.svg and assets/end.svg from live GitHub data.
Pure standard library. Runs inside GitHub Actions (see .github/workflows/update-profile.yml).
"""
import os, sys, json, math, random, urllib.request, datetime as dt

USER = os.environ.get("PROFILE_USER", "zNishanth")
NAME = "zNishanth"                  # name shown under the planet
INTERESTS = "LLMs, Backend"         # only value that is not read from GitHub (edit freely)
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
LANG_FIELDS = "languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name color } } }"

QUERY = """
query($login:String!){ user(login:$login){
  createdAt
  allRepos: repositories(ownerAffiliations:OWNER, privacy:PUBLIC){ totalCount }
  repositories(ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false, first:100){
    nodes{ stargazerCount %(L)s }
  }
  contributionsCollection{
    totalCommitContributions
    totalPullRequestContributions
    contributionCalendar{ totalContributions }
    commitContributionsByRepository(maxRepositories:100){
      repository{ %(L)s }
      contributions{ totalCount }
    }
  }
}}""" % {"L": LANG_FIELDS}


def gql():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload and not payload.get("data"):
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]


def add_langs(acc, repo_langs, weight):
    edges = repo_langs["edges"]
    total = sum(e["size"] for e in edges)
    if not total or not weight:
        return
    for e in edges:
        n = e["node"]
        slot = acc.setdefault(n["name"], {"v": 0.0, "color": n.get("color")})
        slot["v"] += weight * e["size"] / total


def fetch():
    u = gql()
    cc = u["contributionsCollection"]
    by_commit, by_code = {}, {}
    for item in cc["commitContributionsByRepository"]:
        add_langs(by_commit, item["repository"]["languages"], item["contributions"]["totalCount"])
    for node in u["repositories"]["nodes"]:
        for e in node["languages"]["edges"]:
            n = e["node"]
            slot = by_code.setdefault(n["name"], {"v": 0.0, "color": n.get("color")})
            slot["v"] += e["size"]
    if sum(v["v"] for v in by_commit.values()) > 0:
        langs, basis = by_commit, "commit"
    else:
        langs, basis = by_code, "code"
    return dict(
        created=dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00")),
        repos=u["allRepos"]["totalCount"],
        stars=sum(n["stargazerCount"] for n in u["repositories"]["nodes"]),
        commits=cc["totalCommitContributions"],
        prs=cc["totalPullRequestContributions"],
        total=cc["contributionCalendar"]["totalContributions"],
        langs=langs, basis=basis,
    )


def demo():
    """Local preview only (no token). Built from your public repos' main languages, not commit data."""
    return dict(created=dt.datetime(2025, 12, 6, 10, 16, tzinfo=dt.timezone.utc), repos=7, stars=4,
                commits=92, prs=0, total=116, basis="code",
                langs={"Python": {"v": 3, "color": "#3572A5"}, "HTML": {"v": 2, "color": "#e34c26"},
                       "C++": {"v": 1, "color": "#f34b7d"}})


def uptime(created):
    now = dt.datetime.now(dt.timezone.utc)
    y = now.year - created.year
    anniv = created.replace(year=created.year + y)
    if anniv > now:
        y -= 1
        anniv = created.replace(year=created.year + y)
    return y, (now - anniv).days


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def readable(color):
    """Lift very dark language colours so they stay visible on the dark card."""
    c = (color or "#8b949e").lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    if 0.299 * r + 0.587 * g + 0.114 * b < 90:
        r, g, b = (int(v + (255 - v) * 0.45) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


# --------------------------------------------------------------------------- hero
def hero(d):
    import base64
    W, H, PH = 900, 390, 259
    CX, CY, SQ, TILT = 449, 150, 0.21, -7        # black-hole centre / disk squash / disk tilt (matches planet.png)
    BG = "#04050a"
    rnd = random.Random(11)
    with open(os.path.join(OUT, "planet.png"), "rb") as f:
        img = base64.b64encode(f.read()).decode()

    css = [
        "@keyframes d1{to{transform:translate(2px,-1.5px)}}",
        "@keyframes d2{to{transform:translate(-1.6px,2px)}}",
        "@keyframes d3{to{transform:translate(1.8px,1.4px)}}",
        "@keyframes tw{0%,100%{opacity:.2}50%{opacity:.9}}",
        ".a1{animation:d1 34s ease-in-out infinite alternate}",
        ".a2{animation:d2 41s ease-in-out infinite alternate}",
        ".a3{animation:d3 47s ease-in-out infinite alternate}",
        ".a1.t{animation:d1 34s ease-in-out infinite alternate,tw 6s ease-in-out infinite}",
        ".a2.t{animation:d2 41s ease-in-out infinite alternate,tw 7s ease-in-out infinite}",
        ".a3.t{animation:d3 47s ease-in-out infinite alternate,tw 5s ease-in-out infinite}",
    ]

    # a few extra stars that drift very slightly (the picture already has its own static ones)
    stars = ""
    for _ in range(55):
        x, y = rnd.uniform(10, W - 10), rnd.uniform(10, 255)
        if abs(x - CX) < 270 and abs(y - CY) < 70:      # keep the disk area clean
            continue
        cls = f"a{rnd.randint(1, 3)}" + (" t" if rnd.random() < .3 else "")
        stars += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.choice([0.8, 1, 1.3])}" fill="#fff" opacity="{rnd.choice([.35, .5, .65])}" '
                  f'class="{cls}" style="animation-delay:-{rnd.randint(0, 40)}s,-{rnd.randint(0, 6)}s"/>')

    # slow orbiting streaks laid over the disk of the picture (outside the black hole and its rings)
    N, R0, R1 = 12, 104, 244
    rings = ""
    for k in range(N):
        R = R0 + k * (R1 - R0) / (N - 1)
        circ = 2 * math.pi * R
        col = rnd.choice(["#ffd391", "#f4ad52", "#e8923c", "#efe6d6"]) if k < 8 else rnd.choice(["#c98a3a", "#b9731f"])
        parts, tot = [], 0.0
        while tot < circ:
            dash, gap = rnd.uniform(14, 60), rnd.uniform(40, 150)
            parts += [dash, gap]
            tot += dash + gap
        f = circ / tot
        arr = [round(v * f, 2) for v in parts]
        total = round(sum(arr), 2)
        css.append(f"@keyframes r{k}{{to{{stroke-dashoffset:-{total}}}}}")
        css.append(f".r{k}{{animation:r{k} {110 + k * 18}s linear infinite}}")
        rings += (f'<circle class="r{k}" r="{R:.1f}" fill="none" stroke="{col}" stroke-width="2.6" '
                  f'stroke-dasharray="{" ".join(map(str, arr))}" opacity="{max(.25, .62 - k * .03):.2f}"/>')
    css.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}}")

    stats = f'{d["total"]} contributions · {d["commits"]} commits · {d["repos"]} repos · {d["stars"]} stars'
    hole = (f"M0 0H{W}V{H}H0Z M{CX - 78} {CY}a78 78 0 1 0 156 0a78 78 0 1 0 -156 0Z")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(NAME)}: a black hole with a slowly rotating accretion disk.">
<style>{"".join(css)}</style>
<defs>
<linearGradient id="fb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>
<linearGradient id="ft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath>
<clipPath id="nohole"><path clip-rule="evenodd" d="{hole}"/></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<image href="data:image/png;base64,{img}" x="0" y="0" width="{W}" height="{PH}" preserveAspectRatio="xMidYMid slice"/>
<rect x="0" y="0" width="{W}" height="36" fill="url(#ft)"/>
<rect x="0" y="{PH - 60}" width="{W}" height="60" fill="url(#fb)"/>
{stars}
<g clip-path="url(#nohole)"><g transform="translate({CX} {CY}) rotate({TILT})"><g transform="scale(1 {SQ})">{rings}</g></g></g>
</g>
<text x="{W // 2}" y="304" text-anchor="middle" fill="#f2efe8" font-family="{SANS}" font-size="38" font-weight="300" letter-spacing="8">{esc(NAME)}</text>
<line x1="28" y1="332" x2="{W - 28}" y2="332" stroke="#2a2d3a" stroke-width="1"/>
<text x="{W // 2}" y="362" text-anchor="middle" fill="#f5c16c" font-family="{MONO}" font-size="14" letter-spacing=".5">{esc(stats)}</text>
</svg>'''


# ------------------------------------------------------------------------ terminal
def donut(d):
    items = sorted(d["langs"].items(), key=lambda kv: -kv[1]["v"])
    total = sum(v["v"] for _, v in items)
    cx, cy, r, sw = 672, 196, 50, 24
    title = "Top Languages by Commit" if d["basis"] == "commit" else "Top Languages by Code"
    out = f'<text x="430" y="92" fill="#ff6e6e" font-size="14" font-weight="bold">{title}</text>'
    if not total:
        out += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#21262d" stroke-width="{sw}"/>'
                f'<text x="430" y="128" fill="#8b949e" font-size="12">no commit data yet</text>')
        return out, "n/a"
    top = items[:5]
    rest = sum(v["v"] for _, v in items[5:])
    segs = [(n, v["v"], readable(v["color"])) for n, v in top]
    if rest > 0:
        segs.append(("Other", rest, "#6e7681"))
    circ = 2 * math.pi * r
    start = 0.0
    for i, (n, v, col) in enumerate(segs):
        frac = v / total
        ln = max(frac * circ - (1.5 if len(segs) > 1 else 0), 0.5)
        out += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="{sw}" '
                f'stroke-dasharray="{ln:.2f} {circ - ln:.2f}" stroke-dashoffset="{-start:.2f}" '
                f'transform="rotate(-90 {cx} {cy})"/>')
        pct = frac * 100
        label = f"{pct:.0f}%" if pct >= 1 else "<1%"
        yy = 124 + i * 26
        out += (f'<rect x="430" y="{yy - 11}" width="12" height="12" rx="2" fill="{col}"/>'
                f'<text x="450" y="{yy}" fill="#c9d1d9" font-size="13">{esc(n)} <tspan fill="#8b949e">{label}</tspan></text>')
        start += frac * circ
    names = ", ".join(n for n, _ in items[:3])
    return out, names


def terminal(d):
    y, days = uptime(d["created"])
    up = f'{y} year{"s" if y != 1 else ""}, {days} day{"s" if days != 1 else ""}' if y else f"{days} days"
    chart, names = donut(d)
    rows = [("uptime", up), ("languages", names), ("interests", INTERESTS), ("repos", d["repos"]),
            ("stars earned", d["stars"]), ("commits", d["commits"]),
            ("pull requests", d["prs"])]
    W, H = 760, 326
    body = ""
    for i, (k, v) in enumerate(rows):
        yy = 112 + i * 26
        lead = 28 + len(k) * 7.9 + 8
        body += (f'<text x="28" y="{yy}" fill="#f0883e" font-size="13">{k}</text>'
                 f'<line x1="{lead:.0f}" y1="{yy - 4}" x2="164" y2="{yy - 4}" stroke="#30363d" stroke-dasharray="1 4"/>'
                 f'<text x="174" y="{yy}" fill="#58a6ff" font-size="13">{esc(v)}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Terminal showing live GitHub stats and top languages for {esc(USER)}">
<style>
text{{font-family:{MONO}}}
.cur{{animation:blink 1.1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.cur{{animation:none}}}}
</style>
<rect width="{W}" height="{H}" rx="10" fill="#0d1117" stroke="#30363d"/>
<rect width="{W}" height="36" rx="10" fill="#161b22"/><rect y="24" width="{W}" height="12" fill="#161b22"/>
<circle cx="22" cy="18" r="6" fill="#ff5f56"/><circle cx="44" cy="18" r="6" fill="#ffbd2e"/><circle cx="66" cy="18" r="6" fill="#27c93f"/>
<text x="{W // 2}" y="23" text-anchor="middle" fill="#8b949e" font-size="12">{esc(USER)}@github: ~</text>
<text x="28" y="72" fill="#3fb950" font-size="14">$ stats</text>
{body}
{chart}
<text x="28" y="308" fill="#3fb950" font-size="14">$ <tspan class="cur">_</tspan></text>
</svg>'''


def end():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="90" viewBox="0 0 900 90" role="img" aria-label="End of transmission">
<rect width="900" height="90" rx="14" fill="#04050a"/>
<line x1="28" y1="22" x2="872" y2="22" stroke="#2a2d3a"/><line x1="28" y1="68" x2="872" y2="68" stroke="#2a2d3a"/>
<text x="450" y="52" text-anchor="middle" fill="#8b8fa3" font-family="{MONO}" font-size="14" letter-spacing="6">END OF TRANSMISSION</text>
</svg>'''


if __name__ == "__main__":
    if TOKEN:
        data = fetch()
    else:
        print("No GITHUB_TOKEN set: using DEMO data (preview only)", file=sys.stderr)
        data = demo()
    os.makedirs(OUT, exist_ok=True)
    for fn, svg in (("hero.svg", hero(data)), ("terminal.svg", terminal(data)), ("end.svg", end())):
        with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
            f.write(svg)
    print("ok")
