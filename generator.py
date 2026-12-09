#!/usr/bin/env python3
"""Generate the oiltea94 Risograph Overprint Poster GitHub profile suite."""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
README_PATH = ROOT / "README.md"

FONT_MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
FONT_SANS = "'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
FONT_DISPLAY = "'Space Grotesk','Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

PALETTES = {
    "light": {
        "bg": "#F8F3E8",
        "surface": "#FDFBF5",
        "ink": "#17203B",
        "sub": "#3E4A6B",
        "muted": "#6D7896",
        "border": "#17203B",
        "borderSoft": "#D7CEBC",
        "accent": "#0066CC",
        "accentFg": "#FFFFFF",
        "secondary": "#FF4F5E",
        "tertiary": "#0E9472",
        "highlight": "#F59E0B",
        "patternBg": "#EFE8D8",
        "patternFg": "#C9D7EA",
    },
    "dark": {
        "bg": "#121318",
        "surface": "#1A1C24",
        "ink": "#F7F4EC",
        "sub": "#C2C5D3",
        "muted": "#878CA0",
        "border": "#383D4F",
        "borderSoft": "#272B38",
        "accent": "#22D3EE",
        "accentFg": "#0F1218",
        "secondary": "#FF5E7E",
        "tertiary": "#34D399",
        "highlight": "#F5B700",
        "patternBg": "#161822",
        "patternFg": "#263348",
    },
}

METRICS = [
    ("01 · REPOS", "13", "owned · public"),
    ("02 · STARS", "28", "across public repos"),
    ("03 · FOLLOWERS", "11", "network · 7 following"),
    ("04 · LANGUAGES", "5", "JS · Java · Python · HTML"),
]

BUTTONS = [
    ("profile", "GITHUB PROFILE", "https://github.com/oiltea94", True),
    ("dbeaver", "DBEAVER LICENSE", "https://github.com/oiltea94/dbeaver-license", False),
    ("skills", "AGENT SKILLS", "https://github.com/oiltea94/agent-skill-localizer", False),
    ("bruno", "BRUNO LAB", "https://github.com/oiltea94/bruno-license-lab", False),
]

CARDS = [
    {
        "cid": "dbeaver-license",
        "name": "DBeaver License",
        "num": "01",
        "tag": "DBEAVER",
        "d1": "Cross-platform Java GUI/CLI tool for DBeaver license",
        "d2": "generation, import, and backup with EN/ZH UI.",
        "stack": "Java · 24 ★ · 13 forks",
        "url": "https://github.com/oiltea94/dbeaver-license",
    },
    {
        "cid": "dbeaver-license-tool",
        "name": "DBeaver License Tool",
        "num": "02",
        "tag": "DBEAVER TOOL",
        "d1": "License generation, registration import, and backup",
        "d2": "restore in a cross-platform Java GUI/CLI tool.",
        "stack": "Java · 1 ★ · 1 fork",
        "url": "https://github.com/oiltea94/dbeaver-license-tool",
    },
    {
        "cid": "agent-skill-localizer",
        "name": "Agent Skill Localizer",
        "num": "03",
        "tag": "AGENT SKILLS",
        "d1": "Localize Agent Skill display names, descriptions,",
        "d2": "and starter prompts without changing skills.",
        "stack": "Skills · localization",
        "url": "https://github.com/oiltea94/agent-skill-localizer",
    },
    {
        "cid": "bruno-license-lab",
        "name": "Bruno License Lab",
        "num": "04",
        "tag": "BRUNO LAB",
        "d1": "Self-hosted Bruno license protocol lab for activation,",
        "d2": "verification, and refresh, locally or on Cloudflare.",
        "stack": "JavaScript · 1 ★",
        "url": "https://github.com/oiltea94/bruno-license-lab",
    },
    {
        "cid": "npp-formatter",
        "name": "NPP Formatter",
        "num": "05",
        "tag": "NOTEPAD++",
        "d1": "A configurable code formatter and text transformer",
        "d2": "plugin for Notepad++.",
        "stack": "Python · 1 fork",
        "url": "https://github.com/oiltea94/npp-formatter",
    },
    {
        "cid": "npp-yaml-properties",
        "name": "NPP YAML Properties",
        "num": "06",
        "tag": "YAML ↔ PROPERTIES",
        "d1": "A Notepad++ plugin for YAML ↔ Java Properties conversion",
        "d2": "with automatic format detection.",
        "stack": "Python · 1 fork",
        "url": "https://github.com/oiltea94/npp-yaml-properties",
    },
]

BENTO_ROWS = 2


def esc(value: str) -> str:
    return escape(value)


