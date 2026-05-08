#!/usr/bin/env python3
"""
Park Regency — Cinco de Mayo · High-Resolution Story Export
Renders the Instagram Story at 2160×3506 (2× pixel density).

Canvas logic:
  Logical canvas : 1080 × 1753  (same layout, slightly compressed vertical gaps)
  Device scale   : 2×
  Physical output: 2160 × 3506 px  — crisp at any display or print size

Usage:
    python3 toolkit/export_story_hires.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

# Make generate module importable from repo root
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_cinco_mayo_package import build_story, _load_logos

OUTPUT_DIR = Path.home() / "Downloads" / "cinco-mayo-2025"
CHROME     = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SIPS       = "/usr/bin/sips"

# Logical canvas height that yields 3506 physical px at 2× scale
LOGICAL_H  = 1753   # 1753 × 2 = 3506
LOGICAL_W  = 1080   # 1080 × 2 = 2160
SCALE      = 2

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


def export_hires_story() -> Path:
    _load_logos()

    # Build story at the compact logical height
    html = build_story(H_override=LOGICAL_H)
    html_clean = html.replace("</head>", INJECT_CSS + "\n</head>", 1)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_png  = OUTPUT_DIR / "png"  / "01-instagram-story-2160x3506-hires.png"
    out_jpg  = OUTPUT_DIR / "jpeg" / "01-instagram-story-2160x3506-hires.jpg"
    (OUTPUT_DIR / "png").mkdir(exist_ok=True)
    (OUTPUT_DIR / "jpeg").mkdir(exist_ok=True)

    with tempfile.NamedTemporaryFile(
        suffix=".html", delete=False, mode="w", encoding="utf-8"
    ) as f:
        f.write(html_clean)
        tmp = Path(f.name)

    print(f"\n  Rendering at {LOGICAL_W}×{LOGICAL_H} logical @ {SCALE}× scale"
          f"  →  {LOGICAL_W * SCALE}×{LOGICAL_H * SCALE} physical px …", end="", flush=True)

    try:
        result = subprocess.run(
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
            timeout=60,
        )
        ok = out_png.exists()
    finally:
        tmp.unlink(missing_ok=True)

    if not ok:
        print("  ✗  Chrome screenshot failed")
        return None

    # Confirm exact pixel dimensions
    info = subprocess.run(
        [SIPS, "--getProperty", "pixelWidth", "--getProperty", "pixelHeight", str(out_png)],
        capture_output=True, text=True, timeout=15,
    )
    pw = ph = "?"
    for line in info.stdout.splitlines():
        if "pixelWidth"  in line: pw = line.split(":")[-1].strip()
        if "pixelHeight" in line: ph = line.split(":")[-1].strip()

    kb_png = out_png.stat().st_size // 1024
    print(f"  ✓  PNG {pw}×{ph} px  |  {kb_png} KB")

    # JPEG at 95% quality (higher quality for hi-res print/share)
    subprocess.run(
        [SIPS, "-s", "format", "jpeg", "-s", "formatOptions", "95",
         str(out_png), "--out", str(out_jpg)],
        capture_output=True, timeout=30,
    )
    if out_jpg.exists():
        kb_jpg = out_jpg.stat().st_size // 1024
        print(f"  ✓  JPEG 95q  |  {kb_jpg} KB")

    print(f"\n  Saved to:")
    print(f"    PNG  → {out_png}")
    print(f"    JPEG → {out_jpg}\n")
    return out_png


if __name__ == "__main__":
    export_hires_story()
