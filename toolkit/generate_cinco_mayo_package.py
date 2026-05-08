#!/usr/bin/env python3
"""
Park Regency — Taco Tuesday Cinco de Mayo 2025
Full Promotional Package Generator
Saves to ~/Downloads/cinco-mayo-2025/

Outputs:
  ~/Downloads/cinco-mayo-2025/
    ├── 01-instagram-story-1080x1920.html       (Instagram Story, 9:16)
    ├── 02-instagram-post-1080x1080.html        (Instagram Feed, 1:1)
    ├── 03-print-flyer-8.5x11.html              (Letter-size print, 8.5×11")
    └── 04-facebook-cover-1920x1005.html        (Facebook Event Cover)

Usage:
    python3 toolkit/generate_cinco_mayo_package.py
"""

import base64
import zlib
import struct
from pathlib import Path

# ---------------------------------------------------------------------------
# Brand constants
# ---------------------------------------------------------------------------
C = {
    "forest":      "#37432B",
    "forestDark":  "#2a331f",
    "forestLight": "#4a5c3a",
    "sage":        "#8B907C",
    "sageDark":    "#6e7363",
    "sageLight":   "#a5a99a",
    "cream":       "#F1EBDF",
    "creamDark":   "#e4dccb",
    "gold":        "#C4A15A",
    # Cinco de Mayo festive accent — terracotta blends naturally with brand palette
    "terra":       "#C4714A",
    "terraLight":  "#D4895A",
    "terraDark":   "#A05A35",
}
HF = "'Josefin Sans', sans-serif"
BF = "'Cormorant Garamond', Georgia, serif"

GOOGLE_FONTS = (
    "https://fonts.googleapis.com/css2?"
    "family=Josefin+Sans:wght@200;300;400;600&"
    "family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&"
    "display=swap"
)

BRAND_DIR   = Path(__file__).resolve().parent / "brand"
OUTPUT_DIR  = Path.home() / "Downloads" / "cinco-mayo-2025"
LOGOS: dict = {}

# ---------------------------------------------------------------------------
# Event data — Taco Tuesday Cinco de Mayo 2025
# ---------------------------------------------------------------------------
EVT = {
    "eyebrow":        "Park Regency Presents",
    "taco_tuesday":   "Taco Tuesday",
    "title1":         "Cinco",
    "title2":         "de Mayo",
    "tagline":        "The Real Estate Industry\u2019s Biggest Night Out",
    "tagline_short":  "The Industry\u2019s Biggest Night Out",
    "date_long":      "Tuesday, May 5th, 2026",
    "date_short":     "May 5",
    "year":           "2026",
    "day":            "Tuesday",
    "time":           "Starting at 4:00 PM",
    "time_short":     "4:00 PM",
    "location":       "9275 Corbin Ave, Northridge, CA 91324",
    "location_line1": "9275 Corbin Ave",
    "location_line2": "Northridge, CA 91324",
    "location_city":  "Northridge, CA",
    "host1":          "Park Regency Real Estate",
    "host2":          "The Miracle Lender",
    "hosts":          "Park Regency Real Estate  \u00d7  The Miracle Lender",
    "rsvp":           "RSVP",
    "statement":      (
        "Join real estate\u2019s finest for the ultimate Taco Tuesday \u2014 "
        "craft tacos, a live salsa band, an open bar, and the industry connections "
        "that build careers."
    ),
    "website":        "parkregency.com",
}

FEATURES = [
    ("Craft Taco Bar",                        "Nana\u2019s Kitchen"),
    ("Live 10-Piece Salsa Band",              "La Verdad Orchestra"),
    ("Open Bar  \u00b7  DJ  \u00b7  Dance Floor", ""),
    ("Sweet Churro Bar",                      "JR\u2019s Churros"),
    ("Industry Power Players",                "Real Estate\u2019s Top Producers"),
]

# ---------------------------------------------------------------------------
# PNG processor — converts colored PNG to white-on-transparent (dark bg use)
# ---------------------------------------------------------------------------
def _make_white_on_transparent(b64_uri: str, threshold: int = 200) -> str:
    raw  = base64.b64decode(b64_uri.split(",", 1)[-1] if "," in b64_uri else b64_uri)
    pos  = 8
    w = h = 0
    idat: list = []
    while pos < len(raw):
        length     = struct.unpack(">I", raw[pos:pos + 4])[0]
        chunk_type = raw[pos + 4:pos + 8]
        chunk_data = raw[pos + 8:pos + 8 + length]
        if chunk_type == b"IHDR":
            w, h = struct.unpack(">II", chunk_data[:8])
        elif chunk_type == b"IDAT":
            idat.append(chunk_data)
        elif chunk_type == b"IEND":
            break
        pos += 12 + length
    bpp    = 4
    stride = w * bpp
    pixels = zlib.decompress(b"".join(idat))

    def _paeth(a, b, c):
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        return a if pa <= pb and pa <= pc else (b if pb <= pc else c)

    out_rows = bytearray()
    prev     = bytearray(stride)
    for y in range(h):
        base  = y * (stride + 1)
        ftype = pixels[base]
        row   = bytearray(pixels[base + 1: base + 1 + stride])
        if ftype == 0:
            recon = bytearray(row)
        elif ftype == 1:
            recon = bytearray(stride); recon[:bpp] = row[:bpp]
            for i in range(bpp, stride):
                recon[i] = (row[i] + recon[i - bpp]) & 0xFF
        elif ftype == 2:
            recon = bytearray((a + b) & 0xFF for a, b in zip(row, prev))
        elif ftype == 3:
            recon = bytearray(stride)
            for i in range(stride):
                a = recon[i - bpp] if i >= bpp else 0
                recon[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            recon = bytearray(stride)
            for i in range(stride):
                a = recon[i - bpp] if i >= bpp else 0
                c = prev[i - bpp]  if i >= bpp else 0
                recon[i] = (row[i] + _paeth(a, prev[i], c)) & 0xFF
        else:
            recon = bytearray(row)
        out_row = bytearray(stride)
        for x in range(w):
            o = x * 4
            r, g, b2 = recon[o], recon[o + 1], recon[o + 2]
            if not (r >= threshold and g >= threshold and b2 >= threshold):
                out_row[o] = out_row[o+1] = out_row[o+2] = out_row[o+3] = 255
        out_rows += b"\x00" + out_row
        prev = recon

    def _chunk(ct, cd):
        crc = zlib.crc32(ct + cd) & 0xFFFFFFFF
        return struct.pack(">I", len(cd)) + ct + cd + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(out_rows), 6)
    png  = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")
    return "data:image/png;base64," + base64.b64encode(png).decode()


