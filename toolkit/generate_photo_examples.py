#!/usr/bin/env python3
"""
Park Regency — Photo Treatment Explorations
Creates photo-examples/index.html showing each authentic Park Regency photo
rendered in 6 premium treatment styles plus in-context mockups.

Review in browser, pick favorites, then integrate into the welcome package.

Usage:
    python3 toolkit/generate_photo_examples.py
"""

import shutil
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("  Installing Pillow\u2026")
    subprocess.run([sys.executable, "-m", "pip", "install", "Pillow"], check=True)
    from PIL import Image

SRC_IMAGES = Path("/tmp/welcome-guide-extract/images")
OUT_DIR    = Path.home() / "Downloads" / "park-regency-welcome-guide" / "photo-examples"


def remove_white_bg(src_jpg: Path, dst_png: Path) -> None:
    """
    ML-based background removal using rembg (U2Net).

    Handles the hard cases that simple threshold/flood-fill can't:
      - Light-colored subjects on light backgrounds (no more "green
        bleeding through the windshield")
      - Thin features like antennas and roof accessories
      - Complex edges with anti-aliasing

    The U2Net model was trained specifically on object-vs-background
    segmentation and understands the subject semantically rather than
    just by pixel brightness. First call downloads the ~180MB model
    to ~/.u2net/ (one-time).
    """
    try:
        from rembg import remove, new_session
    except ImportError:
        print("  Installing rembg + onnxruntime\u2026 (first run only, ~200MB)")
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "rembg", "onnxruntime"],
            check=True,
        )
        from rembg import remove, new_session

    session = new_session("u2net")
    with open(src_jpg, "rb") as f:
        input_bytes = f.read()
    output_bytes = remove(input_bytes, session=session)
    with open(dst_png, "wb") as f:
        f.write(output_bytes)


def photo_ref(key: str) -> str:
    """Return the correct filename extension per photo (truck is PNG, rest JPG)."""
    return f"{key}.png" if key == "ice_cream" else f"{key}.jpg"

# Brand constants (match generate_welcome_guide.py)
C = {
    "forest":      "#37432B",
    "forestDark":  "#2a331f",
    "sage":        "#8B907C",
    "sageLight":   "#a5a99a",
    "cream":       "#F1EBDF",
    "creamDark":   "#e4dccb",
    "gold":        "#C4A15A",
}
HF = "'Josefin Sans', sans-serif"
BF = "'Cormorant Garamond', Georgia, serif"

# Only AUTHENTIC Park Regency photos (not stock)
#   key              (src filename,          caption,                           notes)
AUTHENTIC = [
    ("ice_cream",    "page08-img18.jpeg",   "Park Regency Ice Cream Truck",   "UNIQUE USP \u2014 isolated on white, hero-ready"),
    ("print_shop",   "page04-img06.jpeg",   "In-House Print Operations",      "Dramatic DOF, proves the 2M+ claim"),
    ("print_person", "page08-img19.jpeg",   "Marketing In Action",            "Vertical orientation \u2014 editorial sliver"),
    ("houseboat",    "page09-img20.jpeg",   "Annual Houseboat Trip",          "Sunset, authentic family-feel"),
    ("dinner",       "page09-img21.jpeg",   "Team Dinner",                    "Upscale restaurant, sophisticated energy"),
    ("holiday_1",    "page09-img22.jpeg",   "Holiday Celebration",            "Bokeh lights \u2014 elegant party feel"),
    ("holiday_joe",  "page09-img23.jpeg",   "Holiday Party with Joe",         "Features founder Joe Alexander"),
]


def copy_photos():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for key, fname, *_ in AUTHENTIC:
        src = SRC_IMAGES / fname
        if not src.exists():
            continue
        if key == "ice_cream":
            dst = OUT_DIR / "ice_cream.png"
            remove_white_bg(src, dst)
            print(f"  \u2713  ice cream truck \u2014 white bg removed (PNG w/ alpha)")
        else:
            dst = OUT_DIR / f"{key}.jpg"
            shutil.copy(src, dst)


