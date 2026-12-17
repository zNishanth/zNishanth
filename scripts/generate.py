#!/usr/bin/env python3
"""Generates assets/hero.svg, assets/terminal.svg and assets/end.svg from live GitHub data. Stdlib only."""
import os, sys, json, math, random, base64, urllib.request, datetime as dt

USER = os.environ.get("PROFILE_USER", "zNishanth")
NAME = "zNishanth"                       # name shown under the planet
LANGUAGES = "Python, C"                  # edit this line to change the languages row
INTERESTS = "LLMs, Backend"              # edit this line to change the interests row
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "system-ui,-apple-system,Segoe UI,Helvetica,Arial,sans-serif"

QUERY = """
query($login:String!){ user(login:$login){
  createdAt
  allRepos: repositories(ownerAffiliation:OWNER, privacy:PUBLIC){ totalCount }
  repositories(ownerAffiliation:OWNER, privacy:PUBLIC, isFork:false, first:100){ nodes{ stargazerCount } }
  contributionsCollection{
    totalCommitContributions
    contributionCalendar{ totalContributions weeks{ contributionDays{ contributionCount } } }
  }
}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        u = json.load(r)["data"]["user"]
    cc = u["contributionsCollection"]
    return dict(
        created=dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00")),
        repos=u["allRepos"]["totalCount"],
        stars=sum(n["stargazerCount"] for n in u["repositories"]["nodes"]),
        commits=cc["totalCommitContributions"],
        total=cc["contributionCalendar"]["totalContributions"],
        weeks=[[d["contributionCount"] for d in w["contributionDays"]] for w in cc["contributionCalendar"]["weeks"]],
    )


def demo():
    rnd = random.Random(7)
    return dict(created=dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=374), repos=7, stars=4,
                commits=92, total=116, weeks=[[rnd.choice([0, 0, 0, 1, 2, 4, 7]) for _ in range(7)] for _ in range(53)])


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


def hero(d):
    W, H, PH = 900, 390, 259
    BG = "#04050a"
    with open(os.path.join(OUT, "planet.png"), "rb") as f:
        img = base64.b64encode(f.read()).decode()
    stats = f'{d["total"]} contributions · {d["commits"]} commits · {d["repos"]} repos · {d["stars"]} stars'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(NAME)}: a black hole with a glowing accretion disk.">
<defs>
<linearGradient id="fb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>
<linearGradient id="ft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>
<clipPath id="rc"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#rc)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<image href="data:image/png;base64,{img}" x="0" y="0" width="{W}" height="{PH}" preserveAspectRatio="xMidYMid slice"/>
<rect x="0" y="0" width="{W}" height="36" fill="url(#ft)"/>
<rect x="0" y="{PH - 60}" width="{W}" height="60" fill="url(#fb)"/>
</g>
<text x="{W // 2}" y="304" text-anchor="middle" fill="#f2efe8" font-family="{SANS}" font-size="38" font-weight="300" letter-spacing="8">{esc(NAME)}</text>
<line x1="28" y1="332" x2="{W - 28}" y2="332" stroke="#2a2d3a" stroke-width="1"/>
<text x="{W // 2}" y="362" text-anchor="middle" fill="#f5c16c" font-family="{MONO}" font-size="14" letter-spacing=".5">{esc(stats)}</text>
</svg>'''


def terminal(d):
    y, days = uptime(d["created"])
    up = f'{y} year{"s" if y != 1 else ""}, {days} day{"s" if days != 1 else ""}' if y else f"{days} days"
    rows = [("uptime", up), ("languages", LANGUAGES), ("interests", INTERESTS), ("repos", d["repos"]), ("stars", d["stars"]), ("commits", d["commits"])]
    W, H = 760, 330
    body = ""
    for i, (k, v) in enumerate(rows):
        yy = 112 + i * 28
        lead = 28 + len(k) * 7.8 + 8
        body += (f'<text x="28" y="{yy}" fill="#f0883e" font-size="13">{k}</text>'
                 f'<line x1="{lead:.0f}" y1="{yy - 4}" x2="142" y2="{yy - 4}" stroke="#30363d" stroke-dasharray="1 4"/>'
                 f'<text x="152" y="{yy}" fill="#58a6ff" font-size="13">{esc(v)}</text>')
    weeks = d["weeks"][-19:]
    mx = max([c for w in weeks for c in w] + [1])
    pal = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
    cells = ""
    for wi, w in enumerate(weeks):
        for di, c in enumerate(w):
            lvl = 0 if c == 0 else min(4, math.ceil(4 * c / mx))
            cells += f'<rect x="{430 + wi * 16}" y="{108 + di * 16}" width="13" height="13" rx="2" fill="{pal[lvl]}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Terminal showing GitHub stats for {esc(USER)}">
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
<text x="28" y="72" fill="#3fb950" font-size="14">$ neofetch</text>
{body}
<text x="430" y="92" fill="#8b949e" font-size="12">last 12 months: {d["total"]}</text>
{cells}
<text x="430" y="238" fill="#6e7681" font-size="12">last 19 weeks</text>
<text x="28" y="302" fill="#3fb950" font-size="14">$ <tspan class="cur">_</tspan></text>
</svg>'''


def end():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="90" viewBox="0 0 900 90" role="img" aria-label="End of transmission">
<rect width="900" height="90" rx="14" fill="#04050a"/>
<line x1="28" y1="22" x2="872" y2="22" stroke="#2a2d3a"/><line x1="28" y1="68" x2="872" y2="68" stroke="#2a2d3a"/>
<text x="450" y="52" text-anchor="middle" fill="#8b8fa3" font-family="{MONO}" font-size="14" letter-spacing="6">END OF TRANSMISSION</text>
</svg>'''


if __name__ == "__main__":
    data = fetch() if TOKEN else demo()
    if not TOKEN:
        print("No GITHUB_TOKEN set: using demo data", file=sys.stderr)
    os.makedirs(OUT, exist_ok=True)
    for fn, svg in (("hero.svg", hero(data)), ("terminal.svg", terminal(data)), ("end.svg", end())):
        with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
            f.write(svg)
    print("ok")
