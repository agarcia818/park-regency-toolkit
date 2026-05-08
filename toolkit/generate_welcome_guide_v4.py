#!/usr/bin/env python3
"""
Park Regency — Welcome Guide Generator  (v4 — with authentic Park Regency photos)
1275×1650 px canvas  (8.5×11" @ 150 logical dpi)
Render at --force-device-scale-factor=2 → 2550×3300 px = 300 DPI

Photos integrated on 4 pages:
  - P04 Marketing:   print shop duotone split
  - P08 Advantages:  ice cream truck hero (rembg transparent PNG)
  - P09 Events:      holiday celebration full-bleed cinematic
  - P10 Investment:  team dinner warm-mono accent

Outputs to  ~/Downloads/park-regency-welcome-guide-v4/
(Original v3 output is preserved in ~/Downloads/park-regency-welcome-guide/)

Usage:  python3 toolkit/generate_welcome_guide_v4.py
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
    "goldLight":   "#d4b87a",
}
HF = "'Josefin Sans', sans-serif"
BF = "'Cormorant Garamond', Georgia, serif"
GOOGLE_FONTS = (
    "https://fonts.googleapis.com/css2?"
    "family=Josefin+Sans:wght@200;300;400;600&"
    "family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500;1,600&"
    "display=swap"
)

BRAND_DIR  = Path(__file__).resolve().parent / "brand"
IMAGES_DIR = Path("/tmp/welcome-guide-extract/images")
OUTPUT_DIR = Path.home() / "Downloads" / "park-regency-welcome-guide-v4"
PHOTOS_DIR = Path.home() / "Downloads" / "park-regency-welcome-guide" / "photo-examples"

LOGOS: dict = {}
IMGS:  dict = {}
PHOTOS: dict = {}  # feature photos: ice_cream (PNG w/ alpha), print_shop, holiday_1, dinner

# Only real team headshots
IMAGE_MAP = {
    "joe_alexander": "page06-img10.jpeg",
    "patrick_pace":  "page06-img14.jpeg",  # rotated: was Scott's
    "ken_engeron":   "page06-img11.jpeg",  # rotated: was Patrick's
    "jim_sandoval":  "page06-img13.jpeg",
    "scott_green":   "page06-img12.jpeg",  # rotated: was Ken's
    "angel_garcia":  "page06-img15.jpeg",
}

W, H   = 1275, 1650
HDR    = 112   # header bar height
FTR    = 62    # footer bar height
CONT   = H - HDR - FTR   # 1476  main content height


# ---------------------------------------------------------------------------
# PNG utilities (unchanged from v2)
# ---------------------------------------------------------------------------

def _decode_png_rows(raw: bytes):
    pos = 8
    w = h = 0
    idat_chunks = []
    while pos < len(raw):
        length     = struct.unpack(">I", raw[pos:pos + 4])[0]
        chunk_type = raw[pos + 4:pos + 8]
        chunk_data = raw[pos + 8:pos + 8 + length]
        if chunk_type == b"IHDR":
            w, h = struct.unpack(">II", chunk_data[:8])
        elif chunk_type == b"IDAT":
            idat_chunks.append(chunk_data)
        elif chunk_type == b"IEND":
            break
        pos += 12 + length
    bpp    = 4
    stride = w * bpp
    pixels = zlib.decompress(b"".join(idat_chunks))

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
    bpp = 4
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
            r, g, b2 = row[o], row[o+1], row[o+2]
            if not (r >= threshold and g >= threshold and b2 >= threshold):
                out_row[o] = out_row[o+1] = out_row[o+2] = out_row[o+3] = 255
        out_rows.append(out_row)
    return _encode_png_rows(w, h, out_rows)


def _remove_white_bg(b64_uri, threshold=228):
    raw = base64.b64decode(b64_uri.split(",", 1)[-1] if "," in b64_uri else b64_uri)
    w, h, rows = _decode_png_rows(raw)
    out_rows = []
    for row in rows:
        out_row = bytearray(w * 4)
        for x in range(w):
            o = x * 4
            r, g, b2 = row[o], row[o+1], row[o+2]
            if r >= threshold and g >= threshold and b2 >= threshold:
                out_row[o] = out_row[o+1] = out_row[o+2] = out_row[o+3] = 0
            else:
                out_row[o]=r; out_row[o+1]=g; out_row[o+2]=b2; out_row[o+3]=255
        out_rows.append(out_row)
    return _encode_png_rows(w, h, out_rows)


# ---------------------------------------------------------------------------
# Asset loading
# ---------------------------------------------------------------------------

def _load_logos():
    global LOGOS
    mapping = {
        "mono_black":       "PR-monogram-black.png",
        "mono_green":       "PR-monogram-green.png",
        "horizontal_green": "PR-logo-horizontal-green.png",
        "stacked_green":    "PR-logo-stacked-green.png",
    }
    for key, fname in mapping.items():
        p = BRAND_DIR / fname
        if p.exists():
            LOGOS[key] = "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()
    if LOGOS.get("horizontal_green"):
        LOGOS["horizontal_transparent"] = _remove_white_bg(LOGOS["horizontal_green"])
        LOGOS["horizontal_white"]        = _make_white_on_transparent(LOGOS["horizontal_green"])
    if LOGOS.get("mono_green"):
        LOGOS["mono_transparent"] = _remove_white_bg(LOGOS["mono_green"])
    if LOGOS.get("mono_black"):
        LOGOS["mono_white"] = _make_white_on_transparent(LOGOS["mono_black"])


def _load_images():
    global IMGS
    for key, fname in IMAGE_MAP.items():
        p = IMAGES_DIR / fname
        if p.exists():
            ext  = p.suffix.lstrip(".").lower()
            mime = "image/jpeg" if ext in ("jpg","jpeg") else f"image/{ext}"
            IMGS[key] = f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def _load_feature_photos():
    """Load authentic Park Regency photos (processed by photo-examples pipeline)."""
    global PHOTOS
    photo_sources = {
        "ice_cream":  (PHOTOS_DIR / "ice_cream.png",    "image/png"),
        "print_shop": (PHOTOS_DIR / "print_shop.jpg",   "image/jpeg"),
        "holiday_1":  (PHOTOS_DIR / "holiday_1.jpg",    "image/jpeg"),
        "dinner":     (PHOTOS_DIR / "dinner.jpg",       "image/jpeg"),
    }
    for key, (path, mime) in photo_sources.items():
        if path.exists():
            PHOTOS[key] = f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()
        else:
            print(f"  ⚠  missing photo: {path}")


# ---------------------------------------------------------------------------
# HTML wrapper
# ---------------------------------------------------------------------------

def _html_wrapper(title, body):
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
    html {{ background:#e8e4de; min-height:100%; }}
    body {{ display:flex; align-items:center; justify-content:center;
            min-height:100vh; padding:40px; }}
    @media print {{ html,body {{ background:white; padding:0; margin:0; }}
                    body {{ display:block; }} }}
  </style>
</head>
<body>{body}</body>
</html>"""


# ---------------------------------------------------------------------------
# Shared components
# ---------------------------------------------------------------------------

def _canvas(content, bg=None):
    bg_style = f"background:{bg};" if bg else f"background:{C['cream']};"
    return (
        f'<div style="width:{W}px;height:{H}px;overflow:hidden;position:relative;'
        f'{bg_style}font-family:{HF};">'
        + content +
        '</div>'
    )


def _header(title):
    logo = ""
    if LOGOS.get("horizontal_white"):
        logo = f'<img src="{LOGOS["horizontal_white"]}" style="height:46px;display:block;" />'
    elif LOGOS.get("mono_white"):
        logo = f'<img src="{LOGOS["mono_white"]}" style="height:46px;display:block;" />'
    return (
        f'<div style="width:{W}px;height:{HDR}px;background:{C["forest"]};'
        f'display:flex;align-items:center;justify-content:space-between;'
        f'padding:0 60px;flex-shrink:0;position:relative;z-index:2;">'
        f'<div>{logo}</div>'
        f'<div style="font-family:{HF};font-size:20px;font-weight:300;'
        f'letter-spacing:0.38em;text-transform:uppercase;color:{C["cream"]};">'
        f'{title}</div>'
        f'</div>'
    )


def _footer():
    return (
        f'<div style="width:{W}px;height:{FTR}px;background:{C["forest"]};'
        f'display:flex;align-items:center;justify-content:center;flex-shrink:0;">'
        f'<div style="font-family:{HF};font-size:15px;font-weight:300;'
        f'letter-spacing:0.30em;text-transform:uppercase;color:{C["sage"]};">'
        f'PARK REGENCY &nbsp;&nbsp;&middot;&nbsp;&nbsp; www.parkregency.com'
        f'</div></div>'
    )


