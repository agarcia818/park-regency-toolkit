#!/usr/bin/env python3
"""
Park Regency — headless browser helpers

Chrome discovery and the two render operations the toolkit needs: PNG screenshots
for social assets, and real PDFs for print pieces.

Previously every export script hardcoded
`/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` and shelled out to
macOS `sips`, so nothing could run anywhere but one laptop. This finds whatever
Chrome or Chromium is installed, on any platform.
"""

import itertools
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# Checked in order. First hit wins; CHROME_PATH overrides everything.
_CANDIDATES = [
    # macOS
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    # Linux
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/opt/pw-browsers/chromium",
    # Windows
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]

_ON_PATH = ["google-chrome", "google-chrome-stable", "chromium",
            "chromium-browser", "chrome"]


class ChromeNotFound(RuntimeError):
    pass


def find_chrome() -> str:
    """Locate a Chrome/Chromium binary, or raise with instructions."""
    env = os.environ.get("CHROME_PATH")
    if env and Path(env).exists():
        return env

    for name in _ON_PATH:
        found = shutil.which(name)
        if found:
            return found

    for path in _CANDIDATES:
        if Path(path).exists():
            return path

    # Playwright's bundled browsers, if this is a Playwright-enabled environment.
    pw = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if pw:
        for match in sorted(Path(pw).glob("chromium*/**/chrome*")):
            if match.is_file() and os.access(match, os.X_OK):
                return str(match)

    raise ChromeNotFound(
        "Could not find Chrome or Chromium.\n"
        "  macOS:  install Google Chrome, or `brew install --cask chromium`\n"
        "  Linux:  apt install chromium\n"
        "  Or set CHROME_PATH=/path/to/chrome"
    )


def _run(args, timeout=120):
    proc = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip().splitlines()
        tail = "\n    ".join(detail[-6:]) if detail else "(no output)"
        raise RuntimeError(f"Chrome failed (exit {proc.returncode}):\n    {tail}")
    return proc


def _base_flags(user_data_dir):
    return [
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--hide-scrollbars",
        "--force-color-profile=srgb",
        "--allow-file-access-from-files",
        f"--user-data-dir={user_data_dir}",
    ]


def _file_url(path: Path) -> str:
    return Path(path).resolve().as_uri()


def screenshot(html_path, out_png, width: int, height: int,
               scale: float = 2, chrome: str = None, wait_ms: int = 1200):
    """
    Render an HTML file to PNG at width×height, `scale`× device pixel ratio.
    Used for social assets, where raster output is the correct deliverable.
    """
    chrome = chrome or find_chrome()
    out_png = Path(out_png)
    out_png.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        _run([
            chrome, *_base_flags(tmp),
            f"--screenshot={out_png}",
            f"--window-size={width},{height}",
            f"--force-device-scale-factor={scale}",
            f"--virtual-time-budget={wait_ms}",
            _file_url(html_path),
        ])
    return out_png


# Forces the printed appearance: white sheet, no preview gutter or shadow,
# backgrounds preserved. Used for proof screenshots and ink measurement so that
# what is measured (and reviewed) is what the printer will actually put down.
PROOF_CSS = (
    "html,body{background:#FFFFFF!important;padding:0!important;margin:0!important}"
    ".pr-page{margin:0!important;box-shadow:none!important}"
    "*{-webkit-print-color-adjust:exact!important;print-color-adjust:exact!important}"
)

# Strips the preview framing from a screen asset (social post, cover, signature)
# so the export is the artwork alone at its exact pixel dimensions.
ASSET_CSS = (
    "html,body{background:#FFFFFF!important;padding:0!important;margin:0!important;"
    "display:block!important}"
)

# Extra viewport height used when proofing, then cropped away. Without it Chrome
# scales the page down to fit and every measurement comes back wrong.
VIEWPORT_HEADROOM = 240


def screenshot_asset(html_path, out_png, width: int, height: int,
                     scale: float = 2, chrome: str = None, wait_ms: int = 1200):
    """
    Export a fixed-size screen asset (Instagram post, cover, business card) to
    PNG at its exact dimensions, `scale`× for retina/print resolution.

    Keeps the asset's own background — unlike the print proof path, which forces
    white paper.
    """
    return _render_with_css(html_path, out_png, width, height, ASSET_CSS,
                            scale=scale, chrome=chrome, wait_ms=wait_ms)


