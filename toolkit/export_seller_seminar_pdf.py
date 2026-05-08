#!/usr/bin/env python3
"""
Park Regency / Fredy Gonzalez — Seller Seminar PDF Export
Renders each slide at 2560×1440 (2× of the 1280×720 logical canvas) and
compiles a single landscape PDF — perfect for email, print, or projection.

Requirements:
  - Google Chrome (macOS path)
  - sips (macOS built-in)
  - Pillow

Usage:
    python3 toolkit/export_seller_seminar_pdf.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("  Installing Pillow\u2026")
    subprocess.run([sys.executable, "-m", "pip", "install", "Pillow"], check=True)
    from PIL import Image

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
CHROME     = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SIPS       = "/usr/bin/sips"
DECK_DIR   = Path.home() / "Downloads" / "park-regency-fredy-seminar"
PNG_DIR    = DECK_DIR / "png"
OUTPUT_PDF = DECK_DIR / "Fredy-Gonzalez-Seller-Seminar-Sample.pdf"

LOGICAL_W, LOGICAL_H = 1280, 720      # 16:9 logical
SCALE                = 2              # 2x device factor
PHYS_W, PHYS_H       = LOGICAL_W * SCALE, LOGICAL_H * SCALE   # 2560 x 1440

SLIDES = [
    "01-cover.html",
    "02-agenda.html",
    "03-team.html",
    "04-market.html",
    "05-cta.html",
]

# Strip browser chrome / body padding so the canvas fills the screenshot
INJECT_CSS = """<style>
  html { background: transparent !important; min-height: 0 !important; }
  body {
    background: transparent !important;
    padding: 0 !important;
    margin: 0 !important;
    display: block !important;
    min-height: 0 !important;
  }
</style>"""


# ---------------------------------------------------------------------------
# Render helpers
# ---------------------------------------------------------------------------
def render_slide(html_path: Path, out_png: Path) -> bool:
    """Headless Chrome screenshot of html_path at 2x device density."""
    html       = html_path.read_text(encoding="utf-8")
    html_clean = html.replace("</head>", INJECT_CSS + "\n</head>", 1)

    with tempfile.NamedTemporaryFile(
        suffix=".html", delete=False, mode="w", encoding="utf-8"
    ) as f:
        f.write(html_clean)
        tmp = Path(f.name)

    try:
        subprocess.run(
            [
                CHROME,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                f"--force-device-scale-factor={SCALE}",
                f"--window-size={LOGICAL_W},{LOGICAL_H}",
                f"--screenshot={out_png}",
                tmp.as_uri(),
            ],
            capture_output=True, timeout=90,
        )
        return out_png.exists()
    finally:
        tmp.unlink(missing_ok=True)


def crop_to_exact(png: Path) -> None:
    """Trim any stray pixels so the image is exactly PHYS_W x PHYS_H."""
    info = subprocess.run(
        [SIPS, "--getProperty", "pixelWidth", "--getProperty", "pixelHeight", str(png)],
        capture_output=True, text=True, timeout=15,
    )
    pw = ph = None
    for line in info.stdout.splitlines():
        if "pixelWidth"  in line: pw = int(line.split(":")[-1].strip())
        if "pixelHeight" in line: ph = int(line.split(":")[-1].strip())
    if pw == PHYS_W and ph == PHYS_H:
        return
    subprocess.run(
        [SIPS, "--cropToHeightWidth", str(PHYS_H), str(PHYS_W),
         "--cropOffset", "0", "0", str(png)],
        capture_output=True, timeout=30,
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    PNG_DIR.mkdir(parents=True, exist_ok=True)

    print()
    print("  Park Regency / Fredy Gonzalez \u2014 Seller Seminar PDF Export")
    print(f"  Canvas: {LOGICAL_W}\u00d7{LOGICAL_H} logical  \u2192  {PHYS_W}\u00d7{PHYS_H} px ({SCALE}\u00d7)")
    print(f"  Slides: {len(SLIDES)}")
    print()

    pngs = []
    for slide in SLIDES:
        html_path = DECK_DIR / slide
        if not html_path.exists():
            print(f"  \u2717  {slide}  \u2014 not found")
            continue

        out_png = PNG_DIR / f"{Path(slide).stem}.png"
        print(f"  Rendering  {slide}\u2026", end="", flush=True)
        if render_slide(html_path, out_png):
            crop_to_exact(out_png)
            kb = out_png.stat().st_size // 1024
            print(f"  \u2713  {kb:,} KB")
            pngs.append(out_png)
        else:
            print("  \u2717  Chrome screenshot failed")

    if not pngs:
        print("\n  No slides rendered \u2014 aborting.\n")
        return

    # Compile PNGs into a single PDF
    print(f"\n  Compiling {len(pngs)} slides into PDF\u2026", end="", flush=True)
    images = [Image.open(p).convert("RGB") for p in pngs]
    images[0].save(
        OUTPUT_PDF,
        save_all=True,
        append_images=images[1:],
        resolution=200,           # ~200 DPI on a 12.8" slide
        dpi=(200, 200),
    )
    mb = OUTPUT_PDF.stat().st_size / (1024 * 1024)
    print(f"  \u2713  {mb:.1f} MB")

    print(f"\n  PDF  \u2192  {OUTPUT_PDF}")
    print(f"  PNGs \u2192  {PNG_DIR}\n")


if __name__ == "__main__":
    main()