def _sec(text):
    """Section label: small caps + gold rule."""
    return (
        f'<div style="margin-bottom:20px;">'
        f'<div style="font-family:{HF};font-size:20px;font-weight:300;'
        f'letter-spacing:0.44em;text-transform:uppercase;color:{C["sage"]};'
        f'margin-bottom:10px;">{text}</div>'
        f'<div style="width:80px;height:1px;background:{C["gold"]};opacity:0.80;"></div>'
        f'</div>'
    )


def _rule(w=80, color=None, opacity=0.80):
    col = color or C["gold"]
    return f'<div style="width:{w}px;height:1px;background:{col};opacity:{opacity};margin:0 auto;"></div>'


def _body(text, size=27):
    return (
        f'<div style="font-family:{BF};font-size:{size}px;font-weight:400;'
        f'color:{C["forest"]};line-height:1.72;">{text}</div>'
    )


def _diamond(size=14, color=None):
    col = color or C["gold"]
    return (
        f'<div style="width:{size}px;height:{size}px;border:2px solid {col};'
        f'transform:rotate(45deg);flex-shrink:0;"></div>'
    )


# ===========================================================================
# PAGE BUILDERS
# ===========================================================================

# ---------------------------------------------------------------------------
# Page 01 — Cover  (pure brand design, no stock photo)
# ---------------------------------------------------------------------------
def build_cover():
    mono = ""
    if LOGOS.get("mono_white"):
        mono = f'<img src="{LOGOS["mono_white"]}" style="height:220px;display:block;margin:0 auto;opacity:0.92;" />'
    horiz = ""
    if LOGOS.get("horizontal_white"):
        horiz = f'<img src="{LOGOS["horizontal_white"]}" style="height:52px;display:block;margin:0 auto;" />'

    body = f"""
  <!-- Top hero: forest green -->
  <div style="width:{W}px;height:910px;background:{C["forest"]};
              display:flex;flex-direction:column;align-items:center;
              justify-content:center;gap:32px;flex-shrink:0;position:relative;">

    <!-- Decorative corner marks (top-left) -->
    <div style="position:absolute;top:48px;left:56px;">
      <div style="width:52px;height:2px;background:{C["gold"]};opacity:0.55;"></div>
      <div style="width:2px;height:52px;background:{C["gold"]};opacity:0.55;margin-top:0;"></div>
    </div>
    <!-- top-right -->
    <div style="position:absolute;top:48px;right:56px;display:flex;flex-direction:column;align-items:flex-end;">
      <div style="width:52px;height:2px;background:{C["gold"]};opacity:0.55;"></div>
      <div style="width:2px;height:52px;background:{C["gold"]};opacity:0.55;align-self:flex-end;"></div>
    </div>
    <!-- bottom-left -->
    <div style="position:absolute;bottom:48px;left:56px;display:flex;flex-direction:column-reverse;">
      <div style="width:52px;height:2px;background:{C["gold"]};opacity:0.55;"></div>
      <div style="width:2px;height:52px;background:{C["gold"]};opacity:0.55;"></div>
    </div>
    <!-- bottom-right -->
    <div style="position:absolute;bottom:48px;right:56px;display:flex;flex-direction:column-reverse;align-items:flex-end;">
      <div style="width:52px;height:2px;background:{C["gold"]};opacity:0.55;"></div>
      <div style="width:2px;height:52px;background:{C["gold"]};opacity:0.55;align-self:flex-end;"></div>
    </div>

    {mono}
    <div style="width:100px;height:1px;background:{C["gold"]};opacity:0.65;"></div>
    {horiz}
  </div>

  <!-- Bottom: cream -->
  <div style="width:{W}px;height:678px;background:{C["cream"]};
              display:flex;align-items:stretch;overflow:hidden;">

    <!-- Left 62%: big headline -->
    <div style="flex:0 0 62%;padding:56px 0 30px 80px;
                display:flex;flex-direction:column;justify-content:space-between;">
      <div>
        <div style="font-family:{HF};font-size:116px;font-weight:200;
                    letter-spacing:0.14em;text-transform:uppercase;
                    color:{C["forest"]};line-height:0.90;">WELCOME</div>
        <div style="font-family:{HF};font-size:116px;font-weight:200;
                    letter-spacing:0.14em;text-transform:uppercase;
                    color:{C["forest"]};line-height:0.90;margin-bottom:36px;">GUIDE</div>
        <div style="width:80px;height:1px;background:{C["gold"]};opacity:0.75;"></div>
        <div style="font-family:{BF};font-size:20px;font-style:italic;
                    color:{C["sage"]};margin-top:20px;letter-spacing:0.04em;">
          The Park Regency Difference
        </div>
      </div>
    </div>

    <!-- Right 38%: rotated text + green edge bar -->
    <div style="flex:0 0 38%;display:flex;align-items:center;justify-content:center;
                position:relative;overflow:hidden;">
      <!-- subtle sage stripe pattern -->
      <div style="position:absolute;inset:0;
                  background:repeating-linear-gradient(
                    135deg,
                    transparent 0px,
                    transparent 28px,
                    {C['creamDark']}55 28px,
                    {C['creamDark']}55 30px
                  );opacity:0.6;"></div>
      <!-- rotated text -->
      <div style="transform:rotate(90deg);white-space:nowrap;
                  font-family:{HF};font-size:18px;font-weight:300;
                  letter-spacing:0.52em;text-transform:uppercase;
                  color:{C["sage"]};position:relative;z-index:1;">
        THE PARK REGENCY DIFFERENCE
      </div>
      <!-- right edge bar -->
      <div style="position:absolute;right:0;top:0;bottom:0;width:14px;
                  background:{C["forest"]};"></div>
    </div>
  </div>

  <!-- Footer -->
  <div style="position:absolute;bottom:0;left:0;width:{W}px;height:{FTR}px;
              background:{C["forest"]};display:flex;align-items:center;
              justify-content:center;z-index:3;">
    <div style="font-family:{HF};font-size:15px;font-weight:300;
                letter-spacing:0.30em;text-transform:uppercase;color:{C["sage"]};">
      www.parkregency.com
    </div>
  </div>
"""
    return _html_wrapper("Park Regency Welcome Guide — Cover", _canvas(body))


