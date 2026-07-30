#!/usr/bin/env python3
"""
Park Regency — Neighborhood Market Snapshot mailer

Rebuilds the two-page farming piece (market stats + neighborhood comps) in the
Park Regency identity: forest / sage / cream / gold, Josefin Sans over
Cormorant Garamond, hairline gold rules, no flashy elements.

Everything on the page comes from a JSON data file, so the same generator
serves any agent, any neighborhood, any month.

Format: 850x1100 logical px = US Letter at 100 px/in. Render at 3x for a
2550x3300 print file (300 DPI).

Usage:
    python3 toolkit/generate_market_snapshot.py market-snapshot-jorge-yupari.json
"""

import base64
import json
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Brand constants (locked to Park Regency identity)
# ---------------------------------------------------------------------------
C = {
    "forest":      "#37432B",
    "forestDark":  "#2a331f",
    "forestLight": "#4a5c3a",
    "sage":        "#8B907C",
    "sageDark":    "#6e7363",
    "sageLight":   "#a5a99a",
    "cream":       "#F1EBDF",
    "creamDark":   "#e4dccb",
    "gold":        "#C4A15A",
    "goldLight":   "#d4b87a",
    "ink":         "#1a1a1a",
}
HF = "'Josefin Sans', sans-serif"
BF = "'Cormorant Garamond', Georgia, serif"
GOOGLE_FONTS = (
    "https://fonts.googleapis.com/css2?"
    "family=Josefin+Sans:wght@200;300;400;500;600&"
    "family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500;1,600&"
    "display=swap"
)

TOOLKIT_DIR = Path(__file__).resolve().parent
REPO_DIR = TOOLKIT_DIR.parent
BRAND_DIR = TOOLKIT_DIR / "brand"
OUTPUT_DIR = Path.home() / "Downloads" / "park-regency-market-snapshot"

# Canvas — US Letter at 100 px/in
W, H = 850, 1100

# Displayed height of the neighborhood map plate on page 2. Its width follows
# from the artwork's own aspect, keeping the pins registered to the streets.
MAP_H = 392


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _b64_image(path: Path) -> str:
    if not path.exists():
        return ""
    ext = path.suffix.lstrip(".").lower()
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def _b64_logo_on_dark(path: Path, rgb=(0xF1, 0xEB, 0xDF), height: int = 260) -> str:
    """Recolor a line-art logo (forest on white) to `rgb` on transparency.

    The shipped *-white.png files are white artwork on an opaque white plate,
    so they render as a blank box on a dark background. The green masters are
    the usable ones: drop the paper to transparent and repaint the ink.
    Returns "" if Pillow is absent — callers fall back to the wordmark.
    """
    if not path.exists():
        return ""
    try:
        from PIL import Image
    except ImportError:
        return ""

    import io

    ink = Image.open(path).convert("L")
    ink.thumbnail((height * 8, height), Image.LANCZOS)
    # Paper (255) goes clear; anything at or below the forest ink's luminance
    # (~61) goes fully opaque, with the ramp between preserving the antialiasing.
    alpha = ink.point(lambda v: 0 if v >= 250 else min(255, int((255 - v) * 255 / 194)))
    out = Image.new("RGBA", ink.size, (*rgb, 255))
    out.putalpha(alpha)

    buf = io.BytesIO()
    out.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def _resolve(ref: str) -> Path:
    """Data-file paths are relative to the repo root."""
    p = Path(ref).expanduser()
    return p if p.is_absolute() else REPO_DIR / p


def _fill(text: str, **kw) -> str:
    """Light {placeholder} substitution that tolerates unknown keys."""
    for k, v in kw.items():
        text = text.replace("{" + k + "}", str(v))
    return text


def _arrow(direction: str) -> str:
    """A hairline up/down mark — no red/green, the brand has no alert colors."""
    if direction == "up":
        return "&#9650;"
    if direction == "down":
        return "&#9660;"
    return ""