def reg_mark(cx: float, cy: float, r: float, stroke: str, accent: str | None = None) -> str:
    arm = r + 2.6
    ghost = (
        f'<circle cx="{cx + 1.1:.1f}" cy="{cy + 1.1:.1f}" r="{r:.1f}" fill="none" '
        f'stroke="{accent}" stroke-opacity="0.55" stroke-width="0.9"/>'
        if accent
        else ""
    )
    return (
        '<g aria-hidden="true">'
        f'{ghost}'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{stroke}" stroke-width="1"/>'
        f'<line x1="{cx - arm:.1f}" y1="{cy:.1f}" x2="{cx + arm:.1f}" y2="{cy:.1f}" stroke="{stroke}" stroke-width="1"/>'
        f'<line x1="{cx:.1f}" y1="{cy - arm:.1f}" x2="{cx:.1f}" y2="{cy + arm:.1f}" stroke="{stroke}" stroke-width="1"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.1" fill="{stroke}"/>'
        '</g>'
    )


def halftone_pattern(pat_id: str, dot_color: str, dot_opacity: float, step: int = 8, radius: float = 1.35) -> str:
    half = step / 2
    q1 = step * 0.25
    q3 = step * 0.75
    return (
        f'<pattern id="{pat_id}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<circle cx="{q1:.1f}" cy="{q1:.1f}" r="{radius:.2f}" fill="{dot_color}" fill-opacity="{dot_opacity:.2f}"/>'
        f'<circle cx="{q3:.1f}" cy="{q3:.1f}" r="{radius:.2f}" fill="{dot_color}" fill-opacity="{dot_opacity:.2f}"/>'
        f'<circle cx="{half:.1f}" cy="{step:.1f}" r="{radius * 0.75:.2f}" fill="{dot_color}" fill-opacity="{dot_opacity * 0.55:.2f}"/>'
        '</pattern>'
    )


def motion_style(uid: str) -> str:
    return f'''<style>
  @media (prefers-reduced-motion: no-preference) {{
    @keyframes driftA-{uid} {{ 0%, 100% {{ transform: translate(0, 0); }} 50% {{ transform: translate(-2.4px, -1.5px); }} }}
    @keyframes driftB-{uid} {{ 0%, 100% {{ transform: translate(0, 0); }} 50% {{ transform: translate(2.4px, 1.5px); }} }}
    .plate-a-{uid} {{ animation: driftA-{uid} 6.5s ease-in-out infinite; }}
    .plate-b-{uid} {{ animation: driftB-{uid} 6.5s ease-in-out infinite; }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    .plate-a-{uid}, .plate-b-{uid} {{ animation: none !important; }}
  }}
</style>'''


