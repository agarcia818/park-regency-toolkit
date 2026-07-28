#!/usr/bin/env python3
"""
Park Regency — PNG export

Export social posts, covers and business cards to PNG at their exact dimensions.

    python3 toolkit/export_png.py output/Sofia-Martinez/social-posts/instagram/
    python3 toolkit/export_png.py output/Sofia-Martinez/ --scale 2
    python3 toolkit/export_png.py output/Sofia-Martinez/business-cards/ --scale 4

This replaces the old per-campaign export scripts, which each hardcoded
`/Applications/Google Chrome.app/...` and shelled out to macOS `sips`, and so
only ever ran on one machine.

Print pieces are PDFs, not PNGs — their generators emit those directly, and
`preview.py` renders paper proofs. Use this for screen artwork.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import browser
import lint_brand

# Assets whose deliverable is a raster image.
ASSET_HINTS = ("instagram", "story", "post", "cover", "banner", "card", "signature")


def looks_like_asset(path: Path) -> bool:
    if path.name.startswith("."):
        return False
    if "index" in path.name:
        return False
    return any(h in str(path).lower() for h in ASSET_HINTS)


def main() -> int:
    ap = argparse.ArgumentParser(description="Export Park Regency screen assets to PNG")
    ap.add_argument("targets", nargs="+", help="HTML files or directories")
    ap.add_argument("--scale", type=float, default=2,
                    help="device scale factor: 2 = retina (default), 4 = print-grade")
    ap.add_argument("-o", "--output", default=None,
                    help="output directory (default: a png/ folder beside the source)")
    ap.add_argument("--all", action="store_true",
                    help="export every HTML file, not just recognised screen assets")
    args = ap.parse_args()

    files = []
    for target in args.targets:
        p = Path(target)
        if p.is_dir():
            files += sorted(f for f in p.rglob("*.html")
                            if args.all or looks_like_asset(f))
        elif p.exists():
            files.append(p)
        else:
            print(f"  skipped (not found): {target}")

    if not files:
        print("No matching assets found. Pass --all to export every HTML file.")
        return 1

    count = 0
    for f in files:
        html = f.read_text(encoding="utf-8", errors="replace")
        w, h = lint_brand.page_dimensions(html)
        out_dir = Path(args.output) if args.output else f.parent / "png"
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / f"{f.stem}.png"
        try:
            browser.screenshot_asset(f, out, width=w, height=h, scale=args.scale)
            print(f"  + {out.relative_to(out_dir.parent)}  ({round(w * args.scale)}×"
                  f"{round(h * args.scale)})")
            count += 1
        except Exception as exc:
            print(f"  ! {f.name}: {exc}")

    print(f"\n{count} PNG(s) exported at {args.scale}×.")
    return 0 if count else 1


if __name__ == "__main__":
    sys.exit(main())