# ---------------------------------------------------------------------------
# Page 02 — About  (typography-led, no stock photo)
# ---------------------------------------------------------------------------
def build_about():
    about_text = (
        "At Park Regency, we embody Mindset, Commitment, Execution, Marketing, "
        "and Mastery. We develop these traits within our agents through daily "
        "classes and workshops as well as our mentorship programs. Our agents "
        "blend these values around their own strengths, propelling them to reach "
        "new heights of success both in business and their personal lives. We have "
        "a proven track record of helping our agents build wealth beyond real estate "
        "and we believe in helping them build outstanding character."
    )

    values = ["Mindset", "Commitment", "Execution", "Marketing", "Mastery"]
    vals_html = "".join(
        f'<div style="display:flex;align-items:center;gap:16px;padding:18px 0;'
        f'border-bottom:1px solid {C["gold"]}22;">'
        f'<div style="width:8px;height:8px;background:{C["gold"]};transform:rotate(45deg);'
        f'flex-shrink:0;opacity:0.80;"></div>'
        f'<div style="font-family:{HF};font-size:21px;font-weight:300;letter-spacing:0.28em;'
        f'text-transform:uppercase;color:{C["cream"]};">{v}</div></div>'
        for v in values
    )

    return _html_wrapper("Park Regency Welcome Guide — About", _canvas(
        _header("ABOUT PARK REGENCY")
        + f"""
  <div style="width:{W}px;height:{CONT}px;display:flex;overflow:hidden;">

    <!-- Left 44%: forest green, fills full height with space-between -->
    <div style="flex:0 0 44%;background:{C["forest"]};padding:64px 52px 56px 64px;
                display:flex;flex-direction:column;justify-content:space-between;">

      <!-- Top: headline -->
      <div>
        <div style="font-family:{HF};font-size:56px;font-weight:200;letter-spacing:0.18em;
                    text-transform:uppercase;color:{C["cream"]};line-height:1.0;margin-bottom:28px;">
          MEET<br>THE<br>TEAM</div>
        <div style="width:56px;height:1px;background:{C["gold"]};opacity:0.75;"></div>
      </div>

      <!-- Mid: quote -->
      <div style="border-left:4px solid {C["gold"]};padding-left:24px;">
        <div style="font-family:{BF};font-size:26px;font-style:italic;color:{C["cream"]};
                    line-height:1.62;margin-bottom:14px;">
          &ldquo;The success of our agents in business and their personal lives is what we strive for.&rdquo;</div>
        <div style="font-family:{HF};font-size:16px;font-weight:300;letter-spacing:0.28em;
                    text-transform:uppercase;color:{C["gold"]};">&mdash;&nbsp; Joe Alexander</div>
      </div>

      <!-- Bottom: values list -->
      <div>
        <div style="font-family:{HF};font-size:16px;font-weight:300;letter-spacing:0.38em;
                    text-transform:uppercase;color:{C["gold"]};margin-bottom:4px;">
          Our Core Values</div>
        {vals_html}
      </div>
    </div>

    <!-- Right 56%: cream, space-between to fill full height -->
    <div style="flex:0 0 56%;padding:64px 68px 56px 60px;background:{C["cream"]};
                display:flex;flex-direction:column;justify-content:space-between;">

      <!-- Top: section + body -->
      <div style="display:flex;flex-direction:column;gap:24px;">
        {_sec("About Us")}
        {_body(about_text, 27)}
      </div>

      <!-- Mid: callout box -->
      <div style="padding:36px 40px;background:{C["creamDark"]};border-left:4px solid {C["gold"]};">
        <div style="font-family:{HF};font-size:16px;font-weight:300;letter-spacing:0.38em;
                    text-transform:uppercase;color:{C["gold"]};margin-bottom:14px;">
          Our Philosophy</div>
        <div style="font-family:{BF};font-size:28px;font-style:italic;color:{C["forest"]};line-height:1.55;">
          Change and breakthroughs start with a positive mindset and the commitment to never stop growing.
        </div>
      </div>

      <!-- Bottom: stat -->
      <div style="display:flex;align-items:flex-end;gap:32px;">
        <div>
          <div style="font-family:{HF};font-size:72px;font-weight:200;color:{C["forest"]};
                      letter-spacing:0.06em;line-height:0.90;">50+</div>
          <div style="font-family:{HF};font-size:16px;font-weight:300;letter-spacing:0.36em;
                      text-transform:uppercase;color:{C["sage"]};margin-top:8px;">Years of Excellence</div>
        </div>
        <div style="flex:1;height:1px;background:{C["gold"]};opacity:0.35;margin-bottom:14px;"></div>
        <div style="text-align:right;">
          <div style="font-family:{HF};font-size:72px;font-weight:200;color:{C["forest"]};
                      letter-spacing:0.06em;line-height:0.90;">100s</div>
          <div style="font-family:{HF};font-size:16px;font-weight:300;letter-spacing:0.36em;
                      text-transform:uppercase;color:{C["sage"]};margin-top:8px;">of Agents Mentored</div>
        </div>
      </div>

    </div>
  </div>
"""
        + _footer()
    ))


# ---------------------------------------------------------------------------
# Page 03 — Education & Mindset  (typography + color blocks)
# ---------------------------------------------------------------------------
def build_education():
    para1 = (
        "At Park Regency, education goes beyond a computer screen. We have a philosophy "
        "that change and breakthroughs start with a positive mindset and ongoing education. "
        "We empower you to thrive in today\u2019s fast-changing market through in-person "
        "classes and workshops led by our top agents, all with proven track records."
    )
    para2 = (
        "These trainings include classes on developing a proper mindset, listing workshops, "
        "script training, marketing workshops, sales meetings, and 1-on-1 field training where "
        "experienced mentors guide you through actual scenarios and situations."
    )

    programs = [
        "Mindset Development",
        "Listing Workshops",
        "Script Training",
        "Marketing Workshops",
        "Sales Meetings",
        "1-on-1 Field Training",
    ]

    def _prog(text):
        return (
            f'<div style="display:flex;align-items:center;gap:18px;padding:16px 0;'
            f'border-bottom:1px solid {C["gold"]}33;">'
            f'<div style="width:10px;height:10px;background:{C["gold"]};'
            f'transform:rotate(45deg);flex-shrink:0;opacity:0.80;"></div>'
            f'<div style="font-family:{HF};font-size:23px;font-weight:300;'
            f'letter-spacing:0.22em;text-transform:uppercase;color:{C["cream"]};">{text}</div>'
            f'</div>'
        )

    progs_html = "".join(_prog(p) for p in programs)

    content = (
        _header("EDUCATION AND MINDSET")
        + f"""
  <!-- Top display band: forest green -->
  <div style="width:{W}px;height:440px;background:{C["forest"]};
              display:flex;align-items:center;padding:0 80px;gap:60px;flex-shrink:0;">
    <div>
      <div style="font-family:{HF};font-size:72px;font-weight:200;letter-spacing:0.12em;
                  text-transform:uppercase;color:{C["cream"]};line-height:0.92;">
        EDUCATION<br>&amp; MINDSET
      </div>
      <div style="width:80px;height:1px;background:{C["gold"]};opacity:0.70;margin-top:28px;"></div>
    </div>
    <div style="width:1px;height:200px;background:{C["gold"]};opacity:0.30;flex-shrink:0;"></div>
    <div style="font-family:{BF};font-size:26px;font-style:italic;color:{C["sageLight"]};
                line-height:1.65;max-width:420px;">
      Where education goes beyond a computer screen &mdash; breakthroughs start with a positive mindset.
    </div>
  </div>

  <!-- Bottom split -->
  <div style="width:{W}px;height:{CONT - 440}px;display:flex;overflow:hidden;">

    <!-- Left 44%: programs list on forest dark, 3 flex children -->
    <div style="flex:0 0 44%;background:{C["forestDark"]};padding:44px 40px 44px 60px;
                display:flex;flex-direction:column;justify-content:space-between;">

      <!-- Programs section -->
      <div>
        <div style="font-family:{HF};font-size:18px;font-weight:300;letter-spacing:0.38em;
                    text-transform:uppercase;color:{C["gold"]};margin-bottom:6px;">
          Our Programs</div>
        <div style="width:56px;height:1px;background:{C["gold"]};opacity:0.55;margin-bottom:24px;"></div>
        {progs_html}
      </div>

      <!-- Mid: key metrics row -->
      <div style="display:flex;gap:0;border-top:1px solid {C["gold"]}33;padding-top:28px;">
        <div style="flex:1;text-align:center;">
          <div style="font-family:{BF};font-size:52px;font-weight:600;color:{C["cream"]};
                      line-height:0.88;">6</div>
          <div style="font-family:{HF};font-size:13px;font-weight:300;letter-spacing:0.26em;
                      text-transform:uppercase;color:{C["gold"]};margin-top:10px;">Core<br>Programs</div>
        </div>
        <div style="width:1px;background:{C["gold"]};opacity:0.20;align-self:stretch;"></div>
        <div style="flex:1;text-align:center;">
          <div style="font-family:{BF};font-size:52px;font-weight:600;color:{C["cream"]};
                      line-height:0.88;">Daily</div>
          <div style="font-family:{HF};font-size:13px;font-weight:300;letter-spacing:0.26em;
                      text-transform:uppercase;color:{C["gold"]};margin-top:10px;">Live<br>Classes</div>
        </div>
        <div style="width:1px;background:{C["gold"]};opacity:0.20;align-self:stretch;"></div>
        <div style="flex:1;text-align:center;">
          <div style="font-family:{BF};font-size:52px;font-weight:600;color:{C["cream"]};
                      line-height:0.88;">1:1</div>
          <div style="font-family:{HF};font-size:13px;font-weight:300;letter-spacing:0.26em;
                      text-transform:uppercase;color:{C["gold"]};margin-top:10px;">Field<br>Mentoring</div>
        </div>
      </div>

      <!-- Bottom: mentor callout -->
      <div style="padding:28px 24px;background:{C["forest"]};border-left:3px solid {C["gold"]};">
        <div style="font-family:{BF};font-size:22px;font-style:italic;
                    color:{C["sageLight"]};line-height:1.58;">
          Our instructors are active top producers who bring real-world insight to every session.
        </div>
      </div>

    </div>

    <!-- Right 56%: body text cream, 2 flex children -->
    <div style="flex:0 0 56%;padding:52px 68px 44px 56px;background:{C["cream"]};
                display:flex;flex-direction:column;justify-content:space-between;">

      <!-- Top: approach text -->
      <div style="display:flex;flex-direction:column;gap:28px;">
        {_sec("Our Approach")}
        {_body(para1, 27)}
        {_body(para2, 26)}
      </div>

      <!-- Bottom: in-person callout box -->
      <div style="padding:36px 36px;background:{C["creamDark"]};border-left:4px solid {C["gold"]};">
        <div style="font-family:{HF};font-size:16px;font-weight:300;letter-spacing:0.38em;
                    text-transform:uppercase;color:{C["gold"]};margin-bottom:14px;">
          In-Person Training</div>
        <div style="font-family:{BF};font-size:27px;font-style:italic;
                    color:{C["forest"]};line-height:1.50;">
          Join our daily classes, live workshops, and 1-on-1 field mentorship &mdash; where real breakthroughs happen.
        </div>
      </div>

    </div>

  </div>
"""
    )
    return _html_wrapper("Park Regency Welcome Guide — Education & Mindset",
                         _canvas(content + _footer()))