def build_hero(mode: str, p: dict[str, str]) -> str:
    w, h = 846, 300
    uid = f"hero-{mode}"
    pat_main = f"ht-hero-a-{mode}"
    pat_sec = f"ht-hero-b-{mode}"
    plate_spec = "PLATE A: COBALT · PLATE B: CORAL" if mode == "light" else "PLATE A: CYAN · PLATE B: PINK"
    ht_a_op = 0.24 if mode == "light" else 0.22
    ht_b_op = 0.16 if mode == "light" else 0.16
    corners = (
        reg_mark(12, 12, 4, p["ink"], p["secondary"])
        + reg_mark(w - 12, 12, 4, p["ink"], p["accent"])
        + reg_mark(12, h - 12, 4, p["ink"], p["accent"])
        + reg_mark(w - 12, h - 12, 4, p["ink"], p["secondary"])
    )
    col_starts = [24, 224, 424, 624]
    col_blocks = []
    for idx, (lbl, val, sub) in enumerate(METRICS):
        cx = col_starts[idx]
        if idx > 0:
            col_blocks.append(
                f'<line x1="{cx}" y1="212" x2="{cx}" y2="278" stroke="{p["border"]}" stroke-opacity="0.7" stroke-width="1"/>'
            )
        tx = cx + 14
        col_blocks.append(
            f'<rect x="{tx + 1.8:.1f}" y="222.8" width="6" height="6" fill="{p["secondary"] if idx % 2 == 0 else p["accent"]}" fill-opacity="0.65"/>'
            f'<rect x="{tx}" y="221" width="6" height="6" fill="{p["accent"] if idx % 2 == 0 else p["secondary"]}"/>'
            f'<text x="{tx + 13}" y="227.5" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" letter-spacing="0.6" fill="{p["sub"]}">{esc(lbl)}</text>'
            f'<text x="{tx + 1.8:.1f}" y="252.8" font-family="{FONT_DISPLAY}" font-size="20" font-weight="900" fill="{p["secondary"]}" fill-opacity="0.52">{esc(val)}</text>'
            f'<text x="{tx}" y="251" font-family="{FONT_DISPLAY}" font-size="20" font-weight="900" fill="{p["ink"]}">{esc(val)}</text>'
            f'<text x="{tx}" y="268.5" font-family="{FONT_SANS}" font-size="10" fill="{p["sub"]}">{esc(sub)}</text>'
        )
    swatches = [p["accent"], p["secondary"], p["tertiary"], p["highlight"]]
    swatch_svg = []
    for i, sc in enumerate(swatches):
        sx = 38 + i * 24
        swatch_svg.append(
            f'<rect x="{sx + 1.5:.1f}" y="191.5" width="16" height="7" fill="{p["ink"]}" fill-opacity="0.22"/>'
            f'<rect x="{sx}" y="190" width="16" height="7" fill="{sc}"/>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="oiltea94 Risograph Overprint Poster">
  <title>oiltea94 — Risograph Overprint Poster</title>
  <defs>
    {halftone_pattern(pat_main, p["accent"], ht_a_op, step=8, radius=1.35)}
    {halftone_pattern(pat_sec, p["secondary"], ht_b_op, step=10, radius=1.25)}
  </defs>
  {motion_style(uid)}
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="{p["bg"]}" stroke="{p["borderSoft"]}" stroke-width="1"/>
  {corners}
  <rect x="26.5" y="24.5" width="798" height="256" fill="none" stroke="{p["secondary"]}" stroke-opacity="0.34" stroke-width="1.4"/>
  <rect x="24" y="22" width="798" height="256" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1.5"/>
  <rect x="562" y="48" width="260" height="164" fill="{p["patternBg"]}"/>
  <rect x="562" y="48" width="260" height="164" fill="url(#{pat_main})"/>
  <polygon points="738,48 822,48 822,132" fill="url(#{pat_sec})"/>
  <line x1="562" y1="48" x2="562" y2="212" stroke="{p["border"]}" stroke-width="1.2"/>
  <rect x="24.8" y="22.8" width="796.4" height="25" fill="{p["patternBg"]}"/>
  <line x1="24" y1="48" x2="822" y2="48" stroke="{p["border"]}" stroke-width="1.2"/>
  <circle cx="40" cy="35.5" r="4.5" fill="{p["accent"]}"/>
  <circle cx="46.5" cy="35.5" r="4.5" fill="{p["secondary"]}" fill-opacity="0.82"/>
  <text x="59" y="39" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.0" fill="{p["ink"]}">EDITION 094 // 2-INK RISO</text>
  <text x="808" y="39" text-anchor="end" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" letter-spacing="0.7" fill="{p["sub"]}">{esc(plate_spec)}</text>
  <rect x="40.5" y="62.5" width="224" height="19" fill="{p["secondary"]}" fill-opacity="0.82"/>
  <rect x="38" y="60" width="224" height="19" fill="{p["accent"]}" stroke="{p["border"]}" stroke-width="1"/>
  <text x="48" y="73" font-family="{FONT_MONO}" font-size="9.0" font-weight="700" letter-spacing="0.8" fill="{p["accentFg"]}">GITHUB · OPEN SOURCE · EARTH</text>
  <text x="40.5" y="133.5" font-family="{FONT_DISPLAY}" font-size="52" font-weight="900" letter-spacing="-0.6" fill="{p["secondary"]}" fill-opacity="0.78">OILTEA94</text>
  <text x="38" y="131" font-family="{FONT_DISPLAY}" font-size="52" font-weight="900" letter-spacing="-0.6" fill="{p["accent"]}">OILTEA94<tspan fill="{p["ink"]}">.</tspan></text>
  <text x="38" y="156" font-family="{FONT_SANS}" font-size="12.8" font-weight="600" fill="{p["ink"]}">Exploring open source, building small tools, and learning through collaboration.</text>
  <text x="38" y="177" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{p["sub"]}">STACK · JavaScript · Java · Python · HTML · Kotlin</text>
  {''.join(swatch_svg)}
  <text x="142" y="197" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" letter-spacing="0.7" fill="{p["sub"]}">PASS 01/02 · 846PX GRID</text>
  <g aria-hidden="true">
    <circle cx="692" cy="122" r="56" fill="none" stroke="{p["border"]}" stroke-opacity="0.5" stroke-dasharray="3 4" stroke-width="1"/>
    <line x1="628" y1="122" x2="756" y2="122" stroke="{p["border"]}" stroke-opacity="0.28" stroke-width="0.9"/>
    <line x1="692" y1="60" x2="692" y2="184" stroke="{p["border"]}" stroke-opacity="0.28" stroke-width="0.9"/>
    <g class="plate-a-{uid}">
      <circle cx="674" cy="112" r="36" fill="{p["accent"]}" fill-opacity="0.82"/>
      <rect x="702" y="124" width="38" height="38" fill="{p["accent"]}" fill-opacity="0.74"/>
      <rect x="646" y="142" width="22" height="22" fill="none" stroke="{p["accent"]}" stroke-width="2.2"/>
    </g>
    <g class="plate-b-{uid}">
      <circle cx="710" cy="126" r="34" fill="{p["secondary"]}" fill-opacity="0.78"/>
      <polygon points="690,74 726,74 708,104" fill="{p["highlight"]}" fill-opacity="0.88"/>
      <rect x="650" y="146" width="22" height="22" fill="{p["tertiary"]}" fill-opacity="0.78"/>
    </g>
    <circle cx="692" cy="122" r="19" fill="{p["surface"]}" stroke="{p["ink"]}" stroke-width="1.8"/>
    <text x="692" y="127" text-anchor="middle" font-family="{FONT_DISPLAY}" font-size="13.5" font-weight="900" letter-spacing="0.6" fill="{p["ink"]}">OT</text>
  </g>
  <rect x="614" y="188" width="156" height="17" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1"/>
  <text x="692" y="199.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" letter-spacing="0.8" fill="{p["ink"]}">RISO PRESS · NO. 094</text>
  <line x1="24" y1="212" x2="822" y2="212" stroke="{p["border"]}" stroke-width="1.4"/>
  {''.join(col_blocks)}
</svg>'''


def build_button(label: str, primary: bool, alt_idx: int, p: dict[str, str]) -> str:
    w = max(118, int(len(label) * 7.2) + 38)
    h = 30
    shadow_col = p["secondary"] if primary or alt_idx % 2 == 1 else p["accent"]
    box_fill = p["accent"] if primary else p["surface"]
    fg = p["accentFg"] if primary else p["ink"]
    mark_col = p["accentFg"] if primary else (p["secondary"] if alt_idx % 2 == 1 else p["accent"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <title>{esc(label)}</title>
  <rect x="3" y="3" width="{w - 4}" height="25.5" fill="{shadow_col}" fill-opacity="0.88"/>
  <rect x="0.5" y="0.5" width="{w - 4}" height="25.5" fill="{box_fill}" stroke="{p["border"]}" stroke-width="1.2"/>
  {reg_mark(13.5, 13.2, 3, mark_col)}
  <text x="25" y="16.8" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" fill="{fg}">{esc(label)}</text>
</svg>'''


def build_section(plate: str, title: str, right: str, mode: str, sec_id: str, p: dict[str, str]) -> str:
    w, h = 846, 40
    pat_id = f"ht-sec-{sec_id}-{mode}"
    ht_op = 0.24 if mode == "light" else 0.22
    right_w = max(120, int(len(right) * 6.5) + 30)
    right_x = w - 28 - right_w
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(plate)} · {esc(title)}">
  <title>{esc(plate)} — {esc(title)}</title>
  <defs>{halftone_pattern(pat_id, p["accent"], ht_op, step=7, radius=1.2)}</defs>
  <rect x="0" y="0" width="{w}" height="{h}" fill="{p["bg"]}"/>
  <rect x="440" y="4" width="{w - 442}" height="31" fill="{p["patternBg"]}"/>
  <rect x="440" y="4" width="{w - 442}" height="31" fill="url(#{pat_id})"/>
  <line x1="0" y1="2.5" x2="{w}" y2="2.5" stroke="{p["border"]}" stroke-width="1.4"/>
  <line x1="0" y1="36.5" x2="{w}" y2="36.5" stroke="{p["border"]}" stroke-width="1.3"/>
  <line x1="0" y1="38.8" x2="{w}" y2="38.8" stroke="{p["secondary"]}" stroke-opacity="0.72" stroke-width="1.5"/>
  <rect x="8.5" y="9.5" width="112" height="22" fill="{p["secondary"]}" fill-opacity="0.85"/>
  <rect x="6" y="7" width="112" height="22" fill="{p["accent"]}" stroke="{p["border"]}" stroke-width="1.1"/>
  <text x="62" y="21.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="0.8" fill="{p["accentFg"]}">{esc(plate)}</text>
  <text x="135.8" y="25.8" font-family="{FONT_DISPLAY}" font-size="16.5" font-weight="900" letter-spacing="0.6" fill="{p["secondary"]}" fill-opacity="0.62">{esc(title)}</text>
  <text x="134" y="24" font-family="{FONT_DISPLAY}" font-size="16.5" font-weight="900" letter-spacing="0.6" fill="{p["ink"]}">{esc(title)}</text>
  <rect x="{right_x}" y="9" width="{right_w}" height="21" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1"/>
  <text x="{right_x + right_w / 2:.1f}" y="22.8" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" letter-spacing="0.6" fill="{p["ink"]}">{esc(right)}</text>
  {reg_mark(w - 13, 19.5, 3.8, p["ink"], p["secondary"])}