def build_html() -> str:
    # -------------------------------------------------------------------------
    # CSS — all treatments defined here
    # -------------------------------------------------------------------------
    styles = f"""
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      background: #f5f2ec;
      font-family: {HF};
      padding: 60px 40px 120px;
      color: {C["forest"]};
    }}
    h1 {{
      font-family: {HF}; font-weight: 200; font-size: 38px;
      letter-spacing: 0.18em; text-transform: uppercase;
      max-width: 1400px; margin: 0 auto 10px;
    }}
    h1 .sub {{ color: {C["gold"]}; font-size: 14px; font-weight: 300;
               letter-spacing: 0.48em; display:block; margin-bottom: 14px; }}
    h2 {{
      font-family: {HF}; font-weight: 300; font-size: 22px;
      letter-spacing: 0.32em; text-transform: uppercase;
      max-width: 1400px; margin: 80px auto 8px; color: {C["forest"]};
      padding-bottom: 14px; border-bottom: 1px solid {C["gold"]};
    }}
    h2 .tag {{ color: {C["sage"]}; font-size: 13px; letter-spacing: 0.24em;
               float: right; font-weight: 300; margin-top: 6px; }}
    .intro {{
      max-width: 1400px; margin: 16px auto 40px;
      font-family: {BF}; font-size: 19px; color: {C["sage"]};
      font-style: italic; line-height: 1.5;
    }}

    /* ---- Layout ---- */
    .photo-section {{
      max-width: 1400px; margin: 0 auto 48px;
    }}
    .caption {{
      font-family: {HF}; font-size: 14px; font-weight: 300;
      letter-spacing: 0.32em; text-transform: uppercase;
      color: {C["gold"]}; margin: 24px 0 4px;
    }}
    .notes {{
      font-family: {BF}; font-size: 18px; font-style: italic;
      color: {C["sage"]}; margin-bottom: 20px;
    }}

    /* Grid of treatments */
    .grid {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 20px;
      margin-bottom: 24px;
    }}
    .grid-2 {{ grid-template-columns: repeat(2, 1fr); }}
    .grid-6 {{ grid-template-columns: repeat(6, 1fr); gap: 12px; }}

    .treatment {{
      position: relative;
      overflow: hidden;
    }}
    .treatment .label {{
      position: absolute; bottom: 10px; left: 12px; z-index: 3;
      font-family: {HF}; font-size: 10px; font-weight: 400;
      letter-spacing: 0.28em; text-transform: uppercase;
      color: #fff; background: rgba(0,0,0,0.65); padding: 5px 10px;
      border-left: 2px solid {C["gold"]};
    }}
    .treatment img {{
      width: 100%; height: 100%; object-fit: cover;
      display: block;
    }}

    /* ---- TREATMENT STYLES ---- */

    /* T1: Natural (no filter) */
    .t-natural img {{ filter: none; }}

    /* T2: Desaturated + slight cool shift */
    .t-desat img {{ filter: saturate(0.35) contrast(1.05) brightness(0.96); }}

    /* T3: Warm monochrome (editorial B&W with subtle warm tone) */
    .t-mono img {{
      filter: grayscale(1) sepia(0.35) hue-rotate(348deg) contrast(1.08) brightness(1.02);
    }}

    /* T4: Forest duotone (via SVG filter — see defs at top of body) */
    .t-duotone img {{ filter: url(#duotone-forest); }}

    /* T5: Gold-bordered circular */
    .t-circle {{
      border-radius: 50%;
      overflow: hidden;
      border: 5px solid {C["gold"]};
      aspect-ratio: 1 / 1;
    }}
    .t-circle img {{ filter: saturate(0.75) contrast(1.05); }}

    /* T6: Cinematic (image + dark gradient + overlay text) */
    .t-cinema {{ position: relative; overflow: hidden; }}
    .t-cinema img {{
      filter: saturate(0.6) contrast(1.1) brightness(0.72);
    }}
    .t-cinema::after {{
      content: '';
      position: absolute; inset: 0;
      background: linear-gradient(to bottom,
                  rgba(42,51,31,0.35) 0%,
                  rgba(42,51,31,0.30) 50%,
                  rgba(42,51,31,0.92) 100%);
      pointer-events: none;
    }}
    .t-cinema .overlay-text {{
      position: absolute; bottom: 20px; left: 24px; right: 24px; z-index: 2;
      color: {C["cream"]};
    }}
    .t-cinema .overlay-text .small {{
      font-family: {HF}; font-size: 11px; font-weight: 300;
      letter-spacing: 0.40em; text-transform: uppercase;
      color: {C["gold"]};
    }}
    .t-cinema .overlay-text .big {{
      font-family: {HF}; font-size: 26px; font-weight: 200;
      letter-spacing: 0.12em; text-transform: uppercase;
      line-height: 1.10; margin-top: 8px;
    }}

    /* Aspect ratio helpers */
    .ar-16x9 {{ aspect-ratio: 16 / 9; }}
    .ar-4x3  {{ aspect-ratio: 4 / 3; }}
    .ar-3x2  {{ aspect-ratio: 3 / 2; }}
    .ar-1x1  {{ aspect-ratio: 1 / 1; }}
    .ar-9x16 {{ aspect-ratio: 9 / 16; }}

    /* ---- IN-CONTEXT MOCKUPS ---- */
    .mockup {{
      max-width: 1400px; margin: 0 auto 40px;
      display: grid; grid-template-columns: 1fr; gap: 24px;
    }}
    .mockup-page {{
      width: 100%; aspect-ratio: 1275 / 1650;
      background: {C["cream"]};
      position: relative; overflow: hidden;
      box-shadow: 0 6px 48px rgba(0,0,0,0.18);
      font-family: {HF};
    }}

    /* ---- Recommendations ---- */
    .recs {{
      max-width: 1400px; margin: 60px auto; background: {C["forest"]};
      padding: 48px 56px; color: {C["cream"]};
    }}
    .recs h3 {{ font-family: {HF}; font-weight: 300; font-size: 22px;
                letter-spacing: 0.32em; text-transform: uppercase;
                color: {C["gold"]}; margin-bottom: 8px; }}
    .recs .rule {{ width: 60px; height: 1px; background: {C["gold"]};
                   margin-bottom: 22px; }}
    .recs ul {{ list-style: none; }}
    .recs li {{ font-family: {BF}; font-size: 19px; line-height: 1.7;
                padding: 14px 0; border-bottom: 1px solid rgba(196,161,90,0.25); }}
    .recs li strong {{ font-family: {HF}; font-weight: 400; font-size: 15px;
                       letter-spacing: 0.22em; text-transform: uppercase;
                       color: {C["gold"]}; display: block; margin-bottom: 4px; }}
    """

    # -------------------------------------------------------------------------
    # SVG filter defs — real duotone color mapping
    # Maps darkest pixels → forest green, lightest → cream
    #   Forest  #37432B = R 0.216, G 0.263, B 0.169
    #   Cream   #F1EBDF = R 0.945, G 0.922, B 0.875
    # -------------------------------------------------------------------------
    svg_defs = """
    <svg width="0" height="0" style="position:absolute">
      <defs>
        <filter id="duotone-forest" color-interpolation-filters="sRGB">
          <feColorMatrix type="matrix" values="
            0.3333 0.3333 0.3333 0 0
            0.3333 0.3333 0.3333 0 0
            0.3333 0.3333 0.3333 0 0
            0 0 0 1 0"/>
          <feComponentTransfer color-interpolation-filters="sRGB">
            <feFuncR tableValues="0.216 0.945"/>
            <feFuncG tableValues="0.263 0.922"/>
            <feFuncB tableValues="0.169 0.875"/>
          </feComponentTransfer>
        </filter>
      </defs>
    </svg>
    """

    # -------------------------------------------------------------------------
    # Build per-photo exploration sections
    # -------------------------------------------------------------------------
    treatments = [
        ("t-natural", "01 Natural",        "ar-3x2"),
        ("t-desat",   "02 Desaturated",    "ar-3x2"),
        ("t-mono",    "03 Warm Mono",      "ar-3x2"),
        ("t-duotone", "04 Forest Duotone", "ar-3x2"),
        ("t-circle",  "05 Gold Circle",    "ar-1x1"),
        ("t-cinema",  "06 Cinematic",      "ar-3x2"),
    ]

    # Ice cream truck gets a SPECIAL section — transparent PNG on brand backgrounds
    truck_backgrounds = [
        (C["cream"],      "01 Cream",           "filter:none;"),
        (C["creamDark"],  "02 Cream-Dark",      "filter:none;"),
        (C["forest"],     "03 Forest",          "filter:none;"),
        (C["forestDark"], "04 Forest-Dark",     "filter:none;"),
        (C["sage"],       "05 Sage",            "filter:none;"),
        ("#c9a962",       "06 Gold Background", "filter:none;"),
    ]
    truck_cards = []
    for bg, label, filt in truck_backgrounds:
        truck_cards.append(f"""
          <div class="treatment ar-3x2" style="background:{bg};
               display:flex; align-items:center; justify-content:center;">
            <img src="ice_cream.png" alt=""
                 style="width:92%; height:auto; {filt}
                        filter: drop-shadow(0 14px 28px rgba(0,0,0,0.35));">
            <div class="label">{label}</div>
          </div>""")

    # Second row for ice cream: treatments applied to truck itself
    truck_treatment_cards = []
    for cls, label, ar in treatments:
        extra_text = ""
        if cls == "t-cinema":
            extra_text = f"""
                <div class="overlay-text">
                  <div class="small">A Park Regency Advantage</div>
                  <div class="big">Ice Cream Trucks</div>
                </div>"""
        # For the truck, keep a cream background so transparency reads properly
        bg_style = f"background:{C['cream']};" if cls != "t-cinema" else f"background:{C['forestDark']};"
        truck_treatment_cards.append(f"""
          <div class="treatment {cls} {ar}" style="{bg_style}
               display:flex; align-items:center; justify-content:center;">
            <img src="ice_cream.png" alt=""
                 style="width:92%; height:auto;">
            <div class="label">{label}</div>
            {extra_text}
          </div>""")

    ice_cream_section = f"""
      <div class="photo-section">
        <div class="caption">Park Regency Ice Cream Truck</div>
        <div class="notes">
          White background removed with anti-aliased transparency (soft edges,
          natural shadow preserved). Row 1: truck on each brand color so you can
          see how it integrates. Row 2: the six treatment filters applied to the
          truck itself.
        </div>
        <div class="grid grid-6" style="margin-bottom:12px;">
          {''.join(truck_cards)}
        </div>
        <div class="grid grid-6">
          {''.join(truck_treatment_cards)}
        </div>
      </div>"""

    # All other photos use the standard 6-treatment grid
    photo_sections = [ice_cream_section]
    for key, fname, caption, notes in AUTHENTIC:
        if key == "ice_cream":
            continue
        cards = []
        for cls, label, ar in treatments:
            extra_text = ""
            if cls == "t-cinema":
                extra_text = f"""
                <div class="overlay-text">
                  <div class="small">Park Regency</div>
                  <div class="big">{caption}</div>
                </div>"""
            cards.append(f"""
          <div class="treatment {cls} {ar}">
            <img src="{photo_ref(key)}" alt="">
            <div class="label">{label}</div>
            {extra_text}
          </div>""")

        photo_sections.append(f"""
      <div class="photo-section">
        <div class="caption">{caption}</div>
        <div class="notes">{notes}</div>
        <div class="grid grid-6">
          {''.join(cards)}
        </div>
      </div>""")

    # -------------------------------------------------------------------------
    # In-context mockups — preview how photos would look on actual guide pages
    # -------------------------------------------------------------------------
    mockup_adv = f"""
      <div class="mockup-page">
        <!-- Header -->
        <div style="position:absolute; top:0; left:0; right:0; height:68px;
                    background:{C["forest"]}; display:flex; align-items:center;
                    padding:0 40px; color:{C["cream"]};
                    font-size:13px; letter-spacing:0.38em; text-transform:uppercase;
                    justify-content:flex-end;">Park Regency Advantages</div>

        <!-- Hero with ice cream truck (transparent PNG \u2014 integrates cleanly) -->
        <div style="position:absolute; top:68px; left:0; right:0; height:62%;
                    background:{C["forestDark"]}; display:flex;
                    align-items:center; justify-content:center; overflow:hidden;">
          <img src="ice_cream.png" style="width:88%; object-fit:contain;
               filter:drop-shadow(0 24px 44px rgba(0,0,0,0.55)) saturate(0.95);">
        </div>

        <!-- Caption -->
        <div style="position:absolute; bottom:8%; left:0; right:0;
                    text-align:center; padding:0 60px;">
          <div style="font-family:{HF}; font-size:10px; font-weight:300;
                      letter-spacing:0.52em; text-transform:uppercase;
                      color:{C["gold"]};">A Park Regency Advantage</div>
          <div style="font-family:{HF}; font-size:36px; font-weight:200;
                      letter-spacing:0.14em; text-transform:uppercase;
                      color:{C["forest"]}; margin-top:12px; line-height:1.0;">
            Our Ice Cream Trucks<br>in Your Farm Area</div>
          <div style="width:56px; height:1px; background:{C["gold"]};
                      margin:18px auto;"></div>
          <div style="font-family:{BF}; font-size:17px; color:{C["sage"]};
                      font-style:italic; max-width:420px; margin:0 auto;
                      line-height:1.55;">
            Two branded trucks. Parked in your neighborhoods.
            Hundreds of free ice creams. Memorable every time.
          </div>
        </div>
      </div>"""

    mockup_events = f"""
      <div class="mockup-page">
        <!-- Full-bleed photo with overlay (using holiday_1 \u2014 higher quality) -->
        <div style="position:absolute; inset:0; overflow:hidden;">
          <img src="holiday_1.jpg" style="width:100%; height:100%;
               object-fit:cover; filter:saturate(0.55) brightness(0.55) contrast(1.1);">
        </div>
        <!-- Dark gradient overlay -->
        <div style="position:absolute; inset:0;
                    background: linear-gradient(to bottom,
                      rgba(42,51,31,0.25) 0%,
                      rgba(42,51,31,0.60) 60%,
                      rgba(42,51,31,0.92) 100%);"></div>
        <!-- Text content -->
        <div style="position:absolute; bottom:10%; left:10%; right:10%; z-index:3;
                    color:{C["cream"]};">
          <div style="font-family:{HF}; font-size:12px; letter-spacing:0.48em;
                      text-transform:uppercase; color:{C["gold"]};
                      margin-bottom:14px;">Company Events</div>
          <div style="font-family:{HF}; font-size:52px; font-weight:200;
                      letter-spacing:0.10em; text-transform:uppercase;
                      line-height:0.96; margin-bottom:18px;">
            We are more<br>than colleagues</div>
          <div style="width:72px; height:1px; background:{C["gold"]};
                      margin-bottom:18px;"></div>
          <div style="font-family:{BF}; font-size:22px; font-style:italic;
                      max-width:460px; line-height:1.55;
                      color:{C["sageLight"]};">
            We are family &mdash; and we celebrate everything together.
          </div>
        </div>
      </div>"""

    mockup_marketing = f"""
      <div class="mockup-page" style="background:{C["forest"]};">
        <!-- Split layout: photo right, hero text left -->
        <div style="position:absolute; right:0; top:0; bottom:0; width:50%;
                    overflow:hidden;">
          <img src="print_shop.jpg" style="width:100%; height:100%;
               object-fit:cover; filter:url(#duotone-forest);">
        </div>
        <!-- Left content -->
        <div style="position:absolute; left:0; top:0; bottom:0; width:50%;
                    padding:80px 50px; color:{C["cream"]};
                    display:flex; flex-direction:column; justify-content:center;">
          <div style="font-family:{HF}; font-size:13px; letter-spacing:0.52em;
                      text-transform:uppercase; color:{C["gold"]};">
            In-House Marketing</div>
          <div style="width:56px; height:1px; background:{C["gold"]};
                      margin:18px 0 28px;"></div>
          <div style="font-family:{BF}; font-size:108px; font-weight:600;
                      line-height:0.88; letter-spacing:-0.01em;">2M+</div>
          <div style="font-family:{HF}; font-size:18px; letter-spacing:0.24em;
                      text-transform:uppercase; color:{C["sageLight"]};
                      margin-top:14px;">Pieces Per Year</div>
          <div style="font-family:{BF}; font-size:20px; font-style:italic;
                      color:{C["sageLight"]}; margin-top:26px;
                      line-height:1.55;">
            Two full-time directors. Two high-speed printers.<br>
            Your materials, ready in hours &mdash; not weeks.
          </div>
        </div>
      </div>"""

    mockup_sliver = f"""
      <div class="mockup-page">
        <!-- Left sliver image -->
        <div style="position:absolute; top:0; left:0; bottom:0; width:32%;
                    overflow:hidden;">
          <img src="print_person.jpg" style="width:100%; height:100%;
               object-fit:cover; filter:saturate(0.5) contrast(1.05) brightness(0.92);">
        </div>
        <!-- Right text area -->
        <div style="position:absolute; top:0; right:0; bottom:0; left:32%;
                    padding:90px 60px; display:flex; flex-direction:column;
                    justify-content:center;">
          <div style="font-family:{HF}; font-size:13px; letter-spacing:0.44em;
                      text-transform:uppercase; color:{C["gold"]};
                      margin-bottom:10px;">Editorial Sliver</div>
          <div style="width:60px; height:1px; background:{C["gold"]};
                      margin-bottom:28px;"></div>
          <div style="font-family:{HF}; font-size:52px; font-weight:200;
                      letter-spacing:0.12em; text-transform:uppercase;
                      line-height:0.96; color:{C["forest"]};
                      margin-bottom:26px;">Built<br>In-House</div>
          <div style="font-family:{BF}; font-size:22px; line-height:1.65;
                      color:{C["forest"]}; max-width:420px;">
            Most brokerages outsource their marketing and charge agents for it.
            We built our own department. Design, print, postage &mdash; all in-house,
            all included, all for you.
          </div>
          <div style="margin-top:36px; font-family:{HF}; font-size:14px;
                      letter-spacing:0.36em; text-transform:uppercase;
                      color:{C["sage"]};">
            <span style="display:inline-block; width:32px; height:1px;
                         background:{C["gold"]}; vertical-align:middle;
                         margin-right:14px;"></span>
            A Park Regency Difference
          </div>
        </div>
      </div>"""

    # -------------------------------------------------------------------------
    # Assemble the full HTML
    # -------------------------------------------------------------------------
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Park Regency — Photo Treatment Explorations</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Josefin+Sans:wght@200;300;400;600&family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500;1,600&display=swap" rel="stylesheet">
  <style>{styles}</style>
