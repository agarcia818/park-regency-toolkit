#!/usr/bin/env python3
"""
Park Regency — Cinco de Mayo Celebration Flyer Generator
Outputs a self-contained, brand-consistent HTML flyer at 1080×1920px.

Usage:
    python3 toolkit/generate_cinco_mayo.py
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
    "gold":        "#C4A15A",   # warm antique gold — used sparingly for festive accents
}
HF = "'Josefin Sans', sans-serif"          # headline / UI font
BF = "'Cormorant Garamond', Georgia, serif"  # body / editorial font

GOOGLE_FONTS = (
    "https://fonts.googleapis.com/css2?"
    "family=Josefin+Sans:wght@200;300;400;600&"
    "family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&"
    "display=swap"
)

BRAND_DIR = Path(__file__).resolve().parent / "brand"
LOGOS: dict = {}

W, H = 1080, 1920   # flyer canvas

# ---------------------------------------------------------------------------
# PNG processor — white-on-transparent for dark backgrounds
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
                out_row[o] = out_row[o + 1] = out_row[o + 2] = out_row[o + 3] = 255
        out_rows += b"\x00" + out_row
        prev = recon

    def _chunk(ct, cd):
        crc = zlib.crc32(ct + cd) & 0xFFFFFFFF
        return struct.pack(">I", len(cd)) + ct + cd + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(out_rows), 6)
    png  = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")
    return "data:image/png;base64," + base64.b64encode(png).decode()


def load_logos():
    for key, fname in {"mono_black": "PR-monogram-black.png",
                       "stacked_green": "PR-logo-stacked-green.png"}.items():
        p = BRAND_DIR / fname
        if p.exists():
            LOGOS[key] = "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()
    if LOGOS.get("mono_black"):
        LOGOS["mono_white"] = _make_white_on_transparent(LOGOS["mono_black"])


# ---------------------------------------------------------------------------
# Design components
# ---------------------------------------------------------------------------
def _bunting() -> str:
    """
    Elegant papel picado bunting — muted cream/sage triangles on a fine string.
    Reimagines the traditional rainbow bunting in brand palette.
    """
    palette = [C["cream"], C["sage"], C["creamDark"], C["sageLight"],
               C["cream"], C["sage"], C["creamDark"], C["sageLight"],
               C["cream"], C["sage"], C["creamDark"], C["sageLight"]]
    n   = len(palette)
    tw  = W // n          # triangle base width (90px)
    th  = int(tw * 1.25)  # triangle height    (112px)
    hw  = tw // 2

    tris = "".join(
        f'<div style="position:absolute;left:{i * tw}px;top:0;width:0;height:0;'
        f'border-left:{hw}px solid transparent;border-right:{hw}px solid transparent;'
        f'border-top:{th}px solid {col};opacity:0.70;"></div>'
        for i, col in enumerate(palette)
    )
    # Thin string across the top
    string = (
        f'<div style="position:absolute;top:1px;left:0;right:0;height:1px;'
        f'background:{C["sageLight"]};opacity:0.55;z-index:2;"></div>'
    )
    return (
        f'<div style="position:relative;width:{W}px;height:{th + 2}px;'
        f'overflow:hidden;flex-shrink:0;">'
        f'{string}{tris}</div>'
    )


def _vignette() -> str:
    return (
        '<div style="position:absolute;inset:0;pointer-events:none;z-index:0;'
        'background:radial-gradient(ellipse at 50% 35%,'
        'transparent 25%, rgba(0,0,0,0.38) 100%);"></div>'
    )


def _thin_rule(opacity: float = 0.35, width: int = 72) -> str:
    return (
        f'<div style="width:{width}px;height:1px;background:{C["sage"]};'
        f'opacity:{opacity};margin:0 auto;"></div>'
    )


def _feature(title: str, detail: str = "") -> str:
    """Diamond-bulleted feature item — headline + optional italic detail."""
    detail_html = (
        f'<div style="font-family:{BF};font-size:19px;font-style:italic;'
        f'color:{C["sageLight"]};margin-top:3px;">{detail}</div>'
    ) if detail else ""
    return (
        f'<div style="display:flex;align-items:flex-start;gap:18px;margin-bottom:26px;">'
        f'<div style="width:9px;height:9px;border:1px solid {C["gold"]};'
        f'transform:rotate(45deg);flex-shrink:0;margin-top:8px;"></div>'
        f'<div>'
        f'<div style="font-family:{HF};font-size:18px;font-weight:300;'
        f'letter-spacing:0.14em;text-transform:uppercase;color:{C["cream"]};">{title}</div>'
        f'{detail_html}'
        f'</div></div>'
    )


def _detail_row(label: str, value: str) -> str:
    """One row in the event details block: LABEL  value."""
    return (
        f'<div style="display:flex;align-items:baseline;gap:20px;margin-bottom:16px;">'
        f'<div style="font-family:{HF};font-size:11px;font-weight:300;'
        f'letter-spacing:0.25em;text-transform:uppercase;color:{C["sage"]};'
        f'min-width:66px;flex-shrink:0;">{label}</div>'
        f'<div style="font-family:{BF};font-size:21px;'
        f'color:{C["cream"]};letter-spacing:0.02em;">{value}</div>'
        f'</div>'
    )


def _partner_badge(name: str, subtitle: str = "") -> str:
    """Typographic badge for partner logos (no file needed)."""
    sub_html = (
        f'<div style="font-family:{BF};font-size:11px;font-style:italic;'
        f'color:{C["sageDark"]};margin-top:3px;">{subtitle}</div>'
    ) if subtitle else ""
    return (
        f'<div style="padding:10px 16px;border:1px solid {C["sageDark"]};'
        f'border-radius:3px;text-align:center;">'
        f'<div style="font-family:{HF};font-size:10px;font-weight:300;'
        f'letter-spacing:0.18em;text-transform:uppercase;color:{C["cream"]};">{name}</div>'
        f'{sub_html}</div>'
    )


# ---------------------------------------------------------------------------
# Flyer builder
# ---------------------------------------------------------------------------
def build_flyer() -> str:
    load_logos()

    bunting = _bunting()

    # Park Regency badge with actual monogram if available
    if LOGOS.get("mono_white"):
        pr_badge = (
            f'<div style="padding:10px 16px;border:1px solid {C["sageDark"]};'
            f'border-radius:3px;text-align:center;">'
            f'<img src="{LOGOS["mono_white"]}" style="height:30px;width:30px;'
            f'display:block;margin:0 auto 4px;" />'
            f'<div style="font-family:{HF};font-size:9px;font-weight:300;'
            f'letter-spacing:0.22em;text-transform:uppercase;color:{C["cream"]};">'
            f'PARK REGENCY</div></div>'
        )
    else:
        pr_badge = _partner_badge("PARK REGENCY", "Realty")

    features_html = (
        _feature("Authentic Mexican Catering",    "Nana's Kitchen")
        + _feature("Live Salsa Band",             "La Verdad — 10-Piece Band")
        + _feature("DJ + Live Entertainment")
        + _feature("Food, Drinks &amp; Great Vibes All Night")
    )

    details_html = (
        _detail_row("Location", "18546 Sherman Way, Reseda, CA")
        + _detail_row("Date",     "Monday, May 5th, 2025")
        + _detail_row("Time",     "Starting at 6:00 PM")
    )

    partners_html = (
        f'<div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;'
        f'align-items:center;margin-top:4px;">'
        + _partner_badge("NANA'S KITCHEN",  "Catering")
        + pr_badge
        + _partner_badge("MIRACLE LENDING", "Inc.")
        + _partner_badge("JR'S CHURROS",    "")
        + _partner_badge("LA VERDAD",       "Live Band")
        + "</div>"
    )

    body = f"""