# ---------------------------------------------------------------------------
# Page 04 — In-House Marketing  (stats-led design)
# ---------------------------------------------------------------------------
def build_marketing():
    intro = (
        "We have 2 full-time Marketing Directors to meet your demands with modern design "
        "and two high-speed printers. Requests for materials are typically ready within "
        "just a few hours. We\u2019re here to elevate your brand and make an impact "
        "in all of your marketing!"
    )

    highlights = [
        ("2", "Full-Time Marketing Directors"),
        ("2", "High-Speed In-House Printers"),
        ("Same Day", "Most Requests Ready Within Hours"),
        ("In-House", "Design, Print & Postage Services"),
    ]

    def _stat(num, label):
        return (
            f'<div style="border-left:4px solid {C["gold"]};padding-left:22px;margin-bottom:36px;">'
            f'<div style="font-family:{BF};font-size:42px;font-weight:600;'
            f'color:{C["forest"]};line-height:1.0;">{num}</div>'
            f'<div style="font-family:{HF};font-size:20px;font-weight:300;'
            f'letter-spacing:0.22em;text-transform:uppercase;color:{C["sage"]};margin-top:8px;">{label}</div>'
            f'</div>'
        )

    stats_html = "".join(_stat(n, l) for n, l in highlights)

    service_items = [
        ("Custom Designs",    "Tailored to your brand — ready within hours"),
        ("Print Materials",   "2 million+ pieces per year, all in-house"),
        ("Postage &amp; Mail", "Fully coordinated, effortlessly delivered"),
    ]

    def _svc(title, sub):
        return (
            f'<div style="display:flex;align-items:flex-start;gap:16px;padding:18px 0;'
            f'border-bottom:1px solid {C["gold"]}33;">'
            f'<div style="width:8px;height:8px;background:{C["gold"]};transform:rotate(45deg);'
            f'flex-shrink:0;margin-top:10px;opacity:0.80;"></div>'
            f'<div>'
            f'<div style="font-family:{HF};font-size:21px;font-weight:300;letter-spacing:0.22em;'
            f'text-transform:uppercase;color:{C["forest"]};">{title}</div>'
            f'<div style="font-family:{BF};font-size:23px;color:{C["sage"]};'
            f'font-style:italic;margin-top:4px;">{sub}</div>'
            f'</div>'
            f'</div>'
        )

    svcs_html = "".join(_svc(t, s) for t, s in service_items)

    content = (
        _header("IN-HOUSE MARKETING")
        + f"""
  <!-- Hero stat band with print shop photo backdrop -->
  <div style="width:{W}px;height:480px;background:{C["forest"]};
              flex-shrink:0;position:relative;display:flex;overflow:hidden;">

    <!-- Left: stat content (55%) -->
    <div style="flex:0 0 55%;position:relative;display:flex;flex-direction:column;
                align-items:center;justify-content:center;">
      <div style="position:absolute;left:0;top:0;bottom:0;width:16px;background:{C["forestDark"]};"></div>
      <div style="font-family:{HF};font-size:16px;font-weight:300;letter-spacing:0.52em;
                  text-transform:uppercase;color:{C["gold"]};margin-bottom:16px;">
        In-House Marketing</div>
      <div style="font-family:{BF};font-size:140px;font-weight:600;color:{C["cream"]};
                  line-height:0.85;letter-spacing:-0.02em;">2M+</div>
      <div style="font-family:{HF};font-size:24px;font-weight:300;letter-spacing:0.28em;
                  text-transform:uppercase;color:{C["sageLight"]};margin-top:12px;">
        Marketing Pieces Per Year</div>
      <div style="width:80px;height:1px;background:{C["gold"]};opacity:0.60;margin-top:28px;"></div>
    </div>

    <!-- Right: print shop photo (45%) with duotone treatment -->
    <div style="flex:0 0 45%;position:relative;overflow:hidden;">
      { '<img src="' + PHOTOS["print_shop"] + '" style="width:100%;height:100%;object-fit:cover;filter:grayscale(1) brightness(0.55) contrast(1.15) sepia(0.25);" />' if PHOTOS.get("print_shop") else '' }
      <!-- Forest tint overlay for duotone effect -->
      <div style="position:absolute;inset:0;background:{C["forest"]};
                  mix-blend-mode:color;opacity:0.55;"></div>
      <!-- Subtle gold accent line on left edge -->
      <div style="position:absolute;left:0;top:0;bottom:0;width:2px;
                  background:{C["gold"]};opacity:0.55;"></div>
    </div>
  </div>

  <!-- Bottom split -->
  <div style="width:{W}px;height:{CONT - 480}px;display:flex;overflow:hidden;">

    <!-- Left: intro + tagline + services, 3 flex children -->
    <div style="flex:0 0 52%;padding:52px 52px 44px 64px;background:{C["cream"]};
                display:flex;flex-direction:column;justify-content:space-between;">

      <!-- Top: section + body -->
      <div style="display:flex;flex-direction:column;gap:24px;">
        {_sec("Full-Service In-House Marketing")}
        {_body(intro, 27)}
      </div>

      <!-- Mid: brand tagline -->
      <div style="font-family:{BF};font-size:30px;font-style:italic;
                  color:{C["sage"]};line-height:1.40;">
        Modern design. Premium materials.<br>Your brand, elevated.
      </div>

      <!-- Bottom: services list -->
      <div>
        <div style="font-family:{HF};font-size:16px;font-weight:300;letter-spacing:0.38em;
                    text-transform:uppercase;color:{C["gold"]};margin-bottom:6px;">Our Services</div>
        <div style="width:44px;height:1px;background:{C["gold"]};opacity:0.60;margin-bottom:8px;"></div>
        {svcs_html}
      </div>

    </div>

    <!-- Right: stats on cream dark, 3 flex children -->
    <div style="flex:0 0 48%;padding:52px 60px 44px 48px;background:{C["creamDark"]};
                display:flex;flex-direction:column;justify-content:space-between;">

      <!-- Top: header -->
      <div>
        <div style="font-family:{HF};font-size:18px;font-weight:300;letter-spacing:0.38em;
                    text-transform:uppercase;color:{C["sage"]};margin-bottom:8px;">
          What We Offer</div>
        <div style="width:56px;height:1px;background:{C["gold"]};opacity:0.65;"></div>
      </div>

      <!-- Mid: stats -->
      <div>{stats_html}</div>

      <!-- Bottom: emphasis -->
      <div style="padding:24px 28px;background:{C["cream"]};border-left:3px solid {C["gold"]};">
        <div style="font-family:{BF};font-size:28px;font-style:italic;
                    color:{C["forest"]};line-height:1.52;">
          Professional design, print &amp; postage &mdash; all in-house, all for you.
        </div>
      </div>

    </div>

  </div>
"""
    )
    return _html_wrapper("Park Regency Welcome Guide — In-House Marketing",
                         _canvas(content + _footer()))