</svg>'''


def build_card(idx: int, card: dict[str, str], mode: str, p: dict[str, str]) -> str:
    w, h = 417, 196
    colors = [p["accent"], p["secondary"], p["tertiary"], p["highlight"], p["accent"], p["secondary"]]
    col = colors[idx % len(colors)]
    pat_id = f"ht-card-{card['cid']}-{mode}"
    ht_op = 0.28 if mode == "light" else 0.30
    shadow_op = 0.85 if mode == "light" else 0.72
    tag_w = max(88, int(len(card["tag"]) * 6.8) + 34)
    densities = [1.0, 0.72, 0.45, 0.22]
    density_svg = []
    for i, op in enumerate(densities):
        bx = 274 + i * 13
        density_svg.append(
            f'<rect x="{bx}" y="167" width="10" height="9" fill="{col}" fill-opacity="{op:.2f}" stroke="{p["border"]}" stroke-opacity="0.35" stroke-width="0.6"/>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(card["name"])} — Print {esc(card["num"])}">
  <title>{esc(card["name"])} — Risograph Art Print {esc(card["num"])}</title>
  <defs>{halftone_pattern(pat_id, col, ht_op, step=7, radius=1.25)}</defs>
  <rect x="4" y="4" width="{w - 5}" height="{h - 5}" fill="{col}" fill-opacity="{shadow_op:.2f}"/>
  <rect x="0.5" y="0.5" width="{w - 6}" height="{h - 6}" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1.4"/>
  <rect x="1.2" y="1.2" width="{w - 7.4:.1f}" height="44" fill="{p["patternBg"]}"/>
  <rect x="1.2" y="1.2" width="{w - 7.4:.1f}" height="44" fill="url(#{pat_id})"/>
  <line x1="0.5" y1="45.2" x2="{w - 5.5}" y2="45.2" stroke="{p["border"]}" stroke-width="1.2"/>
  <rect x="14.5" y="11" width="38" height="27" fill="{col}"/>
  <rect x="12" y="8.5" width="38" height="27" fill="{p["ink"]}" stroke="{p["border"]}" stroke-width="1"/>
  <text x="31" y="26.5" text-anchor="middle" font-family="{FONT_DISPLAY}" font-size="15" font-weight="900" fill="{p["surface"]}">{esc(card["num"])}</text>
  <rect x="60" y="12.5" width="{tag_w}" height="20" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1"/>
  <circle cx="70.5" cy="22.5" r="3.2" fill="{col}"/>
  <text x="80" y="25.8" font-family="{FONT_MONO}" font-size="9.0" font-weight="700" letter-spacing="0.8" fill="{p["ink"]}">{esc(card["tag"])}</text>
  {reg_mark(w - 24, 22.5, 4, p["ink"], col)}
  <text x="18" y="85.8" font-family="{FONT_DISPLAY}" font-size="25" font-weight="900" fill="{col}" fill-opacity="0.50">{esc(card["name"])}</text>
  <text x="16" y="84" font-family="{FONT_DISPLAY}" font-size="25" font-weight="900" fill="{p["ink"]}">{esc(card["name"])}</text>
  <text x="16" y="112" font-family="{FONT_SANS}" font-size="12.2" fill="{p["sub"]}">{esc(card["d1"])}</text>
  <text x="16" y="131" font-family="{FONT_SANS}" font-size="12.2" fill="{p["sub"]}">{esc(card["d2"])}</text>
  <line x1="16" y1="152" x2="{w - 22}" y2="152" stroke="{p["borderSoft"]}" stroke-width="1"/>
  <text x="16" y="175" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" fill="{p["sub"]}">{esc(card["stack"])}</text>
  {''.join(density_svg)}
  <text x="{w - 22}" y="174.5" text-anchor="end" font-family="{FONT_MONO}" font-size="9.8" font-weight="700" fill="{p["ink"]}">OPEN ↗</text>
  <rect x="{w - 64}" y="178" width="42" height="2.6" fill="{col}"/>
</svg>'''


