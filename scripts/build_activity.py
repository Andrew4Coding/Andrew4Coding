import json
import os
import urllib.request
from datetime import date

from draw import THEMES, text, write

LOGIN = os.environ.get("PROFILE_LOGIN", "Andrew4Coding")
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


def fetch():
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise SystemExit(payload["errors"])
    return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def longest_streak(days):
    best = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        best = max(best, run)
    return best


def render(calendar, theme, suffix, w, visible_weeks, k):
    c = THEMES[theme]
    days = [day for week in calendar["weeks"] for day in week["contributionDays"]]
    busiest = max(days, key=lambda day: day["contributionCount"])
    when = date.fromisoformat(busiest["date"])
    stats = [
        (f'{calendar["totalContributions"]:,}', "contributions in the last year"),
        (f"{longest_streak(days)} days", "longest streak"),
        (f'{busiest["contributionCount"]:,}', f"on the busiest day, {when.day} {when:%b}"),
    ]
    pad = 44
    out, x, y = [], pad, 0
    for i, (value, label) in enumerate(stats):
        if suffix:
            y = 76 + i * 62
            out.append(text(value, pad, y, 42, c["text"], family="Sora") + text(label, w - pad, y, 24, c["muted"], "end"))
        else:
            x = pad + [0, 480, 800][i]
            y = 116
            out.append(text(value, x, 82, 46, c["text"], family="Sora") + text(label, x, y, 20, c["muted"]))

    weeks = calendar["weeks"][-visible_weeks:]
    step = (w - 2 * pad + 4 * k) / len(weeks)
    cell, top = step - 4 * k, y + 72
    month = None
    for i, week in enumerate(weeks):
        first = date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != month and first.day <= 7 and i < len(weeks) - 2:
            out.append(text(f"{first:%b}", pad + i * step, top - 14, 16 * k, c["muted"]))
        month = first.month
        for day in week["contributionDays"]:
            row = (date.fromisoformat(day["date"]).weekday() + 1) % 7
            level = LEVELS.index(day["contributionLevel"])
            delay = (i + row) * 0.055 - 9
            out.append(
                f'<rect class="d" style="animation-delay:{delay:.2f}s" x="{pad + i * step:.1f}" y="{top + row * step:.1f}" '
                f'width="{cell:.1f}" height="{cell:.1f}" rx="{cell * .28:.1f}" fill="{c["levels"][level]}"/>'
            )
    h = round(top + 7 * step + pad - 4 * k)
    css = (
        ".d{transform-box:fill-box;transform-origin:50% 50%;animation:w 9s ease-in-out infinite}"
        "@keyframes w{0%,9%,100%{transform:none}4%{transform:translateY(-3px) scale(1.22)}}"
    )
    label = ", ".join(f"{v} {l}" for v, l in stats)
    write(f"activity{suffix}-{theme}.svg", w, h, label, css, f'<rect width="{w}" height="{h}" rx="30" fill="{c["bg"]}"/>' + "".join(out))


calendar = fetch()
for theme in THEMES:
    render(calendar, theme, "", 1280, 53, 1)
    render(calendar, theme, "-mobile", 720, 26, 1.5)