# ---------------------------------------------------------------------------
# Page 05 — Agent Support Services  (card grid, no photos)
# ---------------------------------------------------------------------------
def build_support():
    services = [
        (
            "Administrative\nStaff",
            "Our administrative staff understands the daily challenges that realtors face "
            "and are committed to offer support in any way needed.",
        ),
        (
            "Transaction\nCoordinator",
            "Park Regency has many transaction coordinators available to help you focus on "
            "sales while they handle the complexities of every transaction.",
        ),
        (
            "Full Escrow\nServices",
            "Work with Mid-Valley Escrow and benefit from expertise gained through thousands "
            "of successful transactions. Dedicated to a stress-free process.",
        ),
        (
            "Lender\nPartners",
            "Park Regency has meticulously vetted and developed partnerships with diverse "
            "lenders who deeply understand the unique needs of individual buyers.",
        ),
    ]

    def _card(title, text, dark=False):
        bg   = C["forest"]   if dark else C["cream"]
        tbg  = C["forestDark"] if dark else C["creamDark"]
        tc   = C["cream"]    if dark else C["forest"]
        bc   = C["sageLight"] if dark else C["forest"]
        return (
            f'<div style="flex:1;background:{bg};display:flex;flex-direction:column;">'
            f'<div style="background:{tbg};padding:24px 28px 20px;">'
            f'<div style="font-family:{HF};font-size:20px;font-weight:300;'
            f'letter-spacing:0.26em;text-transform:uppercase;color:{tc};'
            f'white-space:pre-line;line-height:1.3;">{title}</div>'
            f'<div style="width:44px;height:2px;background:{C["gold"]};'
            f'opacity:0.80;margin-top:12px;"></div>'
            f'</div>'
            f'<div style="padding:24px 28px 24px;flex:1;">'
            f'<div style="font-family:{BF};font-size:25px;color:{bc};line-height:1.68;">{text}</div>'
            f'</div>'
            f'</div>'
        )

    content = (
        _header("AGENT SUPPORT SERVICES")
        + f"""
  <!-- Intro band -->
  <div style="width:{W}px;height:220px;background:{C["forest"]};flex-shrink:0;
              display:flex;align-items:center;padding:0 72px;gap:48px;">
    <div>
      <div style="font-family:{HF};font-size:52px;font-weight:200;letter-spacing:0.16em;
                  text-transform:uppercase;color:{C["cream"]};line-height:0.95;">
        AGENT<br>SUPPORT</div>
    </div>
    <div style="width:1px;height:120px;background:{C["gold"]};opacity:0.40;flex-shrink:0;"></div>
    <div style="font-family:{BF};font-size:26px;font-style:italic;
                color:{C["sageLight"]};line-height:1.55;max-width:480px;">
      We are here every step of the way — so you can focus on what matters most: serving your clients.
    </div>
  </div>

  <!-- 2×2 card grid -->
  <div style="width:{W}px;height:{CONT - 220}px;display:flex;flex-direction:column;gap:6px;
              padding:6px 0 0;background:{C["creamDark"]};">
    <div style="display:flex;gap:6px;flex:1;">
      {_card(services[0][0], services[0][1], dark=True)}
      {_card(services[1][0], services[1][1], dark=False)}
    </div>
    <div style="display:flex;gap:6px;flex:1;">
      {_card(services[2][0], services[2][1], dark=False)}
      {_card(services[3][0], services[3][1], dark=True)}
    </div>
  </div>
"""
    )
    return _html_wrapper("Park Regency Welcome Guide — Agent Support Services",
                         _canvas(content + _footer()))


# ---------------------------------------------------------------------------
# Page 06 — Mentorship  (actual headshots, improved layout)
# ---------------------------------------------------------------------------
def build_mentorship():
    leaders = [
        ("JOE ALEXANDER",  "joe_alexander",
         "Founder and President of Park Regency with over 50 years of real estate experience. "
         "Joe excels at simplifying complex challenges and guiding agents toward lasting success."),
        ("KEN ENGERON",    "ken_engeron",
         "Partner and VP of Marketing for over 35 years. Ken created the in-house marketing "
         "department and continues to lead it with unmatched talent and strategic vision."),
        ("SCOTT GREEN",    "scott_green",
         "A veteran with over 40 years of experience and a career-long top producer. Scott "
         "regularly hosts training sessions and shares his wealth of knowledge with the team."),
        ("JIM SANDOVAL",   "jim_sandoval",
         "Top producing member since 2003. Jim attributes his success to Park Regency\u2019s "
         "coaching and is committed to sharing that expertise with agents at every level."),
        ("PATRICK PACE",   "patrick_pace",
         "Partner and CFO with over 35 years at Park Regency. Patrick\u2019s expertise in "
         "personal finance, debt reduction, and investing guides agents toward financial freedom."),
        ("ANGEL GARCIA",   "angel_garcia",
         "Consistent top producer who has invested deeply in coaching and industry learning. "
         "Angel generously shares his proven game plan to help agents elevate their businesses."),
    ]

    def _card(name, img_key, bio):
        img_src = IMGS.get(img_key, "")
        photo = (
            f'<div style="width:160px;height:160px;border-radius:50%;overflow:hidden;'
            f'border:3px solid {C["gold"]};margin:0 auto 14px;flex-shrink:0;">'
            f'<img src="{img_src}" style="width:160px;height:160px;object-fit:cover;" />'
            f'</div>'
        ) if img_src else (
            f'<div style="width:160px;height:160px;border-radius:50%;background:{C["creamDark"]};'
            f'border:3px solid {C["gold"]};margin:0 auto 14px;"></div>'
        )
        return (
            f'<div style="flex:1;min-width:0;text-align:center;padding:20px 14px 16px;">'
            f'{photo}'
            f'<div style="font-family:{HF};font-size:20px;font-weight:400;'
            f'letter-spacing:0.26em;text-transform:uppercase;'
            f'color:{C["forest"]};margin-bottom:10px;">{name}</div>'
            f'<div style="width:36px;height:1px;background:{C["gold"]};'
            f'opacity:0.65;margin:0 auto 12px;"></div>'
            f'<div style="font-family:{BF};font-size:23px;color:{C["forest"]};'
            f'line-height:1.62;text-align:left;">{bio}</div>'
            f'</div>'
        )

    row1 = (f'<div style="display:flex;gap:10px;flex:1;">'
            + _card(*leaders[0]) + _card(*leaders[1]) + _card(*leaders[2]) + '</div>')
    row2 = (f'<div style="display:flex;gap:10px;flex:1;">'
            + _card(*leaders[3]) + _card(*leaders[4]) + _card(*leaders[5]) + '</div>')

    content = (
        _header("MENTORSHIP")
        + f"""
  <div style="width:{W}px;height:{CONT}px;padding:28px 52px 20px;
              background:{C["cream"]};display:flex;flex-direction:column;gap:14px;">
    {_sec("Leadership Team")}
    <div style="display:flex;flex-direction:column;gap:8px;flex:1;">
      {row1}
      {row2}
    </div>
  </div>
"""
    )
    return _html_wrapper("Park Regency Welcome Guide — Mentorship",
                         _canvas(content + _footer()))