</head>
<body>
{svg_defs}

  <h1>
    <span class="sub">Photo Treatment Explorations</span>
    Park Regency &nbsp;&mdash;&nbsp; Authentic Photography
  </h1>
  <p class="intro">
    Every photo below is from the original Park Regency welcome guide &mdash;
    no stock imagery. Each is shown in six premium treatment options.
    Scroll to the bottom for four <em>in-context</em> mockups and final recommendations.
  </p>

  <h2>
    Treatment Options per Photo
    <span class="tag">7 photos &middot; 6 treatments each</span>
  </h2>

  {''.join(photo_sections)}

  <h2>
    In-Context Mockups
    <span class="tag">How photos fit inside the guide</span>
  </h2>

  <div class="photo-section">
    <div class="caption">Mockup 1 &nbsp;&middot;&nbsp; Advantages Page with Ice Cream Truck Hero</div>
    <div class="notes">Product-style isolated photo with drop shadow. The truck IS the hero.</div>
    {mockup_adv}
  </div>

  <div class="photo-section">
    <div class="caption">Mockup 2 &nbsp;&middot;&nbsp; Events Page with Cinematic Holiday Photo</div>
    <div class="notes">Full-bleed photo with forest-gradient overlay &mdash; Joe visible, family-feel preserved, cinematic mood.</div>
    {mockup_events}
  </div>

  <div class="photo-section">
    <div class="caption">Mockup 3 &nbsp;&middot;&nbsp; Marketing Page with Duotone Print Shop</div>
    <div class="notes">Forest duotone on a split layout. Photo feels integrated into the brand system rather than overlaid on it.</div>
    {mockup_marketing}
  </div>

  <div class="photo-section">
    <div class="caption">Mockup 4 &nbsp;&middot;&nbsp; Editorial Sliver Layout</div>
    <div class="notes">Narrow vertical crop alongside body text. Magazine-style, sophisticated, lets the photo whisper rather than shout.</div>
    {mockup_sliver}
  </div>

  <div class="recs">
    <h3>Recommendations</h3>
    <div class="rule"></div>
    <ul>
      <li>
        <strong>Ice Cream Truck \u2192 Page 08 (Advantages)</strong>
        Natural or lightly desaturated. This is a product shot, not a mood shot \u2014 resist duotone here.
        Float it on forest-dark background with a subtle drop shadow. Biggest single wow moment in the guide.
      </li>
      <li>
        <strong>Holiday Celebration \u2192 Page 09 (Events) \u2014 Cinematic</strong>
        Full-bleed with forest-green gradient overlay. Higher image quality than the
        alternate holiday photo; bokeh lights preserve the elegant party feel.
        Cream-on-dark text maintains brand cohesion.
      </li>
      <li>
        <strong>Print Shop / Marketing \u2192 Page 04 (In-House Marketing) \u2014 Duotone</strong>
        Forest duotone integrates seamlessly with the brand palette. The 2M+ hero stays the focal point,
        with the image providing texture behind the claim.
      </li>
      <li>
        <strong>Team Dinner \u2192 Page 02 or Page 07 (About / Partnerships)</strong>
        Warm monochrome. The refined restaurant setting reinforces the premium brand,
        and muted tones keep it sophisticated rather than glossy.
      </li>
      <li>
        <strong>Houseboat Trip \u2192 Page 09 (Events) Secondary or Page 12 (Back Cover)</strong>
        Desaturated or warm mono. Casual swimwear reads as off-brand at full saturation
        \u2014 treatment pulls it back toward editorial.
      </li>
      <li>
        <strong>AVOID: Over-filtering</strong>
        The 4 stock images from the original PDF (page05, page07 mic, page10 finance)
        are generic and should stay out. Real photos beat stock every time.
      </li>
    </ul>
  </div>

</body>
</html>"""


def main():
    copy_photos()
    html = build_html()
    out_file = OUT_DIR / "index.html"
    out_file.write_text(html, encoding="utf-8")

    print(f"\n  Photo examples \u2192 {out_file}")
    print(f"  Photos copied to \u2192 {OUT_DIR}\n")


if __name__ == "__main__":
    main()
