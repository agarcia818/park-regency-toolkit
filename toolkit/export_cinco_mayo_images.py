#!/usr/bin/env python3
"""
Park Regency — Cinco de Mayo 2025 · Image Exporter
Converts all 4 HTML templates to PNG and JPEG.

Supports standard (1×) and high-resolution (2×) export modes.

Usage:
    python3 toolkit/export_cinco_mayo_images.py          # 1× (standard)
    python3 toolkit/export_cinco_mayo_images.py --hires  # 2× (high-res)

Requirements:
  - Chrome (macOS)  — for headless screenshot
  - sips (macOS built-in) — for PNG → JPEG conversion
"""

import subprocess
import sys
import tempfile
from pathlib import Path

OUTPUT_DIR  = Path.home() / "Downloads" / "cinco-mayo-2025"
CHROME      = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SIPS        = "/usr/bin/sips"

# CSS injected into each page to strip the dark background/padding
# so the canvas fills the viewport edge-to-edge for a clean crop.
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

# (html filename, logical width, logical height, base stem)
FILES = [
    ("01-instagram-story-1080x1920.html",  1080, 1920, "01-instagram-story"),
    ("02-instagram-post-1080x1080.html",   1080, 1080, "02-instagram-post"),
    ("03-print-flyer-8.5x11.html",          816, 1056, "03-print-flyer"),
    ("04-facebook-cover-1920x1005.html",   1920, 1005, "04-facebook-cover"),
]


def screenshot_html(html_path: Path, w: int, h: int, scale: int, out_png: Path) -> bool:
    """Render html_path in Chrome headless at logical w×h and device scale."""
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
                f"--force-device-scale-factor={scale}",
                f"--window-size={w},{h}",
                f"--screenshot={out_png}",
                tmp.as_uri(),
            ],
            capture_output=True,
            timeout=60,
        )
        return out_png.exists()
    finally:
        tmp.unlink(missing_ok=True)


def crop_to_exact(png: Path, w: int, h: int) -> None:
    """Crop PNG to exact w×h from top-left (removes any stray Chrome pixels)."""
    info = subprocess.run(
        [SIPS, "--getProperty", "pixelWidth", "--getProperty", "pixelHeight", str(png)],
        capture_output=True, text=True, timeout=15,
    )
    pw = ph = None
    for line in info.stdout.splitlines():
        if "pixelWidth"  in line: pw = int(line.split(":")[-1].strip())
        if "pixelHeight" in line: ph = int(line.split(":")[-1].strip())
    if pw == w and ph == h:
        return
    subprocess.run(
        [SIPS, "--cropToHeightWidth", str(h), str(w), "--cropOffset", "0", "0", str(png)],
        capture_output=True, timeout=30,
    )


def png_to_jpeg(png: Path, jpg: Path, quality: int) -> bool:
    """Convert PNG to JPEG using macOS sips."""
    subprocess.run(
        [SIPS, "-s", "format", "jpeg", "-s", "formatOptions", str(quality),
         str(png), "--out", str(jpg)],
        capture_output=True, timeout=30,
    )
    return jpg.exists()


def main(scale: int = 1):
    hires    = scale > 1
    subdir   = "hires" if hires else ""
    png_dir  = OUTPUT_DIR / "png"  / subdir if hires else OUTPUT_DIR / "png"
    jpeg_dir = OUTPUT_DIR / "jpeg" / subdir if hires else OUTPUT_DIR / "jpeg"
    quality  = 95 if hires else 92

    png_dir.mkdir(parents=True, exist_ok=True)
    jpeg_dir.mkdir(parents=True, exist_ok=True)

    label = f"  Park Regency — Cinco de Mayo · {'Hi-Res ' if hires else ''}Image Export  ({scale}×)"
    print(f"\n{label}\n")

    for html_file, lw, lh, base in FILES:
        pw, ph = lw * scale, lh * scale          # physical pixel dimensions
        stem   = f"{base}-{pw}x{ph}"
        src    = OUTPUT_DIR / html_file
        png    = png_dir  / f"{stem}.png"
        jpg    = jpeg_dir / f"{stem}.jpg"

        print(f"  {html_file}  →  {pw}×{ph} px …", end="", flush=True)

        if not screenshot_html(src, lw, lh, scale, png):
            print("  ✗  PNG failed")
            continue

        crop_to_exact(png, pw, ph)

        kb_png = png.stat().st_size // 1024
        print(f"  ✓  PNG {kb_png} KB", end="", flush=True)

        if png_to_jpeg(png, jpg, quality):
            kb_jpg = jpg.stat().st_size // 1024
            print(f"  |  JPEG {kb_jpg} KB")
        else:
            print("  ✗  JPEG failed")

    print(f"\n  PNGs  → {png_dir}")
    print(f"  JPEGs → {jpeg_dir}\n")


if __name__ == "__main__":
    scale = 2 if "--hires" in sys.argv else 1
    main(scale=scale)
