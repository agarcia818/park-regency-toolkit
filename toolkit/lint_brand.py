#!/usr/bin/env python3
"""
Park Regency — brand linter

Checks generated HTML, not just source, because everything here is built with
f-strings: a stray hex literal only becomes visible in the output. Run it over
an output folder and it will tell you what drifted.

    python3 toolkit/lint_brand.py output/
    python3 toolkit/lint_brand.py output/ --ink        # also measure toner use
    python3 toolkit/lint_brand.py output/ --ink --budget 0.15

Checks
------
color   every hex literal must be a brand token or a tint of one
font    every font-family must be an approved family
logo    every asset must carry the Park Regency mark
ink     (with --ink) measured coverage of print pieces against the budget

Exit status is non-zero when any error is found, so this can gate a build.
"""

import argparse
import re
import sys
import tempfile
from pathlib import Path

import brand
import printspec

# ---------------------------------------------------------------------------

HEX_RE = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b")
FONT_RE = re.compile(r"font-family\s*:\s*([^;\"'}]+)", re.I)
DATA_URI_RE = re.compile(r"data:[^;]+;base64,[A-Za-z0-9+/=]+")

# Print pieces are the ones the ink budget applies to.
PRINT_HINTS = ("flyer", "brochure", "guide", "sign-in", "signin",
               "handout", "open-house", "presentation", "print", "card")


class Finding:
    def __init__(self, path, kind, message, severity="error"):
        self.path = path
        self.kind = kind
        self.message = message
        self.severity = severity

    def __str__(self):
        mark = {"error": "ERROR", "warn": "warn ", "info": "info "}.get(
            self.severity, "warn ")
        return f"  {mark}  [{self.kind}] {self.message}"


def _strip_noise(html: str) -> str:
    """Remove base64 payloads before scanning — they are megabytes of nothing."""
    return DATA_URI_RE.sub("data:...", html)


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_colors(path: Path, html: str, legal: set) -> list:
    findings = []
    seen = {}
    for match in HEX_RE.finditer(html):
        value = match.group(0).upper()
        if len(value) == 4:                      # #abc -> #aabbcc
            value = "#" + "".join(c * 2 for c in value[1:])
        if value not in legal:
            seen[value] = seen.get(value, 0) + 1
    for value, count in sorted(seen.items(), key=lambda kv: -kv[1]):
        findings.append(Finding(
            path, "color",
            f"{value} is not a brand token or a tint of one ({count}×). "
            f"Add it to brand.COLORS or use an existing token."))
    return findings


def check_fonts(path: Path, html: str) -> list:
    findings = []
    bad = {}
    for match in FONT_RE.finditer(html):
        stack = match.group(1)
        for family in stack.split(","):
            name = family.strip().strip("'\"")
            if not name or name.lower() in ("inherit", "initial", "unset"):
                continue
            if name not in brand.APPROVED_FONT_FAMILIES:
                bad[name] = bad.get(name, 0) + 1
    for name, count in sorted(bad.items(), key=lambda kv: -kv[1]):
        findings.append(Finding(
            path, "font",
            f"'{name}' is not an approved family ({count}×). "
            f"Use Josefin Sans (headlines) or Cormorant Garamond (body)."))
    return findings


def check_logo(path: Path, html: str) -> list:
    """
    Every asset must carry the mark — either an embedded logo PNG or the CSS
    typographic lockup.
    """
    has_png = "data:image/png;base64," in html
    has_css_lockup = "PARK&nbsp;REGENCY" in html or "Park Regency" in html
    if has_png or has_css_lockup:
        return []
    return [Finding(path, "logo", "no Park Regency mark found in this file")]


# ---------------------------------------------------------------------------
# Ink coverage — measured from rendered pixels, not estimated from CSS
# ---------------------------------------------------------------------------

# Green-channel threshold for "solid dark". Green carries 0.587 of luma, so it
# is a good single-channel proxy and lets us count via bytes.translate.
_DARK_CUTOFF = 128
_DARK_TABLE = bytes(1 if v < _DARK_CUTOFF else 0 for v in range(256))



CSS_PX_PER_INCH = 96
PAGE_SIZE_RE = re.compile(r"@page\s*\{[^}]*size\s*:\s*([\d.]+)in\s+([\d.]+)in", re.I)
CANVAS_RE = re.compile(r"width\s*:\s*(\d{3,5})px\s*;\s*height\s*:\s*(\d{3,5})px", re.I)


def page_dimensions(html: str) -> tuple:
    """
    Work out the CSS pixel size of one page so the whole sheet is captured.

    Print pieces declare `@page { size: 8.5in 11in }`; the older generators use a
    fixed pixel canvas instead. Getting this wrong silently clips the capture and
    under-reports coverage, so both forms are detected.
    """
    match = PAGE_SIZE_RE.search(html)
    if match:
        return (round(float(match.group(1)) * CSS_PX_PER_INCH),
                round(float(match.group(2)) * CSS_PX_PER_INCH))
    match = CANVAS_RE.search(html)
    if match:
        return int(match.group(1)), int(match.group(2))
    return 816, 1056                      # Letter at 96 CSS px/in


