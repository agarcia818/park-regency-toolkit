#!/usr/bin/env python3
"""
Park Regency — Brand System (single source of truth)

Every generator in this toolkit imports its colors, fonts, logos and shared
HTML snippets from this module. Nothing else may declare a palette.

If you need a new color, add a token here. Raw hex literals anywhere else are
a bug, and `lint_brand.py` will fail the build on them.

    import brand
    brand.load_logos()
    html = brand.html_shell("Card", 1050, 600, body)
"""

import base64
import re
import struct
import unicodedata
import zlib
from pathlib import Path
from typing import Dict, Optional

# ---------------------------------------------------------------------------
# Palette — the canonical token set
#
# Reconciled from the two palettes that had drifted apart: generate.py (which
# carried white/black but no gold) and generate_welcome_guide_v4.py (which
# carried gold but no white/black). This is the union, and it is the only one.
# ---------------------------------------------------------------------------
COLORS = {
    # Primary
    "forest":      "#37432B",   # primary brand color
    "sage":        "#8B907C",   # secondary / muted accents
    "cream":       "#F1EBDF",   # light backgrounds (SCREEN — see note below)

    # Extended
    "forestDark":  "#2a331f",
    "forestLight": "#4a5c3a",
    "sageDark":    "#6e7363",
    "sageLight":   "#a5a99a",
    "creamDark":   "#e4dccb",

    # Accent
    "gold":        "#C4A15A",
    "goldLight":   "#d4b87a",

    # Neutrals
    "white":       "#FFFFFF",
    "black":       "#000000",

    # Print semantics — see printspec.py.
    # "paper" is the absence of ink. On screen, cream is a background; on paper
    # it is a full-sheet flood fill of tan toner, so print layouts use `paper`.
    "paper":       "#FFFFFF",
    "ink":         "#37432B",   # same as forest; named for intent in print work
}

# Screen-only backgrounds. Using these as a full-page fill in a print piece is
# what made the guides so expensive to run — printspec.py rejects them.
SCREEN_ONLY_FILLS = ("cream", "creamDark")

FONTS = {
    "headline": "'Josefin Sans', sans-serif",
    "body":     "'Cormorant Garamond', Georgia, serif",
    "email":    "Arial, Helvetica, sans-serif",
}

# Approved font families, for the linter. Nothing else may appear in output.
APPROVED_FONT_FAMILIES = ("Josefin Sans", "Cormorant Garamond",
                          "Georgia", "serif", "sans-serif",
                          "Arial", "Helvetica")

TYPE = {
    # Headlines are always all-caps with wide tracking.
    "headline_tracking": "0.20em",
    "wide_tracking":     "0.38em",
    "brand_tracking":    "0.30em",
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

# ---------------------------------------------------------------------------
# Logos
# ---------------------------------------------------------------------------
BRAND_DIR = Path(__file__).resolve().parent / "brand"

LOGO_FILES = {
    "monogramGreen":   "PR-monogram-green.png",
    "monogramWhite":   "PR-monogram-white.png",
    "monogramBlack":   "PR-monogram-black.png",
    "stackedGreen":    "PR-logo-stacked-green.png",
    "stackedWhite":    "PR-logo-stacked-white.png",
    "horizontalGreen": "PR-logo-horizontal-green.png",
}

# Base64 data URIs — populated once by load_logos()
LOGOS: Dict[str, str] = {}


# ---------------------------------------------------------------------------
# Color utilities
# ---------------------------------------------------------------------------

def hex_to_rgb(value: str):
    """'#37432B' -> (55, 67, 43)."""
    v = value.lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb) -> str:
    return "#{:02X}{:02X}{:02X}".format(*(max(0, min(255, int(round(c)))) for c in rgb))


def tint(token_or_hex: str, pct: int) -> str:
    """
    Blend a brand color toward paper white. `pct` is ink strength: tint("forest", 10)
    is a 10% green tint — reads as a panel, costs a tenth of the toner of a solid fill.

    Tints are generated in 1% steps from brand tokens only, so the linter can
    recompute the legal set and still reject arbitrary hex.
    """
    base = COLORS.get(token_or_hex, token_or_hex)
    r, g, b = hex_to_rgb(base)
    f = max(0, min(100, pct)) / 100.0
    return rgb_to_hex((255 + (r - 255) * f,
                       255 + (g - 255) * f,
                       255 + (b - 255) * f))