# ---------------------------------------------------------------------------
# Page 07 — Partnerships  (name-drop editorial style)
# ---------------------------------------------------------------------------
def build_partnerships():
    # Real guest appearances with descriptors that give each name substance
    guests = [
        ("MIKE FERRY",     "Legendary Real Estate Coach"),
        ("TONY ROBBINS",   "Peak Performance Strategist"),
        ("JIM ROHN",       "Business Philosopher &amp; Speaker"),
        ("TERRELL OWENS",  "NFL Hall of Fame, Entrepreneur"),
        ("RORIAN GRACIE",  "UFC Co-Founder"),
        ("ROB O\u2019NEILL",    "Navy SEAL, Bin Laden Raid"),
    ]

    partnerships_text = (
        "At Park Regency, we believe relationships are everything. Our commitment "
        "to building world-class partnerships brings the sharpest minds in business, "
        "motivation, and real estate directly to our agents \u2014 creating opportunities "
        "that simply don\u2019t exist anywhere else."
    )
    partnerships_text2 = (
        "Every partnership is designed to equip you with perspectives that go far beyond "
        "real estate \u2014 from the mindset of peak performers to the strategies of top-producing "
        "teams. Insights you can apply on Monday morning."
    )

    def _guest_card(name, role, i):
        return (
            f'<div style="padding:22px 0;border-bottom:1px solid {C["gold"]}44;'
            f'display:flex;align-items:center;gap:20px;">'
            # Small numeral accent
            f'<div style="font-family:{BF};font-size:24px;font-style:italic;'
            f'color:{C["gold"]};opacity:0.85;flex-shrink:0;min-width:28px;">'
            f'{i:02d}</div>'
            # Name + role
            f'<div style="flex:1;">'
            f'<div style="font-family:{HF};font-size:26px;font-weight:400;'
            f'letter-spacing:0.22em;text-transform:uppercase;color:{C["forest"]};'
            f'line-height:1.0;">{name}</div>'
            f'<div style="font-family:{BF};font-size:19px;font-style:italic;'
            f'color:{C["sage"]};margin-top:6px;">{role}</div>'
            f'</div>'
            f'</div>'
        )

    guests_html = "".join(_guest_card(n, r, i + 1) for i, (n, r) in enumerate(guests))

    content = (
        _header("INDUSTRY PARTNERSHIPS")
        + f"""
  <div style="width:{W}px;height:{CONT}px;display:flex;overflow:hidden;">

    <!-- Left 48%: forest green \u2014 mission + Kiyosaki quote -->
    <div style="flex:0 0 48%;background:{C["forest"]};padding:64px 52px 56px 68px;
                display:flex;flex-direction:column;justify-content:space-between;">

      <!-- Top: section heading -->
      <div>
        <div style="font-family:{HF};font-size:13px;font-weight:300;letter-spacing:0.52em;
                    text-transform:uppercase;color:{C["gold"]};margin-bottom:18px;">
          Partnerships</div>
        <div style="font-family:{HF};font-size:60px;font-weight:200;letter-spacing:0.12em;
                    text-transform:uppercase;color:{C["cream"]};line-height:0.92;">
          Industry<br>Partnerships</div>
        <div style="width:72px;height:1px;background:{C["gold"]};opacity:0.70;margin-top:22px;"></div>
      </div>

      <!-- Mid: partnerships body text -->
      <div style="display:flex;flex-direction:column;gap:24px;">
        <div style="font-family:{BF};font-size:25px;color:{C["cream"]};line-height:1.68;">
          {partnerships_text}
        </div>
        <div style="font-family:{BF};font-size:23px;color:{C["sageLight"]};line-height:1.60;">
          {partnerships_text2}
        </div>
      </div>

      <!-- Bottom: Kiyosaki quote callout -->
      <div style="border-left:3px solid {C["gold"]};padding-left:24px;">
        <div style="font-family:{BF};font-size:24px;font-style:italic;
                    color:{C["cream"]};line-height:1.42;">
          &ldquo;The richest people in the world look for and build networks. Everyone else looks for work.&rdquo;
        </div>
        <div style="font-family:{HF};font-size:14px;font-weight:300;letter-spacing:0.30em;
                    text-transform:uppercase;color:{C["gold"]};margin-top:12px;">
          &mdash;&nbsp; Robert Kiyosaki
        </div>
      </div>

    </div>

    <!-- Right 52%: cream \u2014 featured speaker roster as the hero -->
    <div style="flex:0 0 52%;padding:64px 56px 56px 56px;background:{C["cream"]};
                display:flex;flex-direction:column;justify-content:space-between;">

      <!-- Top: header -->
      <div>
        <div style="font-family:{HF};font-size:13px;font-weight:300;letter-spacing:0.52em;
                    text-transform:uppercase;color:{C["gold"]};margin-bottom:12px;">
          Featured Guest Speakers</div>
        <div style="font-family:{BF};font-size:22px;font-style:italic;
                    color:{C["sage"]};line-height:1.50;margin-bottom:8px;">
          World-class minds have taught our team on-site \u2014 in real estate, business, mindset, and life.
        </div>
        <div style="width:56px;height:1px;background:{C["gold"]};opacity:0.65;margin-top:14px;"></div>
      </div>

      <!-- Speaker roster -->
      <div style="flex:1;display:flex;flex-direction:column;justify-content:center;margin:12px 0;">
        {guests_html}
      </div>

      <!-- Bottom tagline -->
      <div style="display:flex;align-items:center;gap:18px;">
        <div style="width:40px;height:1px;background:{C["gold"]};opacity:0.55;flex-shrink:0;"></div>
        <div style="font-family:{HF};font-size:15px;font-weight:300;letter-spacing:0.38em;
                    text-transform:uppercase;color:{C["sage"]};">
          Learning beyond boundaries
        </div>
      </div>

    </div>

  </div>
"""
    )
    return _html_wrapper("Park Regency Welcome Guide — Partnerships",
                         _canvas(content + _footer()))


# ---------------------------------------------------------------------------
# Page 08 — Park Regency Advantages  (3×2 card grid)
# ---------------------------------------------------------------------------
def build_advantages():
    advantages = [
        ("Design",          "Our skilled designers craft visuals that captivate and effectively "
                            "convey your message — ready within hours."),
        ("Printing",        "2 million+ pieces printed annually in-house. Cutting-edge "
                            "capabilities that bring your ideas to life."),
        ("Postage",         "Your marketing materials reach their intended audience seamlessly "
                            "— coordinated and delivered effortlessly."),
        ("Ice Cream Trucks","Two branded Park Regency ice cream trucks create engaging, "
                            "memorable interactions in the neighborhoods you serve."),
        ("Shared Promotions","From Amazon gift card giveaways to Thanksgiving turkey drives "
                             "and adopting a local elementary school."),
        ("Buying Power",    "Coordinated bulk orders on office supplies and more — "
                            "company-sized discounts passed directly to agents."),
    ]

    def _card(label, desc, i):
        dark = (i % 2 == 0)
        bg  = C["forest"]    if dark else C["cream"]
        tc  = C["gold"]      if dark else C["sage"]
        bc  = C["sageLight"] if dark else C["forest"]
        bd  = C["gold"]
        return (
            f'<div style="flex:1;background:{bg};padding:36px 32px;'
            f'display:flex;flex-direction:column;border-left:4px solid {bd};">'
            f'<div style="font-family:{HF};font-size:20px;font-weight:300;'
            f'letter-spacing:0.28em;text-transform:uppercase;color:{tc};margin-bottom:14px;">'
            f'{label}</div>'
            f'<div style="width:36px;height:1px;background:{C["gold"]};opacity:0.65;margin-bottom:16px;"></div>'
            f'<div style="font-family:{BF};font-size:24px;color:{bc};line-height:1.65;flex:1;">{desc}</div>'
            f'</div>'
        )

    row1 = (f'<div style="display:flex;gap:6px;flex:1;">'
            + _card(*advantages[0], 0) + _card(*advantages[1], 1) + _card(*advantages[2], 2)
            + '</div>')
    row2 = (f'<div style="display:flex;gap:6px;flex:1;">'
            + _card(*advantages[3], 3) + _card(*advantages[4], 4) + _card(*advantages[5], 5)
            + '</div>')

    # Ice cream truck hero \u2014 uses rembg transparent PNG
    truck_img = ""
    if PHOTOS.get("ice_cream"):
        truck_img = (
            f'<img src="{PHOTOS["ice_cream"]}" style="max-width:100%;max-height:320px;'
            f'object-fit:contain;filter:drop-shadow(0 28px 44px rgba(0,0,0,0.55));" />'
        )

    content = (
        _header("PARK REGENCY ADVANTAGES")
        + f"""
  <!-- Intro band with ice cream truck hero -->
  <div style="width:{W}px;height:400px;background:{C["forestDark"]};flex-shrink:0;
              display:flex;align-items:center;padding:0 56px 0 72px;position:relative;">
    <!-- Left: text -->
    <div style="flex:0 0 36%;z-index:2;">
      <div style="font-family:{HF};font-size:13px;font-weight:300;letter-spacing:0.48em;
                  text-transform:uppercase;color:{C["gold"]};margin-bottom:14px;">
        A Park Regency Difference</div>
      <div style="font-family:{HF};font-size:52px;font-weight:200;letter-spacing:0.14em;
                  text-transform:uppercase;color:{C["cream"]};line-height:0.95;">
        OUR<br>ADVANTAGES</div>
      <div style="width:64px;height:1px;background:{C["gold"]};opacity:0.70;margin-top:22px;"></div>
      <div style="font-family:{BF};font-size:21px;font-style:italic;
                  color:{C["sageLight"]};line-height:1.55;margin-top:22px;max-width:340px;">
        Everything you need to build your brand &mdash; already in-house.
      </div>
    </div>
    <!-- Right: ice cream truck -->
    <div style="flex:0 0 64%;height:100%;display:flex;align-items:center;
                justify-content:center;overflow:hidden;">
      {truck_img}
    </div>
  </div>

  <!-- 3\u00d72 card grid -->
  <div style="width:{W}px;height:{CONT - 400}px;display:flex;flex-direction:column;
              gap:6px;padding:6px 0 0;background:{C["creamDark"]};">
    {row1}
    {row2}
  </div>
"""
    )
    return _html_wrapper("Park Regency Welcome Guide — Park Regency Advantages",
                         _canvas(content + _footer()))