def build_bento_row(row_idx: int, mode: str, p: dict[str, str]) -> str:
    w, h = 846, 160
    uid = f"bento-row-{row_idx}-{mode}"
    pat_id = f"ht-bento-{row_idx}-{mode}"
    ht_op = 0.22 if mode == "light" else 0.20
    x1, y, w1 = 11, 11, 402
    x2, w2 = 423, 201
    x3, w3 = 634, 201
    cell_h = 138
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Bento row {row_idx}: pixel companion, coffee tile, and weather tile">
  <title>Bento Row {row_idx} — Pixel Companion, Hot Brew, Rainy Compile</title>
  <defs>{halftone_pattern(pat_id, p["accent"], ht_op, step=8, radius=1.1)}</defs>
  {motion_style(uid)}
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="{p["bg"]}" stroke="{p["borderSoft"]}" stroke-width="1"/>
  {reg_mark(10, 10, 3.5, p["ink"], p["accent"])}
  {reg_mark(w - 10, 10, 3.5, p["ink"], p["secondary"])}
  {reg_mark(10, h - 10, 3.5, p["ink"], p["secondary"])}
  {reg_mark(w - 10, h - 10, 3.5, p["ink"], p["accent"])}
  <g class="plate-a-{uid}">
    <rect x="{x1 + 3.5}" y="{y + 3.5}" width="{w1}" height="{cell_h}" fill="{p["secondary"]}" fill-opacity="0.38"/>
    <rect x="{x2 + 3.5}" y="{y + 3.5}" width="{w2}" height="{cell_h}" fill="{p["tertiary"]}" fill-opacity="0.34"/>
    <rect x="{x3 + 3.5}" y="{y + 3.5}" width="{w3}" height="{cell_h}" fill="{p["highlight"]}" fill-opacity="0.30"/>
  </g>
  <g class="plate-b-{uid}">
    <rect x="{x1 + 2.5}" y="{y + 2.5}" width="{w1}" height="{cell_h}" fill="{p["accent"]}" fill-opacity="0.24"/>
    <rect x="{x2 + 2.5}" y="{y + 2.5}" width="{w2}" height="{cell_h}" fill="{p["secondary"]}" fill-opacity="0.20"/>
    <rect x="{x3 + 2.5}" y="{y + 2.5}" width="{w3}" height="{cell_h}" fill="{p["accent"]}" fill-opacity="0.18"/>
  </g>
  <rect x="{x1}" y="{y}" width="{w1}" height="{cell_h}" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1.2"/>
  <rect x="{x1 + 1}" y="{y + 1}" width="{w1 - 2}" height="20" fill="{p["patternBg"]}"/>
  <rect x="{x1 + 1}" y="{y + 1}" width="{w1 - 2}" height="20" fill="url(#{pat_id})"/>
  <line x1="{x1}" y1="{y + 21}" x2="{x1 + w1}" y2="{y + 21}" stroke="{p["border"]}" stroke-width="1"/>
  <circle cx="{x1 + 18}" cy="{y + 11}" r="3.5" fill="{p["accent"]}"/>
  <text x="{x1 + 28}" y="{y + 15}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="0.7" fill="{p["ink"]}">MOCHI · LV.08</text>
  <text x="{x1 + w1 - 10}" y="{y + 15}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" letter-spacing="0.5" fill="{p["sub"]}">DESK COMPANION</text>
  <g>
    <polygon points="{x1 + 36},{y + 45} {x1 + 54},{y + 45} {x1 + 45},{y + 58}" fill="{p["secondary"]}"/>
    <polygon points="{x1 + 62},{y + 45} {x1 + 80},{y + 45} {x1 + 71},{y + 58}" fill="{p["secondary"]}"/>
    <rect x="{x1 + 36}" y="{y + 55}" width="44" height="34" rx="3" fill="{p["accent"]}"/>
    <rect x="{x1 + 44}" y="{y + 67}" width="7" height="7" fill="{p["surface"]}"/>
    <rect x="{x1 + 58}" y="{y + 67}" width="7" height="7" fill="{p["surface"]}"/>
    <rect x="{x1 + 51}" y="{y + 78}" width="9" height="4" fill="{p["highlight"]}"/>
    <rect x="{x1 + 36}" y="{y + 89}" width="44" height="20" rx="3" fill="{p["tertiary"]}"/>
    <rect x="{x1 + 84}" y="{y + 82}" width="18" height="8" rx="4" fill="{p["secondary"]}"/>
  </g>
  <rect x="{x1 + 112}" y="{y + 38}" width="262" height="64" rx="3" fill="{p["patternBg"]}" stroke="{p["border"]}" stroke-width="1"/>
  <rect x="{x1 + 120}" y="{y + 46}" width="188" height="6" fill="{p["accent"]}" fill-opacity="0.70"/>
  <rect x="{x1 + 120}" y="{y + 58}" width="142" height="6" fill="{p["secondary"]}" fill-opacity="0.65"/>
  <rect x="{x1 + 120}" y="{y + 70}" width="166" height="6" fill="{p["tertiary"]}" fill-opacity="0.62"/>
  <rect x="{x1 + 120}" y="{y + 82}" width="98" height="6" fill="{p["highlight"]}" fill-opacity="0.68"/>
  <text x="{x1 + 112}" y="{y + 116}" font-family="{FONT_SANS}" font-size="11.2" font-weight="600" fill="{p["ink"]}">Shipping clean 4-col Bento widgets.</text>
  <rect x="{x1 + 112}" y="{y + 124}" width="120" height="10" fill="{p["accent"]}" fill-opacity="0.16"/>
  <text x="{x1 + 118}" y="{y + 132}" font-family="{FONT_MONO}" font-size="8.2" font-weight="700" letter-spacing="0.6" fill="{p["sub"]}">LV.08 · DESK COMPANION</text>
  <rect x="{x2}" y="{y}" width="{w2}" height="{cell_h}" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1.2"/>
  <rect x="{x2 + 1}" y="{y + 1}" width="{w2 - 2}" height="18" fill="{p["patternBg"]}"/>
  <rect x="{x2 + 1}" y="{y + 1}" width="{w2 - 2}" height="18" fill="url(#{pat_id})"/>
  <line x1="{x2}" y1="{y + 19}" x2="{x2 + w2}" y2="{y + 19}" stroke="{p["border"]}" stroke-width="1"/>
  <circle cx="{x2 + 16}" cy="{y + 10}" r="3" fill="{p["tertiary"]}"/>
  <text x="{x2 + 25}" y="{y + 14}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" letter-spacing="0.5" fill="{p["ink"]}">HOT BREW</text>
  <g>
    <rect x="{x2 + 58}" y="{y + 60}" width="62" height="42" rx="4" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1.2"/>
    <path d="M {x2 + 120} {y + 68} q 14 8 0 22" fill="none" stroke="{p["border"]}" stroke-width="2"/>
    <rect x="{x2 + 64}" y="{y + 66}" width="50" height="8" fill="{p["secondary"]}" fill-opacity="0.48"/>
    <rect x="{x2 + 64}" y="{y + 80}" width="50" height="8" fill="{p["highlight"]}" fill-opacity="0.34"/>
    <rect x="{x2 + 64}" y="{y + 92}" width="50" height="8" fill="{p["tertiary"]}" fill-opacity="0.24"/>
  </g>
  <path d="M {x2 + 72} {y + 42} q 4 -8 0 -12 M {x2 + 84} {y + 42} q 4 -8 0 -12 M {x2 + 96} {y + 42} q 4 -8 0 -12" fill="none" stroke="{p["secondary"]}" stroke-opacity="0.58" stroke-width="2"/>
  <text x="{x2 + 14}" y="{y + 42}" font-family="{FONT_DISPLAY}" font-size="14" font-weight="900" fill="{p["ink"]}">Hot Brew</text>
  <text x="{x2 + 14}" y="{y + 124}" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" letter-spacing="0.4" fill="{p["sub"]}">CAFFEINE · 92%</text>
  <rect x="{x3}" y="{y}" width="{w3}" height="{cell_h}" fill="{p["surface"]}" stroke="{p["border"]}" stroke-width="1.2"/>
  <rect x="{x3 + 1}" y="{y + 1}" width="{w3 - 2}" height="18" fill="{p["patternBg"]}"/>
  <rect x="{x3 + 1}" y="{y + 1}" width="{w3 - 2}" height="18" fill="url(#{pat_id})"/>
  <line x1="{x3}" y1="{y + 19}" x2="{x3 + w3}" y2="{y + 19}" stroke="{p["border"]}" stroke-width="1"/>
  <circle cx="{x3 + 16}" cy="{y + 10}" r="3" fill="{p["accent"]}"/>
  <text x="{x3 + 25}" y="{y + 14}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" letter-spacing="0.5" fill="{p["ink"]}">RAIN</text>
  <g>
    <ellipse cx="{x3 + 80}" cy="{y + 54}" rx="40" ry="17" fill="{p["accent"]}" fill-opacity="0.38"/>
    <ellipse cx="{x3 + 105}" cy="{y + 64}" rx="22" ry="11" fill="{p["secondary"]}" fill-opacity="0.32"/>
  </g>
  <path d="M {x3 + 54} {y + 72} l -4 14 M {x3 + 70} {y + 76} l -4 14 M {x3 + 86} {y + 72} l -4 14 M {x3 + 102} {y + 76} l -4 14 M {x3 + 118} {y + 72} l -4 14" stroke="{p["accent"]}" stroke-width="2" stroke-linecap="round"/>
  <text x="{x3 + 14}" y="{y + 42}" font-family="{FONT_DISPLAY}" font-size="13.4" font-weight="900" fill="{p["ink"]}">Rainy Compile</text>
  <text x="{x3 + 14}" y="{y + 124}" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" letter-spacing="0.4" fill="{p["sub"]}">SHANGHAI · 19°C</text>
