#!/usr/bin/env python3
"""
Park Regency — Market Snapshot PNG export

Renders each page of the mailer at 3x the 850x1100 logical canvas, giving
2550x3300 PNGs — US Letter at a true 300 DPI, ready for the print vendor.

Chrome is located automatically: macOS install first, then the Playwright
Chromium bundled in Linux containers.

Usage:
    python3 toolkit/export_market_snapshot.py [agent-slug]
"""

import shutil
import subprocess
import sys
import time
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("Install Pillow first:  pip3 install Pillow")

DECK_ROOT = Path.home() / "Downloads" / "park-regency-market-snapshot"
LOGICAL_W, LOGICAL_H = 850, 1100
SCALE = 3  # 2550 x 3300 = 300 DPI at US Letter

# Headless Chrome reserves part of the window for browser furniture, so the
# viewport comes back ~87px shorter than --window-size asks for. Render into a
# deliberately tall window and crop the page out of the top-left corner.
WINDOW_PAD = 220

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/opt/pw-browsers/chromium-1194/chrome-linux/chrome",
    "/opt/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell",
]


def find_chrome() -> str:
    for path in CHROME_CANDIDATES:
        if Path(path).exists():
            return path
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    # Any Playwright Chromium revision, whatever the build number.
    for pattern in ("chromium-*/chrome-linux/chrome",
                    "chromium_headless_shell-*/chrome-linux/headless_shell"):
        for hit in sorted(Path("/opt/pw-browsers").glob(pattern), reverse=True):
            return str(hit)
    sys.exit("Google Chrome / Chromium not found.")


def shot(chrome: str, html: Path, png: Path) -> None:
    subprocess.run(
        [
            chrome,
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--force-color-profile=srgb",
            f"--window-size={LOGICAL_W},{LOGICAL_H + WINDOW_PAD}",
            f"--force-device-scale-factor={SCALE}",
            # Google Fonts must land before the shot or the type falls back.
            "--virtual-time-budget=12000",
            f"--screenshot={png}",
            html.resolve().as_uri(),
        ],
        check=True,
        capture_output=True,
    )

    target = (LOGICAL_W * SCALE, LOGICAL_H * SCALE)
    with Image.open(png) as im:
        if im.size == target:
            return
        if im.size[0] < target[0] or im.size[1] < target[1]:
            raise SystemExit(
                f"{png.name}: rendered {im.size}, smaller than the {target} page. "
                "Raise WINDOW_PAD."
            )
        im.convert("RGB").crop((0, 0, *target)).save(png)


def main() -> None:
    slug = sys.argv[1] if len(sys.argv) > 1 else None
    if slug:
        dirs = [DECK_ROOT / slug]
    else:
        dirs = sorted(p for p in DECK_ROOT.glob("*") if p.is_dir())
    if not dirs or not dirs[0].exists():
        sys.exit(f"Nothing to export under {DECK_ROOT} — run the generator first.")

    chrome = find_chrome()
    print(f"\n  Chrome: {chrome}")

    for d in dirs:
        pages = sorted(d.glob("page-*.html"))
        if not pages:
            continue
        png_dir = d / "png"
        png_dir.mkdir(exist_ok=True)
        print(f"\n  {d.name}  →  {png_dir}")
        for html in pages:
            png = png_dir / f"{html.stem}.png"
            start = time.time()
            shot(chrome, html, png)
            size_kb = png.stat().st_size // 1024 if png.exists() else 0
            print(f"    ✓  {png.name:<34} {LOGICAL_W * SCALE}x{LOGICAL_H * SCALE}"
                  f"  {size_kb:>5} KB  ({time.time() - start:.1f}s)")
    print()


if __name__ == "__main__":
    main()
