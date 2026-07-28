#!/usr/bin/env python3
"""
Park Regency — proof preview

Render any generated piece to PNG exactly as it will print, so you can look at
it without a printer.

    python3 toolkit/preview.py output/listings/*/​*-flyer.html
    python3 toolkit/preview.py output/brochures/Sofia-Martinez/ --open

Multi-page documents produce one PNG per page. The screen preview shows pages on
a dark surround with a drop shadow; this strips both, because neither prints.
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import browser
import lint_brand

PAGE_SPLIT_RE = re.compile(r'<div class="pr-page"', re.I)


def page_count(html: str) -> int:
    return max(1, len(PAGE_SPLIT_RE.findall(html)))


def preview(path: Path, out_dir: Path, dpi_scale: float = 1.0) -> list:
    html = path.read_text(encoding="utf-8", errors="replace")
    w, h = lint_brand.page_dimensions(html)
    pages = page_count(html)

    out_dir.mkdir(parents=True, exist_ok=True)
    written = []

    # One PNG per page — a single tall strip is awkward to review, and a
    # viewport sized to the whole stack loses per-page framing.
    if pages == 1:
        out = out_dir / f"{path.stem}.png"
        browser.screenshot_print(path, out, width=w, height=h, scale=dpi_scale)
        written.append(out)
    else:
        for n in range(1, pages + 1):
            out = out_dir / f"{path.stem}-p{n}.png"
            browser.screenshot_print(path, out, width=w, height=h,
                                     scale=dpi_scale, page=n)
            written.append(out)
    return written


def main() -> int:
    ap = argparse.ArgumentParser(description="Render print pieces to PNG proofs")
    ap.add_argument("targets", nargs="+", help="HTML files or directories")
    ap.add_argument("--scale", type=float, default=1.0,
                    help="device scale factor (2 = retina, default 1)")
    ap.add_argument("-o", "--output", default=None,
                    help="output directory (default: alongside the source)")
    ap.add_argument("--open", action="store_true", help="open the proofs when done")
    args = ap.parse_args()

    files = []
    for target in args.targets:
        p = Path(target)
        if p.is_dir():
            files += sorted(f for f in p.rglob("*.html") if not f.name.startswith("."))
        elif p.exists():
            files.append(p)
        else:
            print(f"  skipped (not found): {target}")

    if not files:
        print("Nothing to preview.")
        return 1

    written = []
    for f in files:
        out_dir = Path(args.output) if args.output else f.parent / "proofs"
        try:
            made = preview(f, out_dir, args.scale)
            written += made
            for m in made:
                print(f"  + {out_dir.name}/{m.name}")
        except Exception as exc:
            print(f"  ! {f.name}: {exc}")

    if args.open and written:
        browser.open_in_browser(written[0])
    print(f"\n{len(written)} proof(s) written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