</svg>'''


def picture(light: str, dark: str, alt: str, width: str | None, height: str | None = None) -> str:
    width_attr = f' width="{width}"' if width else ""
    height_attr = f' height="{height}"' if height else ""
    return f'''<picture>
  <source media="(prefers-color-scheme: dark)" srcset="{dark}">
  <img src="{light}" alt="{esc(alt)}"{width_attr}{height_attr}>
</picture>'''


def build_readme() -> str:
    hero = picture("assets/hero-light.svg", "assets/hero-dark.svg", "oiltea94 Risograph Overprint Poster", "100%")
    bento1 = picture("assets/bento-row-1-light.svg", "assets/bento-row-1-dark.svg", "Bento row 1: pixel companion, hot brew, rainy compile", "100%")
    bento2 = picture("assets/bento-row-2-light.svg", "assets/bento-row-2-dark.svg", "Bento row 2: pixel companion, hot brew, rainy compile", "100%")
    sec_work = picture("assets/sec-work-light.svg", "assets/sec-work-dark.svg", "Selected works section", "100%")
    sec_activity = picture("assets/sec-activity-light.svg", "assets/sec-activity-dark.svg", "Contribution ledger section", "100%")
    button_html = []
    for bid, label, url, _ in BUTTONS:
        button_html.append(
            f'<a href="{url}">' + picture(f"assets/btn-{bid}-light.svg", f"assets/btn-{bid}-dark.svg", label, None, "30") + '</a>'
        )
    card_rows = []
    for i in range(0, len(CARDS), 2):
        row_cards = CARDS[i:i + 2]
        parts = []
        for card in row_cards:
            parts.append(
                f'<a href="{card["url"]}">' + picture(f"assets/card-{card['cid']}-light.svg", f"assets/card-{card['cid']}-dark.svg", f"{card['name']} project card", "49%") + '</a>'
            )
        card_rows.append('<p align="center">' + ' '.join(parts) + '</p>')
    return f'''# oiltea94

