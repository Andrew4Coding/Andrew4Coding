import json

from draw import ROOT, THEMES, glyphs, text, write

STATS = [("16+", "Projects shipped"), ("5+", "iOS apps released"), ("3+", "Years of engineering")]

HERO = {
    "": {
        "size": (1280, 520), "title": (148, 196), "sub": (26, 40, 270),
        "lines": ["Software engineer and CS student building mobile, web,", "and cloud products, from native iOS apps to full-stack systems."],
        "stats": (352, 190, 116, 14, 42, 17),
    },
    "-mobile": {
        "size": (720, 640), "title": (100, 158), "sub": (31, 46, 234),
        "lines": ["Software engineer and CS student", "building mobile, web, and cloud", "products, from native iOS apps to", "full-stack systems."],
        "stats": (430, 212, 132, 12, 50, 19),
    },
}

HERO_CSS = """
.l{animation:rise .9s cubic-bezier(.2,.8,.2,1) both}
@keyframes rise{from{opacity:0;transform:translateY(46px)}}
.f{animation:fade .9s ease-out both}
@keyframes fade{from{opacity:0;transform:translateY(16px)}}
.g{transform-box:fill-box;transform-origin:50% 50%;animation:glow 8s ease-in-out infinite}
@keyframes glow{0%,100%{transform:scale(.88);opacity:.75}50%{transform:scale(1.08);opacity:1}}
"""


def hero(theme, suffix):
    c, spec = THEMES[theme], HERO[suffix]
    w, h = spec["size"]
    size, baseline = spec["title"]
    letters, width = glyphs("hi, i'm andrew", size, family="Sora", weight=400, tracking=-0.03)
    out = [
        f'<defs><radialGradient id="g"><stop stop-color="{c["glow"]}" stop-opacity="{c["glow_opacity"]}"/><stop offset="1" stop-color="{c["glow"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="t" gradientUnits="userSpaceOnUse" x1="0" y1="{-size * .75}" x2="0" y2="{size * .2}"><stop offset=".35" stop-color="{c["text"]}"/><stop offset="1" stop-color="{c["fade"]}"/></linearGradient></defs>',
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="36" fill="{c["bg"]}" stroke="{c["outline"]}" stroke-width="2"/>',
        f'<ellipse class="g" cx="{w / 2}" cy="{baseline}" rx="{w * .46}" ry="{h * .46}" fill="url(#g)"/>',
        f'<g transform="translate({(w - width) / 2:.2f} {baseline})" fill="url(#t)">',
    ]
    out += [f'<path class="l" style="animation-delay:{i * .045:.3f}s" d="{d}"/>' for i, d in enumerate(letters) if d]
    out.append("</g>")

    fs, lh, y = spec["sub"]
    for i, line in enumerate(spec["lines"]):
        out.append(f'<g class="f" style="animation-delay:{.55 + i * .08:.2f}s">{text(line, w / 2, y + i * lh, fs, c["muted"], "middle")}</g>')

    y, cw, ch, gap, big, small = spec["stats"]
    left = (w - 3 * cw - 2 * gap) / 2
    for i, (value, label) in enumerate(STATS):
        x = left + i * (cw + gap)
        out.append(
            f'<g class="f" style="animation-delay:{.8 + i * .1:.1f}s"><rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="20" fill="{c["card"]}"/>'
            + text(value, x + cw / 2, y + ch * .5, big, c["text"], "middle", family="Sora", weight=400)
            + text(label, x + cw / 2, y + ch * .79, small, c["muted"], "middle") + "</g>"
        )

    label = "hi, i'm andrew. " + " ".join(spec["lines"]) + " " + ", ".join(f"{v} {l.lower()}" for v, l in STATS) + "."
    write(f"hero{suffix}-{theme}.svg", w, h, label, HERO_CSS, "".join(out))


ROWS = [
    ["swift", "react", "xcode", "nextdotjs", "fastlane", "typescript", "flutter", "reactrouter", "laravel", "svelte", "opencv", "nuxt", "python", "scikitlearn", "mqtt", "git", "vercel"],
    ["nestjs", "postgresql", "hono", "docker", "go", "kubernetes", "rust", "grafana", "springboot", "redis", "django", "prisma", "firebase", "googlecloud", "flydotio", "cloudflare", "k6"],
]


def luminance(hex_color):
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
    return .2126 * r + .7152 * g + .0722 * b


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def skills(theme):
    c = THEMES[theme]
    icons = json.loads((ROOT / "scripts/icons/icons.json").read_text())
    w, pad, ch, gap = 1280, 28, 76, 14
    h = pad * 2 + ch * 2 + gap
    css, body = "", []
    for r, row in enumerate(ROWS):
        x, chips = 0, []
        for slug in row:
            path = (ROOT / f"scripts/icons/{slug}.svg").read_text().split(' d="')[1].split('"')[0]
            title = {"Flydotio": "Fly.io"}.get(icons[slug]["title"], icons[slug]["title"])
            label_width = glyphs(title, 22, weight=500)[1]
            cw = 24 + 32 + 14 + label_width + 26
            color = icons[slug]["hex"] if contrast(icons[slug]["hex"], c["card"]) >= 3 else c["text"]
            chips.append(
                f'<g transform="translate({x:.1f} 0)"><rect width="{cw:.1f}" height="{ch}" rx="22" fill="{c["card"]}"/>'
                f'<path transform="translate(24 22) scale(1.3333)" fill="{color}" d="{path}"/>{text(title, 70, 46, 22, c["text"], weight=500)}</g>'
            )
            x += cw + gap
        start, end = (0, -x) if r == 0 else (-x, 0)
        css += f".r{r}{{animation:m{r} {x / 42:.0f}s linear infinite}}@keyframes m{r}{{from{{transform:translateX({start:.1f}px)}}to{{transform:translateX({end:.1f}px)}}}}"
        body.append(
            f'<g transform="translate(0 {pad + r * (ch + gap)})"><g class="r{r}"><g id="s{r}">{"".join(chips)}</g><use href="#s{r}" x="{x:.1f}"/></g></g>'
        )
    frame = (
        f'<defs><linearGradient id="e"><stop stop-color="#000"/><stop offset=".08" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="k"><rect width="{w}" height="{h}" fill="url(#e)"/></mask></defs><rect width="{w}" height="{h}" rx="30" fill="{c["bg"]}"/><g mask="url(#k)">{"".join(body)}</g>'
    )
    names = ", ".join(icons[s]["title"] for row in ROWS for s in row)
    write(f"skills-{theme}.svg", w, h, f"Tools I build with: {names}", css, frame)


LINKS = [("portfolio", "andrewaryo.com", True), ("cv", "Download CV", False), ("linkedin", "LinkedIn", False), ("instagram", "Instagram", False), ("x", "X", False), ("email", "Email me", False)]


def pill(theme, name, label, primary):
    c = THEMES[theme]
    bg, fg = (c["text"], c["bg"]) if primary else (c["card2"], c["text"])
    width = round(glyphs(label, 16, weight=500)[1] + 40)
    write(f"link-{name}-{theme}.svg", width, 42, label, "", f'<rect width="{width}" height="42" rx="21" fill="{bg}"/>' + text(label, width / 2, 26.6, 16, fg, "middle", weight=500))


for theme in THEMES:
    for suffix in HERO:
        hero(theme, suffix)
    skills(theme)
    for link in LINKS:
        pill(theme, *link)