# ---------------------------------------------------------------------------
# Page 09 — Company Events  (editorial layout, no stock photos)
# ---------------------------------------------------------------------------
def build_events():
    events_text = (
        "At Park Regency we strive to cultivate a family atmosphere and host many events "
        "outside of the workplace to develop it. From our annual Holiday celebration and "
        "houseboat trip to other cocktail parties and social events, we enjoy the fun and "
        "camaraderie that exists between all of us."
    )
    event_items = [
        "Annual Holiday Celebration",
        "Houseboat Trip",
        "Cocktail Parties",
        "Social Gatherings",
        "Team Outings",
    ]

    def _ev(text):
        return (
            f'<div style="display:flex;align-items:center;gap:20px;padding:18px 0;'
            f'border-bottom:1px solid {C["gold"]}44;">'
            f'<div style="width:10px;height:10px;background:{C["gold"]};'
            f'transform:rotate(45deg);flex-shrink:0;opacity:0.85;"></div>'
            f'<div style="font-family:{HF};font-size:25px;font-weight:300;'
            f'letter-spacing:0.22em;text-transform:uppercase;color:{C["cream"]};">{text}</div>'
            f'</div>'
        )

    evs_html = "".join(_ev(e) for e in event_items)

    event_items_extra = [
        "Annual Holiday Celebration",
        "Houseboat Trip",
        "Cocktail Parties",
        "Social Gatherings",
        "Team Outings",
        "Agent Appreciation Events",
        "Community Service Days",
    ]

    evs_html_full = "".join(_ev(e) for e in event_items_extra)

    # Cinematic full-bleed holiday photo with dark gradient overlay
    bg_img_style = ""
    if PHOTOS.get("holiday_1"):
        bg_img_style = (
            f'background-image:url({PHOTOS["holiday_1"]});'
            f'background-size:cover;background-position:center;'
        )

    content = (
        _header("COMPANY EVENTS")
        + f"""
  <!-- Cinematic full-bleed layout with holiday photo -->
  <div style="width:{W}px;height:{CONT}px;position:relative;overflow:hidden;">

    <!-- Full-bleed photo -->
    <div style="position:absolute;inset:0;{bg_img_style}
                filter:saturate(0.7) brightness(0.72) contrast(1.05);"></div>

    <!-- Forest gradient overlay \u2014 darker at top/bottom for legibility -->
    <div style="position:absolute;inset:0;
                background:linear-gradient(to bottom,
                  rgba(42,51,31,0.55) 0%,
                  rgba(42,51,31,0.25) 35%,
                  rgba(42,51,31,0.45) 62%,
                  rgba(42,51,31,0.92) 100%);"></div>

    <!-- Content split -->
    <div style="position:relative;z-index:2;width:100%;height:100%;display:flex;">

      <!-- Left 50%: event list + culture stat -->
      <div style="flex:0 0 50%;padding:60px 48px 56px 68px;
                  display:flex;flex-direction:column;justify-content:space-between;
                  color:{C["cream"]};">
        <div>
          <div style="font-family:{HF};font-size:64px;font-weight:200;letter-spacing:0.14em;
                      text-transform:uppercase;line-height:0.90;margin-bottom:26px;">
            COMPANY<br>EVENTS</div>
          <div style="width:64px;height:1px;background:{C["gold"]};opacity:0.75;"></div>
        </div>

        <div>
          <div style="font-family:{HF};font-size:18px;font-weight:300;letter-spacing:0.38em;
                      text-transform:uppercase;color:{C["gold"]};margin-bottom:8px;">
            Annual Programs</div>
          {evs_html_full}
        </div>

        <div style="display:flex;align-items:center;gap:24px;
                    border-top:1px solid {C["gold"]}44;padding-top:24px;">
          <div>
            <div style="font-family:{BF};font-size:58px;font-weight:600;line-height:0.88;">50+</div>
            <div style="font-family:{HF};font-size:14px;font-weight:300;letter-spacing:0.28em;
                        text-transform:uppercase;color:{C["gold"]};margin-top:6px;">Years of Culture</div>
          </div>
          <div style="width:1px;height:60px;background:{C["gold"]};opacity:0.35;"></div>
          <div style="font-family:{BF};font-size:20px;font-style:italic;
                      color:{C["sageLight"]};line-height:1.50;">
            A family built on shared success and genuine connection.
          </div>
        </div>
      </div>

      <!-- Right 50%: cinematic pull quote -->
      <div style="flex:0 0 50%;padding:60px 68px 56px 48px;
                  display:flex;flex-direction:column;justify-content:space-between;
                  color:{C["cream"]};">

        <div style="text-align:right;">
          <div style="font-family:{HF};font-size:12px;font-weight:300;letter-spacing:0.48em;
                      text-transform:uppercase;color:{C["gold"]};">Beyond the Office</div>
        </div>

        <div style="border-left:4px solid {C["gold"]};padding-left:30px;">
          <div style="font-family:{BF};font-size:52px;font-style:italic;line-height:1.15;
                      color:{C["cream"]};">
            We are more than colleagues &mdash; we are family.
          </div>
          <div style="width:60px;height:1px;background:{C["gold"]};opacity:0.75;margin-top:24px;"></div>
          <div style="font-family:{BF};font-size:22px;color:{C["sageLight"]};
                      line-height:1.65;margin-top:22px;">
            {events_text}
          </div>
        </div>

        <div style="font-family:{HF};font-size:14px;font-weight:300;letter-spacing:0.40em;
                    text-transform:uppercase;color:{C["gold"]};text-align:right;">
          Life at Park Regency
        </div>

      </div>
    </div>

  </div>
"""
    )
    return _html_wrapper("Park Regency Welcome Guide — Company Events",
                         _canvas(content + _footer()))


# ---------------------------------------------------------------------------
# Page 10 — Investment Club  (stats hero)
# ---------------------------------------------------------------------------
def build_investment():
    para1 = (
        "Introducing the Park Regency Investment Club, founded in November of 2002 by "
        "their Chief Financial Officer Patrick Pace. What began as a modest investment "
        "among the founding members has now blossomed into an impressive portfolio "
        "with more than $1.3 million in holdings among its 35 members."
    )
    para2 = (
        "Patrick Pace\u2019s vision was to empower agents to cultivate long-term financial "
        "well-being. The heart of the Investment Club lies in its collaborative "
        "decision-making to invest in stocks, bonds, and investment funds, "
        "generating substantial returns over time."
    )
    para3 = (
        "The Park Regency Investment Club isn\u2019t just about financial growth; it\u2019s "
        "a testament to the power of collaboration and the drive to secure a brighter "
        "financial future. Join us on the journey towards building wealth, together."
    )

    stats = [
        ("$1.3M",  "Portfolio Holdings"),
        ("35",     "Active Members"),
        ("2002",   "Year Founded"),
    ]

    def _stat(num, label):
        return (
            f'<div style="flex:1;text-align:center;padding:0 24px;">'
            f'<div style="font-family:{BF};font-size:72px;font-weight:600;'
            f'color:{C["cream"]};line-height:0.90;">{num}</div>'
            f'<div style="width:40px;height:1px;background:{C["gold"]};'
            f'opacity:0.65;margin:14px auto;""></div>'
            f'<div style="font-family:{HF};font-size:18px;font-weight:300;'
            f'letter-spacing:0.30em;text-transform:uppercase;'
            f'color:{C["sageLight"]};">{label}</div>'
            f'</div>'
        )

    divider = f'<div style="width:1px;background:{C["gold"]};opacity:0.25;align-self:stretch;"></div>'
    stats_html = divider.join(_stat(n, l) for n, l in stats)

    content = (
        _header("INVESTMENT CLUB")
        + f"""
  <!-- Stats hero band with dinner photo backdrop -->
  <div style="width:{W}px;height:320px;background:{C["forest"]};flex-shrink:0;
              position:relative;overflow:hidden;">
    <!-- Dinner photo background -->
    { '<div style="position:absolute;inset:0;background-image:url(' + PHOTOS["dinner"] + ');background-size:cover;background-position:center;filter:grayscale(1) brightness(0.40) contrast(1.15) sepia(0.22);"></div>' if PHOTOS.get("dinner") else '' }
    <!-- Forest tint for cohesion with brand -->
    <div style="position:absolute;inset:0;background:{C["forest"]};opacity:0.72;"></div>
    <!-- Stats content -->
    <div style="position:relative;z-index:2;width:100%;height:100%;
                display:flex;flex-direction:column;align-items:center;
                justify-content:center;padding:0 60px;gap:20px;">
      <div style="font-family:{HF};font-size:18px;font-weight:300;letter-spacing:0.48em;
                  text-transform:uppercase;color:{C["gold"]};margin-bottom:8px;">
        Park Regency Investment Club</div>
      <div style="display:flex;align-items:center;gap:0;width:100%;">
        {stats_html}
      </div>
    </div>
  </div>

  <!-- Content -->
  <div style="width:{W}px;height:{CONT - 320}px;display:flex;overflow:hidden;">

    <!-- Left accent bar -->
    <div style="flex:0 0 28px;background:{C["forestDark"]};"></div>

    <!-- Main content, 2 flex children: text group + callout -->
    <div style="flex:1;padding:52px 68px 44px 52px;background:{C["cream"]};
                display:flex;flex-direction:column;justify-content:space-between;overflow:hidden;">

      <!-- Top: section heading + 3 paragraphs -->
      <div style="display:flex;flex-direction:column;gap:24px;">
        <div>
          <div style="font-family:{HF};font-size:24px;font-weight:300;letter-spacing:0.36em;
                      text-transform:uppercase;color:{C["forest"]};margin-bottom:12px;">
            Building Wealth Together</div>
          <div style="width:80px;height:1px;background:{C["gold"]};opacity:0.70;"></div>
        </div>
        {_body(para1, 27)}
        {_body(para2, 27)}
        {_body(para3, 27)}
      </div>

      <!-- Bottom: join callout -->
      <div style="padding:36px 40px;background:{C["creamDark"]};border-left:4px solid {C["gold"]};">
        <div style="font-family:{HF};font-size:16px;font-weight:300;letter-spacing:0.38em;
                    text-transform:uppercase;color:{C["gold"]};margin-bottom:14px;">
          Ready to Build Wealth?</div>
        <div style="font-family:{BF};font-size:27px;font-style:italic;
                    color:{C["forest"]};line-height:1.50;">
          The Park Regency Investment Club welcomes new members. Join a community of agents building financial freedom — together.
        </div>
        <div style="margin-top:20px;display:flex;align-items:center;gap:16px;">
          <div style="width:36px;height:1px;background:{C["gold"]};opacity:0.60;"></div>
          <div style="font-family:{HF};font-size:15px;font-weight:300;letter-spacing:0.32em;
                      text-transform:uppercase;color:{C["sage"]};">
            Ask Patrick Pace to learn more</div>
        </div>
      </div>

    </div>
  </div>
"""
    )
    return _html_wrapper("Park Regency Welcome Guide — Investment Club",
                         _canvas(content + _footer()))