<p align="center">
{hero}
</p>

<p align="center"><strong>oiltea94</strong> — Exploring open source, building small tools, and learning through collaboration.</p>

<p align="center">
{' '.join(button_html)}
</p>

<p align="center">
{bento1}
</p>

<p align="center">
{bento2}
</p>

<p align="center">
{sec_work}
</p>

{chr(10).join(card_rows)}

<p align="center">
{sec_activity}
</p>

<p align="center">
<strong>13</strong> public repos · <strong>28</strong> stars · <strong>11</strong> followers · <strong>5</strong> languages<br>
JavaScript · Java · Python · HTML · Kotlin
</p>
'''


def luminance(hex_color: str) -> float:
    hex_color = hex_color.lstrip('#')
    rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(color1: str, color2: str) -> float:
    l1 = luminance(color1)
    l2 = luminance(color2)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def validate_contrast() -> list[tuple[str, float]]:
    checks = []
    for mode, p in PALETTES.items():
        checks.extend([
            (f"{mode}: ink on background", contrast_ratio(p["ink"], p["bg"])),
            (f"{mode}: ink on surface", contrast_ratio(p["ink"], p["surface"])),
            (f"{mode}: accentFg on accent", contrast_ratio(p["accentFg"], p["accent"])),
        ])
    return checks


def validate_outputs() -> None:
    svg_files = sorted(ASSETS.glob('*.svg'))
    assert svg_files, 'No SVG assets generated'
    banned = ['Furina-he', 'NeverGiveUp', 'cloudlink', 'openpet', 'myfurina', 'blessc.com']
    for path in svg_files:
        ET.parse(path)
        text = path.read_text(encoding='utf-8')
        assert '<script' not in text.lower(), f'script tag found in {path.name}'
        assert not re.search(r'\son[a-zA-Z]+\s*=', text, flags=re.I), f'event attribute found in {path.name}'
        assert not re.search(r'<image\b[^>]*\bhref=["\']https?://', text, flags=re.I), f'external image found in {path.name}'
        assert '@import' not in text, f'CSS import found in {path.name}'
        keyframes = [m.start() for m in re.finditer(r'@keyframes', text)]
        for pos in keyframes:
            before = text[:pos]
            last_media = before.rfind('@media')
            assert last_media != -1, f'unguarded keyframes in {path.name}'
            assert 'prefers-reduced-motion' in text[last_media:pos], f'unguarded keyframes in {path.name}'
        for token in banned:
            assert token.lower() not in text.lower(), f'demo token {token} found in {path.name}'
    readme = README_PATH.read_text(encoding='utf-8')
    for token in banned:
        assert token.lower() not in readme.lower(), f'demo token {token} found in README.md'
    for label, ratio in validate_contrast():
        assert ratio >= 4.5, f'contrast {label} = {ratio:.2f}'


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    count = 0
    for mode, palette in PALETTES.items():
        outputs = {
            'hero': build_hero(mode, palette),
            'sec-work': build_section('+ PLATE 01', 'SELECTED WORKS', '06 ART PRINTS', mode, 'work', palette),
            'sec-activity': build_section('+ PLATE 02', 'CONTRIBUTION LEDGER', '13 REPOS · 28 STARS', mode, 'activity', palette),
        }
        for row_idx in range(1, BENTO_ROWS + 1):
            outputs[f'bento-row-{row_idx}'] = build_bento_row(row_idx, mode, palette)
        for idx, (bid, label, url, primary) in enumerate(BUTTONS):
            outputs[f'btn-{bid}'] = build_button(label, primary, idx, palette)
        for idx, card in enumerate(CARDS):
            outputs[f'card-{card["cid"]}'] = build_card(idx, card, mode, palette)
        for name, svg in outputs.items():
            ET.fromstring(svg)
            path = ASSETS / f'{name}-{mode}.svg'
            path.write_text(svg, encoding='utf-8', newline='\n')
            count += 1
    README_PATH.write_text(build_readme(), encoding='utf-8', newline='\n')
    validate_outputs()
    print(f'Generated and validated {count} SVGs plus README.md')
    print('Contrast checks:')
    for label, ratio in validate_contrast():
        print(f'  {label}: {ratio:.2f}:1')


if __name__ == '__main__':
    main()