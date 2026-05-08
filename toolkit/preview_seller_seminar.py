#!/usr/bin/env python3
"""
Park Regency / Fredy Gonzalez — Seller Seminar Preview
Generates a single-scroll _preview.html stacking all sample slides
in iframes (CSS-isolated, scaled to fit the viewport).

Usage:
    python3 toolkit/preview_seller_seminar.py
"""

from pathlib import Path

GUIDE_DIR = Path.home() / "Downloads" / "park-regency-fredy-seminar"
OUT       = GUIDE_DIR / "_preview.html"

W, H  = 1280, 720          # 16:9 logical canvas
SCALE = 0.85               # 0.85 -> 1088 x 612 displayed per slide

SW = int(W * SCALE)
SH = int(H * SCALE)

PAGES = [
    ("01-cover.html",  "Cover"),
    ("02-agenda.html", "Today\u2019s Agenda"),
    ("03-team.html",   "Meet Your Team"),
    ("04-market.html", "Reseda Market Overview"),
    ("05-cta.html",    "Ready to Sell?"),
]


def build():
    blocks = []
    for i, (fname, title) in enumerate(PAGES):
        blocks.append(
            f'  <p class="label">Slide {i+1:02d} &nbsp;&mdash;&nbsp; {title}</p>\n'
            f'  <div class="frame-wrap">'
            f'<iframe src="{fname}" scrolling="no" title="{title}"></iframe>'
            f'</div>'
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Fredy Gonzalez \u2014 Seller Seminar (Sample)</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    background: #0f0f0f;
    padding: 56px 0 96px;
    font-family: system-ui, -apple-system, sans-serif;
  }}
  h1 {{
    width: {SW}px; margin: 0 auto 40px;
    color: #C4A15A; font-size: 15px; font-weight: 400;
    letter-spacing: 0.32em; text-transform: uppercase;
    border-bottom: 1px solid #333; padding-bottom: 20px;
  }}
  .label {{
    width: {SW}px; margin: 0 auto 10px;
    color: #888; font-size: 12px;
    letter-spacing: 0.16em; text-transform: uppercase;
  }}
  .frame-wrap {{
    width: {SW}px; height: {SH}px; margin: 0 auto 36px;
    overflow: hidden; position: relative;
    box-shadow: 0 6px 48px rgba(0,0,0,0.75);
  }}
  .frame-wrap iframe {{
    width: {W + 60}px; height: {H + 60}px; border: none;
    position: absolute; top: -{int(30 * SCALE)}px; left: -{int(30 * SCALE)}px;
    transform: scale({SCALE}); transform-origin: top left;
    pointer-events: none;
  }}
</style>
</head>
<body>
  <h1>Fredy Gonzalez &nbsp;&mdash;&nbsp; Seller Seminar &nbsp;&middot;&nbsp; Sample ({len(PAGES)} slides)</h1>
{"".join(f'{chr(10)}{b}' for b in blocks)}
</body>
</html>"""


def main():
    if not GUIDE_DIR.exists():
        print(f"  Output folder not found: {GUIDE_DIR}")
        print("  Run generate_seller_seminar.py first.")
        return

    missing = [f for f, _ in PAGES if not (GUIDE_DIR / f).exists()]
    if missing:
        print(f"  Missing slides: {', '.join(missing)}")
        return

    OUT.write_text(build(), encoding="utf-8")
    print(f"\n  Preview \u2192 {OUT}\n")


if __name__ == "__main__":
    main()
