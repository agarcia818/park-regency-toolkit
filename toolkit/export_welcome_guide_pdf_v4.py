#!/usr/bin/env python3
"""
Park Regency — Welcome Guide PDF Export
Renders all 12 HTML pages at 2550×3300 px (300 DPI) and compiles a single PDF.

Canvas:  1275×1650 logical  (8.5×11" at 150 logical dpi)
Scale:   2× device factor   → 2550×3300 physical px = 300 DPI

Requirements:
  - Chrome (macOS)
  - sips (macOS built-in)
  - Pillow: pip3 install Pillow

Usage:
    python3 toolkit/export_welcome_guide_pdf.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

# ---------------------------------------------------------------------------
# Install Pillow if missing
# ---------------------------------------------------------------------------
try:
    from PIL import Image
except ImportError:
    print("  Pillow not found — installing…")
    subprocess.run([sys.executable, "-m", "pip", "install", "Pillow"], check=True)
    from PIL import Image

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
CHROME     = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SIPS       = "/usr/bin/sips"
GUIDE_DIR  = Path.home() / "Downloads" / "park-regency-welcome-guide-v4"
PNG_DIR    = GUIDE_DIR / "png-300dpi"
OUTPUT_PDF = GUIDE_DIR / "Park-Regency-Welcome-Guide-v4-300dpi.pdf"

LOGICAL_W  = 1275
LOGICAL_H  = 1650
SCALE      = 2          # 2× → 2550×3300 physical = 300 DPI at 8.5×11"
PHYS_W     = LOGICAL_W * SCALE   # 2550
PHYS_H     = LOGICAL_H * SCALE   # 3300

PAGES = [
    "01-cover.html",
    "02-about.html",
    "03-education.html",
    "04-marketing.html",
    "05-support.html",
    "06-mentorship.html",
    "07-partnerships.html",
    "08-advantages.html",
    "09-events.html",
    "10-investment.html",
    "11-testimonials.html",
    "12-back-cover.html",
]

# Strip browser chrome so we get a clean canvas edge-to-edge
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

def render_page(html_path: Path, out_png: Path) -> bool:
    """Screenshot an HTML page via Chrome headless at SCALE× device density."""
    html = html_path.read_text(encoding="utf-8")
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
            capture_output=True,
            timeout=90,
        )
        return out_png.exists()
    finally:
        tmp.unlink(missing_ok=True)


def crop_to_exact(png: Path) -> None:
    """Safety crop: trim any stray Chrome pixels down to exact canvas size."""
    info = subprocess.run(
        [SIPS, "--getProperty", "pixelWidth", "--getProperty", "pixelHeight", str(png)],
        capture_output=True, text=True, timeout=15,
    )
    pw = ph = None
    for line in info.stdout.splitlines():
        if "pixelWidth"  in line: pw = int(line.split(":")[-1].strip())
        if "pixelHeight" in line: ph = int(line.split(":")[-1].strip())

    if pw == PHYS_W and ph == PHYS_H:
        return   # already exact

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

    dpi_label = f"{PHYS_W}×{PHYS_H} px  ({SCALE}× scale = 300 DPI at 8.5×11\")"
    print(f"\n  Park Regency — Welcome Guide PDF Export")
    print(f"  Canvas: {LOGICAL_W}×{LOGICAL_H} logical  →  {dpi_label}")
    print(f"  Pages : {len(PAGES)}\n")

    pngs = []
    for page in PAGES:
        html_path = GUIDE_DIR / page
        if not html_path.exists():
            print(f"  ✗  {page}  — not found (run generate_welcome_guide.py first)")
            continue

        stem    = Path(page).stem
        out_png = PNG_DIR / f"{stem}.png"

        print(f"  Rendering  {page}…", end="", flush=True)

        if render_page(html_path, out_png):
            crop_to_exact(out_png)
            kb = out_png.stat().st_size // 1024
            print(f"  ✓  {kb:,} KB")
            pngs.append(out_png)
        else:
            print("  ✗  Chrome screenshot failed")

    if not pngs:
        print("\n  No pages rendered — aborting PDF compilation.\n")
        return

    # -----------------------------------------------------------------------
    # Compile PNG pages → single PDF at 300 DPI
    # -----------------------------------------------------------------------
    print(f"\n  Compiling {len(pngs)} pages into PDF…", end="", flush=True)

    images = [Image.open(p).convert("RGB") for p in pngs]

    images[0].save(
        OUTPUT_PDF,
        save_all=True,
        append_images=images[1:],
        resolution=300,
        dpi=(300, 300),
    )

    mb = OUTPUT_PDF.stat().st_size / (1024 * 1024)
    print(f"  ✓  {mb:.1f} MB")
    print(f"\n  PDF  →  {OUTPUT_PDF}")
    print(f"  PNGs →  {PNG_DIR}\n")


if __name__ == "__main__":
    main()
