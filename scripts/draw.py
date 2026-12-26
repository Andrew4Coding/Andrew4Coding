from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

THEMES = {
    "dark": {
        "bg": "#0a0a0a", "card": "#141414", "card2": "#242424", "outline": "#242424",
        "text": "#fafafa", "fade": "#8a8a8a", "muted": "#a1a1a1", "glow": "#ffffff", "glow_opacity": 0.11,
        "levels": ["#1c1c1c", "#4a4a4a", "#7d7d7d", "#b9b9b9", "#fafafa"],
    },
    "light": {
        "bg": "#f6f6f6", "card": "#ffffff", "card2": "#eaeaea", "outline": "#e5e5e5",
        "text": "#0a0a0a", "fade": "#6b6b6b", "muted": "#666666", "glow": "#ffffff", "glow_opacity": 0.9,
        "levels": ["#e7e7e7", "#bdbdbd", "#8c8c8c", "#525252", "#0a0a0a"],
    },
}


@lru_cache
def load(family, weight):
    face = hb.Face((ROOT / "scripts" / "fonts" / f"{family}.ttf").read_bytes())
    font = hb.Font(face)
    font.set_variations({"wght": weight})
    return font, face.upem


# GitHub blocks external and embedded fonts in SVGs, so text ships as outlines.
def glyphs(text, size, family="Geist", weight=400, tracking=0):
    font, upem = load(family, weight)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    scale = size / upem
    x, out = 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(None, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        font.draw_glyph_with_pen(
            info.codepoint,
            TransformPen(pen, (scale, 0, 0, -scale, x + pos.x_offset * scale, 0)),
        )
        out.append(pen.getCommands())
        x += pos.x_advance * scale + tracking * size
    return out, x - tracking * size


def text(content, x, y, size, fill, anchor="start", **font):
    paths, width = glyphs(content, size, **font)
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    return f'<path transform="translate({x:.2f} {y})" fill="{fill}" d="{"".join(paths)}"/>'


def write(name, width, height, label, css, body):
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{label}">'
        f"<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        f"{body}</svg>\n"
    )