def legal_colors() -> set:
    """Every color this brand system can legitimately produce (for lint_brand.py)."""
    allowed = {v.upper() for v in COLORS.values()}
    for token in COLORS:
        for pct in range(0, 101):
            allowed.add(tint(token, pct).upper())
    return allowed


def is_dark(color: str) -> bool:
    """True when white type belongs on this background."""
    r, g, b = hex_to_rgb(COLORS.get(color, color))
    # Rec. 601 luma
    return (0.299 * r + 0.587 * g + 0.114 * b) < 140


def ink_weight(color: str) -> float:
    """
    Rough toner cost of a solid fill of `color`, 0.0 (paper) to 1.0 (solid black).
    Used by the ink-coverage estimator. Approximates CMYK total-area-coverage by
    how far the color sits from white.
    """
    r, g, b = hex_to_rgb(COLORS.get(color, color))
    return round((1 - (0.299 * r + 0.587 * g + 0.114 * b) / 255.0), 4)


# ---------------------------------------------------------------------------
# PNG processing — strip white backgrounds from the logo PNGs
# ---------------------------------------------------------------------------

def decode_png(data) -> tuple:
    """
    Decode a PNG (bytes, or a base64 data-URI) to (width, height, rows) where
    each row is a bytearray of RGBA pixels.

    Handles all 5 scanline filter types and the 8-bit color types Chrome and our
    logo assets actually emit: grayscale (0), RGB (2), and RGBA (6). Interlaced
    and 16-bit PNGs are rejected rather than silently mis-decoded.
    """
    if isinstance(data, str):
        raw = base64.b64decode(data.split(',', 1)[-1] if ',' in data else data)
    else:
        raw = data

    pos = 8  # skip 8-byte PNG signature
    w = h = 0
    depth = color_type = interlace = 0
    idat_chunks = []
    while pos < len(raw):
        length = struct.unpack('>I', raw[pos:pos + 4])[0]
        chunk_type = raw[pos + 4:pos + 8]
        chunk_data = raw[pos + 8:pos + 8 + length]
        if chunk_type == b'IHDR':
            w, h, depth, color_type, _comp, _filt, interlace = \
                struct.unpack('>IIBBBBB', chunk_data[:13])
        elif chunk_type == b'IDAT':
            idat_chunks.append(chunk_data)
        elif chunk_type == b'IEND':
            break
        pos += 12 + length

    if depth != 8:
        raise ValueError(f"unsupported PNG bit depth {depth} (need 8)")
    if interlace:
        raise ValueError("interlaced PNG is not supported")
    channels = {0: 1, 2: 3, 4: 2, 6: 4}.get(color_type)
    if channels is None:
        raise ValueError(f"unsupported PNG color type {color_type}")

    bpp = channels
    stride = w * bpp
    pixels = zlib.decompress(b''.join(idat_chunks))

    def _paeth(a, b, c):
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        return a if pa <= pb and pa <= pc else (b if pb <= pc else c)

    rows = []
    prev = bytearray(stride)
    for y in range(h):
        base = y * (stride + 1)
        ftype = pixels[base]
        row = bytearray(pixels[base + 1: base + 1 + stride])

        if ftype == 0:      # None
            recon = bytearray(row)
        elif ftype == 1:    # Sub
            recon = bytearray(stride)
            recon[:bpp] = row[:bpp]
            for i in range(bpp, stride):
                recon[i] = (row[i] + recon[i - bpp]) & 0xFF
        elif ftype == 2:    # Up
            recon = bytearray((a + b) & 0xFF for a, b in zip(row, prev))
        elif ftype == 3:    # Average
            recon = bytearray(stride)
            for i in range(stride):
                a = recon[i - bpp] if i >= bpp else 0
                recon[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:    # Paeth
            recon = bytearray(stride)
            for i in range(stride):
                a = recon[i - bpp] if i >= bpp else 0
                c = prev[i - bpp] if i >= bpp else 0
                recon[i] = (row[i] + _paeth(a, prev[i], c)) & 0xFF
        else:
            recon = bytearray(row)

        rows.append(recon)
        prev = recon

    if channels == 4:
        return w, h, rows

    # Normalize everything to RGBA so callers only handle one layout.
    rgba_rows = []
    for recon in rows:
        out = bytearray(w * 4)
        for x in range(w):
            s, d = x * channels, x * 4
            if channels == 1:                      # grayscale
                out[d] = out[d + 1] = out[d + 2] = recon[s]
                out[d + 3] = 255
            elif channels == 2:                    # grayscale + alpha
                out[d] = out[d + 1] = out[d + 2] = recon[s]
                out[d + 3] = recon[s + 1]
            else:                                  # RGB
                out[d], out[d + 1], out[d + 2] = recon[s], recon[s + 1], recon[s + 2]
                out[d + 3] = 255
        rgba_rows.append(out)
    return w, h, rgba_rows


# Backwards-compatible alias — the logo helpers below were written against this.
_decode_png_rgba = decode_png


def encode_png_bytes(w: int, h: int, rows) -> bytes:
    """Encode RGBA scanlines as PNG bytes."""
    out = bytearray()
    for row in rows:
        out += b'\x00' + row      # filter type 0 (None)

    def _chunk(ctype: bytes, cdata: bytes) -> bytes:
        crc = zlib.crc32(ctype + cdata) & 0xFFFFFFFF
        return struct.pack('>I', len(cdata)) + ctype + cdata + struct.pack('>I', crc)

    return (b'\x89PNG\r\n\x1a\n'
            + _chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
            + _chunk(b'IDAT', zlib.compress(bytes(out), 6))
            + _chunk(b'IEND', b''))


def _encode_png_rgba(w: int, h: int, rows) -> str:
    """Re-encode RGBA scanlines as a base64 PNG data-URI."""
    out = bytearray()
    for row in rows:
        out += b'\x00' + row      # filter type 0 (None)

    def _chunk(ctype: bytes, cdata: bytes) -> bytes:
        crc = zlib.crc32(ctype + cdata) & 0xFFFFFFFF
        return struct.pack('>I', len(cdata)) + ctype + cdata + struct.pack('>I', crc)

    png = (b'\x89PNG\r\n\x1a\n'
           + _chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
           + _chunk(b'IDAT', zlib.compress(bytes(out), 6))
           + _chunk(b'IEND', b''))
    return 'data:image/png;base64,' + base64.b64encode(png).decode()


def png_to_white_on_transparent(b64_uri: str, threshold: int = 200) -> str:
    """
    Near-white pixels become transparent; every other pixel becomes opaque white.
    Gives a logo that reads cleanly on any dark background.
    """
    w, h, rows = _decode_png_rgba(b64_uri)
    out_rows = []
    for recon in rows:
        out_row = bytearray(len(recon))      # zeros = transparent
        for x in range(w):
            o = x * 4
            r, g, b = recon[o], recon[o + 1], recon[o + 2]
            if not (r >= threshold and g >= threshold and b >= threshold):
                out_row[o] = out_row[o + 1] = out_row[o + 2] = out_row[o + 3] = 255
        out_rows.append(out_row)
    return _encode_png_rgba(w, h, out_rows)


def png_remove_white_bg(b64_uri: str, threshold: int = 230) -> str:
    """
    Near-white pixels become transparent; colored pixels keep their original
    color. Places a green logo on a light surface without the white rectangle.
    """
    w, h, rows = _decode_png_rgba(b64_uri)
    out_rows = []
    for recon in rows:
        out_row = bytearray(len(recon))
        for x in range(w):
            o = x * 4
            r, g, b = recon[o], recon[o + 1], recon[o + 2]
            if not (r >= threshold and g >= threshold and b >= threshold):
                out_row[o], out_row[o + 1], out_row[o + 2] = r, g, b
                out_row[o + 3] = 255
        out_rows.append(out_row)
    return _encode_png_rgba(w, h, out_rows)


def load_logos(quiet: bool = False):
    """Read each logo PNG into a base64 data-URI, plus processed variants."""
    if LOGOS.get("_loaded"):
        return
    for key, filename in LOGO_FILES.items():
        path = BRAND_DIR / filename
        if not path.exists():
            if not quiet:
                print(f"  WARNING: logo not found — {path}")
            LOGOS[key] = ""
            continue
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        LOGOS[key] = f"data:image/png;base64,{b64}"

    # White-on-transparent monogram for dark backgrounds.
    if LOGOS.get("monogramBlack"):
        LOGOS["monogramDark"] = png_to_white_on_transparent(LOGOS["monogramBlack"])

    # Transparent-background variants of the colored logos for light surfaces.
    for src, dst in (("monogramGreen",   "monogramGreenTransp"),
                     ("stackedGreen",    "stackedGreenTransp"),
                     ("horizontalGreen", "horizontalGreenTransp")):
        if LOGOS.get(src):
            LOGOS[dst] = png_remove_white_bg(LOGOS[src])

    LOGOS["_loaded"] = "1"


# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------

def slugify(text: str) -> str:
    """
    Filesystem-safe name. Accented letters fold to their base form rather than
    being dropped, so 'Sofia Martínez' becomes 'Sofia-Martinez' and not
    'Sofia-Mart-nez'.
    """
    normalized = unicodedata.normalize("NFKD", str(text))
    ascii_only = "".join(c for c in normalized if not unicodedata.combining(c))
    return re.sub(r"[^a-zA-Z0-9]+", "-", ascii_only).strip("-") or "Agent"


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

def font_link(use_google_fonts: bool = True) -> str:
    if not use_google_fonts:
        return ""
    return (
        f'<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        f'  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        f'  <link href="{GOOGLE_FONTS_URL}" rel="stylesheet">'
    )


def html_shell(title: str, width: int, height: int, body_html: str,
               *, use_google_fonts: bool = True, extra_head: str = "",
               page_bg: str = "#1c1c1c") -> str:
    """
    Standalone document wrapper for a fixed-size screen asset.

    Print pieces should use printspec.print_shell() instead — it emits the
    @page rules that make Chrome produce a correctly-sized PDF.
    """
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{safe(title)}</title>
  {font_link(use_google_fonts)}
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html {{ background: {page_bg}; min-height: 100%; }}
    body {{ display: flex; align-items: center; justify-content: center;
            min-height: 100vh; padding: 24px; overflow: auto; }}
  </style>{chr(10) + "  " + extra_head if extra_head else ""}
</head>
<body>
{body_html}
</body>
</html>"""


# ---------------------------------------------------------------------------
# Shared brand snippets
# ---------------------------------------------------------------------------

def logo_for_bg(bg: str) -> str:
    """Return the correct monogram data URI for the given background color."""
    if bg in (COLORS["forest"], COLORS["forestDark"], COLORS["sage"]):
        return LOGOS["monogramDark"]
    return LOGOS.get("monogramGreenTransp") or LOGOS.get("monogramGreen", "")


def brand_bar(bg: str, width: int) -> str:
    """60px bottom bar with PR logo left, parkregency.com right."""
    dark     = bg in (COLORS["forest"], COLORS["forestDark"])
    bar_bg   = COLORS["forestDark"] if dark else COLORS["creamDark"]
    text_col = COLORS["sageLight"]  if dark else COLORS["sage"]

    if dark:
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
        f'text-transform:uppercase;color:{text_col};">{COMPANY["website"]}</span>'
        f'</div>'
    )


def logo_mark(bg: str, position: str = "bottom-left") -> str:
    src = logo_for_bg(bg)
    pos = {
        "bottom-left": "bottom:70px;left:30px;",
        "top-left":    "top:30px;left:30px;",
        "top-right":   "top:30px;right:30px;",
    }.get(position, "bottom:70px;left:30px;")
    return (
        f'<img src="{src}" style="position:absolute;{pos}'
        f'height:50px;width:50px;opacity:0.85;" />'
    )


def css_monogram(size: int, color: str = None, opacity: float = 1.0) -> str:
    """CSS-drawn circular PR monogram — clean on any background, no PNG required."""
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


def css_stacked_logo(color: str = None, size: int = 100) -> str:
    """CSS typographic stacked logo — sharp at any size on any background."""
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


def headshot_circle(agent: dict, size: int, bg_color: str, border_color: str,
                    initial_color: str, shadow: bool = False) -> str:
    """
    Agent headshot. Uses the photo at agent["headshot"] when present, otherwise
    falls back to a double-ring initial monogram.
    """
    shadow_css = "box-shadow:0 8px 32px rgba(0,0,0,0.25);" if shadow else ""
    outer = size + 16

    photo = agent.get("_headshot_uri")
    if photo:
        inner = (
            f'<div style="width:{size}px;height:{size}px;border-radius:50%;'
            f'border:2px solid {border_color};overflow:hidden;flex-shrink:0;">'
            f'<img src="{photo}" alt="{safe(agent.get("name", ""))}" '
            f'style="width:100%;height:100%;object-fit:cover;display:block;" />'
            f'</div>'
        )
    else:
        inner = (
            f'<div style="width:{size}px;height:{size}px;border-radius:50%;'
            f'background:{bg_color};display:flex;align-items:center;'
            f'justify-content:center;border:2px solid {border_color};">'
            f'<span style="font-family:{FONTS["headline"]};font-size:{size // 3}px;'
            f'font-weight:200;letter-spacing:0.05em;color:{initial_color};">'
            f'{agent_initial(agent)}</span>'
            f'</div>'
        )

    return (
        f'<div style="width:{outer}px;height:{outer}px;border-radius:50%;'
        f'border:1px solid {border_color};display:flex;align-items:center;'
        f'justify-content:center;flex-shrink:0;{shadow_css}">'
        f'{inner}</div>'
    )


IMAGE_MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
              ".webp": "image/webp", ".gif": "image/gif"}


def embed_image(path_str, quiet: bool = False) -> str:
    """
    Read an image file into a base64 data URI so output stays self-contained.
    Returns "" when the file is missing or an unsupported type — callers fall
    back to a placeholder rather than failing the run.
    """
    if not path_str:
        return ""
    path = Path(path_str).expanduser()
    if not path.is_absolute():
        path = (Path.cwd() / path).resolve()
    if not path.exists():
        if not quiet:
            print(f"  WARNING: image not found — {path}")
        return ""
    mime = IMAGE_MIME.get(path.suffix.lower())
    if not mime:
        if not quiet:
            print(f"  WARNING: unsupported image format {path.suffix} — {path.name}")
        return ""
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def load_headshot(agent: dict, quiet: bool = False) -> dict:
    """
    Resolve agent["headshot"] (a file path) into an embedded data URI stored at
    agent["_headshot_uri"]. Missing or unreadable files fall back to the initial
    monogram rather than failing the run.
    """
    path_str = agent.get("headshot")
    if not path_str:
        return agent
    path = Path(path_str).expanduser()
    if not path.is_absolute():
        path = (Path.cwd() / path).resolve()
    if not path.exists():
        if not quiet:
            print(f"  WARNING: headshot not found — {path} (using initial instead)")
        return agent
    mime = IMAGE_MIME.get(path.suffix.lower())
    if not mime:
        if not quiet:
            print(f"  WARNING: unsupported headshot format {path.suffix} (using initial)")
        return agent
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    agent["_headshot_uri"] = f"data:{mime};base64,{b64}"
    return agent


def divider(color: str, width: int = 40) -> str:
    return f'<div style="width:{width}px;height:1px;background:{color};"></div>'


def vignette() -> str:
    """Subtle radial vignette overlay — adds depth to dark backgrounds."""
    return (
        '<div style="position:absolute;inset:0;pointer-events:none;'
        'background:radial-gradient(ellipse at 50% 48%,'
        'transparent 38%, rgba(0,0,0,0.20) 100%);"></div>'
    )
