#!/usr/bin/env python3
"""
Park Regency / Fredy Gonzalez — Seller Seminar (Rebuild Sample)

Five sample slides demonstrating the new design system applied to Fredy's deck.
Same brand language as the welcome guide: forest green / cream / gold,
Josefin Sans + Cormorant Garamond, disciplined hierarchy, premium spacing.

Format: 1280×720 logical (16:9 widescreen). Render at 2× for 2560×1440 output.

Slides included in this sample:
    01 — Cover
    02 — Today's Agenda          (replaces P2 of original)
    03 — Meet Your Team          (replaces P4)
    04 — Reseda Market Overview  (replaces P11)
    05 — Ready to Sell? (Closing) (replaces P20)

Once approved, the remaining 15 slides apply the same system.

Usage:
    python3 toolkit/generate_seller_seminar.py
"""

import base64
from pathlib import Path

# ---------------------------------------------------------------------------
# Brand constants (locked to Park Regency identity)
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
    "goldLight":   "#d4b87a",
    "ink":         "#1a1a1a",
}
HF = "'Josefin Sans', sans-serif"
BF = "'Cormorant Garamond', Georgia, serif"
GOOGLE_FONTS = (
    "https://fonts.googleapis.com/css2?"
    "family=Josefin+Sans:wght@200;300;400;500;600&"
    "family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500;1,600&"
    "display=swap"
)

# ---------------------------------------------------------------------------
# Asset locations
# ---------------------------------------------------------------------------
TOOLKIT_DIR   = Path(__file__).resolve().parent
BRAND_DIR     = TOOLKIT_DIR / "brand"
FREDY_EXTRACT = Path("/tmp/fredy-extract")
OUTPUT_DIR    = Path.home() / "Downloads" / "park-regency-fredy-seminar"

# Canvas
W, H = 1280, 720


# ---------------------------------------------------------------------------
# Image helpers (mostly reused from welcome guide)
# ---------------------------------------------------------------------------
import zlib
import struct


def _b64_image(path: Path) -> str:
    if not path.exists():
        return ""
    ext = path.suffix.lstrip(".").lower()
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def _decode_png_rows(raw: bytes):
    pos = 8
    w = h = 0
    idat = []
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
                c = prev[i - bpp]  if i >= bpp else 0
                recon[i] = (row[i] + _paeth(a, prev[i], c)) & 0xFF
        else:
            recon = bytearray(row)
        rows.append(recon)
        prev = recon
    return w, h, rows


def _encode_png_rows(w, h, rows):
    def _chunk(ct, cd):
        crc = zlib.crc32(ct + cd) & 0xFFFFFFFF
        return struct.pack(">I", len(cd)) + ct + cd + struct.pack(">I", crc)
    out = bytearray()
    for row in rows:
        out += b"\x00" + bytes(row)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(out), 6)
    png  = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")
    return "data:image/png;base64," + base64.b64encode(png).decode()


def _make_white_on_transparent(b64_uri, threshold=200):
    raw = base64.b64decode(b64_uri.split(",", 1)[-1] if "," in b64_uri else b64_uri)
    w, h, rows = _decode_png_rows(raw)
    out_rows = []
    for row in rows:
        out_row = bytearray(w * 4)
        for x in range(w):
            o = x * 4
            r, g, b2 = row[o], row[o + 1], row[o + 2]
            if not (r >= threshold and g >= threshold and b2 >= threshold):
                out_row[o] = out_row[o + 1] = out_row[o + 2] = out_row[o + 3] = 255
        out_rows.append(out_row)
    return _encode_png_rows(w, h, out_rows)


# ---------------------------------------------------------------------------
# Asset loading
# ---------------------------------------------------------------------------
ASSETS = {}


def _load_assets():
    # Park Regency logos
    for key, fname in [
        ("pr_horizontal_green", "PR-logo-horizontal-green.png"),
        ("pr_mono_green",       "PR-monogram-green.png"),
        ("pr_mono_white",       "PR-monogram-white.png"),
        ("pr_mono_black",       "PR-monogram-black.png"),
    ]:
        p = BRAND_DIR / fname
        if p.exists():
            ASSETS[key] = _b64_image(p)

    # Derive a white-on-transparent version of the horizontal logo for dark bgs
    if ASSETS.get("pr_horizontal_green"):
        ASSETS["pr_horizontal_white"] = _make_white_on_transparent(
            ASSETS["pr_horizontal_green"]
        )

    # Fredy assets extracted from the original PDF
    ASSETS["fredy_headshot"] = _b64_image(FREDY_EXTRACT / "p01-img01-x2318.png")
    ASSETS["fredy_logo"]     = _b64_image(FREDY_EXTRACT / "p01-img02-x2317.png")
    ASSETS["fredy_qr"]       = _b64_image(FREDY_EXTRACT / "p20-img04-x92.png")