def _remove_white_bg(b64_uri: str, threshold: int = 228) -> str:
    """Remove near-white background pixels, keeping original logo colors on transparent.
    Use this for green logos that need to display on light (cream) backgrounds."""
    raw  = base64.b64decode(b64_uri.split(",", 1)[-1] if "," in b64_uri else b64_uri)
    pos  = 8
    w = h = 0
    idat: list = []
    while pos < len(raw):
        length     = struct.unpack(">I", raw[pos:pos + 4])[0]
        chunk_type = raw[pos + 4:pos + 8]
        chunk_data = raw[pos + 8:pos + 8 + length]
        if chunk_type == b"IHDR":
            w, h = struct.unpack(">II", chunk_data[:8])
        elif chunk_type == b"IDAT":
            idat.append(chunk_data)
        elif chunk_type == b"IEND":
            break
        pos += 12 + length
    bpp    = 4
    stride = w * bpp
    pixels = zlib.decompress(b"".join(idat))

    def _paeth(a, b, c):
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        return a if pa <= pb and pa <= pc else (b if pb <= pc else c)

    out_rows = bytearray()
    prev     = bytearray(stride)
    for y in range(h):
        base  = y * (stride + 1)
        ftype = pixels[base]
        row   = bytearray(pixels[base + 1: base + 1 + stride])
        if ftype == 0:
            recon = bytearray(row)
        elif ftype == 1:
            recon = bytearray(stride); recon[:bpp] = row[:bpp]
            for i in range(bpp, stride):
                recon[i] = (row[i] + recon[i - bpp]) & 0xFF
        elif ftype == 2:
            recon = bytearray((a + b) & 0xFF for a, b in zip(row, prev))
        elif ftype == 3:
            recon = bytearray(stride)
            for i in range(stride):
                a = recon[i - bpp] if i >= bpp else 0
                recon[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            recon = bytearray(stride)
            for i in range(stride):
                a = recon[i - bpp] if i >= bpp else 0
                c = prev[i - bpp]  if i >= bpp else 0
                recon[i] = (row[i] + _paeth(a, prev[i], c)) & 0xFF
        else:
            recon = bytearray(row)
        out_row = bytearray(stride)
        for x in range(w):
            o = x * 4
            r, g, b2 = recon[o], recon[o + 1], recon[o + 2]
            if r >= threshold and g >= threshold and b2 >= threshold:
                # near-white → fully transparent
                out_row[o] = out_row[o+1] = out_row[o+2] = out_row[o+3] = 0
            else:
                # keep original color at full opacity
                out_row[o] = r; out_row[o+1] = g; out_row[o+2] = b2; out_row[o+3] = 255
        out_rows += b"\x00" + out_row
        prev = recon

    def _chunk(ct, cd):
        crc = zlib.crc32(ct + cd) & 0xFFFFFFFF
        return struct.pack(">I", len(cd)) + ct + cd + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(out_rows), 6)
    png  = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")
    return "data:image/png;base64," + base64.b64encode(png).decode()


