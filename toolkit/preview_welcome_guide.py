#!/usr/bin/env python3
"""
Park Regency — Single-scroll preview of all 12 Welcome Guide pages.

Each page is rendered in an isolated iframe (no CSS bleed-through),
scaled to fit a standard laptop screen, stacked top-to-bottom.

Usage:
    python3 toolkit/preview_welcome_guide.py
"""

from pathlib import Path

GUIDE_DIR = Path.home() / "Downloads" / "park-regency-welcome-guide"
OUT       = GUIDE_DIR / "_preview.html"

# Logical canvas dimensions (matches generate_welcome_guide.py)
W, H  = 1200, 1575    # matches generate_welcome_guide.py (8"×10.5" press size)
PAD   = 40            # body padding in _html_wrapper — must account for it
SCALE = 0.70          # 0.70 → each page displays at 840×1103 px

# Iframe is larger than the canvas so the body padding fits; then we offset
# the iframe by -PAD*SCALE so only the canvas itself shows in the clip box.
IW = W + 2 * PAD      # 1355 — full iframe width
IH = H + 2 * PAD      # 1730 — full iframe height
SW = int(W * SCALE)   # 892  — visible wrapper width  (canvas only)
SH = int(H * SCALE)   # 1155 — visible wrapper height (canvas only)
OFF = int(PAD * SCALE)  # 28 — pixels to shift iframe to hide body padding

PAGES = [
    ("01-cover.html",        "Cover"),
    ("02-about.html",        "About Park Regency"),
    ("03-education.html",    "Education & Mindset"),
    ("04-marketing.html",    "In-House Marketing"),
    ("05-support.html",      "Agent Support Services"),
    ("06-mentorship.html",   "Mentorship"),
    ("07-partnerships.html", "Partnerships"),
    ("08-advantages.html",   "Park Regency Advantages"),
    ("09-events.html",       "Company Events"),
    ("10-investment.html",   "Investment Club"),
    ("11-testimonials.html", "Agent Testimonials"),
    ("12-back-cover.html",   "Back Cover"),
]


def build_preview() -> str:
    blocks = []
    for i, (fname, title) in enumerate(PAGES):
        blocks.append(
            f'  <p class="label">Page {i+1:02d} &nbsp;&mdash;&nbsp; {title}</p>\n'
            f'  <div class="frame-wrap">'
            f'<iframe src="{fname}" scrolling="no" title="{title}"></iframe>'
            f'</div>'
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Park Regency Welcome Guide — Preview</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}

  body {{
    background: #0f0f0f;
    padding: 56px 0 96px;
    font-family: system-ui, -apple-system, sans-serif;
  }}

  h1 {{
    width: {SW}px;
    margin: 0 auto 40px;
    color: #C4A15A;
    font-size: 15px;
    font-weight: 400;
    letter-spacing: 0.32em;
    text-transform: uppercase;
    border-bottom: 1px solid #333;
    padding-bottom: 20px;
  }}

  .label {{
    width: {SW}px;
    margin: 0 auto 10px;
    color: #666;
    font-size: 12px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
  }}

  /* Clip box — exactly the scaled canvas (no body padding visible) */
  .frame-wrap {{
    width: {SW}px;
    height: {SH}px;
    margin: 0 auto 36px;
    overflow: hidden;
    position: relative;
    box-shadow: 0 6px 48px rgba(0, 0, 0, 0.75);
  }}

  /* Iframe is larger than the canvas so body padding fits;
     then shifted by -OFF px so only the canvas shows in the clip box. */
  .frame-wrap iframe {{
    width: {IW}px;
    height: {IH}px;
    border: none;
    position: absolute;
    top: -{OFF}px;
    left: -{OFF}px;
    transform: scale({SCALE});
    transform-origin: top left;
    pointer-events: none;   /* prevent accidental scroll inside iframe */
  }}
</style>
</head>
<body>
  <h1>Park Regency Welcome Guide &nbsp;&mdash;&nbsp; Preview ({len(PAGES)} pages)</h1>
{"".join(f'{chr(10)}{b}' for b in blocks)}
</body>
</html>"""


def main():
    if not GUIDE_DIR.exists():
        print(f"  Output folder not found: {GUIDE_DIR}")
        print("  Run generate_welcome_guide.py first.")
        return

    missing = [f for f, _ in PAGES if not (GUIDE_DIR / f).exists()]
    if missing:
        print(f"  Missing pages: {', '.join(missing)}")
        print("  Run generate_welcome_guide.py first.")
        return

    OUT.write_text(build_preview(), encoding="utf-8")
    print(f"\n  Preview written → {OUT}\n")


if __name__ == "__main__":
    main()