# ---------------------------------------------------------------------------
# Page wrapper
# ---------------------------------------------------------------------------
def _wrap(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{GOOGLE_FONTS}" rel="stylesheet">
  <style>
    * {{ margin:0; padding:0; box-sizing:border-box; }}
    html, body {{
      margin:0; padding:0;
      width:{W}px; height:{H}px;
      overflow:hidden;
      background:#1a1a1a;
    }}
    @media print {{
      html, body {{ background:white; }}
    }}
  </style>
</head>
<body>{body}</body>
</html>"""


def _slide(content, bg=None):
    bg_style = f"background:{bg};" if bg else f"background:{C['cream']};"
    return (
        f'<div style="width:{W}px;height:{H}px;overflow:hidden;position:relative;'
        f'{bg_style}font-family:{HF};">'
        f'{content}'
        f'</div>'
    )


# ---------------------------------------------------------------------------
# Reusable elements
# ---------------------------------------------------------------------------
def _gold_corners(opacity: float = 0.45, size: int = 32, inset: int = 28) -> str:
    """Decorative gold L-marks in all four corners."""
    g = C["gold"]
    return f"""
    <div style="position:absolute;top:{inset}px;left:{inset}px;z-index:5;">
      <div style="width:{size}px;height:1.5px;background:{g};opacity:{opacity};"></div>
      <div style="width:1.5px;height:{size}px;background:{g};opacity:{opacity};"></div>
    </div>
    <div style="position:absolute;top:{inset}px;right:{inset}px;display:flex;flex-direction:column;align-items:flex-end;z-index:5;">
      <div style="width:{size}px;height:1.5px;background:{g};opacity:{opacity};"></div>
      <div style="width:1.5px;height:{size}px;background:{g};opacity:{opacity};align-self:flex-end;"></div>
    </div>
    <div style="position:absolute;bottom:{inset}px;left:{inset}px;display:flex;flex-direction:column-reverse;z-index:5;">
      <div style="width:{size}px;height:1.5px;background:{g};opacity:{opacity};"></div>
      <div style="width:1.5px;height:{size}px;background:{g};opacity:{opacity};"></div>
    </div>
    <div style="position:absolute;bottom:{inset}px;right:{inset}px;display:flex;flex-direction:column-reverse;align-items:flex-end;z-index:5;">
      <div style="width:{size}px;height:1.5px;background:{g};opacity:{opacity};"></div>
      <div style="width:1.5px;height:{size}px;background:{g};opacity:{opacity};align-self:flex-end;"></div>
    </div>
    """


def _co_brand_strip(dark_bg=True):
    """Top-bar co-branding: PR mono on left, Fredy name on right.

    dark_bg=True  → white logo + cream text  (for forest/dark slides)
    dark_bg=False → green logo + forest text (for cream/light slides)
    """
    logo_key   = "pr_mono_white"  if dark_bg else "pr_mono_green"
    text_color = C["cream"]       if dark_bg else C["forest"]
    sub_color  = C["sageLight"]   if dark_bg else C["sage"]

    pr = ""
    if ASSETS.get(logo_key):
        pr = (f'<img src="{ASSETS[logo_key]}" '
              f'style="height:34px;display:block;opacity:0.95;" />')
    return f"""
    <div style="position:absolute;top:24px;left:32px;display:flex;align-items:center;gap:14px;z-index:6;">
      {pr}
      <div style="width:1px;height:26px;background:{C['gold']};opacity:0.55;"></div>
      <div style="font-family:{HF};font-size:11px;font-weight:300;letter-spacing:0.40em;
                  text-transform:uppercase;color:{text_color};">
        Park Regency
      </div>
    </div>
    <div style="position:absolute;top:24px;right:32px;text-align:right;z-index:6;">
      <div style="font-family:{HF};font-size:14px;font-weight:400;letter-spacing:0.32em;
                  text-transform:uppercase;color:{C['gold']};">FREDY GONZALEZ</div>
      <div style="font-family:{BF};font-size:12px;font-style:italic;
                  color:{sub_color};margin-top:2px;letter-spacing:0.04em;">
        Realtor &middot; Reseda Specialist
      </div>
    </div>
    """


def _slide_label(text: str) -> str:
    """Small section label used at the top-left of content slides."""
    return (
        f'<div style="font-family:{HF};font-size:11px;font-weight:300;'
        f'letter-spacing:0.46em;text-transform:uppercase;color:{C["gold"]};'
        f'margin-bottom:8px;">{text}</div>'
        f'<div style="width:48px;height:1px;background:{C["gold"]};opacity:0.7;"></div>'
    )


def _portrait(name_initials, photo_b64=None, size=130, frame_color=None):
    """
    Round portrait. If a photo is provided, render it centered. Otherwise show
    the initials in Cormorant on a sage-green disc. Either way the frame is
    forest-dark + gold, so Fredy's black-backdrop photo blends seamlessly with
    the placeholder discs.
    """
    fc = frame_color or C["gold"]
    inner_size = size - 8
    if photo_b64:
        inner = (
            f'<img src="{photo_b64}" '
            f'style="width:{inner_size}px;height:{inner_size}px;'
            f'object-fit:cover;border-radius:50%;display:block;'
            f'background:{C["forestDark"]};" />'
        )
    else:
        inner = (
            f'<div style="width:{inner_size}px;height:{inner_size}px;'
            f'border-radius:50%;background:{C["forestDark"]};'
            f'display:flex;align-items:center;justify-content:center;">'
            f'<span style="font-family:{BF};font-size:{int(inner_size*0.34)}px;'
            f'font-weight:500;color:{C["gold"]};letter-spacing:0.04em;">'
            f'{name_initials}</span></div>'
        )
    return (
        f'<div style="width:{size}px;height:{size}px;border-radius:50%;'
        f'border:2px solid {fc};padding:2px;background:{C["forestDark"]};'
        f'display:flex;align-items:center;justify-content:center;'
        f'box-shadow:0 4px 14px rgba(0,0,0,0.18);">'
        f'{inner}'
        f'</div>'
    )


# ===========================================================================
# SLIDE BUILDERS
# ===========================================================================

# ---------------------------------------------------------------------------
# 01 — Cover
# ---------------------------------------------------------------------------
def build_cover() -> str:
    pr_logo = ""
    if ASSETS.get("pr_horizontal_white"):
        pr_logo = (f'<img src="{ASSETS["pr_horizontal_white"]}" '
                   f'style="height:30px;display:block;opacity:0.95;" />')

    body = f"""
  <!-- Subtle diagonal stripe pattern -->
  <div style="position:absolute;inset:0;
              background:
                repeating-linear-gradient(135deg,
                  transparent 0px, transparent 70px,
                  rgba(196,161,90,0.04) 70px, rgba(196,161,90,0.04) 71px);"></div>

  {_gold_corners(opacity=0.55, size=42, inset=34)}

  <!-- Top: co-brand strip -->
  <div style="position:absolute;top:32px;left:34px;display:flex;align-items:center;gap:18px;z-index:6;">
    {pr_logo}
    <div style="width:1px;height:24px;background:{C['gold']};opacity:0.55;"></div>
    <div style="font-family:{HF};font-size:11px;font-weight:300;letter-spacing:0.44em;
                text-transform:uppercase;color:{C['cream']};">
      Presents
    </div>
  </div>

  <div style="position:absolute;top:34px;right:34px;text-align:right;z-index:6;">
    <div style="font-family:{HF};font-size:13px;font-weight:300;letter-spacing:0.42em;
                text-transform:uppercase;color:{C['gold']};">An Educational Event</div>
  </div>

  <!-- Center: editorial headline -->
  <div style="position:absolute;left:0;right:0;top:50%;transform:translateY(-50%);
              padding:0 90px;text-align:center;">

    <div style="font-family:{HF};font-size:13px;font-weight:300;letter-spacing:0.62em;
                text-transform:uppercase;color:{C['gold']};margin-bottom:22px;">
      &mdash;&nbsp;&nbsp; Seller Seminar &nbsp;&nbsp;&mdash;
    </div>

    <div style="font-family:{HF};font-size:78px;font-weight:200;letter-spacing:0.10em;
                text-transform:uppercase;color:{C['cream']};line-height:0.95;
                margin-bottom:6px;">
      Reseda Home
    </div>
    <div style="font-family:{HF};font-size:78px;font-weight:300;letter-spacing:0.10em;
                text-transform:uppercase;color:{C['gold']};line-height:0.95;">
      Seller Seminar
    </div>

    <div style="display:flex;align-items:center;justify-content:center;gap:18px;margin:28px 0 18px;">
      <div style="width:60px;height:1px;background:{C['gold']};opacity:0.65;"></div>
      <div style="width:5px;height:5px;background:{C['gold']};transform:rotate(45deg);"></div>
      <div style="width:60px;height:1px;background:{C['gold']};opacity:0.65;"></div>
    </div>

    <div style="font-family:{BF};font-size:25px;font-style:italic;
                color:{C['sageLight']};line-height:1.50;max-width:760px;margin:0 auto;">
      Selling your Reseda home for top dollar in today&rsquo;s market.
    </div>
  </div>

  <!-- Bottom: 3-column event details -->
  <div style="position:absolute;bottom:48px;left:80px;right:80px;
              display:flex;align-items:center;justify-content:space-between;
              padding:24px 0;border-top:1px solid rgba(196,161,90,0.35);
              border-bottom:1px solid rgba(196,161,90,0.35);">

    <div style="text-align:center;flex:1;">
      <div style="font-family:{HF};font-size:10px;font-weight:300;letter-spacing:0.42em;
                  text-transform:uppercase;color:{C['gold']};margin-bottom:6px;">Date</div>
      <div style="font-family:{BF};font-size:21px;color:{C['cream']};
                  letter-spacing:0.02em;">Saturday, April 25, 2026</div>
    </div>

    <div style="width:1px;height:38px;background:{C['gold']};opacity:0.35;"></div>

    <div style="text-align:center;flex:1;">
      <div style="font-family:{HF};font-size:10px;font-weight:300;letter-spacing:0.42em;
                  text-transform:uppercase;color:{C['gold']};margin-bottom:6px;">Time</div>
      <div style="font-family:{BF};font-size:21px;color:{C['cream']};
                  letter-spacing:0.02em;">10:00 AM &ndash; 12:00 PM</div>
    </div>

    <div style="width:1px;height:38px;background:{C['gold']};opacity:0.35;"></div>

    <div style="text-align:center;flex:1;">
      <div style="font-family:{HF};font-size:10px;font-weight:300;letter-spacing:0.42em;
                  text-transform:uppercase;color:{C['gold']};margin-bottom:6px;">Location</div>
      <div style="font-family:{BF};font-size:21px;color:{C['cream']};
                  letter-spacing:0.02em;">9275 Corbin Ave, Northridge</div>
    </div>
  </div>
"""
    return _wrap("Reseda Seller Seminar — Cover", _slide(body, bg=C["forest"]))


# ---------------------------------------------------------------------------
# 02 — Today's Agenda
# ---------------------------------------------------------------------------
def build_agenda() -> str:
    items = [
        ("01", "Reseda Market Overview",      "Current prices, trends &amp; what buyers want today"),
        ("02", "Preparing Your Home",         "Staging, repairs &amp; curb appeal that pay off"),
        ("03", "Pricing Strategy",            "How to price for maximum return"),
        ("04", "AS-IS vs. Repairs",           "Which strategy maximizes your net proceeds"),
        ("05", "Capital Gains Tax",           "Exclusions, rates &amp; what you owe (or don&rsquo;t)"),
        ("06", "Seller Closing Costs",        "Every fee explained &mdash; plus your net sheet"),
        ("07", "Our Marketing Plan",          "Maximum exposure = maximum offers"),
        ("08", "Offers, Negotiation &amp; Closing", "From accepted offer to your proceeds check"),
        ("09", "The Four Experts on Your Team", "Title &middot; Escrow &middot; Loan &middot; Insurance"),
    ]

    def _card(num, title, sub):
        return f"""
        <div style="background:{C['cream']};padding:22px 22px 20px;
                    border-left:3px solid {C['gold']};
                    box-shadow:0 1px 0 rgba(55,67,43,0.06);
                    display:flex;flex-direction:column;justify-content:space-between;
                    min-height:130px;">
          <div style="display:flex;align-items:flex-start;gap:18px;">
            <div style="font-family:{BF};font-size:38px;font-weight:500;
                        color:{C['gold']};line-height:0.9;letter-spacing:-0.01em;">
              {num}
            </div>
            <div style="flex:1;">
              <div style="font-family:{HF};font-size:14px;font-weight:400;
                          letter-spacing:0.16em;text-transform:uppercase;
                          color:{C['forest']};line-height:1.18;margin-bottom:6px;">
                {title}
              </div>
              <div style="font-family:{BF};font-size:15px;color:{C['sage']};
                          font-style:italic;line-height:1.45;">
                {sub}
              </div>
            </div>
          </div>
        </div>
        """

    cards = "\n".join(_card(*item) for item in items)

    body = f"""
  {_co_brand_strip(dark_bg=False)}

  <!-- Header -->
  <div style="position:absolute;top:78px;left:60px;right:60px;">
    {_slide_label("Saturday, April 25 &middot; 10AM &ndash; 12PM &middot; 9275 Corbin Ave")}
    <div style="font-family:{HF};font-size:42px;font-weight:300;letter-spacing:0.16em;
                text-transform:uppercase;color:{C['forest']};line-height:1.0;
                margin-top:14px;">Today&rsquo;s Agenda</div>
  </div>

  <!-- 3x3 grid -->
  <div style="position:absolute;top:200px;left:60px;right:60px;bottom:74px;
              display:grid;grid-template-columns:repeat(3,1fr);
              grid-template-rows:repeat(3,1fr);gap:14px;">
    {cards}
  </div>

  <!-- Bottom note -->
  <div style="position:absolute;bottom:24px;left:60px;right:60px;text-align:center;">
    <div style="font-family:{HF};font-size:11px;font-weight:300;letter-spacing:0.30em;
                text-transform:uppercase;color:{C['sage']};">
      Light refreshments provided
      &nbsp;&middot;&nbsp; Q&amp;A throughout
      &nbsp;&middot;&nbsp; Free home valuation after the seminar
    </div>
  </div>
"""
    return _wrap("Reseda Seller Seminar — Agenda", _slide(body, bg=C["cream"]))


# ---------------------------------------------------------------------------
# 03 — Meet Your Team
# ---------------------------------------------------------------------------
def build_team() -> str:
    fredy_photo = ASSETS.get("fredy_headshot", "")

    team = [
        # (initials, name,            role,                photo_b64,   primary)
        ("FG", "Fredy Gonzalez",   "Listing Agent / REALTOR\u00ae", fredy_photo, True),
        ("SK", "Sandy Krause",     "Title Insurance",   None, False),
        ("GR", "Gaby Rojas",       "Escrow Officer",    None, False),
        ("AP", "Alma Pulido",      "Loan Officer",      None, False),
        ("GM", "George Martinez",  "Insurance Rep",     None, False),
    ]

    role_descriptions = {
        "Listing Agent / REALTOR\u00ae":
            "Leads strategy, marketing, negotiation &amp; coordination from listing day to closing day.",
        "Title Insurance":
            "Researches ownership history &amp; issues your title insurance policy at closing.",
        "Escrow Officer":
            "Neutral third party managing all funds, documents &amp; final disbursements.",
        "Loan Officer":
            "Qualifies the buyer&rsquo;s financing and works to fund the loan on time.",
        "Insurance Rep":
            "Ensures the buyer has proper hazard / fire coverage locked in before closing.",
    }

    def _card(initials, name, role, photo, primary):
        size = 138 if primary else 110
        portrait = _portrait(initials, photo, size=size)
        name_size = 18 if primary else 16
        return f"""
        <div style="flex:{2 if primary else 1};text-align:center;
                    padding:28px 14px 18px;
                    {'background:rgba(196,161,90,0.06);' if primary else ''}">
          <div style="display:flex;justify-content:center;margin-bottom:18px;">
            {portrait}
          </div>
          <div style="font-family:{HF};font-size:{name_size}px;font-weight:400;
                      letter-spacing:0.18em;text-transform:uppercase;
                      color:{C['forest']};margin-bottom:6px;">
            {name}
          </div>
          <div style="font-family:{HF};font-size:11px;font-weight:300;letter-spacing:0.34em;
                      text-transform:uppercase;color:{C['gold']};margin-bottom:12px;">
            {role}
          </div>
          <div style="width:32px;height:1px;background:{C['gold']};opacity:0.55;
                      margin:0 auto 14px;"></div>
          <div style="font-family:{BF};font-size:15px;color:{C['forest']};
                      line-height:1.55;max-width:200px;margin:0 auto;">
            {role_descriptions[role]}
          </div>
        </div>
        """

    cards = "".join(_card(*member) for member in team)

    body = f"""
  <!-- Top header band: forest -->
  <div style="position:absolute;top:0;left:0;right:0;height:140px;
              background:{C['forest']};
              display:flex;flex-direction:column;justify-content:center;padding:0 60px;">

    <div style="display:flex;align-items:flex-end;justify-content:space-between;">
      <div>
        <div style="font-family:{HF};font-size:11px;font-weight:300;letter-spacing:0.46em;
                    text-transform:uppercase;color:{C['gold']};margin-bottom:8px;">
          The Specialists Working For You
        </div>
        <div style="font-family:{HF};font-size:38px;font-weight:300;letter-spacing:0.16em;
                    text-transform:uppercase;color:{C['cream']};line-height:1.0;">
          Meet Your Team
        </div>
      </div>

      <div style="text-align:right;font-family:{BF};font-size:17px;font-style:italic;
                  color:{C['sageLight']};line-height:1.45;max-width:300px;">
        Every specialist below plays a critical<br>role in getting you to the closing table.
      </div>
    </div>
  </div>

  <!-- Cards -->
  <div style="position:absolute;top:140px;left:0;right:0;bottom:0;
              display:flex;align-items:center;padding:0 24px;">
    {cards}
  </div>
"""
    return _wrap("Reseda Seller Seminar — Meet Your Team", _slide(body, bg=C["cream"]))


# ---------------------------------------------------------------------------
# 04 — Reseda Market Overview
# ---------------------------------------------------------------------------
def build_market() -> str:
    def _stat(big, label, sub):
        return f"""
        <div style="flex:1;text-align:center;padding:0 18px;">
          <div style="font-family:{BF};font-size:72px;font-weight:600;
                      color:{C['forest']};line-height:0.92;letter-spacing:-0.02em;">
            {big}
          </div>
          <div style="width:36px;height:1px;background:{C['gold']};
                      margin:14px auto;"></div>
          <div style="font-family:{HF};font-size:13px;font-weight:400;letter-spacing:0.32em;
                      text-transform:uppercase;color:{C['forest']};margin-bottom:8px;">
            {label}
          </div>
          <div style="font-family:{BF};font-size:14px;font-style:italic;
                      color:{C['sage']};">
            {sub}
          </div>
        </div>
        """

    stats = (
        _stat("$778K", "Median Sale Price", "Feb 2026 &middot; Redfin / MLS")
        + f'<div style="width:1px;background:{C["gold"]};opacity:0.30;align-self:stretch;"></div>'
        + _stat("52", "Days on Market", "Up from 35 days last year")
        + f'<div style="width:1px;background:{C["gold"]};opacity:0.30;align-self:stretch;"></div>'
        + _stat("97.9%", "Sale-to-List Ratio", "California &middot; Dec 2025 &middot; C.A.R.")
    )

    insights = [
        "Longer market times mean pricing &amp; staging matter more than ever.",
        "Fewer bidding wars &mdash; condition and presentation are king.",
        "Buyers have options. Your home must stand out from day one.",
        "Right pricing from listing day is the single most important decision.",
    ]

    insight_html = "".join(f"""
        <div style="display:flex;gap:14px;padding:11px 0;
                    border-bottom:1px solid rgba(196,161,90,0.22);">
          <div style="width:6px;height:6px;background:{C['gold']};
                      transform:rotate(45deg);flex-shrink:0;margin-top:9px;"></div>
          <div style="font-family:{BF};font-size:16px;color:{C['forest']};
                      line-height:1.55;">{txt}</div>
        </div>
        """ for txt in insights)

    # Chart: simple SVG sparkline-style line chart of 9 quarterly data points
    points = [(0, 740), (1, 770), (2, 800), (3, 790), (4, 810),
              (5, 870), (6, 805), (7, 790), (8, 778)]
    labels = ["Q1\u201924", "Q2\u201924", "Q3\u201924", "Q4\u201924",
              "Q1\u201925", "Q2\u201925", "Q3\u201925", "Q4\u201925", "Feb \u201926"]
    chart_w, chart_h = 520, 200
    pad_l, pad_r, pad_t, pad_b = 30, 18, 16, 32
    plot_w = chart_w - pad_l - pad_r
    plot_h = chart_h - pad_t - pad_b
    ymin, ymax = 720, 880
    coords = []
    for i, (x, y) in enumerate(points):
        cx = pad_l + (i / (len(points) - 1)) * plot_w
        cy = pad_t + (1 - (y - ymin) / (ymax - ymin)) * plot_h
        coords.append((cx, cy))
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{C["gold"]}"/>' for x, y in coords)
    label_text = "".join(
        f'<text x="{coords[i][0]:.1f}" y="{chart_h - 8}" '
        f'font-family="Josefin Sans" font-size="9" fill="{C["sage"]}" '
        f'text-anchor="middle" letter-spacing="1">{labels[i]}</text>'
        for i in range(len(points))
    )
    yaxis = "".join(
        f'<text x="{pad_l - 6}" y="{pad_t + (1 - (val - ymin) / (ymax - ymin)) * plot_h + 3:.1f}" '
        f'font-family="Josefin Sans" font-size="9" fill="{C["sage"]}" '
        f'text-anchor="end">${val}K</text>'
        for val in [750, 800, 850]
    )

    body = f"""
  <!-- Top dark band -->
  <div style="position:absolute;top:0;left:0;right:0;height:120px;
              background:{C['forest']};display:flex;align-items:center;
              justify-content:space-between;padding:0 60px;">
    <div>
      <div style="font-family:{HF};font-size:11px;font-weight:300;letter-spacing:0.46em;
                  text-transform:uppercase;color:{C['gold']};margin-bottom:8px;">
        San Fernando Valley &middot; 2026
      </div>
      <div style="font-family:{HF};font-size:34px;font-weight:300;letter-spacing:0.18em;
                  text-transform:uppercase;color:{C['cream']};line-height:1.0;">
        Reseda Market Overview
      </div>
    </div>
    <div style="text-align:right;font-family:{BF};font-size:16px;font-style:italic;
                color:{C['sageLight']};max-width:280px;line-height:1.45;">
      Where the market is &mdash; and what it means for your sale.
    </div>
  </div>

  <!-- Hero stats row -->
  <div style="position:absolute;top:138px;left:40px;right:40px;height:200px;
              background:{C['cream']};display:flex;align-items:center;
              justify-content:space-between;border:1px solid rgba(196,161,90,0.28);">
    {stats}
  </div>

  <!-- Bottom split: chart + insights -->
  <div style="position:absolute;top:362px;left:40px;right:40px;bottom:30px;
              display:flex;gap:24px;">

    <!-- Chart -->
    <div style="flex:1.35;background:{C['creamDark']};padding:18px 22px;
                display:flex;flex-direction:column;">
      <div style="font-family:{HF};font-size:11px;font-weight:300;letter-spacing:0.36em;
                  text-transform:uppercase;color:{C['forest']};margin-bottom:4px;">
        Reseda Median Sale Price Trend
      </div>
      <div style="width:32px;height:1px;background:{C['gold']};opacity:0.7;margin-bottom:8px;"></div>
      <svg viewBox="0 0 {chart_w} {chart_h}" width="100%" height="100%"
           preserveAspectRatio="xMidYMid meet"
           style="flex:1;">
        <line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{chart_h - pad_b}"
              stroke="{C['sage']}" stroke-opacity="0.3" stroke-width="0.8"/>
        <line x1="{pad_l}" y1="{chart_h - pad_b}" x2="{chart_w - pad_r}" y2="{chart_h - pad_b}"
              stroke="{C['sage']}" stroke-opacity="0.3" stroke-width="0.8"/>
        {yaxis}
        <polyline points="{poly}" fill="none" stroke="{C['gold']}"
                  stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>
        {dots}
        {label_text}
      </svg>
    </div>

    <!-- Insights -->
    <div style="flex:1;background:{C['forest']};padding:24px 26px;color:{C['cream']};">
      <div style="font-family:{HF};font-size:11px;font-weight:300;letter-spacing:0.40em;
                  text-transform:uppercase;color:{C['gold']};margin-bottom:6px;">
        What This Means For You
      </div>
      <div style="width:32px;height:1px;background:{C['gold']};opacity:0.7;
                  margin-bottom:14px;"></div>
      <div style="color:{C['cream']};">
        {insight_html}
      </div>
    </div>
  </div>
"""
    return _wrap("Reseda Seller Seminar — Market Overview", _slide(body, bg=C["cream"]))


# ---------------------------------------------------------------------------
# 05 — Ready to Sell? (Closing CTA)
# ---------------------------------------------------------------------------
def build_cta() -> str:
    fredy_photo = ASSETS.get("fredy_headshot", "")
    qr = ASSETS.get("fredy_qr", "")

    steps = [
        ("01", "Schedule",  "Book your FREE home valuation"),
        ("02", "Tour",      "Fredy walks your home &amp; reviews your goals"),
        ("03", "Strategy",  "Receive your custom selling plan"),
        ("04", "List",      "Hit the market &mdash; we go to work"),
    ]
    step_html = "".join(f"""
      <div style="display:flex;align-items:flex-start;gap:18px;
                  padding:14px 0;border-bottom:1px solid rgba(196,161,90,0.18);">
        <div style="font-family:{BF};font-size:30px;font-weight:500;color:{C['gold']};
                    line-height:0.9;min-width:42px;">{n}</div>
        <div>
          <div style="font-family:{HF};font-size:14px;font-weight:400;letter-spacing:0.24em;
                      text-transform:uppercase;color:{C['cream']};">{title}</div>
          <div style="font-family:{BF};font-size:15px;color:{C['sageLight']};
                      font-style:italic;margin-top:3px;">{sub}</div>
        </div>
      </div>
    """ for n, title, sub in steps)

    portrait_html = ""
    if fredy_photo:
        portrait_html = f"""
        <div style="width:160px;height:160px;border-radius:50%;
                    border:3px solid {C['gold']};padding:3px;background:{C['forestDark']};
                    margin:0 auto 18px;">
          <img src="{fredy_photo}" style="width:154px;height:154px;border-radius:50%;
                       object-fit:cover;display:block;" />
        </div>"""

    qr_html = ""
    if qr:
        qr_html = f"""
        <div style="background:{C['cream']};padding:8px;display:inline-block;margin-top:10px;">
          <img src="{qr}" style="width:78px;height:78px;display:block;" />
        </div>
        <div style="font-family:{HF};font-size:9px;font-weight:300;letter-spacing:0.30em;
                    text-transform:uppercase;color:{C['sageLight']};margin-top:6px;">
          Watch on YouTube
        </div>"""

    body = f"""
  {_gold_corners(opacity=0.45, size=42, inset=30)}

  <!-- subtle stripe -->
  <div style="position:absolute;inset:0;
              background:repeating-linear-gradient(135deg,
                transparent 0px, transparent 70px,
                rgba(196,161,90,0.04) 70px, rgba(196,161,90,0.04) 71px);"></div>

  <!-- Left 60%: editorial CTA -->
  <div style="position:absolute;top:0;bottom:0;left:0;width:60%;
              padding:72px 60px 60px;display:flex;flex-direction:column;
              justify-content:center;">

    <div style="font-family:{HF};font-size:11px;font-weight:300;letter-spacing:0.50em;
                text-transform:uppercase;color:{C['gold']};margin-bottom:14px;">
      Your Next Step
    </div>
    <div style="width:48px;height:1px;background:{C['gold']};opacity:0.7;margin-bottom:24px;"></div>

    <div style="font-family:{HF};font-size:80px;font-weight:200;letter-spacing:0.08em;
                text-transform:uppercase;color:{C['cream']};line-height:0.92;">
      Ready
    </div>
    <div style="font-family:{HF};font-size:80px;font-weight:300;letter-spacing:0.08em;
                text-transform:uppercase;color:{C['gold']};line-height:0.92;">
      to&nbsp;sell?
    </div>

    <div style="font-family:{BF};font-size:21px;font-style:italic;color:{C['sageLight']};
                margin:22px 0 26px;line-height:1.4;max-width:520px;">
      Let&rsquo;s get your home sold for top dollar. Call or text Fredy today &mdash; he&rsquo;ll answer.
    </div>

    <div>
      {step_html}
    </div>
  </div>

  <!-- Right 40%: Fredy contact card -->
  <div style="position:absolute;top:60px;bottom:60px;right:60px;width:32%;
              background:{C['forestDark']};padding:32px 28px;text-align:center;
              display:flex;flex-direction:column;justify-content:center;
              border-left:3px solid {C['gold']};">

    {portrait_html}

    <div style="font-family:{HF};font-size:18px;font-weight:400;letter-spacing:0.26em;
                text-transform:uppercase;color:{C['cream']};margin-bottom:4px;">
      Fredy Gonzalez
    </div>
    <div style="font-family:{HF};font-size:11px;font-weight:300;letter-spacing:0.32em;
                text-transform:uppercase;color:{C['gold']};">
      Realtor &middot; Reseda Specialist
    </div>

    <div style="width:48px;height:1px;background:{C['gold']};opacity:0.65;
                margin:18px auto;"></div>

    <div style="font-family:{BF};font-size:18px;color:{C['cream']};line-height:1.65;">
      <div style="margin-bottom:4px;">(818) 689-3471</div>
      <div style="font-size:14px;font-style:italic;color:{C['sageLight']};">
        fredygonzalezrealestate@gmail.com
      </div>
      <div style="font-size:14px;font-style:italic;color:{C['sageLight']};margin-top:2px;">
        fredysellsla.com
      </div>
    </div>

    {qr_html}
  </div>
"""
    return _wrap("Reseda Seller Seminar — Ready to Sell?", _slide(body, bg=C["forest"]))


# ===========================================================================
# Main
# ===========================================================================
def main():
    print()
    print("  Park Regency / Fredy Gonzalez \u2014 Seller Seminar Sample")
    print("  Loading assets\u2026")
    _load_assets()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    slides = [
        ("01-cover.html",  "Cover",            build_cover),
        ("02-agenda.html", "Today\u2019s Agenda",   build_agenda),
        ("03-team.html",   "Meet Your Team",   build_team),
        ("04-market.html", "Market Overview",  build_market),
        ("05-cta.html",    "Ready to Sell?",   build_cta),
    ]

    print()
    for fname, title, builder in slides:
        html = builder()
        out = OUTPUT_DIR / fname
        out.write_text(html, encoding="utf-8")
        kb = len(html.encode("utf-8")) // 1024
        print(f"  \u2713  {fname:<22}  ({title:<22})  {kb:>5} KB")

    print()
    print(f"  Output \u2192 {OUTPUT_DIR}")
    print()


if __name__ == "__main__":
    main()