def _caps(text: str, size, color, weight=400, spacing="0.2em", line="1.3") -> str:
    return (
        f'<div style="font-family:{HF};font-size:{size}px;font-weight:{weight};'
        f'letter-spacing:{spacing};text-transform:uppercase;color:{color};'
        f'line-height:{line};">{text}</div>'
    )


def _rule(color=None, width="100%", thickness=1, opacity=1.0) -> str:
    return (
        f'<div style="width:{width};height:{thickness}px;'
        f'background:{color or C["gold"]};opacity:{opacity};"></div>'
    )


# ---------------------------------------------------------------------------
# Shared page furniture
# ---------------------------------------------------------------------------
def _wrap(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{GOOGLE_FONTS}" rel="stylesheet">
  <style>
    * {{ margin:0; padding:0; box-sizing:border-box; }}
    html, body {{
      margin:0; padding:0;
      width:{W}px; height:{H}px;
      overflow:hidden;
      background:#1a1a1a;
    }}
    @media print {{
      html, body {{ background:white; }}
      @page {{ size:8.5in 11in; margin:0; }}
    }}
  </style>
</head>
<body>{body}</body>
</html>"""


def _page(content: str) -> str:
    return (
        f'<div style="width:{W}px;height:{H}px;overflow:hidden;position:relative;'
        f'background:{C["cream"]};font-family:{HF};">{content}</div>'
    )


def _masthead(assets: dict, right_top: str, right_bottom: str, height: int = 78) -> str:
    """Forest bar: PR logo left, contextual label right, gold hairline beneath."""
    logo = assets.get("logo_h_white", "")
    logo_img = (
        f'<img src="{logo}" style="height:34px;display:block;">' if logo else
        _caps("Park Regency", 20, C["cream"], 300, "0.32em")
    )
    return f"""
    <div style="height:{height}px;background:{C['forest']};display:flex;
                align-items:center;justify-content:space-between;
                padding:0 40px;flex:0 0 auto;">
      {logo_img}
      <div style="text-align:right;">
        {_caps(right_top, 11, C["gold"], 400, "0.3em")}
        <div style="height:4px;"></div>
        {_caps(right_bottom, 13, C["cream"], 300, "0.24em")}
      </div>
    </div>
    <div style="height:2px;background:{C['gold']};flex:0 0 auto;"></div>"""


def _spanish_badge(text: str, dark_bg: bool = False) -> str:
    """The bilingual signal — a gold-ruled pill, set in the brand's own caps."""
    fg = C["cream"] if dark_bg else C["forest"]
    return (
        f'<div style="display:inline-flex;align-items:center;gap:9px;'
        f'border:1px solid {C["gold"]};padding:6px 15px 5px;">'
        f'<span style="font-family:{HF};font-size:11px;font-weight:400;'
        f'letter-spacing:0.26em;text-transform:uppercase;color:{C["gold"]};">&#9670;</span>'
        f'<span style="font-family:{HF};font-size:12px;font-weight:400;'
        f'letter-spacing:0.24em;text-transform:uppercase;color:{fg};">{text}</span>'
        f'</div>'
    )


def _contact_lines(agent: dict, color: str, muted: str, size: int = 17) -> str:
    return f"""
    <div style="font-family:{BF};font-size:{size}px;color:{color};line-height:1.55;">
      <div><span style="color:{muted};font-family:{HF};font-size:{size - 6}px;
           letter-spacing:0.18em;text-transform:uppercase;">Cell</span>
           &nbsp;&nbsp;{agent['phone']}</div>
      <div><span style="color:{muted};font-family:{HF};font-size:{size - 6}px;
           letter-spacing:0.18em;text-transform:uppercase;">Email</span>
           &nbsp;&nbsp;{agent['email']}</div>
    </div>"""


# ---------------------------------------------------------------------------
# Page 1 — market snapshot
# ---------------------------------------------------------------------------
def _agent_header(d: dict, assets: dict) -> str:
    a = d["agent"]
    seal = f"""
    <div style="width:112px;height:112px;border-radius:50%;
                border:1px solid {C['gold']};display:flex;flex-direction:column;
                align-items:center;justify-content:center;text-align:center;
                flex:0 0 auto;">
      <div style="width:70px;height:1px;background:{C['gold']};opacity:0.6;"></div>
      <div style="height:8px;"></div>
      {_caps("Guaranteed", 10.5, C["forest"], 400, "0.16em")}
      {_caps("Cash Offer", 10.5, C["forest"], 600, "0.16em")}
      <div style="height:6px;"></div>
      <div style="font-family:{BF};font-style:italic;font-size:12.5px;
                  color:{C['sageDark']};">ask me how</div>
      <div style="height:8px;"></div>
      <div style="width:70px;height:1px;background:{C['gold']};opacity:0.6;"></div>
    </div>"""

    return f"""
    <div style="display:flex;align-items:center;gap:24px;
                padding:19px 40px 17px;flex:0 0 auto;">
      <div style="width:134px;height:168px;flex:0 0 auto;position:relative;
                  border:1px solid {C['gold']};padding:5px;background:{C['cream']};">
        <img src="{assets['headshot']}" style="width:100%;height:100%;
             object-fit:cover;object-position:center 12%;display:block;">
      </div>

      <div style="flex:1 1 auto;min-width:0;">
        {_caps(a["name"], 30, C["forest"], 300, "0.16em", "1.1")}
        <div style="height:5px;"></div>
        <div style="font-family:{BF};font-style:italic;font-size:18px;
                    color:{C['sageDark']};">{a['title']}</div>
        <div style="height:10px;"></div>
        {_rule(C["gold"], "72px", 1)}
        <div style="height:10px;"></div>
        {_contact_lines(a, C["ink"], C["sage"], 16)}
        <div style="height:5px;"></div>
        <div style="font-family:{HF};font-size:10.5px;letter-spacing:0.14em;
                    color:{C['sage']};text-transform:uppercase;">{a['license']}</div>
        <div style="height:11px;"></div>
        {_spanish_badge(a["spanish_badge"])}
      </div>

      {seal}
    </div>"""


def _neighborhood_banner(d: dict) -> str:
    return f"""
    <div style="background:{C['forest']};padding:14px 40px;text-align:center;
                flex:0 0 auto;position:relative;">
      <div style="position:absolute;left:40px;right:40px;top:7px;height:1px;
                  background:{C['gold']};opacity:0.5;"></div>
      {_caps(d["neighborhood"], 36, C["cream"], 200, "0.32em", "1.15")}
      <div style="height:7px;"></div>
      {_caps(f"{d['region']} &middot; {d['segment']} &middot; {d['period']}",
             11, C["gold"], 400, "0.28em")}
      <div style="position:absolute;left:40px;right:40px;bottom:7px;height:1px;
                  background:{C['gold']};opacity:0.5;"></div>
    </div>"""


def _stat_change(change: str, direction: str, color: str, size: int = 12) -> str:
    if not change:
        return ""
    mark = _arrow(direction)
    return (
        f'<div style="font-family:{HF};font-size:{size}px;letter-spacing:0.16em;'
        f'color:{color};text-transform:uppercase;white-space:nowrap;">'
        f'<span style="font-size:{size - 3}px;">{mark}</span>&nbsp;{change} YOY</div>'
    )


def _snapshot(d: dict) -> str:
    s = d["snapshot"]
    hero = s["hero"]

    secondary = ""
    for item in s["secondary"]:
        label = item["label"].replace("\n", "<br>")
        secondary += f"""
        <div style="flex:1 1 0;padding:0 16px;border-left:1px solid {C['creamDark']};">
          <div style="font-family:{HF};font-size:10.5px;letter-spacing:0.16em;
                      text-transform:uppercase;color:{C['sage']};line-height:1.5;">{label}</div>
          <div style="height:6px;"></div>
          <div style="font-family:{HF};font-size:25px;font-weight:300;
                      letter-spacing:0.04em;color:{C['forest']};">{item['value']}</div>
          <div style="height:4px;"></div>
          {_stat_change(item["change"], item["direction"], C["sageDark"], 11)}
        </div>"""

    counts = ""
    for i, item in enumerate(s["counts"]):
        edge = ("" if i == len(s["counts"]) - 1
                else f"border-right:1px solid {C['creamDark']};")
        counts += f"""
        <div style="flex:1 1 0;text-align:center;padding:11px 6px;{edge}">
          <div style="font-family:{HF};font-size:29px;font-weight:300;
                      letter-spacing:0.03em;color:{C['forest']};line-height:1;">{item['value']}</div>
          <div style="height:7px;"></div>
          <div style="font-family:{HF};font-size:10px;letter-spacing:0.2em;
                      text-transform:uppercase;color:{C['sageDark']};">{item['label']}</div>
          <div style="height:4px;"></div>
          {_stat_change(item["change"], item["direction"], C["sage"], 10)}
        </div>"""

    figures = ""
    for i, item in enumerate(s["figures"]):
        change = _stat_change(item["change"], item["direction"], C["gold"], 10)
        edge = ("" if i == len(s["figures"]) - 1
                else "border-right:1px solid rgba(241,235,223,0.18);")
        figures += f"""
        <div style="flex:1 1 0;text-align:center;padding:0 12px;{edge}">
          <div style="font-family:{HF};font-size:10px;letter-spacing:0.2em;
                      text-transform:uppercase;color:{C['sageLight']};">{item['label']}</div>
          <div style="height:8px;"></div>
          <div style="display:flex;align-items:baseline;justify-content:center;gap:6px;">
            <span style="font-family:{HF};font-size:26px;font-weight:300;
                         color:{C['cream']};">{item['value']}</span>
            <span style="font-family:{BF};font-style:italic;font-size:14px;
                         color:{C['sageLight']};">{item['unit']}</span>
          </div>
          <div style="height:4px;"></div>
          {change}
        </div>"""

    return f"""
    <div style="flex:1 1 auto;display:flex;flex-direction:column;
                justify-content:center;padding:14px 40px;min-height:0;">

      <div style="display:flex;align-items:center;gap:14px;flex:0 0 auto;">
        {_caps("Market Snapshot", 14, C["forest"], 400, "0.3em")}
        <div style="flex:1 1 auto;height:1px;background:{C['creamDark']};"></div>
        <div style="font-family:{BF};font-style:italic;font-size:13.5px;
                    color:{C['sage']};">{s['source']}</div>
      </div>

      <div style="height:13px;"></div>

      <!-- hero median + the two companion medians -->
      <div style="display:flex;align-items:center;flex:0 0 auto;">
        <div style="flex:0 0 auto;padding-right:24px;">
          <div style="font-family:{HF};font-size:10.5px;letter-spacing:0.22em;
                      text-transform:uppercase;color:{C['sage']};">{hero['label']}</div>
          <div style="height:3px;"></div>
          <div style="font-family:{HF};font-size:46px;font-weight:200;
                      letter-spacing:0.01em;color:{C['forest']};line-height:1.05;">{hero['value']}</div>
          <div style="height:6px;"></div>
          <div style="display:flex;align-items:center;gap:12px;">
            {_stat_change(hero["change"], hero["direction"], C["sageDark"], 11.5)}
            <div style="font-family:{BF};font-style:italic;font-size:13.5px;
                        color:{C['sage']};">{hero['sublabel']}</div>
          </div>
        </div>
        {secondary}
      </div>

      <div style="height:14px;"></div>
      {_rule(C["gold"], "100%", 1, 0.55)}

      <!-- listing + sale counts -->
      <div style="display:flex;flex:0 0 auto;">{counts}</div>

      {_rule(C["creamDark"], "100%", 1)}
      <div style="height:13px;"></div>

      <!-- volume / days / inventory, reversed out on forest -->
      <div style="background:{C['forest']};padding:14px 0;display:flex;
                  flex:0 0 auto;">{figures}</div>

      <div style="height:10px;"></div>
      <div style="font-family:{BF};font-size:11px;line-height:1.4;
                  color:{C['sage']};flex:0 0 auto;">{s['disclaimer']}</div>
    </div>"""


def _cash_offer(d: dict) -> str:
    co = d["cash_offer"]
    points = ""
    for i, p in enumerate(co["points"]):
        divider = (
            f'<div style="flex:0 0 auto;width:1px;height:13px;'
            f'background:{C["gold"]};opacity:0.7;"></div>'
            if i else ""
        )
        points += divider + (
            f'<div style="flex:0 0 auto;font-family:{HF};font-size:11px;'
            f'letter-spacing:0.16em;text-transform:uppercase;color:{C["cream"]};'
            f'white-space:nowrap;">{p}</div>'
        )

    cta = _fill(co["cta"], phone=d["agent"]["phone"])

    return f"""
    <div style="background:{C['forestDark']};padding:17px 40px 18px;
                flex:0 0 auto;position:relative;">
      <div style="position:absolute;top:0;left:0;right:0;height:2px;
                  background:{C['gold']};"></div>
      <div style="display:flex;align-items:center;gap:26px;">

        <div style="flex:1 1 auto;min-width:0;">
          {_caps(co["eyebrow"], 10, C["gold"], 400, "0.28em")}
          <div style="height:7px;"></div>
          <div style="font-family:{HF};font-size:26px;font-weight:200;
                      letter-spacing:0.2em;text-transform:uppercase;
                      color:{C['cream']};line-height:1.1;
                      white-space:nowrap;">{co['title']}</div>
          <div style="height:10px;"></div>
          <div style="font-family:{BF};font-size:15.5px;line-height:1.45;
                      color:{C['creamDark']};max-width:485px;">{co['body']}</div>
        </div>

        <div style="flex:0 0 auto;text-align:center;border-left:1px solid
                    rgba(196,161,90,0.5);padding-left:26px;">
          <div style="font-family:{BF};font-style:italic;font-size:14.5px;
                      color:{C['sageLight']};">no obligation</div>
          <div style="height:7px;"></div>
          {_caps("Call Today", 12, C["gold"], 400, "0.26em")}
          <div style="height:8px;"></div>
          <div style="font-family:{HF};font-size:26px;font-weight:300;
                      letter-spacing:0.05em;color:{C['cream']};white-space:nowrap;">
            {d['agent']['phone']}</div>
          <div style="height:11px;"></div>
          <div style="display:flex;justify-content:center;">
            {_spanish_badge(d["agent"]["spanish_badge"], dark_bg=True)}
          </div>
        </div>
      </div>

      <div style="height:14px;"></div>
      <!-- full width, so the hairline dividers survive: inside the copy
           column the row overflows and flex collapses them to nothing -->
      <div style="display:flex;align-items:center;justify-content:center;
                  gap:18px;">{points}</div>
      <div style="height:13px;"></div>
      {_rule(C["gold"], "100%", 1, 0.35)}
      <div style="height:10px;"></div>
      <div style="font-family:{BF};font-style:italic;font-size:15px;
                  color:{C['goldLight']};text-align:center;">{co['spanish']}</div>
      <div style="height:3px;"></div>
      <div style="font-family:{HF};font-size:10px;letter-spacing:0.18em;
                  text-transform:uppercase;color:{C['sageLight']};text-align:center;">
        {cta}</div>
    </div>"""


def build_page1(d: dict, assets: dict) -> str:
    body = _page(f"""
      <div style="width:{W}px;height:{H}px;display:flex;flex-direction:column;">
        {_masthead(assets, d["region"], f"{d['period']} Market Report")}
        {_agent_header(d, assets)}
        {_neighborhood_banner(d)}
        {_snapshot(d)}
        {_cash_offer(d)}
      </div>""")
    return _wrap(f"{d['agent']['name']} — {d['neighborhood']} Market Snapshot", body)


# ---------------------------------------------------------------------------
# Page 2 — neighborhood activity
# ---------------------------------------------------------------------------
def _map_block(d: dict, assets: dict) -> str:
    pins = ""
    for row in d["comps"]["rows"]:
        p = row.get("pin")
        if not p:
            continue
        # The pin's point sits 24px below the marker's centre once rotated, so
        # offset the box by half its size plus that, anchoring the tip on the address.
        pins += f"""
        <div style="position:absolute;left:{p['x']}%;top:{p['y']}%;
                    width:34px;height:34px;margin-left:-17px;margin-top:-41px;
                    border-radius:50% 50% 50% 0;transform:rotate(-45deg);
                    background:{C['forest']};border:1.5px solid {C['gold']};
                    display:flex;align-items:center;justify-content:center;
                    box-shadow:0 2px 5px rgba(55,67,43,0.3);">
          <span style="transform:rotate(45deg);font-family:{HF};font-size:15px;
                       font-weight:600;letter-spacing:0.02em;
                       color:{C['cream']};">{row['n']}</span>
        </div>"""

    # The frame shrink-wraps the image rather than the image filling a fixed
    # box: any cropping would slide the pins off the streets they mark, since
    # their coordinates are percentages of the artwork itself.
    return f"""
    <div style="padding:0 40px;flex:0 0 auto;display:flex;
                flex-direction:column;align-items:center;">
      <div style="border:1px solid {C['gold']};padding:6px;
                  background:{C['cream']};">
        <div style="position:relative;display:block;font-size:0;">
          <img src="{assets['map']}" style="height:{MAP_H}px;width:auto;
               display:block;">
          {pins}
        </div>
      </div>
      <div style="height:8px;"></div>
      <div style="font-family:{BF};font-style:italic;font-size:13px;
                  color:{C['sage']};text-align:center;">{d['map']['caption']}</div>
    </div>"""


def _comps_table(d: dict) -> str:
    c = d["comps"]
    widths = ["44%", "9%", "10%", "11%", "13%", "13%"]
    aligns = ["left", "center", "center", "center", "right", "right"]

    head = ""
    for col, w, al in zip(c["columns"], widths, aligns):
        head += (
            f'<th style="width:{w};text-align:{al};padding:11px 14px;'
            f'font-family:{HF};font-size:10.5px;font-weight:400;letter-spacing:0.2em;'
            f'text-transform:uppercase;color:{C["cream"]};">{col}</th>'
        )

    body = ""
    for i, row in enumerate(c["rows"]):
        bg = C["cream"] if i % 2 == 0 else C["creamDark"]
        marker = (
            f'<span style="display:inline-flex;align-items:center;justify-content:center;'
            f'width:19px;height:19px;border-radius:50%;background:{C["forest"]};'
            f'color:{C["cream"]};font-family:{HF};font-size:11px;font-weight:500;'
            f'letter-spacing:0;margin-right:11px;vertical-align:middle;">{row["n"]}</span>'
        )
        cells = [
            marker + f'<span style="font-family:{BF};font-size:17px;color:{C["ink"]};'
                     f'vertical-align:middle;">{row["address"]}</span>',
            row["beds"] or "&mdash;",
            row["baths"] or "&mdash;",
            row["sqft"] or "&mdash;",
            row["list"] or "&mdash;",
            row["sold"] or "&mdash;",
        ]
        tds = ""
        for j, (cell, w, al) in enumerate(zip(cells, widths, aligns)):
            if j == 0:
                style = f"font-family:{BF};font-size:17px;"
            elif j >= 4:
                style = (f"font-family:{HF};font-size:15px;font-weight:400;"
                         f"letter-spacing:0.03em;color:{C['forest']};")
            else:
                style = (f"font-family:{HF};font-size:14px;font-weight:300;"
                         f"letter-spacing:0.06em;color:{C['sageDark']};")
            tds += (f'<td style="width:{w};text-align:{al};padding:9px 14px;'
                    f'border-bottom:1px solid {C["creamDark"]};{style}">{cell}</td>')
        body += f'<tr style="background:{bg};">{tds}</tr>'

    disclaimer = _fill(c["disclaimer"], **{"from": c["period_from"], "to": c["period_to"]})

    return f"""
    <div style="padding:0 40px;flex:0 0 auto;">
      <table style="width:100%;border-collapse:collapse;table-layout:fixed;">
        <thead><tr style="background:{C['forest']};">{head}</tr></thead>
        <tbody>{body}</tbody>
      </table>
      <div style="height:9px;"></div>
      <div style="font-family:{BF};font-size:11.5px;line-height:1.45;
                  color:{C['sage']};">{disclaimer}</div>
    </div>"""


def _pitch(d: dict) -> str:
    p = d["pitch"]
    return f"""
    <div style="padding:0 40px;flex:0 0 auto;">
      <div style="border-top:1px solid {C['creamDark']};padding-top:13px;
                  display:flex;gap:26px;align-items:flex-start;">
        <div style="flex:1 1 auto;font-family:{BF};font-size:15.5px;
                    line-height:1.48;color:{C['ink']};">{p['english']}</div>
        <div style="flex:0 0 252px;border-left:1px solid {C['gold']};
                    padding-left:19px;">
          <div style="font-family:{HF};font-size:10px;letter-spacing:0.24em;
                      text-transform:uppercase;color:{C['gold']};">En Español</div>
          <div style="height:7px;"></div>
          <div style="font-family:{BF};font-style:italic;font-size:15px;
                      line-height:1.45;color:{C['forestLight']};">{p['spanish']}</div>
        </div>
      </div>
    </div>"""


def _footer(d: dict, assets: dict) -> str:
    a = d["agent"]
    logo = assets.get("logo_stacked_white", "")
    logo_img = (
        f'<img src="{logo}" style="height:64px;display:block;">' if logo else
        _caps("Park Regency", 15, C["cream"], 300, "0.3em")
    )
    return f"""
    <div style="margin-top:auto;background:{C['forest']};padding:16px 40px;
                flex:0 0 auto;position:relative;">
      <div style="position:absolute;top:0;left:0;right:0;height:2px;
                  background:{C['gold']};"></div>
      <div style="display:flex;align-items:center;gap:20px;">

        <div style="width:72px;height:72px;border-radius:50%;overflow:hidden;
                    border:1px solid {C['gold']};flex:0 0 auto;">
          <img src="{assets['headshot']}" style="width:100%;height:100%;
               object-fit:cover;object-position:center 10%;display:block;">
        </div>

        <div style="flex:1 1 auto;min-width:0;">
          {_caps(a["name"], 20, C["cream"], 300, "0.18em", "1.15")}
          <div style="height:3px;"></div>
          <div style="font-family:{BF};font-style:italic;font-size:14px;
                      color:{C['sageLight']};">{a['title']}
            &nbsp;&middot;&nbsp;{a['license']}</div>
          <div style="height:7px;"></div>
          {_contact_lines(a, C["cream"], C["sageLight"], 15)}
        </div>

        <div style="flex:0 0 auto;text-align:center;">
          {_spanish_badge(a["spanish_badge"], dark_bg=True)}
          <div style="height:7px;"></div>
          <div style="font-family:{BF};font-style:italic;font-size:13px;
                      color:{C['sageLight']};">{a['spanish_note']}</div>
        </div>

        <div style="flex:0 0 auto;padding-left:20px;
                    border-left:1px solid rgba(196,161,90,0.45);">{logo_img}</div>
      </div>
    </div>"""


def build_page2(d: dict, assets: dict) -> str:
    sub = _fill(d["headline"]["subhead"], neighborhood=d["neighborhood"])
    # Let the neighborhood name carry the emphasis in the subhead.
    sub = sub.replace(
        d["neighborhood"],
        f'<span style="font-family:{HF};font-size:18px;letter-spacing:0.16em;'
        f'text-transform:uppercase;color:{C["forest"]};">{d["neighborhood"]}</span>'
    )

    body = _page(f"""
      <div style="width:{W}px;height:{H}px;display:flex;flex-direction:column;">
        {_masthead(assets, d["neighborhood"], "Neighborhood Activity")}

        <div style="padding:18px 40px 14px;text-align:center;flex:0 0 auto;">
          <div style="font-family:{BF};font-style:italic;font-size:33px;
                      color:{C['forest']};line-height:1.15;">
            {d['headline']['question']}</div>
          <div style="height:8px;"></div>
          <div style="display:flex;align-items:center;justify-content:center;gap:14px;">
            {_rule(C['gold'], "54px", 1)}
            <div style="font-family:{BF};font-size:18px;color:{C['sageDark']};
                        white-space:nowrap;">{sub}</div>
            {_rule(C['gold'], "54px", 1)}
          </div>
        </div>

        {_map_block(d, assets)}
        <div style="height:14px;"></div>
        {_comps_table(d)}
        <div style="height:13px;"></div>
        {_pitch(d)}
        {_footer(d, assets)}
      </div>""")
    return _wrap(f"{d['agent']['name']} — {d['neighborhood']} Neighborhood Activity", body)


# ---------------------------------------------------------------------------
def _load_assets(d: dict) -> dict:
    assets = {
        "headshot": _b64_image(_resolve(d["agent"]["headshot"])),
        "map": _b64_image(_resolve(d["map"]["image"])),
        "logo_h_white": _b64_logo_on_dark(
            BRAND_DIR / "PR-logo-horizontal-green.png", height=80
        ),
        "logo_stacked_white": _b64_logo_on_dark(
            BRAND_DIR / "PR-logo-stacked-green.png", height=200
        ),
    }
    if not assets["headshot"]:
        print(f"  !  headshot not found: {d['agent']['headshot']}")
    if not assets["map"]:
        print(f"  !  map not found: {d['map']['image']}")
    return assets


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("Usage: python3 toolkit/generate_market_snapshot.py <data.json>")

    data_path = Path(sys.argv[1]).expanduser()
    if not data_path.exists():
        sys.exit(f"Data file not found: {data_path}")

    d = json.loads(data_path.read_text(encoding="utf-8"))

    print()
    print(f"  Park Regency — {d['neighborhood']} Market Snapshot")
    print(f"  Agent: {d['agent']['name']}")
    print("  Loading assets…")
    assets = _load_assets(d)

    slug = d["agent"]["name"].replace(" ", "-")
    out_dir = OUTPUT_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    pages = [
        ("page-1-market-snapshot.html", "Market Snapshot", build_page1),
        ("page-2-neighborhood.html", "Neighborhood Activity", build_page2),
    ]

    print()
    for fname, title, builder in pages:
        html = builder(d, assets)
        (out_dir / fname).write_text(html, encoding="utf-8")
        kb = len(html.encode("utf-8")) // 1024
        print(f"  ✓  {fname:<30}  ({title:<22})  {kb:>5} KB")

    print()
    print(f"  Output → {out_dir}")
    print()


if __name__ == "__main__":
    main()
