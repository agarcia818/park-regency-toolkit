#!/usr/bin/env python3
"""
Park Regency Agent Onboarding — Asset Generator

Generates a complete, standalone marketing package for a new real estate agent.
All HTML files are self-contained with inline CSS and base64-encoded logos.
Includes an overview index.html with scaled previews and download buttons.

Usage:
    python3 toolkit/generate.py agent.json
    echo '{"name":"..."}' | python3 toolkit/generate.py -
"""

import os
import sys
import json
import base64
import re
import zlib
import struct
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

# ---------------------------------------------------------------------------
# Brand constants — single source of truth
# ---------------------------------------------------------------------------
COLORS = {
    "forest":     "#37432B",
    "sage":       "#8B907C",
    "cream":      "#F1EBDF",
    "white":      "#FFFFFF",
    "black":      "#000000",
    "forestLight": "#4a5c3a",
    "forestDark":  "#2a331f",
    "sageLight":   "#a5a99a",
    "sageDark":    "#6e7363",
    "creamDark":   "#e4dccb",
}

FONTS = {
    "headline": "'Josefin Sans', sans-serif",
    "body":     "'Cormorant Garamond', Georgia, serif",
    "email":    "Arial, Helvetica, sans-serif",
}

COMPANY = {
    "name":    "PARK REGENCY",
    "website": "parkregency.com",
}

GOOGLE_FONTS_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Josefin+Sans:wght@200;300;400;600&"
    "family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&"
    "display=swap"
)

# Paths to logo PNGs (relative to this script)
BRAND_DIR = Path(__file__).resolve().parent / "brand"
LOGO_FILES = {
    "monogramGreen":   "PR-monogram-green.png",
    "monogramWhite":   "PR-monogram-white.png",
    "monogramBlack":   "PR-monogram-black.png",
    "stackedGreen":    "PR-logo-stacked-green.png",
    "stackedWhite":    "PR-logo-stacked-white.png",
    "horizontalGreen": "PR-logo-horizontal-green.png",
}

# Base64-encoded data URIs — populated once by load_logos()
LOGOS: Dict[str, str] = {}


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def _png_to_white_on_transparent(b64_uri: str, threshold: int = 200) -> str:
    """
    Process a PNG with a white/light background (any logo color) and return a
    new PNG where near-white pixels are transparent and all other pixels are
    white & fully opaque — ideal for rendering the logo on dark backgrounds.
    Correctly handles all 5 PNG scanline filter types.
    """
    raw = base64.b64decode(b64_uri.split(',', 1)[-1] if ',' in b64_uri else b64_uri)

    # ── Parse PNG chunks ──────────────────────────────────────────────────────
    pos = 8  # skip 8-byte PNG signature
    w = h = 0
    idat_chunks = []
    while pos < len(raw):
        length = struct.unpack('>I', raw[pos:pos + 4])[0]
        chunk_type = raw[pos + 4:pos + 8]
        chunk_data = raw[pos + 8:pos + 8 + length]
        if chunk_type == b'IHDR':
            w, h = struct.unpack('>II', chunk_data[:8])
        elif chunk_type == b'IDAT':
            idat_chunks.append(chunk_data)
        elif chunk_type == b'IEND':
            break
        pos += 12 + length

    bpp    = 4              # RGBA — 4 bytes per pixel
    stride = w * bpp       # bytes per decoded scanline
    pixels = zlib.decompress(b''.join(idat_chunks))

    # ── Paeth predictor (PNG filter type 4) ──────────────────────────────────
    def _paeth(a, b, c):
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        return a if pa <= pb and pa <= pc else (b if pb <= pc else c)

    # ── Decode each scanline and transform pixels ─────────────────────────────
    out_rows = bytearray()
    prev = bytearray(stride)   # previous decoded row (zeros at start)

    for y in range(h):
        base  = y * (stride + 1)
        ftype = pixels[base]
        row   = bytearray(pixels[base + 1: base + 1 + stride])

        if ftype == 0:    # None — stored as-is
            recon = bytearray(row)
        elif ftype == 1:  # Sub — delta from left pixel
            recon = bytearray(stride)
            recon[:bpp] = row[:bpp]
            for i in range(bpp, stride):
                recon[i] = (row[i] + recon[i - bpp]) & 0xFF
        elif ftype == 2:  # Up — delta from pixel above
            recon = bytearray((a + b) & 0xFF for a, b in zip(row, prev))
        elif ftype == 3:  # Average — delta from avg of left + above
            recon = bytearray(stride)
            for i in range(stride):
                a = recon[i - bpp] if i >= bpp else 0
                recon[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:  # Paeth predictor
            recon = bytearray(stride)
            for i in range(stride):
                a = recon[i - bpp] if i >= bpp else 0
                c = prev[i - bpp]  if i >= bpp else 0
                recon[i] = (row[i] + _paeth(a, prev[i], c)) & 0xFF
        else:
            recon = bytearray(row)

        # Transform: near-white → transparent;  logo pixel → white opaque
        out_row = bytearray(stride)  # default: all zeros = transparent black
        for x in range(w):
            o = x * 4
            r, g, b = recon[o], recon[o + 1], recon[o + 2]
            if not (r >= threshold and g >= threshold and b >= threshold):
                # Logo pixel — make pure white, fully opaque
                out_row[o]     = 255
                out_row[o + 1] = 255
                out_row[o + 2] = 255
                out_row[o + 3] = 255
            # else: near-white background → remains (0,0,0,0) = transparent

        out_rows += b'\x00'    # output filter byte = 0 (None)
        out_rows += out_row
        prev = recon

    # ── Re-encode as PNG ──────────────────────────────────────────────────────
    def _chunk(ctype: bytes, cdata: bytes) -> bytes:
        crc = zlib.crc32(ctype + cdata) & 0xFFFFFFFF
        return struct.pack('>I', len(cdata)) + ctype + cdata + struct.pack('>I', crc)

    ihdr_data  = struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)  # 8-bit RGBA
    idat_data  = zlib.compress(bytes(out_rows), 6)
    out_png = (b'\x89PNG\r\n\x1a\n'
               + _chunk(b'IHDR', ihdr_data)
               + _chunk(b'IDAT', idat_data)
               + _chunk(b'IEND', b''))

    return 'data:image/png;base64,' + base64.b64encode(out_png).decode()


def _png_remove_white_bg(b64_uri: str, threshold: int = 230) -> str:
    """
    Process a PNG with a white/light background and return a new PNG where
    near-white pixels are transparent while all other (colored) pixels are
    kept at their original color — ideal for placing colored logos on any
    light background without the white rectangle artifact.
    Uses the same filter-reconstruction logic as _png_to_white_on_transparent.
    """
    raw = base64.b64decode(b64_uri.split(',', 1)[-1] if ',' in b64_uri else b64_uri)

    pos = 8  # skip PNG signature
    w = h = 0
    idat_chunks = []
    while pos < len(raw):
        length = struct.unpack('>I', raw[pos:pos + 4])[0]
        chunk_type = raw[pos + 4:pos + 8]
        chunk_data = raw[pos + 8:pos + 8 + length]
        if chunk_type == b'IHDR':
            w, h = struct.unpack('>II', chunk_data[:8])
        elif chunk_type == b'IDAT':
            idat_chunks.append(chunk_data)
        elif chunk_type == b'IEND':
            break
        pos += 12 + length

    bpp = 4
    stride = w * bpp
    pixels = zlib.decompress(b''.join(idat_chunks))

    def _paeth(a, b, c):
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        return a if pa <= pb and pa <= pc else (b if pb <= pc else c)

    out_rows = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        base = y * (stride + 1)
        ftype = pixels[base]
        row = bytearray(pixels[base + 1: base + 1 + stride])
        if ftype == 0:
            recon = bytearray(row)
        elif ftype == 1:
            recon = bytearray(stride)
            recon[:bpp] = row[:bpp]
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
                c = prev[i - bpp] if i >= bpp else 0
                recon[i] = (row[i] + _paeth(a, prev[i], c)) & 0xFF
        else:
            recon = bytearray(row)

        out_row = bytearray(stride)
        for x in range(w):
            o = x * 4
            r, g, b = recon[o], recon[o + 1], recon[o + 2]
            if r >= threshold and g >= threshold and b >= threshold:
                # Near-white background pixel → transparent
                out_row[o] = out_row[o + 1] = out_row[o + 2] = out_row[o + 3] = 0
            else:
                # Colored logo pixel → keep original color, fully opaque
                out_row[o] = r
                out_row[o + 1] = g
                out_row[o + 2] = b
                out_row[o + 3] = 255
        out_rows += b'\x00' + out_row
        prev = recon

    def _chunk(ctype: bytes, cdata: bytes) -> bytes:
        crc = zlib.crc32(ctype + cdata) & 0xFFFFFFFF
        return struct.pack('>I', len(cdata)) + ctype + cdata + struct.pack('>I', crc)

    ihdr_data = struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)
    idat_data = zlib.compress(bytes(out_rows), 6)
    out_png = (b'\x89PNG\r\n\x1a\n'
               + _chunk(b'IHDR', ihdr_data)
               + _chunk(b'IDAT', idat_data)
               + _chunk(b'IEND', b''))
    return 'data:image/png;base64,' + base64.b64encode(out_png).decode()


def load_logos():
    """Read each logo PNG and store as a base64 data-URI string.
    Also pre-processes a white-on-transparent dark-background variant."""
    for key, filename in LOGO_FILES.items():
        path = BRAND_DIR / filename
        if not path.exists():
            print(f"  WARNING: logo not found — {path}")
            LOGOS[key] = ""
            continue
        raw = path.read_bytes()
        b64 = base64.b64encode(raw).decode("ascii")
        LOGOS[key] = f"data:image/png;base64,{b64}"

    # Create a white-on-transparent variant of the monogram for dark backgrounds
    # This removes the opaque white background from the monogramBlack PNG so it
    # renders cleanly over any dark-coloured surface.
    if LOGOS.get("monogramBlack"):
        LOGOS["monogramDark"] = _png_to_white_on_transparent(LOGOS["monogramBlack"])

    # Create a transparent-background variant of the colored logos for light
    # backgrounds — strips white bg while preserving the original green/dark colors.
    if LOGOS.get("monogramGreen"):
        LOGOS["monogramGreenTransp"] = _png_remove_white_bg(LOGOS["monogramGreen"])
    if LOGOS.get("stackedGreen"):
        LOGOS["stackedGreenTransp"] = _png_remove_white_bg(LOGOS["stackedGreen"])
    if LOGOS.get("horizontalGreen"):
        LOGOS["horizontalGreenTransp"] = _png_remove_white_bg(LOGOS["horizontalGreen"])


def agent_initial(agent: dict) -> str:
    return (agent.get("name") or "A")[0].upper()


def agent_first(agent: dict) -> str:
    return (agent.get("name") or "Agent").split()[0]


def safe(text: Optional[str], fallback: str = "") -> str:
    """HTML-escape a value (lightweight)."""
    if text is None:
        return fallback
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def fill_caption(template: str, agent: dict) -> str:
    """Replace {name}, {firstName}, {title}, etc. in caption strings."""
    mapping = {
        "{name}":        agent.get("name", "Agent Name"),
        "{firstName}":   agent_first(agent),
        "{title}":       agent.get("title", "Real Estate Specialist"),
        "{specialties}": agent.get("specialties", "Luxury Real Estate"),
        "{areas}":       agent.get("areas", "Your Local Market"),
        "{phone}":       agent.get("phone", "(000) 000-0000"),
        "{email}":       agent.get("email", "agent@parkregency.com"),
        "{bio}":         agent.get("bio", ""),
    }
    result = template
    for key, val in mapping.items():
        result = result.replace(key, val)
    return result


# ---------------------------------------------------------------------------
# HTML shell — wraps every asset in a full standalone document
# ---------------------------------------------------------------------------