def _crop_transparent_padding(b64_uri: str, pad: int = 12) -> str:
    """Crop a PNG to its non-transparent content bounding box (+ small padding).
    Handles logos that ship with lots of blank transparent margins."""
    raw  = base64.b64decode(b64_uri.split(",", 1)[-1] if "," in b64_uri else b64_uri)
    pos  = 8
    w = h = 0
    idat: list = []
    while pos < len(raw):
        length     = struct.unpack(">I", raw[pos:pos + 4])[0]
        chunk_type = raw[pos + 4:pos + 8]
        chunk_data = raw[pos + 8:pos + 8 + length]
        if chunk_type == b"IHDR":
            w, h = struct.unpack(">II", chunk_data[:8])
        elif chunk_type == b"IDAT":
            idat.append(chunk_data)
        elif chunk_type == b"IEND":
            break
        pos += 12 + length

    bpp    = 4
    stride = w * bpp
    pixels = zlib.decompress(b"".join(idat))

    def _paeth(a, b, c):
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        return a if pa <= pb and pa <= pc else (b if pb <= pc else c)

    rows = []
    prev = bytearray(stride)
    for y in range(h):
        base  = y * (stride + 1)
        ftype = pixels[base]
        row   = bytearray(pixels[base + 1: base + 1 + stride])
        if ftype == 0:
            recon = bytearray(row)
        elif ftype == 1:
            recon = bytearray(stride); recon[:bpp] = row[:bpp]
            for i in range(bpp, stride):
                recon[i] = (row[i] + recon[i - bpp]) & 0xFF
        elif ftype == 2:
            recon = bytearray((a + b) & 0xFF for a, b in zip(row, prev))
        elif ftype == 3:
            recon = bytearray(stride)
            for i in range(stride):
                a = recon[i - bpp] if i >= bpp else 0
                recon[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            recon = bytearray(stride)
            for i in range(stride):
                a = recon[i - bpp] if i >= bpp else 0
                c = prev[i - bpp]  if i >= bpp else 0
                recon[i] = (row[i] + _paeth(a, prev[i], c)) & 0xFF
        else:
            recon = bytearray(row)
        rows.append(recon)
        prev = recon

    # Find tight bounding box
    min_y = min_x = None
    max_y = max_x = 0
    for y, row in enumerate(rows):
        for x in range(w):
            if row[x * bpp + 3] > 10:
                if min_y is None: min_y = y
                max_y = y
                if min_x is None or x < min_x: min_x = x
                if x > max_x: max_x = x

    if min_y is None:
        return b64_uri  # Nothing to crop

    # Apply padding, clamp to image bounds
    x0 = max(0, min_x - pad)
    y0 = max(0, min_y - pad)
    x1 = min(w, max_x + pad + 1)
    y1 = min(h, max_y + pad + 1)
    nw, nh = x1 - x0, y1 - y0

    def _chunk(ct, cd):
        crc = zlib.crc32(ct + cd) & 0xFFFFFFFF
        return struct.pack(">I", len(cd)) + ct + cd + struct.pack(">I", crc)

    out_rows = bytearray()
    for y in range(y0, y1):
        row = rows[y]
        out_rows += b"\x00" + bytes(row[x0 * bpp: x1 * bpp])

    ihdr = struct.pack(">IIBBBBB", nw, nh, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(out_rows), 6)
    png  = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")
    return "data:image/png;base64," + base64.b64encode(png).decode()


def _load_logos():
    global LOGOS
    mapping = {
        "mono_black":       "PR-monogram-black.png",
        "mono_green":       "PR-monogram-green.png",
        "stacked_green":    "PR-logo-stacked-green.png",
        "horizontal_green": "PR-logo-horizontal-green.png",
    }
    for key, fname in mapping.items():
        p = BRAND_DIR / fname
        if p.exists():
            LOGOS[key] = "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()
    if LOGOS.get("mono_black"):
        LOGOS["mono_white"] = _make_white_on_transparent(LOGOS["mono_black"])
    if LOGOS.get("stacked_green"):
        LOGOS["stacked_white"] = _make_white_on_transparent(LOGOS["stacked_green"])
        LOGOS["stacked_transparent"] = _remove_white_bg(LOGOS["stacked_green"])
    if LOGOS.get("horizontal_green"):
        LOGOS["horizontal_white"] = _make_white_on_transparent(LOGOS["horizontal_green"])
        LOGOS["horizontal_transparent"] = _remove_white_bg(LOGOS["horizontal_green"])
    if LOGOS.get("mono_green"):
        LOGOS["mono_transparent"] = _remove_white_bg(LOGOS["mono_green"])

    # ── Miracle Lender logo (white-on-transparent, cropped tight) ──────────
    ml_path = BRAND_DIR / "miracle-lender-logo.png"
    if ml_path.exists():
        raw_b64 = "data:image/png;base64," + base64.b64encode(ml_path.read_bytes()).decode()
        LOGOS["ml_logo"] = _crop_transparent_padding(raw_b64, pad=12)


# ---------------------------------------------------------------------------
# HTML wrapper
# ---------------------------------------------------------------------------
def _html_wrapper(title: str, w: int, h: int, body: str, extra_css: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{GOOGLE_FONTS}" rel="stylesheet">
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html {{ background: #1c1c1c; min-height: 100%; }}
    body {{
      display: flex; align-items: center; justify-content: center;
      min-height: 100vh; padding: 32px;
    }}
    @media print {{
      html, body {{ background: white; padding: 0; margin: 0; }}
      body {{ display: block; }}
    }}
    {extra_css}
  </style>
</head>
<body>
{body}
</body>
</html>"""


# ---------------------------------------------------------------------------
# Shared design components
# ---------------------------------------------------------------------------
def _bunting(width: int, n_triangles: int = 12, opacity: float = 0.70) -> str:
    """Papel picado bunting — festive palette with terracotta Cinco de Mayo accents."""
    base_palette = [
        C["cream"],      C["terra"],      C["sage"],      C["creamDark"],
        C["terraLight"], C["cream"],      C["sageLight"], C["terra"],
        C["cream"],      C["sage"],       C["terra"],     C["creamDark"],
        C["terraLight"], C["cream"],      C["sageLight"], C["terra"],
        C["cream"],      C["terra"],      C["sage"],      C["creamDark"],
        C["terraLight"], C["cream"],      C["sageLight"], C["terra"],
        C["cream"],      C["terra"],      C["sage"],      C["creamDark"],
        C["terraLight"], C["cream"],      C["sageLight"], C["terra"],
        C["cream"],      C["terra"],      C["sage"],      C["creamDark"],
    ]
    palette = (base_palette * 4)[:n_triangles]
    tw = width // n_triangles
    th = int(tw * 1.25)
    hw = tw // 2
    tris = "".join(
        f'<div style="position:absolute;left:{i * tw}px;top:0;width:0;height:0;'
        f'border-left:{hw}px solid transparent;'
        f'border-right:{hw}px solid transparent;'
        f'border-top:{th}px solid {col};opacity:{opacity};"></div>'
        for i, col in enumerate(palette)
    )
    string = (
        f'<div style="position:absolute;top:1px;left:0;right:0;height:1px;'
        f'background:{C["sageLight"]};opacity:0.55;z-index:2;"></div>'
    )
    return (
        f'<div style="position:relative;width:{width}px;height:{th + 2}px;'
        f'overflow:hidden;flex-shrink:0;">'
        f'{string}{tris}</div>'
    )


def _taco_tuesday_tag(font_size: int = 16) -> str:
    """Terracotta 'TACO TUESDAY' accent label with flanking hairlines."""
    return (
        f'<div style="display:flex;align-items:center;justify-content:center;gap:16px;">'
        f'<div style="width:36px;height:1px;background:{C["terra"]};opacity:0.70;"></div>'
        f'<div style="font-family:{HF};font-size:{font_size}px;font-weight:400;'
        f'letter-spacing:0.42em;text-transform:uppercase;color:{C["terra"]};">'
        f'Taco Tuesday</div>'
        f'<div style="width:36px;height:1px;background:{C["terra"]};opacity:0.70;"></div>'
        f'</div>'
    )


def _pull_quote_dk(text: str, size: int = 28) -> str:
    """Italic serif pull-quote — dark background."""
    return (
        f'<div style="font-family:{BF};font-size:{size}px;font-style:italic;'
        f'font-weight:400;color:{C["sageLight"]};line-height:1.45;">'
        f'\u201c{text}\u201d</div>'
    )


def _pull_quote_lc(text: str, size: int = 22) -> str:
    """Italic serif pull-quote — light (cream) background."""
    return (
        f'<div style="font-family:{BF};font-size:{size}px;font-style:italic;'
        f'font-weight:400;color:{C["forest"]};line-height:1.45;opacity:0.80;">'
        f'\u201c{text}\u201d</div>'
    )


def _vignette() -> str:
    return (
        '<div style="position:absolute;inset:0;pointer-events:none;z-index:0;'
        'background:radial-gradient(ellipse at 50% 38%,'
        'transparent 20%, rgba(0,0,0,0.32) 100%);"></div>'
    )


def _rule_centered(opacity: float = 0.35, width_px: int = 72) -> str:
    return (
        f'<div style="width:{width_px}px;height:1px;background:{C["sage"]};'
        f'opacity:{opacity};margin:0 auto;"></div>'
    )


def _rule_full(opacity: float = 0.20, color: str = None) -> str:
    col = color or C["sage"]
    return f'<div style="width:100%;height:1px;background:{col};opacity:{opacity};"></div>'


def _gold_rule_centered(width_px: int = 48, opacity: float = 0.65) -> str:
    return (
        f'<div style="width:{width_px}px;height:1px;background:{C["gold"]};'
        f'opacity:{opacity};margin:0 auto;"></div>'
    )


# ── Dark-background components (cream text on forest green) ─────────────────

def _feature_dk(title: str, detail: str = "", size: int = 18, gap: int = 24) -> str:
    """Feature bullet — for dark (forest green) backgrounds."""
    detail_html = (
        f'<div style="font-family:{BF};font-size:{max(size-2,12)}px;font-style:italic;'
        f'color:{C["sageLight"]};margin-top:3px;">{detail}</div>'
    ) if detail else ""
    diamond_mt = max(size // 2 - 2, 4)
    return (
        f'<div style="display:flex;align-items:flex-start;gap:16px;margin-bottom:{gap}px;">'
        f'<div style="width:8px;height:8px;border:1px solid {C["gold"]};'
        f'transform:rotate(45deg);flex-shrink:0;margin-top:{diamond_mt}px;"></div>'
        f'<div>'
        f'<div style="font-family:{HF};font-size:{size}px;font-weight:300;'
        f'letter-spacing:0.14em;text-transform:uppercase;color:{C["cream"]};">{title}</div>'
        f'{detail_html}'
        f'</div></div>'
    )


def _detail_row_dk(label: str, value: str, val_size: int = 20) -> str:
    """Event detail row — for dark backgrounds."""
    return (
        f'<div style="display:flex;align-items:baseline;gap:18px;margin-bottom:14px;">'
        f'<div style="font-family:{HF};font-size:10px;font-weight:300;'
        f'letter-spacing:0.26em;text-transform:uppercase;color:{C["sage"]};'
        f'min-width:64px;flex-shrink:0;">{label}</div>'
        f'<div style="font-family:{BF};font-size:{val_size}px;'
        f'color:{C["cream"]};letter-spacing:0.02em;">{value}</div>'
        f'</div>'
    )


def _partner_badge_dk(name: str, subtitle: str = "", scale: float = 1.0) -> str:
    """Typographic partner badge — dark background."""
    name_size = max(int(10 * scale), 7)
    sub_size  = max(int(11 * scale), 8)
    pad_v     = max(int(10 * scale), 6)
    pad_h     = max(int(16 * scale), 8)
    sub_html  = (
        f'<div style="font-family:{BF};font-size:{sub_size}px;font-style:italic;'
        f'color:{C["sageDark"]};margin-top:3px;">{subtitle}</div>'
    ) if subtitle else ""
    return (
        f'<div style="padding:{pad_v}px {pad_h}px;border:1px solid {C["sageDark"]};'
        f'border-radius:3px;text-align:center;">'
        f'<div style="font-family:{HF};font-size:{name_size}px;font-weight:300;'
        f'letter-spacing:0.18em;text-transform:uppercase;color:{C["cream"]};">{name}</div>'
        f'{sub_html}</div>'
    )


def _pr_logo_badge(scale: float = 1.0) -> str:
    """Park Regency logo badge for partners row (dark bg)."""
    img_h    = max(int(28 * scale), 18)
    pad_v    = max(int(10 * scale), 6)
    pad_h    = max(int(16 * scale), 8)
    name_sz  = max(int(9 * scale), 7)
    if LOGOS.get("mono_white"):
        return (
            f'<div style="padding:{pad_v}px {pad_h}px;border:1px solid {C["sageDark"]};'
            f'border-radius:3px;text-align:center;">'
            f'<img src="{LOGOS["mono_white"]}" '
            f'style="height:{img_h}px;width:{img_h}px;display:block;margin:0 auto 4px;" />'
            f'<div style="font-family:{HF};font-size:{name_sz}px;font-weight:300;'
            f'letter-spacing:0.22em;text-transform:uppercase;color:{C["cream"]};">'
            f'PARK REGENCY</div></div>'
        )
    return _partner_badge_dk("PARK REGENCY", "Realty", scale)


# ── Light-background components (forest green text on cream) ────────────────

def _feature_lc(title: str, detail: str = "", size: int = 15, gap: int = 18) -> str:
    """Feature bullet — for light (cream) backgrounds."""
    detail_html = (
        f'<div style="font-family:{BF};font-size:{max(size-1,11)}px;font-style:italic;'
        f'color:{C["sageDark"]};margin-top:2px;">{detail}</div>'
    ) if detail else ""
    diamond_mt = max(size // 2 - 2, 3)
    return (
        f'<div style="display:flex;align-items:flex-start;gap:12px;margin-bottom:{gap}px;">'
        f'<div style="width:7px;height:7px;border:1px solid {C["gold"]};'
        f'transform:rotate(45deg);flex-shrink:0;margin-top:{diamond_mt}px;"></div>'
        f'<div>'
        f'<div style="font-family:{HF};font-size:{size}px;font-weight:300;'
        f'letter-spacing:0.14em;text-transform:uppercase;color:{C["forest"]};">{title}</div>'
        f'{detail_html}'
        f'</div></div>'
    )


def _detail_row_lc(label: str, value: str, val_size: int = 17) -> str:
    """Event detail row — for light backgrounds."""
    return (
        f'<div style="display:flex;align-items:baseline;gap:16px;margin-bottom:12px;">'
        f'<div style="font-family:{HF};font-size:9px;font-weight:300;'
        f'letter-spacing:0.26em;text-transform:uppercase;color:{C["sage"]};'
        f'min-width:58px;flex-shrink:0;">{label}</div>'
        f'<div style="font-family:{BF};font-size:{val_size}px;'
        f'color:{C["forest"]};letter-spacing:0.02em;">{value}</div>'
        f'</div>'
    )


def _partner_badge_lc(name: str, subtitle: str = "") -> str:
    """Typographic partner badge — light background."""
    sub_html = (
        f'<div style="font-family:{BF};font-size:10px;font-style:italic;'
        f'color:{C["sageDark"]};margin-top:2px;">{subtitle}</div>'
    ) if subtitle else ""
    return (
        f'<div style="padding:8px 14px;border:1px solid {C["sageLight"]};'
        f'border-radius:3px;text-align:center;">'
        f'<div style="font-family:{HF};font-size:9px;font-weight:300;'
        f'letter-spacing:0.16em;text-transform:uppercase;color:{C["forest"]};">{name}</div>'
        f'{sub_html}</div>'
    )


# ---------------------------------------------------------------------------
# Format 1 — Instagram Story (1080 × 1920)
# ---------------------------------------------------------------------------
def build_story(H_override: int = None) -> str:
    W, H = 1080, (H_override or 1920)
    bunting = _bunting(W, n_triangles=12)

    # 5 features — slightly tighter gap to accommodate the extra item
    features_html = "".join(_feature_dk(t, d, size=28, gap=22) for t, d in FEATURES)

    # PR logo for host section
    pr_img = (
        f'<img src="{LOGOS["mono_white"]}" style="height:62px;width:62px;'
        f'display:block;margin:0 auto 14px;" />'
    ) if LOGOS.get("mono_white") else ""

    # Miracle Lender logo (white, cropped tight) — for story host section
    ml_img_story = (
        f'<img src="{LOGOS["ml_logo"]}" style="height:38px;display:block;'
        f'margin:0 auto;" />'
    ) if LOGOS.get("ml_logo") else (
        f'<span style="font-size:28px;font-weight:300;letter-spacing:0.20em;'
        f'text-transform:uppercase;color:{C["cream"]};">{EVT["host2"]}</span>'
    )

    # Host + vendor section — clean, prominent hierarchy
    host_vendor_html = f"""
<div style="text-align:center;">
  {pr_img}
  <div style="font-size:18px;font-weight:300;letter-spacing:0.44em;
              text-transform:uppercase;color:{C["sage"]};margin-bottom:12px;">
    Hosted By
  </div>
  <div style="margin-bottom:22px;">
    <div style="font-size:28px;font-weight:300;letter-spacing:0.20em;
                text-transform:uppercase;color:{C["cream"]};line-height:1.85;">
      {EVT["host1"]}
    </div>
    <div style="display:flex;align-items:center;justify-content:center;
                gap:12px;margin-top:8px;">
      <span style="font-family:{HF};font-size:24px;color:{C["cream"]};
                   opacity:0.70;">&times;</span>
      {ml_img_story}
    </div>
  </div>
  {_rule_centered(0.25, 56)}
  <div style="margin-top:18px;"></div>
  <div style="font-size:16px;font-weight:300;letter-spacing:0.40em;
              text-transform:uppercase;color:{C["sageDark"]};margin-bottom:10px;">
    Featuring
  </div>
  <div style="font-family:{BF};font-size:30px;font-style:italic;
              color:{C["sageLight"]};line-height:2.0;">
    Nana&rsquo;s Kitchen &nbsp;&middot;&nbsp; JR&rsquo;s Churros<br>
    La Verdad Orchestra
  </div>
</div>"""

    body = f"""
<div style="width:{W}px;height:{H}px;background:{C["forest"]};
            color:{C["cream"]};font-family:{HF};
            display:flex;flex-direction:column;
            position:relative;overflow:hidden;">

  {_vignette()}

  <!-- ── Bunting ── -->
  <div style="position:relative;z-index:1;flex-shrink:0;">
    {bunting}
  </div>

  <!-- ── Main content: 4 sections, space-between ── -->
  <div style="position:relative;z-index:1;flex:1;
              display:flex;flex-direction:column;
              align-items:center;text-align:center;
              padding:50px 88px 80px;
              justify-content:space-between;">

    <!-- ① HERO / TITLE BLOCK -->
    <div style="width:100%;">
      <div style="font-size:26px;font-weight:300;letter-spacing:0.50em;
                  text-transform:uppercase;color:{C["sage"]};margin-bottom:20px;">
        {EVT["eyebrow"]}
      </div>
      {_taco_tuesday_tag(22)}
      <div style="margin-bottom:22px;"></div>
      <div style="font-family:{BF};font-size:130px;font-style:italic;
                  font-weight:500;color:{C["cream"]};line-height:0.88;
                  letter-spacing:-0.01em;margin-bottom:26px;">
        Cinco<br>de Mayo
      </div>
      <!-- RSVP badge in gold -->
      <div style="display:inline-block;border:1px solid {C["gold"]};
                  padding:14px 44px;margin-top:6px;">
        <div style="font-size:24px;font-weight:400;letter-spacing:0.38em;
                    text-transform:uppercase;color:{C["gold"]};">
          {EVT["rsvp"]}
        </div>
      </div>
    </div>

    <!-- ② DATE + TAGLINE CALLOUT -->
    <div style="width:100%;">
      {_rule_centered(0.28, 80)}
      <div style="margin:22px 0;">
        <div style="font-family:{BF};font-size:130px;font-weight:400;
                    color:{C["cream"]};line-height:0.84;letter-spacing:-0.01em;
                    margin-bottom:14px;">
          May 5
        </div>
        <!-- "Tuesday" in terracotta — the defining punch of the event name -->
        <div style="margin-bottom:16px;">
          <span style="font-family:{HF};font-size:28px;font-weight:400;
                       letter-spacing:0.18em;text-transform:uppercase;
                       color:{C["terra"]};">{EVT["day"]}</span>
          <span style="font-family:{BF};font-size:32px;font-style:italic;
                       color:{C["sageLight"]};"> &nbsp;&middot;&nbsp; {EVT["time_short"]} &nbsp;&middot;&nbsp; {EVT["location_city"]}</span>
        </div>
        <div style="margin-top:16px;">
          {_pull_quote_dk(EVT["tagline"], 32)}
        </div>
      </div>
      {_rule_centered(0.28, 80)}
    </div>

    <!-- ③ WHAT TO EXPECT — 5 feature bullets -->
    <div style="width:100%;">
      <div style="max-width:640px;margin:0 auto;text-align:left;">
        {features_html}
      </div>
    </div>

    <!-- ④ HOST + VENDOR SECTION -->
    <div style="width:100%;">
      {_rule_centered(0.22, 72)}
      <div style="margin-top:22px;"></div>
      {host_vendor_html}
    </div>

  </div>

  <!-- ── Bottom bar ── -->
  <div style="position:absolute;bottom:0;left:0;width:{W}px;height:56px;
              background:{C["forestDark"]};display:flex;align-items:center;
              justify-content:center;z-index:2;flex-shrink:0;">
    <div style="font-size:14px;font-weight:300;letter-spacing:0.30em;
                text-transform:uppercase;color:{C["sage"]};">
      {EVT["website"]}
    </div>
  </div>

</div>"""

    return _html_wrapper(
        "Park Regency — Taco Tuesday Cinco de Mayo · Instagram Story", W, H, body
    )


# ---------------------------------------------------------------------------
# Format 2 — Instagram Feed Post (1080 × 1080)
# ---------------------------------------------------------------------------
def build_feed_post() -> str:
    W, H = 1080, 1080
    bunting = _bunting(W, n_triangles=12)

    # PR logo for host section — larger for legibility
    pr_img = (
        f'<img src="{LOGOS["mono_white"]}" style="height:54px;width:54px;'
        f'display:block;margin:0 auto 12px;" />'
    ) if LOGOS.get("mono_white") else ""

    # Miracle Lender logo for feed post host section
    ml_img_feed = (
        f'<img src="{LOGOS["ml_logo"]}" style="height:32px;display:block;'
        f'margin:0 auto;" />'
    ) if LOGOS.get("ml_logo") else (
        f'<span style="font-size:24px;font-weight:300;letter-spacing:0.18em;'
        f'text-transform:uppercase;color:{C["cream"]};">{EVT["host2"]}</span>'
    )

    # Host + vendor section — all text bumped up for phone legibility
    host_vendor_html = f"""
<div style="text-align:center;width:100%;">
  {pr_img}
  <div style="font-size:15px;font-weight:300;letter-spacing:0.42em;
              text-transform:uppercase;color:{C["sage"]};margin-bottom:10px;">
    Hosted By
  </div>
  <div style="margin-bottom:16px;">
    <div style="font-size:24px;font-weight:300;letter-spacing:0.18em;
                text-transform:uppercase;color:{C["cream"]};line-height:1.75;">
      {EVT["host1"]}
    </div>
    <div style="display:flex;align-items:center;justify-content:center;
                gap:10px;margin-top:8px;">
      <span style="font-family:{HF};font-size:20px;color:{C["cream"]};
                   opacity:0.70;">&times;</span>
      {ml_img_feed}
    </div>
  </div>
  {_rule_centered(0.22, 56)}
  <div style="margin-top:14px;font-size:14px;font-weight:300;letter-spacing:0.38em;
              text-transform:uppercase;color:{C["sageDark"]};margin-bottom:10px;">
    Featuring
  </div>
  <div style="font-family:{BF};font-size:28px;font-style:italic;
              color:{C["sageLight"]};line-height:1.70;">
    Nana&rsquo;s Kitchen &nbsp;&middot;&nbsp; JR&rsquo;s Churros &nbsp;&middot;&nbsp; La Verdad
  </div>
</div>"""

    body = f"""
<div style="width:{W}px;height:{H}px;background:{C["forest"]};
            color:{C["cream"]};font-family:{HF};
            display:flex;flex-direction:column;
            position:relative;overflow:hidden;">

  {_vignette()}

  <!-- ── Bunting ── -->
  <div style="position:relative;z-index:1;flex-shrink:0;">
    {bunting}
  </div>

  <!-- ── Content: vertically centered ── -->
  <div style="position:relative;z-index:1;flex:1;
              display:flex;flex-direction:column;
              align-items:center;text-align:center;
              padding:24px 80px 48px;
              justify-content:center;gap:16px;">

    <!-- Eyebrow -->
    <div style="font-size:16px;font-weight:300;letter-spacing:0.50em;
                text-transform:uppercase;color:{C["sage"]};">
      {EVT["eyebrow"]}
    </div>

    <!-- TACO TUESDAY tag — terracotta -->
    {_taco_tuesday_tag(20)}

    <!-- Main title -->
    <div style="width:100%;">
      <div style="font-family:{BF};font-size:106px;font-style:italic;
                  font-weight:500;color:{C["cream"]};line-height:0.86;
                  letter-spacing:-0.01em;margin-bottom:14px;">
        Cinco<br>de Mayo
      </div>
      {_gold_rule_centered(56, 0.65)}
    </div>

    <!-- Date + Time — bigger and cleaner -->
    <div style="width:100%;">
      <!-- Day highlighted in terracotta, date in elegant italic -->
      <div style="margin-bottom:10px;">
        <span style="font-family:{HF};font-size:30px;font-weight:400;
                     letter-spacing:0.14em;text-transform:uppercase;
                     color:{C["terra"]};">{EVT["day"]},</span>
        <span style="font-family:{BF};font-size:40px;font-style:italic;
                     color:{C["sageLight"]};"> May 5th</span>
      </div>
      <!-- Time on its own line — prominent -->
      <div style="font-family:{BF};font-size:36px;font-style:italic;
                  color:{C["cream"]};margin-bottom:10px;">
        {EVT["time_short"]}
      </div>
      <!-- Address — no duplicate city -->
      <div style="font-size:20px;font-weight:300;letter-spacing:0.18em;
                  text-transform:uppercase;color:{C["sage"]};">
        9275 Corbin Ave &nbsp;&middot;&nbsp; Northridge, CA
      </div>
    </div>

    <!-- RSVP badge -->
    <div style="display:inline-block;border:1px solid {C["gold"]};
                padding:13px 44px;">
      <div style="font-size:22px;font-weight:400;letter-spacing:0.38em;
                  text-transform:uppercase;color:{C["gold"]};">
        {EVT["rsvp"]}
      </div>
    </div>

    <!-- Separator -->
    {_rule_full(0.16)}

    <!-- HOST + VENDORS -->
    {host_vendor_html}

  </div>

  <!-- ── Bottom bar ── -->
  <div style="position:absolute;bottom:0;left:0;width:{W}px;height:48px;
              background:{C["forestDark"]};display:flex;align-items:center;
              justify-content:center;z-index:2;">
    <div style="font-size:14px;font-weight:300;letter-spacing:0.30em;
                text-transform:uppercase;color:{C["sage"]};">
      {EVT["website"]}
    </div>
  </div>

</div>"""

    return _html_wrapper(
        "Park Regency — Taco Tuesday Cinco de Mayo · Instagram Post", W, H, body
    )


# ---------------------------------------------------------------------------
# Format 3 — Print Flyer, Letter Size (816 × 1056 = 8.5 × 11" @ 96 dpi)
# ---------------------------------------------------------------------------
def build_print_flyer() -> str:
    W, H = 816, 1056

    # Logo — transparent-bg version so it sits cleanly on the cream background
    if LOGOS.get("horizontal_transparent"):
        logo_html = (
            f'<img src="{LOGOS["horizontal_transparent"]}" '
            f'style="height:34px;display:block;" />'
        )
    elif LOGOS.get("stacked_transparent"):
        logo_html = (
            f'<img src="{LOGOS["stacked_transparent"]}" '
            f'style="height:34px;display:block;" />'
        )
    else:
        logo_html = (
            f'<div style="font-family:{HF};font-size:13px;font-weight:300;'
            f'letter-spacing:0.24em;text-transform:uppercase;color:{C["forest"]};">'
            f'PARK REGENCY</div>'
        )

    # Miracle Lender logo for the hosted-by dark block (print flyer)
    ml_img_flyer = (
        f'<img src="{LOGOS["ml_logo"]}" style="height:22px;display:block;" />'
    ) if LOGOS.get("ml_logo") else (
        f'<span style="font-size:16px;font-weight:300;letter-spacing:0.22em;'
        f'text-transform:uppercase;color:{C["cream"]};">{EVT["host2"]}</span>'
    )

    # Monogram for the hosted-by block — forest green bg, use white version
    if LOGOS.get("mono_white"):
        mono_html = (
            f'<img src="{LOGOS["mono_white"]}" '
            f'style="height:48px;width:48px;display:block;margin:0 auto 10px;" />'
        )
    else:
        mono_html = ""

    features_html = "".join(_feature_lc(t, d, size=15, gap=15) for t, d in FEATURES)

    # Vendor badges — hosts are in the dark block above; only show actual vendors here
    partners_html = (
        f'<div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">'
        + _partner_badge_lc("NANA\u2019S KITCHEN", "Catering")
        + _partner_badge_lc("JR\u2019S CHURROS",   "Desserts")
        + _partner_badge_lc("LA VERDAD",            "Live Band")
        + "</div>"
    )

    body = f"""
<div style="width:{W}px;height:{H}px;background:{C["cream"]};
            color:{C["forest"]};font-family:{HF};
            display:flex;flex-direction:column;
            position:relative;overflow:hidden;">

  <!-- Forest green accent bar at top -->
  <div style="width:{W}px;height:6px;background:{C["forest"]};flex-shrink:0;"></div>

  <!-- ── Main content ── -->
  <div style="flex:1;display:flex;flex-direction:column;
              padding:44px 64px 44px;
              justify-content:space-between;">

    <!-- HEADER: Logo left / "You Are Invited" right -->
    <div style="display:flex;justify-content:space-between;align-items:center;">
      {logo_html}
      <div style="font-family:{HF};font-size:9px;font-weight:300;
                  letter-spacing:0.38em;text-transform:uppercase;
                  color:{C["sage"]};text-align:right;line-height:1.8;">
        You Are Invited
      </div>
    </div>

    <!-- TITLE BLOCK — centered -->
    <div style="text-align:center;">
      <div style="font-size:9px;font-weight:300;letter-spacing:0.46em;
                  text-transform:uppercase;color:{C["sage"]};margin-bottom:10px;">
        {EVT["eyebrow"]}
      </div>
      <!-- Terracotta Taco Tuesday tag on cream background -->
      <div style="display:flex;align-items:center;justify-content:center;gap:10px;
                  margin-bottom:10px;">
        <div style="width:20px;height:1px;background:{C["terra"]};opacity:0.60;"></div>
        <div style="font-family:{HF};font-size:9px;font-weight:400;
                    letter-spacing:0.38em;text-transform:uppercase;color:{C["terra"]};">
          Taco Tuesday
        </div>
        <div style="width:20px;height:1px;background:{C["terra"]};opacity:0.60;"></div>
      </div>
      {_rule_centered(0.22, 44)}
      <div style="margin:14px 0;"></div>
      <div style="font-family:{BF};font-size:98px;font-style:italic;
                  font-weight:500;color:{C["forest"]};line-height:0.86;
                  letter-spacing:-0.01em;margin-bottom:32px;">
        Cinco<br>de Mayo
      </div>
      <div style="font-size:11px;font-weight:300;letter-spacing:0.44em;
                  text-transform:uppercase;color:{C["sage"]};margin-bottom:14px;">
        Celebration &nbsp;&middot;&nbsp; {EVT["year"]}
      </div>
      {_rule_centered(0.22, 44)}
    </div>

    <!-- TWO-COLUMN: Details (left) + Highlights (right) -->
    <div style="display:flex;gap:44px;align-items:flex-start;">

      <!-- Left: event details -->
      <div style="flex:1;">
        <div style="font-size:9px;font-weight:300;letter-spacing:0.38em;
                    text-transform:uppercase;color:{C["sage"]};
                    margin-bottom:14px;padding-bottom:10px;
                    border-bottom:1px solid {C["creamDark"]};">
          Event Details
        </div>
        {_detail_row_lc("Date",     EVT["date_long"])}
        {_detail_row_lc("Time",     EVT["time"])}
        {_detail_row_lc("Location", EVT["location_line1"])}
        {_detail_row_lc("",         EVT["location_line2"])}
        <div style="margin-top:18px;">
          <div style="display:inline-block;border:1px solid {C["gold"]};
                      padding:7px 20px;">
            <div style="font-size:9px;font-weight:400;letter-spacing:0.36em;
                        text-transform:uppercase;color:{C["gold"]};">
              {EVT["rsvp"]}
            </div>
          </div>
        </div>
      </div>

      <!-- Vertical divider -->
      <div style="width:1px;background:{C["sage"]};opacity:0.18;
                  margin-top:28px;align-self:stretch;"></div>

      <!-- Right: evening highlights -->
      <div style="flex:1;">
        <div style="font-size:9px;font-weight:300;letter-spacing:0.38em;
                    text-transform:uppercase;color:{C["sage"]};
                    margin-bottom:14px;padding-bottom:10px;
                    border-bottom:1px solid {C["creamDark"]};">
          Evening Highlights
        </div>
        {features_html}
      </div>

    </div>

    <!-- TAGLINE pull quote -->
    <div style="text-align:center;padding:4px 0;">
      {_pull_quote_lc(EVT["tagline"], 20)}
    </div>

    <!-- HOSTED BY block (forest green, centered) -->
    <div style="background:{C["forest"]};padding:20px 32px 18px;
                border-radius:3px;text-align:center;">
      {mono_html}
      <div style="font-size:11px;font-weight:300;letter-spacing:0.36em;
                  text-transform:uppercase;color:{C["sageLight"]};margin-bottom:7px;">
        Hosted in Partnership by
      </div>
      <div style="display:flex;align-items:center;justify-content:center;
                  gap:14px;margin-bottom:10px;">
        <div style="font-size:16px;font-weight:300;letter-spacing:0.22em;
                    text-transform:uppercase;color:{C["cream"]};">
          {EVT["host1"]}
        </div>
        <span style="font-family:{HF};font-size:14px;color:{C["cream"]};
                     opacity:0.60;">&times;</span>
        {ml_img_flyer}
      </div>
      <div style="font-family:{BF};font-size:17px;font-style:italic;
                  color:{C["sageLight"]};line-height:1.70;
                  max-width:500px;margin:0 auto;">
        {EVT["statement"]}
      </div>
    </div>

    <!-- PARTNERS footer row -->
    <div style="display:flex;justify-content:space-between;
                align-items:center;">
      <div style="font-size:8px;font-weight:300;letter-spacing:0.32em;
                  text-transform:uppercase;color:{C["sage"]};">
        Event Partners
      </div>
      {partners_html}
    </div>

  </div>

  <!-- Forest green bottom bar -->
  <div style="width:{W}px;height:46px;background:{C["forest"]};
              display:flex;align-items:center;justify-content:center;
              flex-shrink:0;">
    <div style="font-size:9px;font-weight:300;letter-spacing:0.30em;
                text-transform:uppercase;color:{C["sage"]};">
      {EVT["website"]}
    </div>
  </div>

</div>"""

    print_css = """
    @media print {
      body { padding: 0 !important; }
      div[style*="background: #1c1c1c"] { background: white !important; }
    }
    """
    return _html_wrapper(
        "Park Regency — Taco Tuesday Cinco de Mayo · Print Flyer", W, H, body, print_css
    )


# ---------------------------------------------------------------------------
# Format 4 — Facebook Event Cover (1920 × 1005)
# ---------------------------------------------------------------------------
def build_fb_cover() -> str:
    W, H = 1920, 1005
    # 36 fine triangles — elegant festive header at this canvas width
    bunting = _bunting(W, n_triangles=36)

    # Info cards — "Tuesday" highlighted, correct time
    def _info_card(label, value, last=False):
        border = "" if last else f"border-right:1px solid {C['sageDark']};"
        return (
            f'<div style="padding:20px 60px;text-align:center;{border}">'
            f'<div style="font-size:17px;font-weight:300;letter-spacing:0.38em;'
            f'text-transform:uppercase;color:{C["sage"]};margin-bottom:8px;">{label}</div>'
            f'<div style="font-family:{BF};font-size:34px;'
            f'color:{C["cream"]};letter-spacing:0.02em;">{value}</div>'
            f'</div>'
        )

    info_html = (
        f'<div style="display:flex;border:1px solid {C["sageDark"]};'
        f'width:fit-content;margin:0 auto;">'
        + _info_card("Day &amp; Date",
                     f'<span style="color:{C["terra"]};font-family:{HF};'
                     f'font-size:18px;font-weight:300;letter-spacing:0.14em;'
                     f'text-transform:uppercase;">{EVT["day"]}</span>'
                     f'<span style="font-family:{BF};font-size:26px;'
                     f'font-style:italic;color:{C["sageLight"]};"> · May 5th</span>')
        + _info_card("Time",     EVT["time_short"])
        + _info_card("Location", f'9275 Corbin Ave · {EVT["location_city"]}', last=True)
        + '</div>'
    )

    # All 5 features in a horizontal row — wide container, small font so no wrapping
    feat_items = ""
    for t, d in FEATURES:
        feat_items += (
            f'<div style="display:flex;gap:10px;align-items:flex-start;flex:1;">'
            f'<div style="width:7px;height:7px;border:1px solid {C["gold"]};'
            f'transform:rotate(45deg);flex-shrink:0;margin-top:5px;"></div>'
            f'<div>'
            f'<div style="font-family:{HF};font-size:17px;font-weight:300;'
            f'letter-spacing:0.10em;text-transform:uppercase;white-space:nowrap;'
            f'color:{C["cream"]};">{t}</div>'
            + (f'<div style="font-family:{BF};font-size:16px;font-style:italic;'
               f'color:{C["sageLight"]};margin-top:3px;">{d}</div>' if d else "")
            + '</div></div>'
        )
    features_row = (
        f'<div style="display:flex;gap:30px;justify-content:center;'
        f'max-width:1780px;margin:0 auto;">{feat_items}</div>'
    )

    # Clean host + vendor section
    pr_img_sm = (
        f'<img src="{LOGOS["mono_white"]}" style="height:30px;width:30px;'
        f'display:inline-block;vertical-align:middle;margin-right:10px;opacity:0.85;" />'
    ) if LOGOS.get("mono_white") else ""

    ml_img_fb = (
        f'<img src="{LOGOS["ml_logo"]}" style="height:36px;display:block;" />'
    ) if LOGOS.get("ml_logo") else (
        f'<span style="font-size:28px;font-weight:300;letter-spacing:0.22em;'
        f'text-transform:uppercase;color:{C["cream"]};">{EVT["host2"]}</span>'
    )

    partners_html = f"""
<div style="text-align:center;width:100%;">
  <div style="font-size:20px;font-weight:300;letter-spacing:0.40em;
              text-transform:uppercase;color:{C["sage"]};margin-bottom:9px;">
    Hosted in Partnership by
  </div>
  <div style="display:flex;align-items:center;justify-content:center;
              gap:16px;margin-bottom:10px;">
    <div style="font-size:28px;font-weight:300;letter-spacing:0.22em;
                text-transform:uppercase;color:{C["cream"]};">
      {pr_img_sm}{EVT["host1"]}
    </div>
    <span style="font-family:{HF};font-size:24px;color:{C["cream"]};
                 opacity:0.60;">&times;</span>
    {ml_img_fb}
  </div>
  <div style="font-family:{BF};font-size:24px;font-style:italic;
              color:{C["sageLight"]};">
    Nana&rsquo;s Kitchen &nbsp;&middot;&nbsp; JR&rsquo;s Churros &nbsp;&middot;&nbsp; La Verdad Orchestra
  </div>
</div>"""

    body = f"""
<div style="width:{W}px;height:{H}px;background:{C["forest"]};
            color:{C["cream"]};font-family:{HF};
            display:flex;flex-direction:column;
            position:relative;overflow:hidden;">

  {_vignette()}

  <!-- ── Bunting ── -->
  <div style="position:relative;z-index:1;flex-shrink:0;">
    {bunting}
  </div>

  <!-- ── Centered full-width content ── -->
  <div style="position:relative;z-index:1;flex:1;
              display:flex;flex-direction:column;
              align-items:center;text-align:center;
              padding:22px 120px 46px;
              justify-content:center;gap:24px;">

    <!-- Eyebrow + Taco Tuesday stacked -->
    <div style="width:100%;">
      <div style="font-size:22px;font-weight:300;letter-spacing:0.50em;
                  text-transform:uppercase;color:{C["sage"]};margin-bottom:10px;">
        {EVT["eyebrow"]}
      </div>
      {_taco_tuesday_tag(24)}
    </div>

    <!-- Giant title — single line fills the wide canvas -->
    <div style="font-family:{BF};font-size:148px;font-style:italic;
                font-weight:500;color:{C["cream"]};line-height:1.0;
                letter-spacing:0.01em;white-space:nowrap;">
      Cinco de Mayo
    </div>

    <!-- Subtitle + horizontal rule -->
    <div style="width:100%;">
      <div style="font-size:26px;font-weight:300;letter-spacing:0.52em;
                  text-transform:uppercase;color:{C["sageLight"]};
                  margin-bottom:20px;">
        Celebration &nbsp;&middot;&nbsp; {EVT["year"]}
      </div>
      {_rule_centered(0.28, 80)}
    </div>

    <!-- Info cards: DAY & DATE · TIME · LOCATION -->
    {info_html}

    <!-- RSVP badge -->
    <div style="display:inline-block;border:1px solid {C["gold"]};
                padding:13px 50px;">
      <div style="font-size:22px;font-weight:400;letter-spacing:0.40em;
                  text-transform:uppercase;color:{C["gold"]};">
        {EVT["rsvp"]}
      </div>
    </div>

    <!-- Features row — all 5 -->
    {features_row}

    <!-- Host + vendors -->
    {partners_html}

  </div>

  <!-- ── Bottom bar ── -->
  <div style="position:absolute;bottom:0;left:0;width:{W}px;height:46px;
              background:{C["forestDark"]};display:flex;align-items:center;
              justify-content:center;z-index:2;">
    <div style="font-size:10px;font-weight:300;letter-spacing:0.30em;
                text-transform:uppercase;color:{C["sage"]};">
      {EVT["website"]}
    </div>
  </div>

</div>"""

    return _html_wrapper(
        "Park Regency — Taco Tuesday Cinco de Mayo · Facebook Cover", W, H, body
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    _load_logos()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    files = [
        ("01-instagram-story-1080x1920.html",  build_story,        "Instagram Story   (1080 × 1920)"),
        ("02-instagram-post-1080x1080.html",   build_feed_post,    "Instagram Post    (1080 × 1080)"),
        ("03-print-flyer-8.5x11.html",         build_print_flyer,  "Print Flyer       (8.5 × 11\")  "),
        ("04-facebook-cover-1920x1005.html",   build_fb_cover,     "Facebook Cover    (1920 × 1005)"),
    ]

    print()
    print("  Park Regency — Taco Tuesday Cinco de Mayo 2025  ")
    print("  Generating promotional package…")
    print()

    for fname, builder, label in files:
        html = builder()
        out  = OUTPUT_DIR / fname
        out.write_text(html, encoding="utf-8")
        kb = len(html) // 1024
        print(f"  \u2713  {label}  \u2192  {out.name}  ({kb} KB)")

    print()
    print(f"  Package saved to:")
    print(f"  {OUTPUT_DIR}")
    print()
    print("  Open files in Chrome to preview at exact export dimensions.")
    print("  For PNGs: use macOS Cmd+Shift+4 to capture each template area.")
    print()


if __name__ == "__main__":
    main()