_render_seq = itertools.count()


def _render_with_css(html_path, out_png, width, height, css, *,
                     scale=1, chrome=None, wait_ms=1200, prefix="asset"):
    html_path = Path(html_path)
    html = html_path.read_text(encoding="utf-8", errors="replace")
    patched = (html.replace("</head>", f"<style>{css}</style></head>", 1)
               if "</head>" in html else html + f"<style>{css}</style>")

    # Unique per call: measuring a 12-page document renders it 12 times, and a
    # lint and a preview can run against the same file at once. A shared name
    # means one run deletes the file another is still reading.
    tag = f"{os.getpid()}-{next(_render_seq)}"
    tmp_html = html_path.with_name(f".{prefix}-{tag}-{html_path.name}")
    try:
        tmp_html.write_text(patched, encoding="utf-8")
        screenshot(tmp_html, out_png, width, height + VIEWPORT_HEADROOM,
                   scale=scale, chrome=chrome, wait_ms=wait_ms)
    finally:
        tmp_html.unlink(missing_ok=True)

    _crop_to_height(out_png, round(height * scale))
    return Path(out_png)


def screenshot_print(html_path, out_png, width: int, height: int,
                     scale: float = 1, chrome: str = None, wait_ms: int = 1200,
                     page: int = None):
    """
    Screenshot a print document exactly as it will print.

    The on-screen preview deliberately shows a dark surround and a drop shadow
    so pages read as sheets of paper. Neither is ink, and both would otherwise be
    captured — and the gutter pushes a full-height page out of the viewport, so a
    plain screenshot silently clips the bottom of every page.

    `page` (1-based) isolates a single page of a multi-page document.
    """
    css = PROOF_CSS
    if page:
        # Hide every page but this one. Written as a :not() so the surviving page
        # keeps whatever `display` its own styles set — forcing `display:block`
        # here would flatten a page that lays its content out as a flex row.
        css += f".pr-page:not(:nth-of-type({int(page)})){{display:none!important}}"

    # Chrome shrink-to-fits when the viewport height exactly equals the content
    # height — an 8.5in page comes back rendered at 7.6in, silently scaled. So
    # _render_with_css adds headroom and crops the surplus back off.
    return _render_with_css(html_path, out_png, width, height, css,
                            scale=scale, chrome=chrome, wait_ms=wait_ms,
                            prefix="proof")


def _crop_to_height(png_path, keep_rows: int):
    """Trim a PNG to its first `keep_rows` scanlines, in place."""
    import brand

    png_path = Path(png_path)
    w, h, rows = brand.decode_png(png_path.read_bytes())
    if h <= keep_rows:
        return
    png_path.write_bytes(brand.encode_png_bytes(w, keep_rows, rows[:keep_rows]))


def print_to_pdf(html_path, out_pdf, chrome: str = None, wait_ms: int = 1500):
    """
    Render an HTML file to PDF using Chrome's print pipeline.

    Combined with the `@page { size: ...in }` rules from printspec.py, this
    produces a true page-sized PDF with selectable text — unlike the old
    approach of screenshotting to PNG and stitching the images together, which
    produced a pile of pixels at whatever size the canvas happened to be.
    """
    chrome = chrome or find_chrome()
    out_pdf = Path(out_pdf)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        _run([
            chrome, *_base_flags(tmp),
            f"--print-to-pdf={out_pdf}",
            "--no-pdf-header-footer",
            f"--virtual-time-budget={wait_ms}",
            _file_url(html_path),
        ])
    return out_pdf


def open_in_browser(path):
    """Open a file in the user's default browser, on any platform."""
    path = Path(path).resolve()
    try:
        if sys.platform == "darwin":
            subprocess.run(["open", str(path)], check=False)
        elif sys.platform.startswith("win"):
            os.startfile(str(path))       # noqa: S606  (Windows-only)
        else:
            subprocess.run(["xdg-open", str(path)], check=False)
    except Exception:
        print(f"  Open manually: {path}")


if __name__ == "__main__":
    try:
        print(f"Chrome: {find_chrome()}")
    except ChromeNotFound as exc:
        print(exc)
        sys.exit(1)