def html_shell(title: str, width: int, height: int, body_html: str,
               *, use_google_fonts: bool = True) -> str:
    font_link = (
        f'<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        f'  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        f'  <link href="{GOOGLE_FONTS_URL}" rel="stylesheet">'
        if use_google_fonts else ""
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{safe(title)}</title>
  {font_link}
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html {{ background: #1c1c1c; min-height: 100%; }}
    body {{ display: flex; align-items: center; justify-content: center;
            min-height: 100vh; padding: 24px; overflow: auto; }}
  </style>
</head>
<body>
{body_html}
</body>
</html>"""


# ---------------------------------------------------------------------------
# Shared snippets used across social post templates
# ---------------------------------------------------------------------------

def _logo_for_bg(bg: str) -> str:
    """Return the correct monogram data URI for the given background colour."""
    if bg in (COLORS["forest"], COLORS["forestDark"], COLORS["sage"]):
        # monogramDark = white-on-transparent: renders cleanly on any dark background
        return LOGOS["monogramDark"]
    # monogramGreenTransp = green-on-transparent: no white-bg rectangle on light surfaces
    return LOGOS.get("monogramGreenTransp") or LOGOS["monogramGreen"]


def _brand_bar(bg: str, width: int) -> str:
    """60px bottom bar with PR logo left, parkregency.com right."""
    is_dark = bg in (COLORS["forest"], COLORS["forestDark"])
    bar_bg   = COLORS["forestDark"] if is_dark else COLORS["creamDark"]
    text_col = COLORS["sageLight"]  if is_dark else COLORS["sage"]

    if is_dark:
        # Real monogram logo — white-on-transparent processed PNG, no blend tricks needed
        left_html = (
            f'<div style="display:flex;align-items:center;gap:10px;">'
            f'<img src="{LOGOS["monogramDark"]}" '
            f'style="height:28px;width:28px;opacity:0.85;" />'
            f'<span style="font-family:{FONTS["headline"]};font-size:12px;'
            f'letter-spacing:0.25em;text-transform:uppercase;color:{text_col};">'
            f'Park Regency</span>'
            f'</div>'
        )
    else:
        # Full horizontal green logo for light/sage bars — transparent bg version
        left_html = (
            f'<img src="{LOGOS.get("horizontalGreenTransp") or LOGOS["horizontalGreen"]}" '
            f'style="height:26px;width:auto;opacity:0.88;" />'
        )

    return (
        f'<div style="position:absolute;bottom:0;left:0;width:{width}px;height:60px;'
        f'background:{bar_bg};display:flex;align-items:center;'
        f'justify-content:space-between;padding:0 36px;box-sizing:border-box;">'
        f'{left_html}'
        f'<span style="font-family:{FONTS["headline"]};font-size:12px;letter-spacing:0.18em;'
        f'text-transform:uppercase;color:{text_col};">parkregency.com</span>'
        f'</div>'
    )


def _logo_mark(bg: str, position: str = "bottom-left") -> str:
    src = _logo_for_bg(bg)
    if position == "bottom-left":
        pos = "bottom:70px;left:30px;"
    elif position == "top-left":
        pos = "top:30px;left:30px;"
    elif position == "top-right":
        pos = "top:30px;right:30px;"
    else:
        pos = "bottom:70px;left:30px;"
    return (
        f'<img src="{src}" style="position:absolute;{pos}'
        f'height:50px;width:50px;opacity:0.85;" />'
    )


def _css_monogram(size: int, color: str = None, opacity: float = 1.0) -> str:
    """CSS-drawn circular PR monogram — renders cleanly on any background, no PNG required."""
    c = color or COLORS["cream"]
    font_size = max(8, round(size * 0.30))
    op = f";opacity:{opacity}" if opacity < 1.0 else ""
    return (
        f'<div style="width:{size}px;height:{size}px;border-radius:50%;'
        f'border:1px solid {c};display:flex;align-items:center;justify-content:center;'
        f'flex-shrink:0{op};">'
        f'<span style="font-family:{FONTS["headline"]};font-size:{font_size}px;'
        f'font-weight:200;letter-spacing:0.12em;color:{c};">PR</span>'
        f'</div>'
    )


def _css_stacked_logo(color: str = None, size: int = 100) -> str:
    """CSS typographic Park Regency stacked logo — sharp at any size on any background."""
    c = color or COLORS["cream"]
    divider_w = round(size * 1.1)
    sub_size  = max(9, round(size * 0.13))
    gap       = round(size * 0.14)
    return (
        f'<div style="text-align:center;">'
        f'<div style="font-family:{FONTS["headline"]};font-size:{size}px;'
        f'font-weight:200;letter-spacing:0.12em;color:{c};line-height:0.9;">'
        f'PR</div>'
        f'<div style="width:{divider_w}px;height:1px;background:{c};'
        f'opacity:0.35;margin:{gap}px auto;"></div>'
        f'<div style="font-family:{FONTS["headline"]};font-size:{sub_size}px;'
        f'font-weight:300;letter-spacing:0.38em;text-transform:uppercase;'
        f'color:{c};">PARK&nbsp;REGENCY</div>'
        f'</div>'
    )


def _headshot_circle(agent: dict, size: int, bg_color: str, border_color: str,
                     initial_color: str, shadow: bool = False) -> str:
    """Placeholder circle with agent initial — double-ring luxury design."""
    shadow_css = "box-shadow:0 8px 32px rgba(0,0,0,0.25);" if shadow else ""
    outer = size + 16
    return (
        # outer ring (thin decorative border)
        f'<div style="width:{outer}px;height:{outer}px;border-radius:50%;'
        f'border:1px solid {border_color};display:flex;align-items:center;'
        f'justify-content:center;flex-shrink:0;{shadow_css}">'
        # inner circle
        f'<div style="width:{size}px;height:{size}px;border-radius:50%;'
        f'background:{bg_color};display:flex;align-items:center;justify-content:center;'
        f'border:2px solid {border_color};">'
        f'<span style="font-family:{FONTS["headline"]};font-size:{size // 3}px;'
        f'font-weight:200;letter-spacing:0.05em;color:{initial_color};">'
        f'{agent_initial(agent)}</span>'
        f'</div></div>'
    )


def _divider(color: str, width: int = 40) -> str:
    return f'<div style="width:{width}px;height:1px;background:{color};"></div>'


def _vignette() -> str:
    """Subtle radial vignette overlay — adds depth to dark backgrounds."""
    return (
        '<div style="position:absolute;inset:0;pointer-events:none;'
        'background:radial-gradient(ellipse at 50% 48%,'
        'transparent 38%, rgba(0,0,0,0.20) 100%);"></div>'
    )


# ---------------------------------------------------------------------------
# Business cards (1050 x 600)  —  3.5" x 2" at 300dpi
# Print spec: 0.125" bleed on all sides → full artboard 1126 x 676px
# Safe zone: content must stay ≥50px inside trim line (88px from canvas edge)
# ---------------------------------------------------------------------------
CARD_W, CARD_H = 1050, 600          # trim size
BLEED         = 38                   # 0.125" × 300dpi = 37.5 → 38px
CARD_W_FULL   = CARD_W + BLEED * 2  # 1126px artboard width
CARD_H_FULL   = CARD_H + BLEED * 2  # 676px artboard height
CARD_PAD_H    = BLEED + 52          # 90px  — horizontal content padding
CARD_PAD_V    = BLEED + 50          # 88px  — vertical content padding


def _trim_marks(dark: bool = True) -> str:
    """Corner crop marks at the trim boundary for print-ready files."""
    c   = "rgba(255,255,255,0.30)" if dark else "rgba(55,67,43,0.30)"
    b   = BLEED
    tk  = 18   # tick length
    th  = 1    # tick thickness
    half = tk // 2
    # Each corner: 1 horizontal tick + 1 vertical tick straddling the trim line
    corners = [
        # top-left
        (f'left:{b - half}px;top:{b}px;width:{tk}px;height:{th}px',
         f'left:{b}px;top:{b - half}px;width:{th}px;height:{tk}px'),
        # top-right
        (f'right:{b - half}px;top:{b}px;width:{tk}px;height:{th}px',
         f'right:{b}px;top:{b - half}px;width:{th}px;height:{tk}px'),
        # bottom-left
        (f'left:{b - half}px;bottom:{b}px;width:{tk}px;height:{th}px',
         f'left:{b}px;bottom:{b - half}px;width:{th}px;height:{tk}px'),
        # bottom-right
        (f'right:{b - half}px;bottom:{b}px;width:{tk}px;height:{th}px',
         f'right:{b}px;bottom:{b - half}px;width:{th}px;height:{tk}px'),
    ]
    marks = ""
    for h_style, v_style in corners:
        marks += (
            f'<div style="position:absolute;{h_style};background:{c};'
            f'pointer-events:none;z-index:200;"></div>'
            f'<div style="position:absolute;{v_style};background:{c};'
            f'pointer-events:none;z-index:200;"></div>'
        )
    return marks


def _card_dark_front(a: dict) -> str:
    name  = safe(a.get("name", "Agent Name"))
    title = safe(a.get("title", "Real Estate Specialist"))
    phone = safe(a.get("phone", "(000) 000-0000"))
    email = safe(a.get("email", "agent@parkregency.com"))
    lic   = safe(a.get("license", "DRE #00000000"))
    return (
        f'<div style="width:{CARD_W_FULL}px;height:{CARD_H_FULL}px;'
        f'background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;justify-content:center;'
        f'padding:{CARD_PAD_V}px {CARD_PAD_H}px;'
        f'position:relative;overflow:hidden;">'
        # watermark monogram — white-on-transparent, visible at 18% opacity
        f'<div style="position:absolute;right:-30px;bottom:-30px;opacity:0.18;">'
        f'<img src="{LOGOS["monogramDark"]}" style="width:420px;height:420px;" /></div>'
        # trim marks
        f'{_trim_marks(dark=True)}'
        # name
        f'<div style="font-size:42px;font-weight:300;letter-spacing:0.2em;'
        f'text-transform:uppercase;margin-bottom:8px;">{name}</div>'
        # title — serif italic for luxury contrast
        f'<div style="font-family:{FONTS["body"]};font-size:22px;font-style:italic;'
        f'letter-spacing:0.02em;color:{COLORS["sage"]};margin-bottom:46px;">{title}</div>'
        # contact
        f'<div style="font-size:16px;font-weight:300;letter-spacing:0.12em;'
        f'line-height:1.85;color:{COLORS["sageLight"]};">'
        f'<div>{phone}</div><div>{email}</div><div>{lic}</div></div>'
        f'</div>'
    )


def _card_dark_back(_a: dict) -> str:
    return (
        f'<div style="width:{CARD_W_FULL}px;height:{CARD_H_FULL}px;'
        f'background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};display:flex;align-items:center;justify-content:center;'
        f'position:relative;overflow:hidden;">'
        f'{_trim_marks(dark=True)}'
        f'<img src="{LOGOS["monogramDark"]}" style="height:240px;width:240px;opacity:0.90;" />'
        f'</div>'
    )


def _card_light_front(a: dict) -> str:
    name  = safe(a.get("name", "Agent Name"))
    title = safe(a.get("title", "Real Estate Specialist"))
    phone = safe(a.get("phone", "(000) 000-0000"))
    email = safe(a.get("email", "agent@parkregency.com"))
    lic   = safe(a.get("license", "DRE #00000000"))
    return (
        f'<div style="width:{CARD_W_FULL}px;height:{CARD_H_FULL}px;'
        f'background:{COLORS["cream"]};'
        f'color:{COLORS["forest"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;justify-content:center;'
        f'padding:{CARD_PAD_V}px {CARD_PAD_H}px;'
        f'position:relative;overflow:hidden;">'
        f'<div style="position:absolute;right:-30px;bottom:-30px;opacity:0.12;">'
        f'<img src="{LOGOS["monogramGreenTransp"]}" style="width:420px;height:420px;" /></div>'
        f'{_trim_marks(dark=False)}'
        f'<div style="font-size:42px;font-weight:300;letter-spacing:0.2em;'
        f'text-transform:uppercase;margin-bottom:8px;">{name}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:22px;font-style:italic;'
        f'letter-spacing:0.02em;color:{COLORS["sage"]};margin-bottom:46px;">{title}</div>'
        f'<div style="font-size:16px;font-weight:300;letter-spacing:0.12em;'
        f'line-height:1.85;color:{COLORS["sage"]};">'
        f'<div>{phone}</div><div>{email}</div><div>{lic}</div></div>'
        f'</div>'
    )


def _card_light_back(_a: dict) -> str:
    return (
        f'<div style="width:{CARD_W_FULL}px;height:{CARD_H_FULL}px;'
        f'background:{COLORS["cream"]};'
        f'display:flex;align-items:center;justify-content:center;'
        f'position:relative;overflow:hidden;">'
        f'{_trim_marks(dark=False)}'
        f'<img src="{LOGOS["stackedGreenTransp"]}" style="height:210px;width:auto;opacity:0.95;" />'
        f'</div>'
    )


def generate_business_cards(agent: dict, out: Path):
    cards_dir = out / "business-cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    specs = [
        ("card-dark-front.html",  "Business Card — Dark Front (with bleed)",  _card_dark_front),
        ("card-dark-back.html",   "Business Card — Dark Back (with bleed)",   _card_dark_back),
        ("card-light-front.html", "Business Card — Light Front (with bleed)", _card_light_front),
        ("card-light-back.html",  "Business Card — Light Back (with bleed)",  _card_light_back),
    ]
    for fname, title, renderer in specs:
        # Use full artboard dimensions (includes 0.125" bleed on all sides)
        html = html_shell(title, CARD_W_FULL, CARD_H_FULL, renderer(agent))
        (cards_dir / fname).write_text(html, encoding="utf-8")
        print(f"  + {cards_dir.name}/{fname}")


# ---------------------------------------------------------------------------
# Social posts — Instagram 1080 x 1080
# ---------------------------------------------------------------------------
POST_W, POST_H = 1080, 1080


def _post_welcome(a: dict) -> str:
    """Post 1 — Welcome to the Team (cream bg)."""
    hs = _headshot_circle(a, 240, COLORS["creamDark"], COLORS["sage"],
                          COLORS["sage"])
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["cream"]};'
        f'color:{COLORS["forest"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;align-items:center;justify-content:center;'
        f'padding:70px 80px 80px;position:relative;overflow:hidden;">'
        # label
        f'<div style="font-size:14px;letter-spacing:0.35em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:28px;">Welcome to the Team</div>'
        # headshot placeholder
        f'<div style="margin-bottom:30px;">{hs}</div>'
        # name
        f'<div style="font-size:38px;font-weight:300;letter-spacing:0.2em;'
        f'text-transform:uppercase;text-align:center;margin-bottom:12px;">'
        f'{safe(a.get("name", "Agent Name"))}</div>'
        # title — serif italic for luxury contrast
        f'<div style="font-family:{FONTS["body"]};font-size:22px;font-style:italic;'
        f'color:{COLORS["sage"]};text-align:center;letter-spacing:0.02em;">'
        f'{safe(a.get("title", "Real Estate Specialist"))}</div>'
        # divider
        f'<div style="width:44px;height:1px;background:{COLORS["sage"]};margin:24px 0;"></div>'
        # specialties
        f'<div style="font-family:{FONTS["body"]};font-size:19px;text-align:center;'
        f'color:{COLORS["sage"]};font-style:italic;max-width:440px;line-height:1.7;">'
        f'{safe(a.get("specialties", "Luxury Real Estate"))}</div>'
        # bar (logo lives inside the bar)
        f'{_brand_bar(COLORS["cream"], POST_W)}'
        f'</div>'
    )


def _post_introduction(a: dict) -> str:
    """Post 2 — Meet Your New Agent (forest bg)."""
    hs = _headshot_circle(a, 230, COLORS["sage"], COLORS["cream"],
                          COLORS["cream"], shadow=True)
    h_overlay = int(POST_H * 0.44)
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;align-items:center;justify-content:center;'
        f'padding:70px 80px 80px;position:relative;overflow:hidden;">'
        # darker overlay top + vignette for depth
        f'<div style="position:absolute;top:0;left:0;right:0;height:{h_overlay}px;'
        f'background:{COLORS["forestDark"]};"></div>'
        f'{_vignette()}'
        # content
        f'<div style="position:relative;z-index:1;display:flex;flex-direction:column;'
        f'align-items:center;">'
        f'<div style="margin-bottom:30px;">{hs}</div>'
        f'<div style="font-size:14px;letter-spacing:0.35em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:16px;">Meet Your New Agent</div>'
        f'<div style="font-size:38px;font-weight:300;letter-spacing:0.2em;'
        f'text-transform:uppercase;text-align:center;margin-bottom:12px;">'
        f'{safe(a.get("name", "Agent Name"))}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:22px;font-style:italic;'
        f'letter-spacing:0.02em;color:{COLORS["sage"]};">'
        f'{safe(a.get("title", "Real Estate Specialist"))}</div>'
        f'{_divider(COLORS["sage"])}'
        f'<div style="margin-top:24px;font-family:{FONTS["body"]};font-size:18px;'
        f'text-align:center;color:{COLORS["sageLight"]};max-width:400px;line-height:1.7;">'
        f'Serving {safe(a.get("areas", "Your Local Market"))}</div>'
        f'</div>'
        f'{_brand_bar(COLORS["forest"], POST_W)}'
        f'</div>'
    )


def _post_why_pr(a: dict) -> str:
    """Post 3 — Why Park Regency (forest bg, quote)."""
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;align-items:center;justify-content:center;'
        f'padding:80px;position:relative;overflow:hidden;">'
        # watermark top-right — white-on-transparent, very subtle at 6% opacity
        f'<div style="position:absolute;top:40px;right:40px;opacity:0.06;">'
        f'<img src="{LOGOS["monogramDark"]}" style="width:360px;height:360px;" /></div>'
        f'{_vignette()}'
        # label
        f'<div style="position:relative;z-index:1;font-size:14px;letter-spacing:0.35em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};margin-bottom:36px;'
        f'text-align:center;">Why I Chose Park Regency</div>'
        # quote content
        f'<div style="position:relative;z-index:1;text-align:center;">'
        f'<div style="font-family:{FONTS["body"]};font-size:100px;color:{COLORS["sage"]};'
        f'line-height:0.5;margin-bottom:34px;">&ldquo;</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:26px;font-style:italic;'
        f'line-height:1.8;max-width:520px;color:{COLORS["cream"]};">'
        f'Excellence is not just a word here, it is a standard.</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:100px;color:{COLORS["sage"]};'
        f'line-height:0.5;margin-top:24px;">&rdquo;</div>'
        f'{_divider(COLORS["sage"])}'
        f'<div style="margin-top:32px;font-size:17px;font-weight:300;letter-spacing:0.2em;'
        f'text-transform:uppercase;">{safe(a.get("name", "Agent Name"))}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:17px;font-style:italic;'
        f'color:{COLORS["sage"]};margin-top:8px;">'
        f'{safe(a.get("title", "Real Estate Specialist"))} &middot; Park Regency</div>'
        f'</div>'
        f'{_brand_bar(COLORS["forest"], POST_W)}'
        f'</div>'
    )


def _post_expertise(a: dict) -> str:
    """Post 4 — My Expertise (cream bg)."""
    specs = [s.strip() for s in (a.get("specialties") or "Luxury Estates, Waterfront Properties, Investment Properties").split(",")]
    hs = _headshot_circle(a, 150, COLORS["creamDark"], COLORS["sage"],
                          COLORS["sage"])
    bullets = ""
    for s in specs:
        bullets += (
            f'<div style="display:flex;align-items:center;gap:16px;">'
            f'<div style="width:10px;height:10px;border:1px solid {COLORS["sage"]};'
            f'transform:rotate(45deg);flex-shrink:0;"></div>'
            f'<div style="font-family:{FONTS["body"]};font-size:24px;'
            f'letter-spacing:0.05em;">{safe(s)}</div>'
            f'</div>'
        )
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["cream"]};'
        f'color:{COLORS["forest"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;padding:70px 80px 80px;position:relative;overflow:hidden;">'
        # header row
        f'<div style="display:flex;align-items:center;gap:26px;margin-bottom:40px;">'
        f'{hs}'
        f'<div>'
        f'<div style="font-size:32px;font-weight:300;letter-spacing:0.15em;'
        f'text-transform:uppercase;">{safe(a.get("name", "Agent Name"))}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:20px;font-style:italic;'
        f'letter-spacing:0.02em;color:{COLORS["sage"]};margin-top:6px;">'
        f'{safe(a.get("title", "Real Estate Specialist"))}</div>'
        f'</div></div>'
        # label
        f'<div style="font-size:14px;letter-spacing:0.3em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:28px;">Areas of Expertise</div>'
        # bullets
        f'<div style="display:flex;flex-direction:column;gap:18px;">{bullets}</div>'
        # serving
        f'<div style="margin-top:auto;font-size:14px;letter-spacing:0.22em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};">'
        f'Serving {safe(a.get("areas", "Your Local Market"))}</div>'
        f'{_brand_bar(COLORS["cream"], POST_W)}'
        f'</div>'
    )


def _post_area_spotlight(a: dict) -> str:
    """Post 5 — Area Spotlight (sage bg, white text)."""
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["sage"]};'
        f'color:{COLORS["white"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;align-items:center;justify-content:center;'
        f'padding:80px;text-align:center;position:relative;overflow:hidden;">'
        # gradient overlay
        f'<div style="position:absolute;inset:0;background:'
        f'linear-gradient(180deg, transparent 0%, rgba(55,67,43,0.3) 100%);"></div>'
        # content
        f'<div style="position:relative;z-index:1;">'
        f'<div style="font-size:14px;letter-spacing:0.35em;text-transform:uppercase;'
        f'color:{COLORS["cream"]};margin-bottom:28px;">Your Local Expert</div>'
        f'<div style="font-size:46px;font-weight:300;letter-spacing:0.15em;'
        f'text-transform:uppercase;margin-bottom:16px;">'
        f'{safe(a.get("areas", "Your Market"))}</div>'
        f'<div style="width:50px;height:1px;background:{COLORS["cream"]};'
        f'margin:0 auto 28px;"></div>'
        f'<div style="font-family:{FONTS["body"]};font-size:20px;font-style:italic;'
        f'color:{COLORS["cream"]};max-width:420px;line-height:1.7;">'
        f'Add your favorite neighborhood photo behind this template</div>'
        f'<div style="margin-top:38px;font-size:17px;font-weight:300;'
        f'letter-spacing:0.2em;text-transform:uppercase;">'
        f'{safe(a.get("name", "Agent Name"))}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:18px;font-style:italic;'
        f'color:rgba(241,235,223,0.8);margin-top:6px;">'
        f'{safe(a.get("title", "Real Estate Specialist"))}</div>'
        f'<div style="font-size:12px;letter-spacing:0.2em;text-transform:uppercase;'
        f'color:rgba(241,235,223,0.6);margin-top:6px;">Park Regency</div>'
        f'</div>'
        f'{_brand_bar(COLORS["sage"], POST_W)}'
        f'</div>'
    )


def _post_just_listed(a: dict) -> str:
    """Post 6 — Just Listed (forest bg)."""
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;position:relative;overflow:hidden;">'
        f'{_vignette()}'
        # top half — property placeholder
        f'<div style="flex:1;background:{COLORS["sage"]};display:flex;'
        f'align-items:center;justify-content:center;">'
        f'<span style="font-size:16px;letter-spacing:0.2em;text-transform:uppercase;'
        f'color:{COLORS["cream"]};opacity:0.6;">Property Photo</span></div>'
        # bottom section
        f'<div style="padding:38px 50px;background:{COLORS["forest"]};">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;'
        f'margin-bottom:16px;">'
        f'<div style="font-size:15px;letter-spacing:0.3em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};">Just Listed</div>'
        f'<img src="{LOGOS["monogramDark"]}" style="height:36px;width:36px;'
        f'opacity:0.7;" />'
        f'</div>'
        f'<div style="font-size:30px;font-weight:300;letter-spacing:0.12em;'
        f'text-transform:uppercase;margin-bottom:10px;">[Property Address]</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:18px;color:{COLORS["sage"]};'
        f'letter-spacing:0.05em;">'
        f'[Beds] Bed&nbsp;&nbsp;|&nbsp;&nbsp;[Baths] Bath&nbsp;&nbsp;|&nbsp;&nbsp;'
        f'[SqFt] Sq Ft&nbsp;&nbsp;|&nbsp;&nbsp;$[Price]</div>'
        f'<div style="margin-top:16px;font-size:13px;letter-spacing:0.18em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};">'
        f'{safe(a.get("name", "Agent Name"))}&nbsp;&nbsp;|&nbsp;&nbsp;'
        f'{safe(a.get("phone", "(000) 000-0000"))}&nbsp;&nbsp;|&nbsp;&nbsp;Park Regency</div>'
        f'</div>'
        f'</div>'
    )


def _post_open_house(a: dict) -> str:
    """Post 7 — Open House (cream bg)."""
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["cream"]};'
        f'color:{COLORS["forest"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;align-items:center;justify-content:center;'
        f'padding:80px;text-align:center;position:relative;overflow:hidden;'
        f'border:1px solid {COLORS["creamDark"]};">'
        # label
        f'<div style="font-size:14px;letter-spacing:0.35em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:26px;">You\'re Invited</div>'
        # headline
        f'<div style="font-size:46px;font-weight:200;letter-spacing:0.22em;'
        f'text-transform:uppercase;margin-bottom:10px;">Open House</div>'
        f'<div style="width:50px;height:1px;background:{COLORS["sage"]};margin:20px auto;"></div>'
        # details
        f'<div style="font-family:{FONTS["body"]};font-size:24px;margin-bottom:8px;">'
        f'[Property Address]</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:20px;color:{COLORS["sage"]};'
        f'margin-bottom:26px;">[Saturday, Month Day] | [Time] - [Time]</div>'
        # specs card
        f'<div style="background:{COLORS["creamDark"]};padding:20px 36px;'
        f'border-radius:4px;margin-bottom:30px;">'
        f'<div style="font-size:16px;letter-spacing:0.1em;color:{COLORS["sage"]};">'
        f'[Beds] Bed&nbsp;&nbsp;|&nbsp;&nbsp;[Baths] Bath&nbsp;&nbsp;|&nbsp;&nbsp;[SqFt] Sq Ft</div>'
        f'<div style="font-size:28px;font-weight:300;letter-spacing:0.1em;'
        f'margin-top:8px;">$[Price]</div>'
        f'</div>'
        # agent
        f'<div style="font-size:14px;letter-spacing:0.2em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};">{safe(a.get("name", "Agent Name"))}'
        f'&nbsp;&nbsp;|&nbsp;&nbsp;Park Regency</div>'
        f'<div style="font-size:13px;letter-spacing:0.15em;color:{COLORS["sage"]};'
        f'margin-top:6px;">{safe(a.get("phone", "(000) 000-0000"))}</div>'
        f'{_brand_bar(COLORS["cream"], POST_W)}'
        f'</div>'
    )


def _post_sold(a: dict) -> str:
    """Post 8 — Sold (forest bg)."""
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;position:relative;overflow:hidden;">'
        f'{_vignette()}'
        # top half — photo placeholder with SOLD banner
        f'<div style="flex:1;background:{COLORS["sage"]};display:flex;'
        f'align-items:center;justify-content:center;position:relative;">'
        f'<span style="font-size:16px;letter-spacing:0.2em;text-transform:uppercase;'
        f'color:{COLORS["cream"]};opacity:0.6;">Property Photo</span>'
        f'<div style="position:absolute;top:50%;left:50%;'
        f'transform:translate(-50%,-50%);background:{COLORS["forest"]};'
        f'padding:20px 60px;">'
        f'<div style="font-size:42px;font-weight:300;letter-spacing:0.3em;'
        f'text-transform:uppercase;color:{COLORS["cream"]};">SOLD</div>'
        f'</div></div>'
        # bottom section
        f'<div style="padding:32px 50px;background:{COLORS["forest"]};">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;">'
        f'<div>'
        f'<div style="font-size:26px;font-weight:300;letter-spacing:0.12em;'
        f'text-transform:uppercase;margin-bottom:8px;">[Property Address]</div>'
        f'<div style="font-size:14px;letter-spacing:0.18em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};">'
        f'{safe(a.get("name", "Agent Name"))}&nbsp;&nbsp;|&nbsp;&nbsp;Park Regency</div>'
        f'</div>'
        f'<img src="{LOGOS["monogramDark"]}" style="height:40px;width:40px;'
        f'opacity:0.7;" />'
        f'</div></div>'
        f'</div>'
    )


def _post_testimonial(a: dict) -> str:
    """Post 9 — Client Testimonial (cream bg)."""
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["cream"]};'
        f'color:{COLORS["forest"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;align-items:center;justify-content:center;'
        f'padding:80px;text-align:center;position:relative;overflow:hidden;'
        f'border:1px solid {COLORS["creamDark"]};">'
        # label
        f'<div style="font-size:14px;letter-spacing:0.35em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:30px;">Client Testimonial</div>'
        # open quote
        f'<div style="font-family:{FONTS["body"]};font-size:100px;color:{COLORS["sage"]};'
        f'line-height:0.5;margin-bottom:36px;">&ldquo;</div>'
        # testimonial placeholder
        f'<div style="font-family:{FONTS["body"]};font-size:24px;font-style:italic;'
        f'line-height:1.8;max-width:520px;color:{COLORS["forest"]};margin-bottom:30px;">'
        f'[Client testimonial goes here. Replace with your client\'s words about their '
        f'experience working with you.]</div>'
        # close quote
        f'<div style="font-family:{FONTS["body"]};font-size:100px;color:{COLORS["sage"]};'
        f'line-height:0.5;margin-bottom:30px;">&rdquo;</div>'
        # client name
        f'<div style="font-size:14px;letter-spacing:0.18em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:24px;">&mdash; [Client Name]</div>'
        f'{_divider(COLORS["sage"])}'
        # agent info
        f'<div style="margin-top:24px;display:flex;align-items:center;gap:14px;">'
        f'<div style="text-align:left;">'
        f'<div style="font-size:14px;font-weight:400;letter-spacing:0.18em;'
        f'text-transform:uppercase;">{safe(a.get("name", "Agent Name"))}</div>'
        f'<div style="font-size:13px;letter-spacing:0.15em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};">Park Regency</div>'
        f'</div></div>'
        f'{_brand_bar(COLORS["cream"], POST_W)}'
        f'</div>'
    )


def _post_market_update(a: dict) -> str:
    """Post 10 — Market Update (forest bg)."""
    stats = [
        ("Median Price", "$0,000,000"),
        ("Days on Market", "00"),
        ("Active Listings", "000"),
        ("Sold This Month", "000"),
    ]
    grid = ""
    for label, val in stats:
        grid += (
            f'<div style="background:{COLORS["forestDark"]};padding:28px;'
            f'border-radius:4px;">'
            f'<div style="font-size:13px;letter-spacing:0.22em;text-transform:uppercase;'
            f'color:{COLORS["sage"]};margin-bottom:12px;">{label}</div>'
            f'<div style="font-size:34px;font-weight:300;letter-spacing:0.05em;">{val}</div>'
            f'</div>'
        )
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;padding:64px;position:relative;overflow:hidden;">'
        f'{_vignette()}'
        # header
        f'<div style="margin-bottom:30px;">'
        f'<div style="font-size:14px;letter-spacing:0.3em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:12px;">Monthly Market Report</div>'
        f'<div style="font-size:36px;font-weight:300;letter-spacing:0.15em;'
        f'text-transform:uppercase;">{safe(a.get("areas", "Your Market"))}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:17px;color:{COLORS["sage"]};'
        f'margin-top:8px;">[Month Year]</div>'
        f'</div>'
        # 2x2 grid
        f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;'
        f'margin-bottom:30px;">{grid}</div>'
        # footer
        f'<div style="margin-top:auto;display:flex;justify-content:space-between;'
        f'align-items:center;">'
        f'<div style="font-size:14px;letter-spacing:0.18em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};">'
        f'{safe(a.get("name", "Agent Name"))} | Park Regency</div>'
        f'<img src="{LOGOS["monogramDark"]}" style="height:42px;width:42px;'
        f'opacity:0.7;" />'
        f'</div>'
        f'</div>'
    )


# ---------------------------------------------------------------------------
# Park Regency Benefits Series — Posts 11–21
# ---------------------------------------------------------------------------

def _post_announcement(a: dict) -> str:
    """Post 11 — Joining Announcement (forest bg, centered)."""
    hs = _headshot_circle(a, 210, COLORS["sage"], COLORS["cream"],
                          COLORS["cream"], shadow=True)
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;align-items:center;justify-content:center;'
        f'padding:70px 80px 80px;position:relative;overflow:hidden;">'
        f'{_vignette()}'
        f'<div style="position:relative;z-index:1;display:flex;flex-direction:column;'
        f'align-items:center;text-align:center;">'
        # label
        f'<div style="font-size:13px;letter-spacing:0.45em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:22px;">Big News</div>'
        # headshot
        f'<div style="margin-bottom:24px;">{hs}</div>'
        # agent name
        f'<div style="font-size:34px;font-weight:300;letter-spacing:0.2em;'
        f'text-transform:uppercase;margin-bottom:12px;">'
        f'{safe(a.get("name", "Agent Name"))}</div>'
        # joining line — serif italic
        f'<div style="font-family:{FONTS["body"]};font-size:21px;font-style:italic;'
        f'color:{COLORS["sage"]};margin-bottom:14px;">has officially joined</div>'
        # Park Regency name
        f'<div style="font-size:24px;font-weight:300;letter-spacing:0.28em;'
        f'text-transform:uppercase;margin-bottom:20px;">Park&nbsp;Regency</div>'
        f'<div style="width:44px;height:1px;background:{COLORS["sage"]};margin-bottom:18px;"></div>'
        # title
        f'<div style="font-family:{FONTS["body"]};font-size:18px;font-style:italic;'
        f'color:{COLORS["sageLight"]};max-width:380px;">'
        f'{safe(a.get("title", "Real Estate Specialist"))}</div>'
        f'</div>'
        f'{_brand_bar(COLORS["forest"], POST_W)}'
        f'</div>'
    )


def _post_fifty_years(a: dict) -> str:
    """Post 12 — 50 Years of Local Market Expertise (forest bg, number statement)."""
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;align-items:center;justify-content:center;'
        f'padding:80px;text-align:center;position:relative;overflow:hidden;">'
        # large watermark monogram behind number
        f'<div style="position:absolute;inset:0;display:flex;align-items:center;'
        f'justify-content:center;opacity:0.04;pointer-events:none;">'
        f'<img src="{LOGOS["monogramDark"]}" style="width:700px;height:700px;" /></div>'
        f'{_vignette()}'
        f'<div style="position:relative;z-index:1;">'
        # giant typographic number
        f'<div style="font-size:210px;font-weight:200;letter-spacing:-0.02em;'
        f'line-height:0.85;color:{COLORS["cream"]};">50</div>'
        f'<div style="width:60px;height:1px;background:{COLORS["sage"]};'
        f'margin:22px auto 24px;"></div>'
        f'<div style="font-size:15px;font-weight:300;letter-spacing:0.35em;'
        f'text-transform:uppercase;color:{COLORS["cream"]};margin-bottom:16px;">'
        f'Years of Local Market Expertise</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:20px;font-style:italic;'
        f'color:{COLORS["sage"]};max-width:480px;line-height:1.7;margin:0 auto 28px;">'
        f'Decades of relationships, insight, and results in your community</div>'
        f'<div style="font-size:12px;letter-spacing:0.25em;text-transform:uppercase;'
        f'color:{COLORS["sageLight"]};">'
        f'Park Regency &nbsp;&middot;&nbsp; Est. 1974</div>'
        f'</div>'
        f'{_brand_bar(COLORS["forest"], POST_W)}'
        f'</div>'
    )


def _post_real_office(a: dict) -> str:
    """Post 13 — Real Office. Real People. (cream bg, bold statement)."""
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["cream"]};'
        f'color:{COLORS["forest"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;justify-content:center;'
        f'padding:90px 90px 80px;position:relative;overflow:hidden;'
        f'border:1px solid {COLORS["creamDark"]};">'
        # label
        f'<div style="font-size:13px;letter-spacing:0.35em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:34px;">Park Regency Advantage</div>'
        # bold headline — stacked
        f'<div style="font-size:76px;font-weight:200;letter-spacing:0.08em;'
        f'text-transform:uppercase;line-height:1.0;margin-bottom:8px;">Real</div>'
        f'<div style="font-size:76px;font-weight:300;letter-spacing:0.08em;'
        f'text-transform:uppercase;line-height:1.0;margin-bottom:32px;">Office.</div>'
        f'<div style="font-size:76px;font-weight:200;letter-spacing:0.08em;'
        f'text-transform:uppercase;line-height:1.0;margin-bottom:8px;">Real</div>'
        f'<div style="font-size:76px;font-weight:300;letter-spacing:0.08em;'
        f'text-transform:uppercase;line-height:1.0;margin-bottom:32px;">People.</div>'
        # divider
        f'<div style="width:44px;height:1px;background:{COLORS["sage"]};margin-bottom:26px;"></div>'
        # body
        f'<div style="font-family:{FONTS["body"]};font-size:20px;font-style:italic;'
        f'color:{COLORS["sage"]};line-height:1.75;max-width:480px;">'
        f'A dedicated physical office in your community — not a website. '
        f'Walk in, sit down, get answers.</div>'
        # agent byline
        f'<div style="margin-top:28px;font-size:13px;letter-spacing:0.2em;'
        f'text-transform:uppercase;color:{COLORS["sageDark"]};">'
        f'{safe(a.get("name", "Agent Name"))} &nbsp;&middot;&nbsp; Park Regency</div>'
        f'{_brand_bar(COLORS["cream"], POST_W)}'
        f'</div>'
    )


def _post_marketing_dept(a: dict) -> str:
    """Post 14 — In-House Marketing Department (cream bg, 2×2 service grid)."""
    services = [
        ("Photography\n& Videography",   "Pro shoots for every listing"),
        ("Print &\nDigital Campaigns",    "Designed and produced in-house"),
        ("Social Media\nStrategy",        "Graphics, captions, scheduling"),
        ("Brand &\nPresentation",         "Polished materials at every stage"),
    ]
    grid = ""
    for title_s, sub_s in services:
        title_html = title_s.replace("\n", "<br>")
        grid += (
            f'<div style="background:{COLORS["creamDark"]};padding:24px;border-radius:4px;">'
            f'<div style="width:8px;height:8px;border:1px solid {COLORS["sage"]};'
            f'transform:rotate(45deg);margin-bottom:14px;"></div>'
            f'<div style="font-size:15px;font-weight:300;letter-spacing:0.12em;'
            f'text-transform:uppercase;line-height:1.3;margin-bottom:8px;">{title_html}</div>'
            f'<div style="font-family:{FONTS["body"]};font-size:15px;font-style:italic;'
            f'color:{COLORS["sage"]};line-height:1.5;">{safe(sub_s)}</div>'
            f'</div>'
        )
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["cream"]};'
        f'color:{COLORS["forest"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;padding:64px 72px 80px;position:relative;overflow:hidden;'
        f'border:1px solid {COLORS["creamDark"]};">'
        # header
        f'<div style="margin-bottom:30px;">'
        f'<div style="font-size:13px;letter-spacing:0.35em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:10px;">Park Regency Advantage</div>'
        f'<div style="font-size:28px;font-weight:300;letter-spacing:0.18em;'
        f'text-transform:uppercase;">In-House Marketing</div>'
        f'</div>'
        # 2×2 grid
        f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;flex:1;">'
        f'{grid}</div>'
        # footer
        f'<div style="margin-top:20px;font-size:13px;letter-spacing:0.18em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};">'
        f'{safe(a.get("name", "Agent Name"))} &nbsp;&middot;&nbsp; Park Regency</div>'
        f'{_brand_bar(COLORS["cream"], POST_W)}'
        f'</div>'
    )


def _post_print_dept(a: dict) -> str:
    """Post 15 — In-House Print Department (forest bg, editorial list)."""
    items = [
        "Custom Property Brochures",
        "Listing Flyers & Postcards",
        "Presentation Folders",
        "Signage & Yard Riders",
        "Agent Stationery & Cards",
    ]
    list_html = ""
    for item in items:
        list_html += (
            f'<div style="display:flex;align-items:center;gap:16px;">'
            f'<div style="width:7px;height:7px;background:{COLORS["sage"]};'
            f'transform:rotate(45deg);flex-shrink:0;"></div>'
            f'<div style="font-family:{FONTS["body"]};font-size:21px;'
            f'letter-spacing:0.03em;color:{COLORS["cream"]};">{safe(item)}</div>'
            f'</div>'
        )
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;padding:76px 80px 80px;position:relative;overflow:hidden;">'
        f'{_vignette()}'
        # label
        f'<div style="position:relative;z-index:1;font-size:13px;letter-spacing:0.35em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};margin-bottom:14px;">'
        f'Park Regency Advantage</div>'
        # heading
        f'<div style="position:relative;z-index:1;font-size:34px;font-weight:300;'
        f'letter-spacing:0.15em;text-transform:uppercase;margin-bottom:4px;">In-House</div>'
        f'<div style="position:relative;z-index:1;font-size:34px;font-weight:300;'
        f'letter-spacing:0.15em;text-transform:uppercase;margin-bottom:12px;">'
        f'Print Department</div>'
        f'<div style="position:relative;z-index:1;width:44px;height:1px;'
        f'background:{COLORS["sage"]};margin-bottom:24px;"></div>'
        # body
        f'<div style="position:relative;z-index:1;font-family:{FONTS["body"]};'
        f'font-size:19px;font-style:italic;color:{COLORS["sageLight"]};'
        f'margin-bottom:28px;line-height:1.65;max-width:480px;">'
        f'Everything produced in-house — faster turnaround, '
        f'higher quality, no extra cost to you.</div>'
        # list
        f'<div style="position:relative;z-index:1;display:flex;flex-direction:column;'
        f'gap:15px;">{list_html}</div>'
        # agent
        f'<div style="position:relative;z-index:1;margin-top:auto;padding-top:24px;'
        f'font-size:13px;letter-spacing:0.18em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};">'
        f'{safe(a.get("name", "Agent Name"))} &nbsp;&middot;&nbsp; Park Regency</div>'
        f'{_brand_bar(COLORS["forest"], POST_W)}'
        f'</div>'
    )


def _post_relationships(a: dict) -> str:
    """Post 16 — Relationships First (cream bg, pull-quote)."""
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["cream"]};'
        f'color:{COLORS["forest"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;align-items:center;justify-content:center;'
        f'padding:80px;text-align:center;position:relative;overflow:hidden;'
        f'border:1px solid {COLORS["creamDark"]};">'
        # label
        f'<div style="font-size:13px;letter-spacing:0.35em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:26px;">The Park Regency Philosophy</div>'
        # open quote
        f'<div style="font-family:{FONTS["body"]};font-size:90px;color:{COLORS["sage"]};'
        f'line-height:0.5;margin-bottom:28px;">&ldquo;</div>'
        # quote
        f'<div style="font-family:{FONTS["body"]};font-size:27px;font-style:italic;'
        f'line-height:1.75;max-width:540px;color:{COLORS["forest"]};margin-bottom:22px;">'
        f'We are not in the business of transactions.<br>'
        f'We are in the business of relationships.</div>'
        # close quote
        f'<div style="font-family:{FONTS["body"]};font-size:90px;color:{COLORS["sage"]};'
        f'line-height:0.5;margin-bottom:26px;">&rdquo;</div>'
        f'<div style="width:44px;height:1px;background:{COLORS["sage"]};margin-bottom:20px;"></div>'
        # attribution
        f'<div style="font-size:12px;letter-spacing:0.25em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};">Park Regency &nbsp;&middot;&nbsp; Since 1974</div>'
        f'<div style="margin-top:18px;font-family:{FONTS["body"]};font-size:17px;'
        f'font-style:italic;color:{COLORS["sage"]};max-width:380px;line-height:1.6;">'
        f'Proud to represent a brokerage that puts people first</div>'
        f'<div style="margin-top:12px;font-size:13px;letter-spacing:0.18em;'
        f'text-transform:uppercase;color:{COLORS["sageDark"]};">'
        f'{safe(a.get("name", "Agent Name"))}</div>'
        f'{_brand_bar(COLORS["cream"], POST_W)}'
        f'</div>'
    )


def _post_local_roots(a: dict) -> str:
    """Post 17 — Rooted in the Community (sage bg, centered)."""
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["sage"]};'
        f'color:{COLORS["white"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;align-items:center;justify-content:center;'
        f'padding:80px;text-align:center;position:relative;overflow:hidden;">'
        # gradient overlays for depth
        f'<div style="position:absolute;inset:0;background:'
        f'linear-gradient(180deg,rgba(55,67,43,0.25) 0%,transparent 45%,'
        f'rgba(55,67,43,0.35) 100%);pointer-events:none;"></div>'
        f'<div style="position:relative;z-index:1;">'
        # label
        f'<div style="font-size:13px;letter-spacing:0.35em;text-transform:uppercase;'
        f'color:{COLORS["cream"]};margin-bottom:20px;">Community Roots</div>'
        # large number
        f'<div style="font-size:110px;font-weight:200;letter-spacing:0.04em;'
        f'line-height:0.85;color:{COLORS["cream"]};margin-bottom:18px;">50+</div>'
        # sub-label
        f'<div style="font-size:14px;font-weight:300;letter-spacing:0.3em;'
        f'text-transform:uppercase;margin-bottom:20px;">'
        f'Years of Local Market Knowledge</div>'
        f'<div style="width:44px;height:1px;background:{COLORS["cream"]};'
        f'opacity:0.5;margin:0 auto 22px;"></div>'
        # body
        f'<div style="font-family:{FONTS["body"]};font-size:20px;font-style:italic;'
        f'color:{COLORS["cream"]};max-width:440px;line-height:1.75;margin-bottom:30px;">'
        f'Local offices. Long-standing relationships. Insight no '
        f'online platform can replicate.</div>'
        # agent
        f'<div style="font-size:15px;font-weight:300;letter-spacing:0.2em;'
        f'text-transform:uppercase;">'
        f'{safe(a.get("name", "Agent Name"))}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:17px;font-style:italic;'
        f'color:rgba(241,235,223,0.8);margin-top:6px;">'
        f'{safe(a.get("title", "Real Estate Specialist"))}</div>'
        f'<div style="font-size:12px;letter-spacing:0.2em;text-transform:uppercase;'
        f'color:rgba(241,235,223,0.6);margin-top:6px;">Park Regency</div>'
        f'</div>'
        f'{_brand_bar(COLORS["sage"], POST_W)}'
        f'</div>'
    )


def _post_network(a: dict) -> str:
    """Post 18 — The Network Behind Your Success (forest bg, bordered list)."""
    items = [
        ("Access to Off-Market Listings",    "Private inventory beyond the MLS"),
        ("Exclusive Buyer Network",           "Qualified buyers actively seeking property"),
        ("Agent Referral Community",          "Trusted colleagues across the region"),
        ("Vendor & Contractor Connections",   "Vetted professionals at every price point"),
        ("Relocation & Investment Clients",   "Local and national referral pipeline"),
    ]
    list_html = ""
    for title_s, sub_s in items:
        list_html += (
            f'<div style="border-left:2px solid {COLORS["sage"]};padding-left:18px;'
            f'margin-bottom:18px;">'
            f'<div style="font-size:14px;font-weight:300;letter-spacing:0.15em;'
            f'text-transform:uppercase;margin-bottom:3px;">{safe(title_s)}</div>'
            f'<div style="font-family:{FONTS["body"]};font-size:16px;font-style:italic;'
            f'color:{COLORS["sageLight"]};">{safe(sub_s)}</div>'
            f'</div>'
        )
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;padding:70px 74px 80px;position:relative;overflow:hidden;">'
        f'{_vignette()}'
        # label
        f'<div style="position:relative;z-index:1;font-size:13px;letter-spacing:0.35em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};margin-bottom:10px;">'
        f'Park Regency Advantage</div>'
        # heading
        f'<div style="position:relative;z-index:1;font-size:29px;font-weight:300;'
        f'letter-spacing:0.15em;text-transform:uppercase;margin-bottom:26px;">'
        f'The Network Behind Your Success</div>'
        # list
        f'<div style="position:relative;z-index:1;">{list_html}</div>'
        # agent
        f'<div style="position:relative;z-index:1;margin-top:auto;padding-top:20px;'
        f'font-size:13px;letter-spacing:0.18em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};">'
        f'{safe(a.get("name", "Agent Name"))} &nbsp;&middot;&nbsp; Park Regency</div>'
        f'{_brand_bar(COLORS["forest"], POST_W)}'
        f'</div>'
    )


def _post_team(a: dict) -> str:
    """Post 19 — Your Career, Elevated (forest bg, 3-column benefit blocks)."""
    benefits = [
        ("Mentorship\n& Growth",
         "Seasoned agents and leadership invested in your success"),
        ("Shared Listings\n& Referrals",
         "Internal deal flow from a thriving agent community"),
        ("Collaborative\nCulture",
         "A real office where collaboration happens every day"),
    ]
    cols = ""
    for title_s, body_s in benefits:
        title_html = title_s.replace("\n", "<br>")
        cols += (
            f'<div style="flex:1;background:{COLORS["forestDark"]};padding:26px 20px;'
            f'border-radius:4px;display:flex;flex-direction:column;">'
            f'{_css_monogram(28, COLORS["sage"], 0.55)}'
            f'<div style="margin-top:14px;font-size:14px;font-weight:300;'
            f'letter-spacing:0.14em;text-transform:uppercase;line-height:1.3;'
            f'margin-bottom:10px;">{title_html}</div>'
            f'<div style="font-family:{FONTS["body"]};font-size:15px;font-style:italic;'
            f'color:{COLORS["sageLight"]};line-height:1.55;">{safe(body_s)}</div>'
            f'</div>'
        )
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;padding:70px 70px 80px;position:relative;overflow:hidden;">'
        f'{_vignette()}'
        # label
        f'<div style="position:relative;z-index:1;font-size:13px;letter-spacing:0.35em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};margin-bottom:10px;">'
        f'Park Regency Advantage</div>'
        # heading
        f'<div style="position:relative;z-index:1;font-size:30px;font-weight:300;'
        f'letter-spacing:0.15em;text-transform:uppercase;margin-bottom:26px;">'
        f'Your Career, Elevated</div>'
        # 3 blocks
        f'<div style="position:relative;z-index:1;display:flex;gap:14px;flex:1;">'
        f'{cols}</div>'
        # agent
        f'<div style="position:relative;z-index:1;margin-top:20px;font-size:13px;'
        f'letter-spacing:0.18em;text-transform:uppercase;color:{COLORS["sage"]};">'
        f'{safe(a.get("name", "Agent Name"))} &nbsp;&middot;&nbsp; Park Regency</div>'
        f'{_brand_bar(COLORS["forest"], POST_W)}'
        f'</div>'
    )


def _post_market_intel(a: dict) -> str:
    """Post 20 — Local Market Intelligence (cream bg, numbered pillars)."""
    pillars = [
        ("Deep Local Knowledge",
         "Pricing trends, neighborhood nuances, and off-market activity — "
         "knowledge built over decades in your market"),
        ("First-Hand Insight",
         "Real-time data from active transactions across our brokerage, "
         "not just public records"),
        ("Strategic Guidance",
         "Advice grounded in current conditions, not national headlines"),
    ]
    pillar_html = ""
    for i, (title_s, body_s) in enumerate(pillars):
        num = str(i + 1).zfill(2)
        pillar_html += (
            f'<div style="display:flex;gap:18px;align-items:flex-start;margin-bottom:26px;">'
            f'<div style="font-size:13px;font-weight:300;letter-spacing:0.2em;'
            f'color:{COLORS["sage"]};flex-shrink:0;padding-top:3px;">{num}</div>'
            f'<div>'
            f'<div style="font-size:14px;font-weight:400;letter-spacing:0.18em;'
            f'text-transform:uppercase;margin-bottom:5px;">{safe(title_s)}</div>'
            f'<div style="font-family:{FONTS["body"]};font-size:16px;font-style:italic;'
            f'color:{COLORS["sage"]};line-height:1.65;">{safe(body_s)}</div>'
            f'</div></div>'
        )
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["cream"]};'
        f'color:{COLORS["forest"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;padding:72px 74px 80px;position:relative;overflow:hidden;'
        f'border:1px solid {COLORS["creamDark"]};">'
        # label
        f'<div style="font-size:13px;letter-spacing:0.35em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:10px;">Park Regency Advantage</div>'
        # heading (two lines for visual weight)
        f'<div style="font-size:30px;font-weight:300;letter-spacing:0.15em;'
        f'text-transform:uppercase;margin-bottom:4px;">Local Market</div>'
        f'<div style="font-size:30px;font-weight:300;letter-spacing:0.15em;'
        f'text-transform:uppercase;margin-bottom:26px;">Intelligence</div>'
        f'<div style="width:44px;height:1px;background:{COLORS["sage"]};margin-bottom:28px;"></div>'
        # pillars
        f'{pillar_html}'
        # agent
        f'<div style="margin-top:auto;font-size:13px;letter-spacing:0.18em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};">'
        f'{safe(a.get("name", "Agent Name"))} &nbsp;&middot;&nbsp; Park Regency</div>'
        f'{_brand_bar(COLORS["cream"], POST_W)}'
        f'</div>'
    )


def _post_commitment(a: dict) -> str:
    """Post 21 — My Commitment to You (cream bg, headshot + bullet list)."""
    hs = _headshot_circle(a, 120, COLORS["creamDark"], COLORS["sage"], COLORS["sage"])
    commitments = [
        "Honest, transparent communication from day one",
        "Deep knowledge of your local market and its nuances",
        "Professional marketing backed by in-house support",
        "Your goals guide every decision I make",
        "A relationship that extends beyond the closing table",
    ]
    bullets = ""
    for c_text in commitments:
        bullets += (
            f'<div style="display:flex;align-items:flex-start;gap:14px;margin-bottom:14px;">'
            f'<div style="width:8px;height:8px;border:1px solid {COLORS["sage"]};'
            f'transform:rotate(45deg);flex-shrink:0;margin-top:6px;"></div>'
            f'<div style="font-family:{FONTS["body"]};font-size:19px;font-style:italic;'
            f'color:{COLORS["forest"]};line-height:1.5;">{safe(c_text)}</div>'
            f'</div>'
        )
    return (
        f'<div style="width:{POST_W}px;height:{POST_H}px;background:{COLORS["cream"]};'
        f'color:{COLORS["forest"]};font-family:{FONTS["headline"]};display:flex;'
        f'flex-direction:column;padding:64px 74px 80px;position:relative;overflow:hidden;'
        f'border:1px solid {COLORS["creamDark"]};">'
        # agent header row
        f'<div style="display:flex;align-items:center;gap:22px;margin-bottom:24px;">'
        f'{hs}'
        f'<div>'
        f'<div style="font-size:22px;font-weight:300;letter-spacing:0.18em;'
        f'text-transform:uppercase;">{safe(a.get("name", "Agent Name"))}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:17px;font-style:italic;'
        f'color:{COLORS["sage"]};margin-top:5px;">'
        f'{safe(a.get("title", "Real Estate Specialist"))}</div>'
        f'<div style="font-size:11px;letter-spacing:0.22em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-top:4px;">Park Regency</div>'
        f'</div></div>'
        # divider
        f'<div style="width:44px;height:1px;background:{COLORS["sage"]};margin-bottom:20px;"></div>'
        # label
        f'<div style="font-size:13px;letter-spacing:0.3em;text-transform:uppercase;'
        f'color:{COLORS["sage"]};margin-bottom:18px;">My Commitment to You</div>'
        # bullets
        f'<div>{bullets}</div>'
        f'{_brand_bar(COLORS["cream"], POST_W)}'
        f'</div>'
    )


# ---------------------------------------------------------------------------
# Map post number to renderer
# ---------------------------------------------------------------------------

# Map post number to renderer
POST_RENDERERS = {
    1:  ("welcome",        _post_welcome),
    2:  ("introduction",   _post_introduction),
    3:  ("why-pr",         _post_why_pr),
    4:  ("expertise",      _post_expertise),
    5:  ("area-spotlight",  _post_area_spotlight),
    6:  ("just-listed",     _post_just_listed),
    7:  ("open-house",      _post_open_house),
    8:  ("sold",            _post_sold),
    9:  ("testimonial",     _post_testimonial),
    10: ("market-update",   _post_market_update),
    11: ("announcement",    _post_announcement),
    12: ("fifty-years",     _post_fifty_years),
    13: ("real-office",     _post_real_office),
    14: ("marketing-dept",  _post_marketing_dept),
    15: ("print-dept",      _post_print_dept),
    16: ("relationships",   _post_relationships),
    17: ("local-roots",     _post_local_roots),
    18: ("network",         _post_network),
    19: ("team",            _post_team),
    20: ("market-intel",    _post_market_intel),
    21: ("commitment",      _post_commitment),
}

POST_TITLES = {
    1:  "Welcome to the Team",
    2:  "Agent Introduction",
    3:  "Why I Chose Park Regency",
    4:  "My Expertise",
    5:  "Market Area Spotlight",
    6:  "Just Listed",
    7:  "Open House",
    8:  "Sold / Under Contract",
    9:  "Client Testimonial",
    10: "Market Update",
    11: "Joining Announcement",
    12: "50 Years of Expertise",
    13: "Real Office. Real People.",
    14: "In-House Marketing",
    15: "In-House Print Department",
    16: "Relationships First",
    17: "Local Roots",
    18: "The Network",
    19: "Your Career, Elevated",
    20: "Market Intelligence",
    21: "My Commitment to You",
}


def generate_social_posts(agent: dict, out: Path):
    ig_dir = out / "social-posts" / "instagram"
    ig_dir.mkdir(parents=True, exist_ok=True)

    for num in range(1, 22):
        slug, renderer = POST_RENDERERS[num]
        fname = f"{num:02d}-{slug}-instagram.html"
        title = f"Post {num} — {POST_TITLES[num]} (Instagram)"
        html = html_shell(title, POST_W, POST_H, renderer(agent))
        (ig_dir / fname).write_text(html, encoding="utf-8")
        print(f"  + social-posts/instagram/{fname}")


# ---------------------------------------------------------------------------
# Cover images
# ---------------------------------------------------------------------------
FB_W, FB_H = 820, 312
LI_W, LI_H = 1584, 396


def _fb_cover(a: dict) -> str:
    name  = safe(a.get("name", "Agent Name"))
    title = safe(a.get("title", "Real Estate Specialist"))
    phone = safe(a.get("phone", ""))
    email = safe(a.get("email", ""))
    return (
        f'<div style="width:{FB_W}px;height:{FB_H}px;background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'align-items:center;justify-content:space-between;'
        f'padding:0 60px;position:relative;overflow:hidden;">'
        # watermark — white-on-transparent, very subtle at 4% opacity
        f'<div style="position:absolute;right:-20px;top:-20px;opacity:0.04;">'
        f'<img src="{LOGOS["monogramDark"]}" style="width:340px;height:340px;" /></div>'
        # left group: logo + name/title stacked
        f'<div style="display:flex;align-items:center;gap:28px;min-width:0;flex:1;">'
        f'<img src="{LOGOS["monogramDark"]}" style="height:72px;width:72px;'
        f'opacity:0.9;flex-shrink:0;" />'
        f'<div style="min-width:0;">'
        f'<div style="font-size:26px;font-weight:300;letter-spacing:0.18em;'
        f'text-transform:uppercase;white-space:nowrap;">{name}</div>'
        f'<div style="font-size:12px;font-weight:300;letter-spacing:0.18em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};margin-top:5px;white-space:nowrap;">'
        f'{title} &nbsp;|&nbsp; Park Regency</div>'
        f'</div></div>'
        # right group: contact info, separated with gap
        f'<div style="text-align:right;flex-shrink:0;margin-left:40px;">'
        f'<div style="font-size:12px;letter-spacing:0.16em;text-transform:uppercase;'
        f'color:{COLORS["sageLight"]};">{phone}</div>'
        f'<div style="font-size:12px;letter-spacing:0.16em;text-transform:lowercase;'
        f'color:{COLORS["sageLight"]};margin-top:5px;">{email}</div>'
        f'</div>'
        f'</div>'
    )


def _li_banner(a: dict) -> str:
    title = safe(a.get("title", "Real Estate Specialist"))
    return (
        f'<div style="width:{LI_W}px;height:{LI_H}px;background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};font-family:{FONTS["headline"]};display:flex;'
        f'align-items:center;justify-content:center;position:relative;overflow:hidden;">'
        # watermark left — white-on-transparent, very subtle at 4% opacity
        f'<div style="position:absolute;left:60px;top:50%;transform:translateY(-50%);opacity:0.04;">'
        f'<img src="{LOGOS["monogramDark"]}" style="width:350px;height:350px;" /></div>'
        # center
        f'<div style="text-align:center;position:relative;z-index:1;">'
        f'<img src="{LOGOS["monogramDark"]}" style="height:100px;width:100px;'
        f'opacity:0.9;display:block;margin:0 auto 14px;" />'
        f'<div style="font-size:14px;font-weight:300;letter-spacing:0.25em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};">{title}</div>'
        f'</div>'
        # bottom-right
        f'<div style="position:absolute;bottom:20px;right:60px;font-size:10px;'
        f'letter-spacing:0.15em;text-transform:uppercase;color:{COLORS["sage"]};">'
        f'parkregency.com</div>'
        f'</div>'
    )


def generate_covers(agent: dict, out: Path):
    covers_dir = out / "covers"
    covers_dir.mkdir(parents=True, exist_ok=True)

    html = html_shell("Facebook Cover", FB_W, FB_H, _fb_cover(agent))
    (covers_dir / "fb-cover.html").write_text(html, encoding="utf-8")
    print(f"  + covers/fb-cover.html")

    html = html_shell("LinkedIn Banner", LI_W, LI_H, _li_banner(agent))
    (covers_dir / "li-banner.html").write_text(html, encoding="utf-8")
    print(f"  + covers/li-banner.html")


# ---------------------------------------------------------------------------
# Email signature (table-based for email client compatibility)
# ---------------------------------------------------------------------------
SIG_W, SIG_H = 600, 120


def _email_sig(a: dict) -> str:
    name    = safe(a.get("name", "Agent Name"))
    title   = safe(a.get("title", "Real Estate Specialist"))
    phone   = safe(a.get("phone", "(000) 000-0000"))
    email_v = a.get("email", "agent@parkregency.com")
    lic     = safe(a.get("license", "DRE #00000000"))
    return (
        f'<div style="width:{SIG_W}px;height:{SIG_H}px;display:flex;align-items:center;">'
        f'<table cellpadding="0" cellspacing="0" border="0" '
        f'style="font-family:{FONTS["email"]};background:{COLORS["forest"]};'
        f'color:{COLORS["cream"]};line-height:1.5;">'
        f'<tr>'
        # logo cell — padded inside green background
        f'<td style="padding:20px 22px 20px 24px;border-right:1px solid {COLORS["sage"]};'
        f'vertical-align:middle;">'
        f'<img src="{LOGOS["monogramDark"]}" width="62" height="62" '
        f'alt="Park Regency" style="display:block;" /></td>'
        # text cell
        f'<td style="padding:20px 28px 20px 22px;vertical-align:middle;">'
        f'<div style="font-size:15px;font-weight:700;color:{COLORS["cream"]};'
        f'letter-spacing:0.5px;margin-bottom:2px;">{name}</div>'
        f'<div style="font-size:10px;color:{COLORS["sage"]};text-transform:uppercase;'
        f'letter-spacing:1.5px;margin-bottom:8px;">{title}&nbsp;&nbsp;|&nbsp;&nbsp;Park Regency</div>'
        f'<div style="font-size:12px;color:{COLORS["sageLight"]};">'
        f'<span>{phone}</span>&nbsp;&nbsp;|&nbsp;&nbsp;'
        f'<a href="mailto:{safe(email_v)}" style="color:{COLORS["sageLight"]};'
        f'text-decoration:none;">{safe(email_v)}</a></div>'
        f'<div style="font-size:10px;color:{COLORS["sageDark"]};margin-top:3px;">{lic}</div>'
        f'</td></tr></table></div>'
    )


def _email_sig_raw_html(a: dict) -> str:
    """Return just the inner table HTML (no wrapper div, no html_shell) for clipboard copy."""
    name    = safe(a.get("name", "Agent Name"))
    title   = safe(a.get("title", "Real Estate Specialist"))
    phone   = safe(a.get("phone", "(000) 000-0000"))
    email_v = a.get("email", "agent@parkregency.com")
    lic     = safe(a.get("license", "DRE #00000000"))
    return (
        f'<table cellpadding="0" cellspacing="0" border="0" '
        f'style="font-family:Arial,Helvetica,sans-serif;'
        f'background:{COLORS["forest"]};color:{COLORS["cream"]};line-height:1.5;">'
        f'<tr>'
        f'<td style="padding:20px 22px 20px 24px;border-right:1px solid {COLORS["sage"]};'
        f'vertical-align:middle;">'
        f'<img src="{LOGOS["monogramDark"]}" width="62" height="62" '
        f'alt="Park Regency" style="display:block;" /></td>'
        f'<td style="padding:20px 28px 20px 22px;vertical-align:middle;">'
        f'<div style="font-size:15px;font-weight:700;color:{COLORS["cream"]};'
        f'letter-spacing:0.5px;margin-bottom:2px;">{name}</div>'
        f'<div style="font-size:10px;color:{COLORS["sage"]};text-transform:uppercase;'
        f'letter-spacing:1.5px;margin-bottom:8px;">{title}&nbsp;&nbsp;|&nbsp;&nbsp;Park Regency</div>'
        f'<div style="font-size:12px;color:{COLORS["sageLight"]};">'
        f'<span>{phone}</span>&nbsp;&nbsp;|&nbsp;&nbsp;'
        f'<a href="mailto:{safe(email_v)}" style="color:{COLORS["sageLight"]};'
        f'text-decoration:none;">{safe(email_v)}</a></div>'
        f'<div style="font-size:10px;color:{COLORS["sageDark"]};margin-top:3px;">{lic}</div>'
        f'</td></tr></table>'
    )


def generate_email_signature(agent: dict, out: Path):
    sig_dir = out / "email-signature"
    sig_dir.mkdir(parents=True, exist_ok=True)

    html = html_shell("Email Signature", SIG_W, SIG_H, _email_sig(agent),
                       use_google_fonts=False)
    (sig_dir / "signature.html").write_text(html, encoding="utf-8")
    print(f"  + email-signature/signature.html")


# ---------------------------------------------------------------------------
# Captions & copy markdown
# ---------------------------------------------------------------------------

# Captions mirror the JS posts.js exactly — kept here to avoid a Node dependency.
CAPTION_TEMPLATES = [
    {
        "number": 1, "id": "welcome",
        "title": "Welcome to the Team", "category": "onboarding",
        "voice": "company",
        "caption": (
            "We are thrilled to welcome {name} to the Park Regency family as our "
            "newest {title}. With deep expertise in {specialties}, {firstName} brings "
            "a wealth of knowledge and a commitment to exceptional service that "
            "perfectly embodies the Park Regency standard.\n\n"
            "Please join us in welcoming {firstName} to the team. We look forward to "
            "the remarkable journey ahead.\n\n"
            "Connect with {firstName} today:\n{phone} | {email}"
        ),
        "hashtags": (
            "#ParkRegency #NewAgent #WelcomeToTheTeam #LuxuryRealEstate "
            "#RealEstateTeam #NewBeginnings #RealEstateAgent #LuxuryHomes "
            "#DreamTeam #RealEstateProfessional #JoinTheTeam #LuxuryLiving "
            "#PropertyExperts #RealEstateLife #EliteRealEstate"
        ),
        "tip": (
            "Post on a Tuesday or Wednesday between 10-11am for maximum engagement. "
            "Tag the agent's personal account to boost reach."
        ),
    },
    {
        "number": 2, "id": "introduction",
        "title": "Agent Introduction", "category": "onboarding",
        "voice": "agent",
        "caption": (
            "I am incredibly excited to announce that I have joined Park Regency as "
            "a {title}. This is a milestone moment in my career, and I could not be "
            "more honored to be part of a brokerage that stands for excellence, "
            "integrity, and unparalleled service.\n\n"
            "Specializing in {specialties} across {areas}, I am ready to bring my "
            "passion and expertise to help you find your perfect property or achieve "
            "the best value for your home.\n\n"
            "Let us connect. Your real estate journey starts here.\n"
            "{phone} | {email}"
        ),
        "hashtags": (
            "#ExcitedToAnnounce #ParkRegency #RealEstateAgent #NewChapter "
            "#{firstName}RealEstate #LuxuryRealEstate #HomeBuying #HomeSelling "
            "#RealEstateExpert #PropertySpecialist #DreamHome #RealEstateGoals "
            "#LuxuryListings #TopAgent #RealEstateLife"
        ),
        "tip": (
            "This is the agent's first post from their account. Ensure their profile "
            "bio is updated with Park Regency branding before posting."
        ),
    },
    {
        "number": 3, "id": "why-pr",
        "title": "Why I Chose Park Regency", "category": "onboarding",
        "voice": "agent",
        "caption": (
            "People ask me why I chose Park Regency, and the answer is simple: "
            "excellence is not just a word here, it is a standard.\n\n"
            "From the moment I walked through the doors, I knew this was where I "
            "belonged. A brokerage that values quality over quantity, that prioritizes "
            "relationships over transactions, and that empowers its agents to deliver "
            "truly extraordinary results.\n\n"
            "I am proud to represent Park Regency and everything it stands for.\n\n"
            "{phone} | {email}"
        ),
        "hashtags": (
            "#ParkRegency #WhyParkRegency #RealEstateExcellence #LuxuryBrokerage "
            "#AgentLife #RealEstateCareer #LuxuryRealEstate #PremiumService "
            "#RealEstateValues #BrokerageLife #EliteAgent #RealEstateJourney "
            "#Professionalism #QualityService #RealEstateStandards"
        ),
        "tip": (
            "Encourage the agent to personalize this caption with their own authentic "
            "story. Personal narratives get 2-3x more engagement than generic posts."
        ),
    },
    {
        "number": 4, "id": "expertise",
        "title": "My Expertise", "category": "onboarding",
        "voice": "agent",
        "caption": (
            "Real estate is more than buying and selling properties. It is about "
            "understanding your vision, your lifestyle, and your future.\n\n"
            "As a {title} with Park Regency, I specialize in:\n\n"
            "{specialties}\n\n"
            "Serving: {areas}\n\n"
            "Whether you are searching for your dream home, looking to invest, or "
            "ready to make your next move, I am here to guide you every step of the "
            "way.\n\n"
            "Let us start a conversation.\n{phone} | {email}"
        ),
        "hashtags": (
            "#RealEstateExpert #{firstName}RealEstate #ParkRegency "
            "#LuxurySpecialist #HomeBuying #HomeSelling #RealEstateInvesting "
            "#PropertyExpert #{areas} #LuxuryHomes #DreamHome "
            "#RealEstateServices #PersonalizedService #TopProducer #RealEstateGoals"
        ),
        "tip": (
            "Great time to use Instagram carousel format: slide 1 = this graphic, "
            "slides 2-4 = photos of properties in their specialty areas."
        ),
    },
    {
        "number": 5, "id": "area-spotlight",
        "title": "Market Area Spotlight", "category": "onboarding",
        "voice": "agent",
        "caption": (
            "There is a reason {areas} continues to be one of the most sought-after "
            "markets, and I am proud to call it my specialty.\n\n"
            "From the tree-lined streets to the world-class amenities, this community "
            "offers a lifestyle that is truly unmatched. As your local Park Regency "
            "expert, I have the insight and connections to help you find the perfect "
            "place to call home.\n\n"
            "Curious about the market? Let us talk.\n{phone} | {email}"
        ),
        "hashtags": (
            "#{areas} #LocalExpert #ParkRegency #LuxuryLiving #RealEstateMarket "
            "#CommunitySpotlight #NeighborhoodGuide #HomeBuyers #LuxuryLifestyle "
            "#RealEstateInsights #MarketUpdate #DreamNeighborhood #PropertySearch "
            "#LocalRealEstate #CommunityLiving"
        ),
        "tip": (
            "Replace the placeholder with a stunning local area photo. Golden hour "
            "shots of the neighborhood perform best. Add location tag for local "
            "discoverability."
        ),
    },
    {
        "number": 6, "id": "just-listed",
        "title": "Just Listed", "category": "template",
        "voice": "agent",
        "caption": (
            "Just Listed | [Address]\n\n"
            "[Beds] Bed | [Baths] Bath | [SqFt] Sq Ft\n"
            "Offered at $[Price]\n\n"
            "[2-3 sentences describing the property highlights, unique features, and "
            "lifestyle appeal.]\n\n"
            "Schedule your private showing today.\n"
            "{phone} | {email}\n\n"
            "{name} | {title}\nPark Regency"
        ),
        "hashtags": (
            "#JustListed #ParkRegency #LuxuryListing #NewListing #ForSale "
            "#LuxuryHome #DreamHome #RealEstate #PropertyForSale #HomeTour "
            "#LuxuryLiving #OpenHouse #HomeDesign #RealEstateAgent #LuxuryProperty"
        ),
        "tip": (
            "Use the best exterior or hero interior photo. Post within 24 hours of "
            "MLS listing going live. Add the property address as your location tag."
        ),
    },
    {
        "number": 7, "id": "open-house",
        "title": "Open House", "category": "template",
        "voice": "agent",
        "caption": (
            "Open House This Weekend\n\n"
            "[Address]\n"
            "[Day], [Date] | [Time] - [Time]\n\n"
            "[Beds] Bed | [Baths] Bath | [SqFt] Sq Ft\n"
            "Offered at $[Price]\n\n"
            "Come experience this remarkable [property type] in person. "
            "[1-2 sentences about what makes it special.]\n\n"
            "See you there.\n{name} | Park Regency\n{phone}"
        ),
        "hashtags": (
            "#OpenHouse #ParkRegency #OpenHouseWeekend #LuxuryOpenHouse #HomeTour "
            "#RealEstate #ForSale #ComeVisit #DreamHome #LuxuryLiving #PropertyTour "
            "#HouseHunting #WeekendOpenHouse #RealEstateAgent #HomeShowcase"
        ),
        "tip": (
            "Post 2-3 days before the open house, then again the morning of. "
            "Stories with countdown stickers drive attendance. "
            "Add property address as location."
        ),
    },
    {
        "number": 8, "id": "sold",
        "title": "Sold", "category": "template",
        "voice": "agent",
        "caption": (
            "SOLD | [Address]\n\n"
            "Another dream home, another satisfied client. It is an honor to help my "
            "clients achieve their real estate goals, and this closing is no "
            "exception.\n\n"
            "[Optional: 1-2 sentences about the journey or client experience.]\n\n"
            "Thinking about making your next move? Let us make it happen together.\n"
            "{phone} | {email}\n\n"
            "{name} | {title}\nPark Regency"
        ),
        "hashtags": (
            "#Sold #JustSold #ParkRegency #ClosingDay #RealEstateSuccess "
            "#DreamHomeAchieved #HappyClients #RealEstateAgent #LuxurySold "
            "#ClosedDeal #HomeSold #ClientSuccess #RealEstateWins #TopAgent "
            "#LuxuryRealEstate"
        ),
        "tip": (
            "Sold posts are your best social proof. If clients consent, tag them and "
            "add a brief testimonial. These posts consistently get the highest "
            "engagement."
        ),
    },
    {
        "number": 9, "id": "testimonial",
        "title": "Client Testimonial", "category": "template",
        "voice": "client",
        "caption": (
            "Nothing means more than hearing from a happy client.\n\n"
            '"[Client testimonial quote - 2-3 sentences about their experience '
            'working with you.]"\n\n'
            "-- [Client Name]\n\n"
            "Every client deserves an exceptional experience. If you are ready to "
            "work with someone who truly cares about your goals, let us connect.\n"
            "{phone} | {email}\n\n"
            "{name} | {title}\nPark Regency"
        ),
        "hashtags": (
            "#ClientTestimonial #HappyClients #ParkRegency #FiveStarService "
            "#RealEstateReview #ClientLove #Testimonial #RealEstateAgent "
            "#TrustedAdvisor #ClientFirst #RealEstateExcellence #HomeOwner "
            "#SatisfiedClients #LuxuryService #RealEstateLife"
        ),
        "tip": (
            "Ask clients for testimonials at closing while emotions are high. "
            "Video testimonials on Reels/Stories outperform static posts by 3x."
        ),
    },
    {
        "number": 10, "id": "market-update",
        "title": "Market Update", "category": "template",
        "voice": "agent",
        "caption": (
            "{areas} Market Update | [Month Year]\n\n"
            "Median Sale Price: $[Price]\n"
            "Avg Days on Market: [Days]\n"
            "Active Listings: [Number]\n"
            "Sold This Month: [Number]\n\n"
            "The numbers tell a story, but understanding what they mean for your "
            "specific situation requires a conversation. Whether you are buying, "
            "selling, or simply staying informed, I am here to provide the clarity "
            "you need.\n\n"
            "Let us discuss your strategy.\n{phone} | {email}\n\n"
            "{name} | Park Regency"
        ),
        "hashtags": (
            "#MarketUpdate #RealEstateMarket #ParkRegency #{areas}RealEstate "
            "#MarketStats #RealEstateData #HomeBuyers #HomeSellers #MarketTrends "
            "#RealEstateInsights #PropertyMarket #LuxuryMarket #RealEstateNews "
            "#LocalMarket #HousingMarket"
        ),
        "tip": (
            "Post market updates on the 1st or 2nd of each month. Carousel format "
            "works great: slide 1 = headline graphic, slides 2-4 = individual stat "
            "breakdowns."
        ),
    },
    # ── Park Regency Benefits Series (11-21) ────────────────────────────────
    {
        "number": 11, "id": "announcement",
        "title": "Joining Announcement", "category": "benefits",
        "voice": "agent",
        "caption": (
            "The news is official — I have joined Park Regency, and I could not be more proud.\n\n"
            "This is not just a career move. It is a commitment to bringing my clients access "
            "to an extraordinary level of service, resources, and expertise. Park Regency's "
            "reputation in {areas} is built on decades of trust, and I am honored to carry "
            "that forward.\n\n"
            "If you are thinking about buying or selling, I would love to be your guide.\n"
            "{phone} | {email}"
        ),
        "hashtags": (
            "#ParkRegency #OfficiallyJoined #BigNews #NewChapter #RealEstateAnnouncement "
            "#LuxuryRealEstate #{areas}RealEstate #TopAgent #RealEstateAgent #NewBeginnings "
            "#EliteRealEstate #LuxuryBrokerage #RealEstateProfessional #CareerMove "
            "#ProudToRepresent"
        ),
        "tip": (
            "Post this the day your affiliation goes live. Tag Park Regency's account "
            "to reach their audience. Use Stories with a countdown leading up to the announcement."
        ),
    },
    {
        "number": 12, "id": "fifty-years",
        "title": "50 Years of Expertise", "category": "benefits",
        "voice": "agent",
        "caption": (
            "50 years. That is not just a number — it is a track record.\n\n"
            "When I joined Park Regency, I chose a brokerage with deeper roots in this market "
            "than any other. Five decades of local relationships, market knowledge, and closed "
            "transactions means my clients benefit from insights and access that simply cannot "
            "be replicated.\n\n"
            "Ready to experience the difference? Let us connect.\n"
            "{phone} | {email}\n\n"
            "{name} | Park Regency"
        ),
        "hashtags": (
            "#ParkRegency #50Years #LegacyBrokerage #LocalExpert #RealEstateExperience "
            "#Est1974 #TrustAndExpertise #LuxuryRealEstate #MarketKnowledge #TopBrokerage "
            "#RealEstateHistory #LocalRoots #DecadesOfExcellence #RealEstateExpert "
            "#CommunityTrust"
        ),
        "tip": (
            "This is a strong brand authority post. Pair it with a reel or carousel "
            "highlighting Park Regency milestones to drive saves and shares."
        ),
    },
    {
        "number": 13, "id": "real-office",
        "title": "Real Office. Real People.", "category": "benefits",
        "voice": "agent",
        "caption": (
            "There is something to be said for a real office with real people in it.\n\n"
            "In a world of virtual brokerages and faceless platforms, Park Regency remains "
            "exactly what real estate should be — personal, local, and present. Our physical "
            "office is where strategy is built, questions are answered, and clients are truly "
            "taken care of.\n\n"
            "Stop by. We would love to meet you.\n"
            "{phone} | {email}\n\n"
            "{name} | Park Regency"
        ),
        "hashtags": (
            "#ParkRegency #RealOffice #RealPeople #LocalBrokerage #PersonalService "
            "#NotAnEBrokerage #RealEstateExperience #CommunityPresence #LuxuryRealEstate "
            "#InPersonService #TrustedAdvisor #RealEstateAgent #{areas} #BrickAndMortar "
            "#RelationshipDriven"
        ),
        "tip": (
            "Strong contrast post against e-brokerage culture. Great for LinkedIn. "
            "Consider a photo of the actual office exterior or lobby for authenticity."
        ),
    },
    {
        "number": 14, "id": "marketing-dept",
        "title": "In-House Marketing", "category": "benefits",
        "voice": "agent",
        "caption": (
            "When you list with me, you get more than an agent — "
            "you get an entire marketing department behind you.\n\n"
            "Park Regency's in-house marketing team handles professional photography, "
            "custom print materials, digital campaigns, and social media strategy. "
            "Every listing gets the full package, executed at a level most brokerages "
            "simply cannot match.\n\n"
            "Curious what that looks like for your property? Let us talk.\n"
            "{phone} | {email}\n\n"
            "{name} | {title} | Park Regency"
        ),
        "hashtags": (
            "#ParkRegency #InHouseMarketing #ListingMarketing #ProfessionalPhotography "
            "#RealEstateMarketing #LuxuryListing #FullServiceBrokerage #MarketingExcellence "
            "#HomeSelling #LuxuryRealEstate #RealEstateAgent #PropertyMarketing "
            "#DigitalMarketing #PrintMarketing #SellWithStyle"
        ),
        "tip": (
            "This post answers the seller's #1 question: 'What will you do to market my home?' "
            "Pin it to your Instagram profile or highlight it in your listing presentation."
        ),
    },
    {
        "number": 15, "id": "print-dept",
        "title": "In-House Print Department", "category": "benefits",
        "voice": "agent",
        "caption": (
            "Details matter in luxury real estate — and that includes every piece of "
            "print in your marketing package.\n\n"
            "Park Regency's in-house print department produces custom brochures, flyers, "
            "postcards, signage, and more — all designed to reflect the quality of the "
            "property and the standard of the brand. Fast turnaround, premium materials, "
            "no outsourcing.\n\n"
            "Your listing deserves to look exceptional.\n"
            "{phone} | {email}\n\n"
            "{name} | Park Regency"
        ),
        "hashtags": (
            "#ParkRegency #InHousePrinting #LuxuryMarketing #PrintMarketing "
            "#PropertyBrochure #ListingFlyer #RealEstateMarketing #PremiumPrint "
            "#LuxuryRealEstate #HomeSelling #RealEstateAgent #QualityMatters "
            "#BrandExcellence #FullService #ProfessionalMarketing"
        ),
        "tip": (
            "Photograph actual printed materials — brochures, folders, flyers — and "
            "post as a carousel alongside this graphic for maximum credibility."
        ),
    },
    {
        "number": 16, "id": "relationships",
        "title": "Relationships First", "category": "benefits",
        "voice": "agent",
        "caption": (
            "Real estate done right is not about closing deals — "
            "it is about building lasting relationships.\n\n"
            "At Park Regency, we have spent five decades earning the trust of this "
            "community. And that philosophy shapes everything I do as your agent. "
            "I am invested in your outcome, not just your transaction.\n\n"
            "If you are looking for a real estate partner you can count on for the "
            "long term, I would be honored to earn that trust.\n"
            "{phone} | {email}\n\n"
            "{name} | {title} | Park Regency"
        ),
        "hashtags": (
            "#ParkRegency #RelationshipsFirst #RealEstatePhilosophy #TrustedAdvisor "
            "#LongTermRelationships #ClientFirst #RealEstateAgent #LuxuryRealEstate "
            "#CommunityTrust #AuthenticService #MoreThanTransactions #RealEstateValues "
            "#ClientCare #PersonalizedService #PeopleFirst"
        ),
        "tip": (
            "High-engagement philosophy posts. Ask a question in your caption: "
            "'What matters most to you when choosing an agent?' to spark conversation."
        ),
    },
    {
        "number": 17, "id": "local-roots",
        "title": "Local Roots", "category": "benefits",
        "voice": "agent",
        "caption": (
            "There is no substitute for local knowledge — and Park Regency has "
            "spent 50+ years building it.\n\n"
            "When you work with me, you are working with an agent backed by a brokerage "
            "that has deep, lasting roots in {areas}. That means neighborhood insights, "
            "off-market opportunities, and relationships that give you a genuine edge.\n\n"
            "Let your next move be guided by someone who truly knows this market.\n"
            "{phone} | {email}\n\n"
            "{name} | Park Regency"
        ),
        "hashtags": (
            "#ParkRegency #LocalExpert #{areas} #LocalRoots #CommunityKnowledge "
            "#NeighborhoodExpert #LocalMarket #RealEstateExpert #LuxuryRealEstate "
            "#MarketInsight #50YearsStrong #OffMarket #LocalConnections #RealEstateAgent "
            "#TrustYourLocalExpert"
        ),
        "tip": (
            "Add a location tag for maximum local discoverability. "
            "Pair with a neighborhood aerial or landmark photo as a background."
        ),
    },
    {
        "number": 18, "id": "network",
        "title": "The Network", "category": "benefits",
        "voice": "agent",
        "caption": (
            "One of the most valuable things I can offer you as your agent is not "
            "just my expertise — it is the network behind me.\n\n"
            "Through Park Regency, I have access to off-market listings, a broad buyer "
            "network, trusted vendors, and colleagues who share listings and referrals. "
            "This network has been built over 50 years and it works for you from day one.\n\n"
            "Ready to tap into the most connected team in the market?\n"
            "{phone} | {email}\n\n"
            "{name} | {title} | Park Regency"
        ),
        "hashtags": (
            "#ParkRegency #RealEstateNetwork #OffMarket #ExclusiveListings #BuyerNetwork "
            "#RealEstateConnections #LuxuryRealEstate #MarketAccess #TopBrokerage "
            "#RealEstateAgent #VendorNetwork #ReferralNetwork #LocalNetwork "
            "#ConnectedAgent #MarketInsider"
        ),
        "tip": (
            "This post speaks directly to both buyers (off-market access) and sellers "
            "(buyer network). Boost this one — it demonstrates concrete value to clients."
        ),
    },
    {
        "number": 19, "id": "team",
        "title": "Your Career, Elevated", "category": "benefits",
        "voice": "agent",
        "caption": (
            "Choosing the right brokerage means your career grows as fast as your hard work.\n\n"
            "At Park Regency, I am surrounded by experienced mentors, a collaborative culture, "
            "and real internal deal flow — not just a logo and a desk. The result is better "
            "service for my clients and a career built on a real foundation.\n\n"
            "Considering a brokerage change? I would love to share what this move has meant.\n"
            "{phone} | {email}\n\n"
            "{name} | Park Regency"
        ),
        "hashtags": (
            "#ParkRegency #RealEstateCareer #AgentLife #BrokerageLife #CareerGrowth "
            "#RealEstateMentorship #TopBrokerage #CollaborativeCulture #RealEstateAgent "
            "#AgentSuccess #JoinOurTeam #RealEstateProfessional #BrokerageChange "
            "#CareerElevated #LuxuryRealEstate"
        ),
        "tip": (
            "This post can recruit future agents while demonstrating your commitment "
            "to growth. Great for LinkedIn where other agents will see it."
        ),
    },
    {
        "number": 20, "id": "market-intel",
        "title": "Market Intelligence", "category": "benefits",
        "voice": "agent",
        "caption": (
            "Market data is everywhere. What matters is knowing what it actually means "
            "in your neighborhood, on your street.\n\n"
            "As a Park Regency agent, I bring 50 years of institutional knowledge to "
            "every conversation — combined with real-time insights from active "
            "transactions across our brokerage. This is not information you will find "
            "in a public report.\n\n"
            "Ready to make a smart move? Let me walk you through the numbers.\n"
            "{phone} | {email}\n\n"
            "{name} | {title} | Park Regency"
        ),
        "hashtags": (
            "#ParkRegency #MarketIntelligence #RealEstateData #LocalMarketExpert "
            "#MarketInsights #RealEstateKnowledge #HomeBuying #HomeSelling "
            "#LuxuryRealEstate #RealEstateAgent #DataDriven #MarketAnalysis "
            "#PropertyInsights #{areas}RealEstate #SmartRealEstate"
        ),
        "tip": (
            "Pair this with a real stat from the current market — even one number "
            "makes the post feel timely and expert. Great for a monthly cadence."
        ),
    },
    {
        "number": 21, "id": "commitment",
        "title": "My Commitment to You", "category": "benefits",
        "voice": "agent",
        "caption": (
            "Real estate is one of the most significant decisions of your life. "
            "You deserve an agent who treats it that way.\n\n"
            "My commitment to you goes beyond finding a home or getting an offer "
            "accepted. It is about honesty, preparation, local knowledge, and a "
            "relationship built on trust.\n\n"
            "{firstName} is proud to represent Park Regency — a brokerage where that "
            "standard is not just expected, it is built into everything we do.\n\n"
            "Let us work together.\n{phone} | {email}"
        ),
        "hashtags": (
            "#ParkRegency #MyCommitment #RealEstateAgent #ClientFirst #HonestAgent "
            "#TrustedAdvisor #RealEstateExcellence #LuxuryRealEstate #HomeBuying "
            "#HomeSelling #AgentYouCanTrust #RealEstateProfessional #PersonalService "
            "#CommittedToYou #RealEstateGoals"
        ),
        "tip": (
            "Authentic and personal — this works especially well as a Reel where "
            "you speak directly to camera. Save the graphic for the feed post and "
            "pair it with a video Story."
        ),
    },
]


def generate_captions(agent: dict, out: Path):
    name = agent.get("name", "Agent Name")
    first = agent_first(agent)
    date_str = datetime.now().strftime("%B %d, %Y")

    lines = [
        f"# Park Regency -- Social Media Content Package",
        f"## {name}",
        f"Generated: {date_str}",
        "",
        "---",
        "",
    ]

    # Onboarding posts (1-5)
    lines.append("## Onboarding Posts (1-5)")
    lines.append(
        f"These posts introduce {first} to your audience. "
        f"Post in order over the first 1-2 weeks."
    )
    lines.append("")

    for post in CAPTION_TEMPLATES:
        if post["category"] != "onboarding":
            continue
        caption  = fill_caption(post["caption"], agent)
        hashtags = fill_caption(post["hashtags"], agent)
        voice_label = "Company account" if post["voice"] == "company" else "Agent account"
        n = post["number"]

        lines.append(f"### Post {n}: {post['title']}")
        lines.append(f"**Voice:** {voice_label}")
        lines.append(
            f"**Graphic file:** `{n:02d}-{post['id']}-instagram.html` "
            f"(open in browser, screenshot at 1080x1080)"
        )
        lines.append("")
        lines.append("**Caption:**")
        lines.append(caption)
        lines.append("")
        lines.append("**Hashtags:**")
        lines.append(hashtags)
        lines.append("")
        lines.append(f"**Posting tip:** {post['tip']}")
        lines.append("")
        lines.append("---")
        lines.append("")

    # Template posts (6-10)
    lines.append("## Reusable Templates (6-10)")
    lines.append(
        "These are ongoing templates. Fill in the [bracketed] fields for each use."
    )
    lines.append("")

    for post in CAPTION_TEMPLATES:
        if post["category"] != "template":
            continue
        caption  = fill_caption(post["caption"], agent)
        hashtags = fill_caption(post["hashtags"], agent)
        if post["voice"] == "company":
            voice_label = "Company account"
        elif post["voice"] == "client":
            voice_label = "Client voice"
        else:
            voice_label = "Agent account"
        n = post["number"]

        lines.append(f"### Post {n}: {post['title']}")
        lines.append(f"**Voice:** {voice_label}")
        lines.append(
            f"**Graphic file:** `{n:02d}-{post['id']}-instagram.html` "
            f"(open in browser, screenshot at 1080x1080)"
        )
        lines.append("")
        lines.append("**Caption (fill in [brackets]):**")
        lines.append(caption)
        lines.append("")
        lines.append("**Hashtags:**")
        lines.append(hashtags)
        lines.append("")
        lines.append(f"**Posting tip:** {post['tip']}")
        lines.append("")
        lines.append("---")
        lines.append("")

    # Benefits series (11-21)
    lines.append("## Park Regency Benefits Series (11–21)")
    lines.append(
        "Use these posts across weeks 3–8 following onboarding to position "
        f"{first} as a Park Regency expert and highlight the brokerage's advantages. "
        "Each post can also be reused periodically throughout the year."
    )
    lines.append("")

    for post in CAPTION_TEMPLATES:
        if post["category"] != "benefits":
            continue
        caption  = fill_caption(post["caption"], agent)
        hashtags = fill_caption(post["hashtags"], agent)
        voice_label = "Agent account"
        n = post["number"]

        lines.append(f"### Post {n}: {post['title']}")
        lines.append(f"**Voice:** {voice_label}")
        lines.append(
            f"**Graphic file:** `{n:02d}-{post['id']}-instagram.html` "
            f"(open in browser, screenshot at 1080x1080)"
        )
        lines.append("")
        lines.append("**Caption:**")
        lines.append(caption)
        lines.append("")
        lines.append("**Hashtags:**")
        lines.append(hashtags)
        lines.append("")
        lines.append(f"**Posting tip:** {post['tip']}")
        lines.append("")
        lines.append("---")
        lines.append("")

    # Email signature note
    lines.append("## Email Signature")
    lines.append(
        "Open `email-signature/signature.html` in a browser, then copy-paste "
        "into Gmail/Outlook signature settings."
    )
    lines.append(
        "The signature includes: name, title, phone, email, license number, "
        "and PR monogram."
    )
    lines.append("")
    lines.append("---")
    lines.append("")

    # Posting schedule
    lines.append("## Posting Schedule Recommendation")
    lines.append("")
    lines.append("| Week | Day | Post | Account |")
    lines.append("|------|-----|------|---------|")
    lines.append("| 1    | Tuesday   | 1. Welcome to the Team        | Company |")
    lines.append("| 1    | Thursday  | 2. Agent Introduction         | Agent   |")
    lines.append("| 2    | Monday    | 3. Why I Chose Park Regency   | Agent   |")
    lines.append("| 2    | Wednesday | 4. My Expertise               | Agent   |")
    lines.append("| 2    | Friday    | 5. Market Area Spotlight      | Agent   |")
    lines.append("| 3    | Tuesday   | 11. Joining Announcement      | Agent   |")
    lines.append("| 3    | Friday    | 12. 50 Years of Expertise     | Agent   |")
    lines.append("| 4    | Monday    | 13. Real Office. Real People. | Agent   |")
    lines.append("| 4    | Thursday  | 16. Relationships First       | Agent   |")
    lines.append("| 5    | Tuesday   | 14. In-House Marketing        | Agent   |")
    lines.append("| 5    | Friday    | 15. In-House Print Dept.      | Agent   |")
    lines.append("| 6    | Monday    | 17. Local Roots               | Agent   |")
    lines.append("| 6    | Thursday  | 18. The Network               | Agent   |")
    lines.append("| 7    | Tuesday   | 19. Your Career, Elevated     | Agent   |")
    lines.append("| 7    | Friday    | 20. Market Intelligence       | Agent   |")
    lines.append("| 8    | Wednesday | 21. My Commitment to You      | Agent   |")
    lines.append("| 3+   | As needed | 6–10. Listing Templates       | Agent   |")
    lines.append("")
    lines.append("**Best posting times:** Tuesday–Thursday, 10am–12pm local time")
    lines.append(
        "**Instagram:** Use carousel format when possible "
        "(first slide = graphic, remaining = supporting photos)"
    )
    lines.append(
        "**Stories:** Repost each feed post to Stories within 1 hour of posting"
    )
    lines.append(
        "**LinkedIn:** Same content works — adjust tone slightly more professional "
        "and remove excessive hashtags (keep 3–5 for LinkedIn)"
    )
    lines.append("")

    md = "\n".join(lines)
    (out / "captions-and-copy.md").write_text(md, encoding="utf-8")
    print(f"  + captions-and-copy.md")


# ---------------------------------------------------------------------------
# Overview page — index.html
# ---------------------------------------------------------------------------

def _index_template_card(template_id: str, label: str, width: int, height: int,
                         rel_path: str, body_html: str, preview_w: int,
                         preview_h: int) -> str:
    """Return one template preview card for the overview page."""
    scale = min(preview_w / width, preview_h / height)
    return (
        f'<div class="card">'
        f'<div class="card-label">{safe(label)}</div>'
        f'<div class="card-preview" style="width:{preview_w}px;height:{preview_h}px;'
        f'overflow:hidden;position:relative;">'
        f'<div class="template-content" data-filename="{safe(template_id)}.png" '
        f'data-width="{width}" data-height="{height}" '
        f'style="width:{width}px;height:{height}px;'
        f'transform:scale({scale:.5f});transform-origin:top left;'
        f'position:absolute;top:0;left:0;">'
        f'{body_html}'
        f'</div></div>'
        f'<div class="card-actions">'
        f'<button class="btn btn-download" onclick="downloadPNG(this)">Download PNG</button>'
        f'<a class="btn btn-open" href="{safe(rel_path)}" target="_blank">Open Full Size</a>'
        f'</div></div>'
    )


def _index_email_card(template_id: str, label: str, width: int, height: int,
                      rel_path: str, body_html: str, sig_raw_html: str,
                      preview_w: int, preview_h: int) -> str:
    """Return the email signature card with copy-to-clipboard button."""
    scale = min(preview_w / width, preview_h / height)
    escaped_sig = (
        sig_raw_html
        .replace("\\", "\\\\")
        .replace("`", "\\`")
        .replace("$", "\\$")
    )
    return (
        f'<div class="card card-email">'
        f'<div class="card-label">{safe(label)}</div>'
        f'<div class="card-preview" style="width:{preview_w}px;height:{preview_h}px;'
        f'overflow:hidden;position:relative;background:{COLORS["white"]};">'
        f'<div class="template-content" data-filename="{safe(template_id)}.png" '
        f'data-width="{width}" data-height="{height}" '
        f'style="width:{width}px;height:{height}px;'
        f'transform:scale({scale:.5f});transform-origin:top left;'
        f'position:absolute;top:0;left:0;">'
        f'{body_html}'
        f'</div></div>'
        f'<div class="card-actions">'
        f'<button class="btn btn-copy" onclick="copySignatureHTML(this)">Copy HTML to Clipboard</button>'
        f'<a class="btn btn-open" href="{safe(rel_path)}" target="_blank">Open Full Size</a>'
        f'</div>'
        f'<textarea class="sig-source" style="display:none;">{safe(sig_raw_html)}</textarea>'
        f'</div>'
    )


def generate_index(agent: dict, out: Path):
    """Generate the overview index.html showing all templates with download."""
    name = safe(agent.get("name", "Agent Name"))

    # Collect all template bodies inline (no iframes — everything self-contained)
    # Business cards — use full artboard (trim + bleed) dimensions
    card_specs = [
        ("card-dark-front",  "Dark Front (w/ Bleed)",  CARD_W_FULL, CARD_H_FULL, _card_dark_front),
        ("card-dark-back",   "Dark Back (w/ Bleed)",   CARD_W_FULL, CARD_H_FULL, _card_dark_back),
        ("card-light-front", "Light Front (w/ Bleed)", CARD_W_FULL, CARD_H_FULL, _card_light_front),
        ("card-light-back",  "Light Back (w/ Bleed)",  CARD_W_FULL, CARD_H_FULL, _card_light_back),
    ]

    # Social posts — all 21
    post_specs = []
    for num in range(1, 22):
        slug, renderer = POST_RENDERERS[num]
        post_specs.append((
            f"{num:02d}-{slug}-instagram",
            f"{num}. {POST_TITLES[num]}",
            POST_W, POST_H, renderer
        ))

    # Covers
    cover_specs = [
        ("fb-cover",   "Facebook Cover",  FB_W,  FB_H,  _fb_cover),
        ("li-banner",  "LinkedIn Banner",  LI_W,  LI_H,  _li_banner),
    ]

    # Build HTML sections
    # Card preview sizes
    CARD_PREVIEW_W = 360
    CARD_PREVIEW_H = int(CARD_PREVIEW_W * CARD_H / CARD_W)

    # Post preview sizes
    POST_PREVIEW_W = 320
    POST_PREVIEW_H = 320

    # Cover preview sizes
    FB_PREVIEW_W = 440
    FB_PREVIEW_H = int(FB_PREVIEW_W * FB_H / FB_W)
    LI_PREVIEW_W = 440
    LI_PREVIEW_H = int(LI_PREVIEW_W * LI_H / LI_W)

    # Email sig preview
    SIG_PREVIEW_W = 380
    SIG_PREVIEW_H = int(SIG_PREVIEW_W * SIG_H / SIG_W)

    # --- Business cards section ---
    cards_html = ""
    for tid, label, w, h, renderer in card_specs:
        rel = f"business-cards/{tid}.html"
        cards_html += _index_template_card(tid, label, w, h, rel,
                                           renderer(agent), CARD_PREVIEW_W, CARD_PREVIEW_H)

    # --- Social posts: onboarding (1-5) ---
    onboarding_html = ""
    for tid, label, w, h, renderer in post_specs[:5]:
        rel = f"social-posts/instagram/{tid}.html"
        onboarding_html += _index_template_card(tid, label, w, h, rel,
                                                renderer(agent), POST_PREVIEW_W, POST_PREVIEW_H)

    # --- Social posts: templates (6-10) ---
    templates_html = ""
    for tid, label, w, h, renderer in post_specs[5:10]:
        rel = f"social-posts/instagram/{tid}.html"
        templates_html += _index_template_card(tid, label, w, h, rel,
                                               renderer(agent), POST_PREVIEW_W, POST_PREVIEW_H)

    # --- Social posts: benefits series (11-21) ---
    benefits_html = ""
    for tid, label, w, h, renderer in post_specs[10:]:
        rel = f"social-posts/instagram/{tid}.html"
        benefits_html += _index_template_card(tid, label, w, h, rel,
                                              renderer(agent), POST_PREVIEW_W, POST_PREVIEW_H)

    # --- Covers ---
    covers_html = ""
    cover_previews = [
        (FB_PREVIEW_W, FB_PREVIEW_H),
        (LI_PREVIEW_W, LI_PREVIEW_H),
    ]
    for i, (tid, label, w, h, renderer) in enumerate(cover_specs):
        pw, ph = cover_previews[i]
        rel = f"covers/{tid}.html"
        covers_html += _index_template_card(tid, label, w, h, rel,
                                            renderer(agent), pw, ph)

    # --- Email signature ---
    sig_body = _email_sig(agent)
    sig_raw = _email_sig_raw_html(agent)
    email_html = _index_email_card(
        "email-signature", "Email Signature", SIG_W, SIG_H,
        "email-signature/signature.html", sig_body, sig_raw,
        SIG_PREVIEW_W, SIG_PREVIEW_H
    )

    date_str = datetime.now().strftime("%B %d, %Y")

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Park Regency — {name} Marketing Package</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{GOOGLE_FONTS_URL}" rel="stylesheet">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      font-family: {FONTS["headline"]};
      background: {COLORS["cream"]};
      color: {COLORS["forest"]};
      padding: 40px 60px 80px;
      min-height: 100vh;
    }}

    /* Header */
    .header {{
      text-align: center;
      margin-bottom: 60px;
      padding-bottom: 40px;
      border-bottom: 1px solid {COLORS["creamDark"]};
    }}
    .header-brand {{
      font-size: 12px;
      font-weight: 300;
      letter-spacing: 0.35em;
      text-transform: uppercase;
      color: {COLORS["sage"]};
      margin-bottom: 16px;
    }}
    .header-name {{
      font-size: 36px;
      font-weight: 300;
      letter-spacing: 0.2em;
      text-transform: uppercase;
      margin-bottom: 8px;
    }}
    .header-sub {{
      font-family: {FONTS["body"]};
      font-size: 16px;
      font-style: italic;
      color: {COLORS["sage"]};
    }}

    /* Sections */
    .section {{
      margin-bottom: 60px;
    }}
    .section-title {{
      font-size: 14px;
      font-weight: 400;
      letter-spacing: 0.25em;
      text-transform: uppercase;
      color: {COLORS["sage"]};
      margin-bottom: 8px;
    }}
    .section-heading {{
      font-size: 24px;
      font-weight: 300;
      letter-spacing: 0.15em;
      text-transform: uppercase;
      margin-bottom: 28px;
    }}

    /* Grid */
    .grid {{
      display: flex;
      flex-wrap: wrap;
      gap: 28px;
    }}

    /* Cards */
    .card {{
      background: {COLORS["white"]};
      border: 1px solid {COLORS["creamDark"]};
      border-radius: 6px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }}
    .card-label {{
      padding: 14px 18px;
      font-size: 11px;
      font-weight: 400;
      letter-spacing: 0.18em;
      text-transform: uppercase;
      color: {COLORS["sage"]};
      border-bottom: 1px solid {COLORS["creamDark"]};
      background: {COLORS["cream"]};
    }}
    .card-preview {{
      display: flex;
      align-items: flex-start;
      justify-content: flex-start;
      background: #f8f7f4;
    }}
    .card-actions {{
      display: flex;
      gap: 8px;
      padding: 12px 18px;
      border-top: 1px solid {COLORS["creamDark"]};
      background: {COLORS["cream"]};
    }}

    /* Buttons */
    .btn {{
      display: inline-block;
      padding: 8px 16px;
      font-family: {FONTS["headline"]};
      font-size: 10px;
      font-weight: 400;
      letter-spacing: 0.15em;
      text-transform: uppercase;
      border: none;
      border-radius: 4px;
      cursor: pointer;
      text-decoration: none;
      text-align: center;
      transition: opacity 0.2s;
    }}
    .btn:hover {{ opacity: 0.85; }}
    .btn-download {{
      background: {COLORS["forest"]};
      color: {COLORS["cream"]};
    }}
    .btn-copy {{
      background: {COLORS["forest"]};
      color: {COLORS["cream"]};
    }}
    .btn-open {{
      background: transparent;
      color: {COLORS["sage"]};
      border: 1px solid {COLORS["creamDark"]};
    }}

    /* Toast */
    .toast {{
      position: fixed;
      bottom: 30px;
      left: 50%;
      transform: translateX(-50%) translateY(100px);
      background: {COLORS["forest"]};
      color: {COLORS["cream"]};
      font-family: {FONTS["headline"]};
      font-size: 12px;
      letter-spacing: 0.12em;
      padding: 14px 28px;
      border-radius: 6px;
      opacity: 0;
      transition: transform 0.3s ease, opacity 0.3s ease;
      z-index: 9999;
      pointer-events: none;
    }}
    .toast.show {{
      transform: translateX(-50%) translateY(0);
      opacity: 1;
    }}

    /* Footer */
    .footer {{
      text-align: center;
      margin-top: 60px;
      padding-top: 30px;
      border-top: 1px solid {COLORS["creamDark"]};
      font-size: 11px;
      letter-spacing: 0.12em;
      color: {COLORS["sage"]};
    }}
  </style>
</head>
<body>

  <div class="header">
    <div class="header-brand">Park Regency</div>
    <div class="header-name">{name}</div>
    <div class="header-sub">Marketing Package &mdash; Generated {date_str}</div>
  </div>

  <!-- Business Cards -->
  <div class="section">
    <div class="section-title">Print</div>
    <div class="section-heading">Business Cards</div>
    <div class="grid">{cards_html}</div>
  </div>

  <!-- Social Posts: Onboarding 1-5 -->
  <div class="section">
    <div class="section-title">Social Media</div>
    <div class="section-heading">Onboarding Posts (1-5)</div>
    <div class="grid">{onboarding_html}</div>
  </div>

  <!-- Social Posts: Templates 6-10 -->
  <div class="section">
    <div class="section-title">Social Media</div>
    <div class="section-heading">Reusable Templates (6-10)</div>
    <div class="grid">{templates_html}</div>
  </div>

  <!-- Social Posts: Benefits Series 11-21 -->
  <div class="section">
    <div class="section-title">Social Media</div>
    <div class="section-heading">Park Regency Benefits Series (11-21)</div>
    <div class="grid">{benefits_html}</div>
  </div>

  <!-- Covers -->
  <div class="section">
    <div class="section-title">Profile Assets</div>
    <div class="section-heading">Cover Images</div>
    <div class="grid">{covers_html}</div>
  </div>

  <!-- Email Signature -->
  <div class="section">
    <div class="section-title">Email</div>
    <div class="section-heading">Email Signature</div>
    <div class="grid">{email_html}</div>
  </div>

  <div class="footer">
    Park Regency &mdash; Agent Onboarding Toolkit &mdash; parkregency.com
  </div>

  <div class="toast" id="toast"></div>

  <script>
    function showToast(msg) {{
      var t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.add('show');
      setTimeout(function() {{ t.classList.remove('show'); }}, 2200);
    }}

    function downloadPNG(btn) {{
      var card = btn.closest('.card');
      var el = card.querySelector('.template-content');
      var fname = el.getAttribute('data-filename') || 'template.png';
      var nativeW = parseInt(el.getAttribute('data-width'));
      var nativeH = parseInt(el.getAttribute('data-height'));
      var exportScale = 2; // @2x — doubles resolution for crisp, print-quality output
      btn.textContent = 'Rendering \u40022x\u2026';
      btn.disabled = true;
      html2canvas(el, {{
        width: nativeW,
        height: nativeH,
        scale: exportScale,
        useCORS: true,
        allowTaint: true,
        backgroundColor: null,
        imageTimeout: 0,
        onclone: function(doc) {{
          var clone = doc.querySelector('.template-content[data-filename="' + fname + '"]');
          if (clone) {{
            clone.style.transform = 'none';
            clone.style.width = nativeW + 'px';
            clone.style.height = nativeH + 'px';
          }}
        }}
      }}).then(function(canvas) {{
        var outW = nativeW * exportScale;
        var outH = nativeH * exportScale;
        var link = document.createElement('a');
        link.download = fname;
        link.href = canvas.toDataURL('image/png');
        link.click();
        btn.textContent = 'Download PNG';
        btn.disabled = false;
        showToast('Downloaded ' + fname + ' (' + outW + '\u00d7' + outH + 'px)');
      }}).catch(function(err) {{
        console.error(err);
        btn.textContent = 'Download PNG';
        btn.disabled = false;
        showToast('Error rendering \u2014 try Open Full Size instead');
      }});
    }}

    function copySignatureHTML(btn) {{
      var card = btn.closest('.card');
      var textarea = card.querySelector('.sig-source');
      var html = textarea.value;
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(html).then(function() {{
          showToast('Signature HTML copied to clipboard');
        }}).catch(function() {{
          fallbackCopy(html);
        }});
      }} else {{
        fallbackCopy(html);
      }}
    }}

    function fallbackCopy(text) {{
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.left = '-9999px';
      document.body.appendChild(ta);
      ta.select();
      try {{
        document.execCommand('copy');
        showToast('Signature HTML copied to clipboard');
      }} catch(e) {{
        showToast('Copy failed — select text manually');
      }}
      document.body.removeChild(ta);
    }}
  </script>

</body>
</html>"""

    (out / "index.html").write_text(page, encoding="utf-8")
    print(f"  + index.html (overview page)")


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

def generate_all(agent: dict, output_dir: Path):
    """Generate the complete marketing package for an agent."""
    name = agent.get("name", "Agent")
    print(f"\n{'=' * 60}")
    print(f"  PARK REGENCY — Agent Onboarding Asset Generator")
    print(f"{'=' * 60}")
    print(f"  Agent:  {name}")
    print(f"  Title:  {agent.get('title', 'N/A')}")
    print(f"  Output: {output_dir}")
    print(f"{'=' * 60}\n")

    # Load logos once
    print("[1/7] Loading brand logos...")
    load_logos()
    missing = [k for k, v in LOGOS.items() if not v]
    if missing:
        print(f"  WARNING: missing logos — {', '.join(missing)}")
    else:
        print(f"  Loaded {len(LOGOS)} logo assets as base64\n")

    # Create output root
    output_dir.mkdir(parents=True, exist_ok=True)

    # Business cards
    print("[2/7] Generating business cards...")
    generate_business_cards(agent, output_dir)
    print()

    # Social posts
    print("[3/7] Generating social media posts (Instagram 1080x1080)...")
    generate_social_posts(agent, output_dir)
    print()

    # Covers
    print("[4/7] Generating cover images...")
    generate_covers(agent, output_dir)
    print()

    # Email signature
    print("[5/7] Generating email signature...")
    generate_email_signature(agent, output_dir)
    print()

    # Captions markdown
    print("[6/7] Generating captions & copy document...")
    generate_captions(agent, output_dir)
    print()

    # Overview page
    print("[7/7] Generating overview page (index.html)...")
    generate_index(agent, output_dir)

    # Summary
    total = (
        4   # cards
        + 21  # posts (onboarding 1-10 + benefits series 11-21)
        + 2   # covers
        + 1   # email sig
        + 1   # captions md
        + 1   # index.html
    )
    print(f"\n{'=' * 60}")
    print(f"  COMPLETE — {total} files generated")
    print(f"  Output folder: {output_dir}")
    print(f"  Open index.html in a browser to preview all templates")
    print(f"{'=' * 60}\n")


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 generate.py <agent.json>")
        print("       echo '{...}' | python3 generate.py -")
        sys.exit(1)

    source = sys.argv[1]

    if source == "-":
        data = json.load(sys.stdin)
    else:
        with open(source, "r", encoding="utf-8") as f:
            data = json.load(f)

    # Determine output directory
    # Default: output/<Agent-Name>/ next to the toolkit folder
    agent_name = data.get("name", "Agent")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", agent_name).strip("-")
    project_root = Path(__file__).resolve().parent.parent  # one level above toolkit/
    output_dir = project_root / "output" / slug

    # Allow override via CLI
    if len(sys.argv) >= 3:
        output_dir = Path(sys.argv[2]).resolve()

    generate_all(data, output_dir)


if __name__ == "__main__":
    main()