<div style="width:{W}px;height:{H}px;background:{C["forest"]};
            color:{C["cream"]};font-family:{HF};
            display:flex;flex-direction:column;
            position:relative;overflow:hidden;">

  {_vignette()}

  <!-- ── Bunting ─────────────────────────────────── -->
  <div style="position:relative;z-index:1;flex-shrink:0;">
    {bunting}
  </div>

  <!-- ── Main content ────────────────────────────── -->
  <div style="position:relative;z-index:1;flex:1;
              display:flex;flex-direction:column;
              align-items:center;text-align:center;
              padding:52px 88px 72px;
              justify-content:space-between;">

    <!-- ① TITLE BLOCK -->
    <div style="width:100%;">

      <div style="font-size:11px;font-weight:300;letter-spacing:0.48em;
                  text-transform:uppercase;color:{C["sage"]};margin-bottom:26px;">
        Park Regency Presents
      </div>

      <!-- Cinco de Mayo in editorial serif -->
      <div style="font-family:{BF};font-size:116px;font-style:italic;
                  font-weight:500;color:{C["cream"]};line-height:0.88;
                  letter-spacing:-0.01em;margin-bottom:18px;">
        Cinco<br>de Mayo
      </div>

      <div style="font-size:18px;font-weight:300;letter-spacing:0.48em;
                  text-transform:uppercase;color:{C["sageLight"]};
                  margin-bottom:24px;">
        Celebration
      </div>

      <!-- RSVP badge in gold -->
      <div style="display:inline-block;border:1px solid {C["gold"]};
                  padding:8px 30px;margin-bottom:28px;">
        <div style="font-size:12px;font-weight:400;letter-spacing:0.38em;
                    text-transform:uppercase;color:{C["gold"]};">
          RSVP Required
        </div>
      </div>

      {_thin_rule(0.4, 64)}
      <div style="margin-top:20px;"></div>

      <!-- Hosted by -->
      <div style="font-family:{BF};font-size:20px;font-style:italic;
                  color:{C["sage"]};margin-bottom:7px;">
        Hosted by
      </div>
      <div style="font-size:14px;font-weight:300;letter-spacing:0.22em;
                  text-transform:uppercase;color:{C["cream"]};line-height:1.7;">
        Park Regency Realty &nbsp;&times;&nbsp; Miracle Lending
      </div>

    </div>

    <!-- ② DATE CALLOUT — large editorial element -->
    <div style="width:100%;">
      {_thin_rule(0.3, 80)}
      <div style="margin:24px 0;">
        <div style="font-size:11px;font-weight:300;letter-spacing:0.4em;
                    text-transform:uppercase;color:{C["sage"]};margin-bottom:14px;">
          Save the Date
        </div>
        <div style="font-family:{BF};font-size:120px;font-weight:400;
                    color:{C["cream"]};line-height:0.85;letter-spacing:-0.01em;
                    margin-bottom:12px;">
          May 5
        </div>
        <div style="font-family:{BF};font-size:22px;font-style:italic;
                    color:{C["sageLight"]};">
          6:00 PM &nbsp;&middot;&nbsp; Reseda, CA
        </div>
      </div>
      {_thin_rule(0.3, 80)}
    </div>

    <!-- ③ FEATURES + DETAILS -->
    <div style="width:100%;">

      <!-- Features list — left-aligned in centered container -->
      <div style="max-width:580px;margin:0 auto 20px;text-align:left;">
        {features_html}
      </div>

      <!-- Details card -->
      <div style="max-width:580px;margin:0 auto;
                  background:{C["forestDark"]};
                  padding:26px 30px;border-radius:4px;text-align:left;">
        {details_html}
      </div>

    </div>

    <!-- ④ BOTTOM: Statement + Logos -->
    <div style="width:100%;">

      <div style="font-family:{BF};font-size:19px;font-style:italic;
                  color:{C["sageLight"]};line-height:1.8;max-width:560px;
                  margin:0 auto 28px;">
        Join us as we celebrate an exciting partnership bringing more
        opportunities, more deals, and more value to our community.
      </div>

      {_thin_rule(0.25, 72)}
      <div style="margin-top:22px;"></div>

      {partners_html}

    </div>

  </div>

  <!-- ── Bottom brand bar ────────────────────────── -->
  <div style="position:absolute;bottom:0;left:0;width:{W}px;height:54px;
              background:{C["forestDark"]};display:flex;align-items:center;
              justify-content:center;z-index:2;flex-shrink:0;">
    <div style="font-size:11px;font-weight:300;letter-spacing:0.28em;
                text-transform:uppercase;color:{C["sage"]};">
      parkregency.com
    </div>
  </div>

</div>
"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Park Regency — Cinco de Mayo Celebration 2025</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{GOOGLE_FONTS}" rel="stylesheet">
  <style>
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html {{ background: #1c1c1c; min-height: 100%; }}
    body {{
      display: flex; align-items: center; justify-content: center;
      min-height: 100vh; padding: 24px;
    }}
  </style>
</head>
<body>
{body}
</body>
</html>"""


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    html = build_flyer()
    out  = Path(__file__).resolve().parent.parent / "output" / "events" / "cinco-mayo-2025.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"✓  Generated: {out}")
    print("   Open in Chrome to preview at 1080×1920px")