def measure_document(path: Path, target_px: int = 640) -> dict:
    """
    Measure every page of a document, not just the first.

    A 12-page guide whose cover is nearly blank would otherwise report ~1%
    while its interior pages blew the budget.
    """
    path = Path(path)
    html = path.read_text(encoding="utf-8", errors="replace")
    pages = max(1, len(re.findall(r'<div class="pr-page"', html, re.I)))

    results = [measure_ink(path, target_px=target_px, page=(n + 1 if pages > 1 else None))
               for n in range(pages)]
    coverages = [r["coverage"] for r in results]
    worst = max(range(len(coverages)), key=lambda i: coverages[i])
    return {
        "pages": pages,
        "mean": sum(coverages) / len(coverages),
        "max": coverages[worst],
        "worst_page": worst + 1,
        "per_page": coverages,
    }


def measure_ink(path: Path, css_width: int = None, css_height: int = None,
                target_px: int = 640, page: int = None) -> dict:
    """
    Render the page and average the ink weight of every pixel.

    Coverage is `1 - luma` averaged over the sheet, which tracks toner use
    directly: a white page is 0.00, a page of solid forest green is 0.76, solid
    black is 1.00. A 15% budget is roughly a fifth of the sheet in solid green.

    The full page is captured, then scaled down — averaging is scale-invariant,
    and a 300dpi sheet is 8 million pixels to walk in Python for no extra
    accuracy. Channel sums run at C speed via sum() over bytearray slices.
    """
    import browser

    path = Path(path)
    html = path.read_text(encoding="utf-8", errors="replace")
    if css_width is None or css_height is None:
        detected = page_dimensions(html)
        css_width = css_width or detected[0]
        css_height = css_height or detected[1]

    # Capture the whole page, downscaled to roughly target_px wide.
    scale = max(0.1, min(1.0, target_px / css_width))

    # Measured against the printed appearance, not the on-screen preview — the
    # dark surround and drop shadow are not ink, and the preview gutter would
    # otherwise clip the bottom of the page.
    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "page.png"
        browser.screenshot_print(path, png, width=css_width, height=css_height,
                                 scale=scale, page=page)
        w, h, rows = brand.decode_png(png.read_bytes())

    count = w * h
    if not count:
        return {"coverage": 0.0, "dark_fraction": 0.0, "pixels": 0}

    luma_total = 0.0
    dark = 0
    for row in rows:
        mv = memoryview(row)
        luma_total += (0.299 * sum(mv[0::4])
                       + 0.587 * sum(mv[1::4])
                       + 0.114 * sum(mv[2::4]))
        dark += bytes(mv[1::4]).translate(_DARK_TABLE).count(1)

    return {
        "coverage": 1.0 - (luma_total / (count * 255.0)),
        "dark_fraction": dark / count,
        "pixels": count,
    }


def looks_like_print(path: Path) -> bool:
    name = path.name.lower()
    return any(hint in name for hint in PRINT_HINTS)


# ---------------------------------------------------------------------------

def lint_file(path: Path, legal: set, *, ink: bool, budget: float) -> list:
    raw = path.read_text(encoding="utf-8", errors="replace")
    html = _strip_noise(raw)
    findings = []
    findings += check_colors(path, html, legal)
    findings += check_fonts(path, html)
    # The logo check needs the raw text — _strip_noise removes the data URIs it
    # is looking for.
    findings += check_logo(path, raw)

    if ink and looks_like_print(path):
        try:
            result = measure_document(path)
        except Exception as exc:                      # Chrome missing, bad PNG, …
            findings.append(Finding(path, "ink", f"could not measure: {exc}", "warn"))
        else:
            where = (f", worst is page {result['worst_page']} at {result['max']:.1%}"
                     if result["pages"] > 1 else "")
            if result["max"] > budget:
                findings.append(Finding(
                    path, "ink",
                    f"{result['max']:.1%} on page {result['worst_page']} exceeds the "
                    f"{budget:.0%} budget (document mean {result['mean']:.1%}). "
                    f"Replace solid fills with printspec.tint_panel()."))
            else:
                findings.append(Finding(
                    path, "ink",
                    f"{result['mean']:.1%} mean across {result['pages']} page(s)"
                    f"{where} — budget {budget:.0%}", "info"))
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description="Park Regency brand linter")
    ap.add_argument("target", nargs="?", default="output",
                    help="file or directory of generated HTML (default: output)")
    ap.add_argument("--ink", action="store_true",
                    help="also measure ink coverage of print pieces (needs Chrome)")
    ap.add_argument("--budget", type=float, default=printspec.INK_BUDGET,
                    help=f"ink coverage ceiling (default {printspec.INK_BUDGET})")
    ap.add_argument("--quiet", action="store_true", help="only show problems")
    args = ap.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(f"Nothing to lint: {target} does not exist")
        return 1

    files = [target] if target.is_file() else sorted(target.rglob("*.html"))
    if not files:
        print(f"No HTML files found under {target}")
        return 1

    brand.load_logos(quiet=True)
    legal = brand.legal_colors()

    errors = warns = 0
    checked = 0
    for path in files:
        findings = lint_file(path, legal, ink=args.ink, budget=args.budget)
        checked += 1
        problems = [f for f in findings if f.severity != "info"]
        infos = [f for f in findings if f.severity == "info"]

        if problems or (infos and not args.quiet):
            rel = path.relative_to(target) if target.is_dir() else path.name
            print(f"\n{rel}")
            for f in problems + ([] if args.quiet else infos):
                print(f)

        errors += sum(1 for f in problems if f.severity == "error")
        warns += sum(1 for f in problems if f.severity == "warn")

    print(f"\n{'─' * 60}")
    print(f"Checked {checked} file(s): {errors} error(s), {warns} warning(s)")
    if errors:
        print("Brand check FAILED.")
        return 1
    print("Brand check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