# ---------------------------------------------------------------------------
# Page 11 — Agent Testimonials
# ---------------------------------------------------------------------------
def build_testimonials():
    testimonials = [
        ("ANGEL GARCIA",
         "\u201cWithin 5 years of getting my license, I was doing over 100 deals a year. "
         "I can\u2019t imagine my business without Park Regency\u2019s guidance. They\u2019ve "
         "shaped me, professionally and personally.\u201d"),
        ("CAREY ECKERT",
         "\u201cPark Regency Realty was the only logical choice. Its reputation for a strong "
         "support system, collaborative spirit, mentorship programs, and coaching seminars is "
         "unsurpassed. It\u2019s where success comes to thrive.\u201d"),
        ("JIM SANDOVAL",
         "\u201cOnce on board with the support of management, I quickly elevated my business "
         "and became a top producer while building a portfolio of investment properties.\u201d"),
        ("HECTOR PALACIOS",
         "\u201cWith the in-house marketing department and a renewed direction, I have tripled "
         "my business since coming aboard. The investment club alone was a game changer.\u201d"),
        ("SHIRLEY ANDRIOPOULOS",
         "\u201cManagement is always there for me and doesn\u2019t compete with the agents. "
         "Park Regency was the #1 listings sold office in the San Fernando Valley — "
         "I came aboard and never looked back.\u201d"),
    ]

    def _card(name, quote):
        return (
            f'<div style="background:{C["cream"]};padding:32px 32px;flex:1;'
            f'display:flex;flex-direction:column;justify-content:space-between;'
            f'border-left:4px solid {C["gold"]};">'
            f'<div style="font-family:{BF};font-size:27px;font-style:italic;'
            f'color:{C["forest"]};line-height:1.68;">{quote}</div>'
            f'<div style="font-family:{HF};font-size:16px;font-weight:300;'
            f'letter-spacing:0.30em;text-transform:uppercase;color:{C["gold"]};'
            f'margin-top:20px;">&mdash;&nbsp; {name}</div>'
            f'</div>'
        )

    left  = "".join(_card(*t) for t in testimonials[:3])
    right = "".join(_card(*t) for t in testimonials[3:])

    content = (
        _header("AGENT TESTIMONIALS")
        + f"""
  <div style="width:{W}px;height:{CONT}px;background:{C["creamDark"]};
              padding:40px 52px 36px;display:flex;gap:20px;overflow:hidden;">
    <div style="flex:1;display:flex;flex-direction:column;gap:16px;">{left}</div>
    <div style="flex:1;display:flex;flex-direction:column;gap:16px;">{right}</div>
  </div>
"""
    )
    return _html_wrapper("Park Regency Welcome Guide — Agent Testimonials",
                         _canvas(content + _footer()))


# ---------------------------------------------------------------------------
# Page 12 — Back Cover
# ---------------------------------------------------------------------------
def build_back_cover():
    logo_html = ""
    if LOGOS.get("horizontal_white"):
        logo_html = (
            f'<img src="{LOGOS["horizontal_white"]}" '
            f'style="height:80px;width:300px;object-fit:contain;display:block;margin:0 auto;" />'
        )

    body = f"""
  <!-- Full forest green page -->
  <div style="position:absolute;inset:0;background:{C["forest"]};"></div>

  <!-- Decorative corner marks -->
  <div style="position:absolute;top:56px;left:64px;">
    <div style="width:56px;height:2px;background:{C["gold"]};opacity:0.40;"></div>
    <div style="width:2px;height:56px;background:{C["gold"]};opacity:0.40;"></div>
  </div>
  <div style="position:absolute;top:56px;right:64px;display:flex;flex-direction:column;align-items:flex-end;">
    <div style="width:56px;height:2px;background:{C["gold"]};opacity:0.40;"></div>
    <div style="width:2px;height:56px;background:{C["gold"]};opacity:0.40;align-self:flex-end;"></div>
  </div>
  <div style="position:absolute;bottom:56px;left:64px;display:flex;flex-direction:column-reverse;">
    <div style="width:56px;height:2px;background:{C["gold"]};opacity:0.40;"></div>
    <div style="width:2px;height:56px;background:{C["gold"]};opacity:0.40;"></div>
  </div>
  <div style="position:absolute;bottom:56px;right:64px;display:flex;flex-direction:column-reverse;align-items:flex-end;">
    <div style="width:56px;height:2px;background:{C["gold"]};opacity:0.40;"></div>
    <div style="width:2px;height:56px;background:{C["gold"]};opacity:0.40;align-self:flex-end;"></div>
  </div>

  <!-- Centered content -->
  <div style="position:absolute;inset:0;display:flex;flex-direction:column;
              align-items:center;justify-content:center;gap:36px;">

    {logo_html}
    <div style="width:100px;height:1px;background:{C["gold"]};opacity:0.60;"></div>

    <div style="font-family:{BF};font-size:28px;color:{C["cream"]};
                letter-spacing:0.04em;text-align:center;line-height:1.6;">
      9275 Corbin Ave. &nbsp;&middot;&nbsp; Northridge, CA 91325
    </div>
    <div style="font-family:{HF};font-size:24px;font-weight:300;
                letter-spacing:0.28em;color:{C["sage"]};">
      818.363.6116
    </div>
    <div style="font-family:{HF};font-size:20px;font-weight:300;
                letter-spacing:0.36em;text-transform:uppercase;color:{C["gold"]};">
      www.parkregency.com
    </div>
  </div>

  <!-- Bottom tagline strip -->
  <div style="position:absolute;bottom:0;left:0;right:0;height:120px;
              display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;">
    <div style="width:80%;height:1px;background:{C["sage"]};opacity:0.20;"></div>
    <div style="font-family:{HF};font-size:14px;font-weight:300;
                letter-spacing:0.52em;text-transform:uppercase;color:{C["sageDark"]};">
      THE PARK REGENCY DIFFERENCE
    </div>
  </div>
"""
    return _html_wrapper("Park Regency Welcome Guide — Back Cover",
                         f'<div style="width:{W}px;height:{H}px;overflow:hidden;'
                         f'position:relative;font-family:{HF};">{body}</div>')


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print()
    print("  Park Regency — Welcome Guide Generator  (v3 · premium · 1275×1650)")
    print("  Loading logos and images\u2026")

    _load_logos()
    _load_images()
    _load_feature_photos()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    pages = [
        ("01-cover.html",        build_cover),
        ("02-about.html",        build_about),
        ("03-education.html",    build_education),
        ("04-marketing.html",    build_marketing),
        ("05-support.html",      build_support),
        ("06-mentorship.html",   build_mentorship),
        ("07-partnerships.html", build_partnerships),
        ("08-advantages.html",   build_advantages),
        ("09-events.html",       build_events),
        ("10-investment.html",   build_investment),
        ("11-testimonials.html", build_testimonials),
        ("12-back-cover.html",   build_back_cover),
    ]

    print()
    total_kb = 0
    for fname, builder in pages:
        html = builder()
        out  = OUTPUT_DIR / fname
        out.write_text(html, encoding="utf-8")
        kb   = len(html.encode("utf-8")) // 1024
        total_kb += kb
        print(f"  \u2713  {fname:<32}  ({kb:>5} KB)")

    print()
    print(f"  Total: {total_kb:,} KB  →  {OUTPUT_DIR}")
    print()


if __name__ == "__main__":
    main()
