#!/usr/bin/env python3
"""
Park Regency — Print Specification

Page geometry, print profiles, and the ink-light design primitives that every
print piece is built from.

Why this exists
---------------
Before this module, nothing in the toolkit declared a paper size. There were no
`@page` rules anywhere, so Chrome printed each piece as a scaled screenshot of a
pixel canvas — the output size depended on the print dialog rather than on the
design. And layouts were composed of large solid fills: the Welcome Guide cover
was 100% solid forest green, interior pages 27–55% solid bands, with cream
covering whatever was left. On white stock, cream is not "a light background" —
it is a full-sheet flood fill of tan toner.

Two ideas fix both problems:

1. **Geometry in inches, not pixels.** Pages are sized in real units and carry
   `@page { size: 8.5in 11in; margin: 0 }`, so `chrome --print-to-pdf` emits a
   true Letter PDF with selectable text and no resampling.

2. **An ink budget.** Print layouts leave the paper white and spend ink only
   where it carries meaning. `INK_BUDGET` is the ceiling; `lint_brand.py`
   enforces it.

Profiles
--------
`office`  default. No bleed. Assumes a laser/MFP with a ~0.25" unprintable
          margin, so nothing may touch the sheet edge.
`press`   0.125" bleed plus crop marks, for jobs going to a commercial printer.
"""

import brand
from brand import COLORS, FONTS, COMPANY, safe

# ---------------------------------------------------------------------------
# Paper
# ---------------------------------------------------------------------------

PAPER_SIZES = {
    "letter":            (8.5, 11.0),
    "letter-landscape":  (11.0, 8.5),
    "legal":             (8.5, 14.0),
    "tabloid":           (11.0, 17.0),
    "tabloid-landscape": (17.0, 11.0),
    "a4":                (8.27, 11.69),
    "slide-16x9":        (13.333, 7.5),
}

# Ink coverage ceiling, as a fraction of sheet area weighted by darkness.
# The current Welcome Guide runs 0.55–1.00. See brand.ink_weight().
INK_BUDGET = 0.15

# Most office lasers cannot image closer than this to the sheet edge.
OFFICE_HARDWARE_MARGIN = 0.25

# Commercial print bleed.
PRESS_BLEED = 0.125


class Profile:
    """A print profile: how much bleed, whether crop marks, how close to the edge."""

    def __init__(self, name, bleed, margin, crop_marks, allow_full_bleed):
        self.name = name
        self.bleed = bleed
        self.margin = margin
        self.crop_marks = crop_marks
        self.allow_full_bleed = allow_full_bleed


PROFILES = {
    "office": Profile("office", bleed=0.0, margin=OFFICE_HARDWARE_MARGIN,
                      crop_marks=False, allow_full_bleed=False),
    "press":  Profile("press", bleed=PRESS_BLEED, margin=OFFICE_HARDWARE_MARGIN,
                      crop_marks=True, allow_full_bleed=True),
}


class PageSpec:
    """
    Resolved geometry for one page in one profile.

    All dimensions are inches. `trim_w/trim_h` is the finished sheet;
    `sheet_w/sheet_h` includes bleed (press only); `safe_*` is where content
    may live.
    """

    def __init__(self, paper="letter", profile="office", margin=None):
        if paper not in PAPER_SIZES:
            raise ValueError(
                f"unknown paper {paper!r} — choose from {', '.join(sorted(PAPER_SIZES))}")
        if profile not in PROFILES:
            raise ValueError(
                f"unknown profile {profile!r} — choose from {', '.join(sorted(PROFILES))}")

        self.paper = paper
        self.profile = PROFILES[profile]
        self.trim_w, self.trim_h = PAPER_SIZES[paper]

        b = self.profile.bleed
        self.sheet_w = self.trim_w + b * 2
        self.sheet_h = self.trim_h + b * 2

        m = self.profile.margin if margin is None else margin
        self.margin = m
        self.safe_w = self.trim_w - m * 2
        self.safe_h = self.trim_h - m * 2
        self.safe_x = b + m
        self.safe_y = b + m

    @property
    def allows_full_bleed(self) -> bool:
        return self.profile.allow_full_bleed

    def describe(self) -> str:
        return (f"{self.paper} / {self.profile.name}: "
                f"sheet {self.sheet_w}×{self.sheet_h}in, "
                f"trim {self.trim_w}×{self.trim_h}in, "
                f"safe {self.safe_w:.2f}×{self.safe_h:.2f}in")


# ---------------------------------------------------------------------------
# Document shell
# ---------------------------------------------------------------------------

def print_css(spec: PageSpec) -> str:
    """
    The CSS that makes Chrome emit a correctly-sized PDF.

    `@page size` in real units plus a page box of exactly those dimensions is
    what turns --print-to-pdf from "screenshot of a canvas" into a true page.
    `print-color-adjust: exact` stops Chrome from dropping backgrounds.
    """
    return f"""
    * {{ margin:0; padding:0; box-sizing:border-box;
         -webkit-print-color-adjust: exact; print-color-adjust: exact; }}

    @page {{ size: {spec.sheet_w}in {spec.sheet_h}in; margin: 0; }}

    html, body {{ background: {COLORS["white"]}; }}

    .pr-page {{
      position: relative;
      width: {spec.sheet_w}in;
      height: {spec.sheet_h}in;
      background: {COLORS["paper"]};
      overflow: hidden;
      page-break-after: always;
      break-after: page;
      /* Content lives inside the safe area; nothing touches the sheet edge. */
      padding: {spec.safe_y}in {spec.safe_x}in;
    }}
    .pr-page:last-child {{ page-break-after: auto; break-after: auto; }}

    /* Bleed elements deliberately escape the padding box. Press profile only. */
    .pr-bleed {{ position:absolute; left:0; right:0; }}

    @media screen {{
      /* Preview surround only — never printed. Still a brand token, because
         lint_brand.py checks generated output and does not care about intent. */
      html, body {{ background: {COLORS["sageDark"]}; }}
      body {{ padding: 0.4in 0; }}
      .pr-page {{ margin: 0 auto 0.4in; box-shadow: 0 6px 28px rgba(0,0,0,0.35); }}
    }}
    @media print {{
      html, body {{ background: {COLORS["white"]}; padding:0; margin:0; }}
      .pr-page {{ margin:0; box-shadow:none; }}
    }}
    """


def print_shell(title: str, spec: PageSpec, pages_html: str,
                *, use_google_fonts: bool = True) -> str:
    """Standalone print document. `pages_html` is one or more .pr-page divs."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{safe(title)}</title>
  {brand.font_link(use_google_fonts)}
  <style>{print_css(spec)}</style>
</head>
<body>
{pages_html}
</body>
</html>"""


def page(content_html: str, *, spec: PageSpec = None, extra_style: str = "") -> str:
    """Wrap content in a single page box, with crop marks when the profile asks."""
    marks = trim_marks(spec) if (spec and spec.profile.crop_marks) else ""
    style = f' style="{extra_style}"' if extra_style else ""
    return f'<div class="pr-page"{style}>{marks}{content_html}</div>'


# ---------------------------------------------------------------------------
# Crop marks — generalized from the business-card implementation
# ---------------------------------------------------------------------------

def trim_marks(spec: PageSpec, color: str = None) -> str:
    """
    Corner crop marks sitting on the trim line, for press output. Generalized
    from the card-only version so any trim size can use it.
    """
    if spec.profile.bleed <= 0:
        return ""
    c = color or COLORS["forest"]
    b = spec.profile.bleed
    tick = 0.18          # inches
    half = tick / 2
    th = "0.5pt"

    corners = [
        (f'left:{b - half}in;top:{b}in;width:{tick}in;height:{th}',
         f'left:{b}in;top:{b - half}in;width:{th};height:{tick}in'),
        (f'right:{b - half}in;top:{b}in;width:{tick}in;height:{th}',
         f'right:{b}in;top:{b - half}in;width:{th};height:{tick}in'),
        (f'left:{b - half}in;bottom:{b}in;width:{tick}in;height:{th}',
         f'left:{b}in;bottom:{b - half}in;width:{th};height:{tick}in'),
        (f'right:{b - half}in;bottom:{b}in;width:{tick}in;height:{th}',
         f'right:{b}in;bottom:{b - half}in;width:{th};height:{tick}in'),
    ]
    out = ""
    for h_style, v_style in corners:
        out += (f'<div style="position:absolute;{h_style};background:{c};z-index:200;"></div>'
                f'<div style="position:absolute;{v_style};background:{c};z-index:200;"></div>')
    return out


# ---------------------------------------------------------------------------
# Ink-light primitives
#
# The rule of thumb: paper stays paper. Green is structural — headline type, the
# logo, one masthead band, hairline rules. Panels are tints, not solid fills.
# ---------------------------------------------------------------------------

MASTHEAD_MAX_HEIGHT = 1.25    # inches — one reversed band per page, at most


def masthead(title: str, subtitle: str = "", *, height: float = 0.9,
             reversed_out: bool = True) -> str:
    """
    Page header. `reversed_out=True` gives one white-on-green band — the single
    heaviest element allowed on an ink-light page, capped at 1.25in.
    `reversed_out=False` costs almost nothing: green type on paper over a rule.
    """
    h = min(height, MASTHEAD_MAX_HEIGHT)
    logo = brand.LOGOS.get("monogramDark" if reversed_out else "monogramGreenTransp", "")

    if reversed_out:
        return (
            f'<div style="height:{h}in;background:{COLORS["forest"]};display:flex;'
            f'align-items:center;justify-content:space-between;'
            f'padding:0 0.28in;margin-bottom:0.30in;">'
            f'<div>'
            f'<div style="font-family:{FONTS["headline"]};font-size:15pt;font-weight:300;'
            f'letter-spacing:0.20em;text-transform:uppercase;color:{COLORS["cream"]};">'
            f'{safe(title)}</div>'
            + (f'<div style="font-family:{FONTS["body"]};font-size:10.5pt;font-style:italic;'
               f'color:{COLORS["sageLight"]};margin-top:0.04in;">{safe(subtitle)}</div>'
               if subtitle else "")
            + f'</div>'
            f'<img src="{logo}" style="height:0.46in;width:0.46in;opacity:0.9;" />'
            f'</div>'
        )

    return (
        f'<div style="display:flex;align-items:flex-end;justify-content:space-between;'
        f'padding-bottom:0.10in;margin-bottom:0.28in;'
        f'border-bottom:1.5pt solid {COLORS["forest"]};">'
        f'<div>'
        f'<div style="font-family:{FONTS["headline"]};font-size:15pt;font-weight:300;'
        f'letter-spacing:0.20em;text-transform:uppercase;color:{COLORS["forest"]};">'
        f'{safe(title)}</div>'
        + (f'<div style="font-family:{FONTS["body"]};font-size:10.5pt;font-style:italic;'
           f'color:{COLORS["sageDark"]};margin-top:0.03in;">{safe(subtitle)}</div>'
           if subtitle else "")
        + f'</div>'
        f'<img src="{logo}" style="height:0.42in;width:auto;" />'
        f'</div>'
    )


def rule(*, weight: str = "0.5pt", color: str = None, width: str = "100%",
         margin: str = "0.16in 0") -> str:
    """Hairline divider. Costs essentially nothing to print."""
    return (f'<div style="width:{width};height:{weight};'
            f'background:{color or COLORS["sage"]};margin:{margin};"></div>')


def tint_panel(content_html: str, *, pct: int = 10, token: str = "forest",
               padding: str = "0.20in 0.24in", accent: bool = True) -> str:
    """
    A panel that reads as a block of color at a fraction of the toner: an 8–12%
    tint with a solid accent rule on the leading edge. This replaces the solid
    forest and creamDark panels the old layouts used.
    """
    border = (f'border-left:2.5pt solid {COLORS["gold"]};' if accent else "")
    return (f'<div style="background:{brand.tint(token, pct)};{border}'
            f'padding:{padding};">{content_html}</div>')


def eyebrow(text: str, color: str = None) -> str:
    """Small all-caps label above a heading."""
    return (f'<div style="font-family:{FONTS["headline"]};font-size:8pt;font-weight:400;'
            f'letter-spacing:0.30em;text-transform:uppercase;'
            f'color:{color or COLORS["sageDark"]};">{safe(text)}</div>')


def heading(text: str, *, size: str = "22pt", color: str = None,
            margin: str = "0.06in 0 0.10in") -> str:
    return (f'<div style="font-family:{FONTS["headline"]};font-size:{size};font-weight:300;'
            f'letter-spacing:0.14em;text-transform:uppercase;'
            f'color:{color or COLORS["forest"]};margin:{margin};">{safe(text)}</div>')


def body_text(text: str, *, size: str = "11pt", color: str = None,
              line_height: str = "1.55") -> str:
    return (f'<div style="font-family:{FONTS["body"]};font-size:{size};'
            f'line-height:{line_height};color:{color or COLORS["forestDark"]};">'
            f'{safe(text)}</div>')


def footer(agent: dict = None, *, note: str = "") -> str:
    """
    Thin contact footer pinned to the bottom of the safe area — green type and a
    hairline, no fill.
    """
    agent = agent or {}
    # Name, phone, email only. The licence number is long enough to push the line
    # past the available width and get truncated mid-number, which looks worse
    # than omitting it — pieces that must show it place it in the body.
    bits = [b for b in (agent.get("name"), agent.get("phone"),
                        agent.get("email")) if b]
    logo = brand.LOGOS.get("horizontalGreenTransp", "")

    # The horizontal logo already carries the wordmark, so setting the company
    # name beside it prints "PARK REGENCY PARK REGENCY". Only agent details earn
    # a text line here; with none, the logo stands alone.
    left = "  ·  ".join(safe(b) for b in bits) if bits else ("" if logo else COMPANY["name"])
    right = safe(note) if note else COMPANY["website"]

    return (
        f'<div style="position:absolute;left:0;right:0;bottom:0.34in;'
        f'padding:0 0.5in;display:flex;align-items:center;'
        f'justify-content:space-between;gap:0.2in;">'
        f'<div style="display:flex;align-items:center;gap:0.14in;min-width:0;">'
        + (f'<img src="{logo}" style="height:0.20in;width:auto;flex-shrink:0;" />' if logo else "")
        + (f'<span style="font-family:{FONTS["headline"]};font-size:7.5pt;font-weight:300;'
           f'letter-spacing:0.13em;text-transform:uppercase;color:{COLORS["sageDark"]};'
           f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{left}</span>'
           if left else "")
        + f'</div>'
        f'<span style="font-family:{FONTS["headline"]};font-size:7.5pt;font-weight:300;'
        f'letter-spacing:0.13em;text-transform:uppercase;color:{COLORS["sage"]};'
        f'flex-shrink:0;">{right}</span>'
        f'</div>'
    )


def photo_box(uri: str, *, height: str = "3.1in", caption: str = "",
              width: str = "100%") -> str:
    """
    A placed photo — sized, never bled. An empty `uri` renders a hairline
    placeholder frame that costs nothing to print.
    """
    if uri:
        inner = (f'<img src="{uri}" style="width:100%;height:100%;'
                 f'object-fit:cover;display:block;" />')
        frame = ""
    else:
        inner = (f'<div style="width:100%;height:100%;display:flex;align-items:center;'
                 f'justify-content:center;font-family:{FONTS["headline"]};font-size:8pt;'
                 f'letter-spacing:0.24em;text-transform:uppercase;'
                 f'color:{COLORS["sageLight"]};">Photo</div>')
        frame = f'border:0.5pt solid {COLORS["sageLight"]};'

    cap = (f'<div style="font-family:{FONTS["body"]};font-size:9pt;font-style:italic;'
           f'color:{COLORS["sageDark"]};margin-top:0.06in;">{safe(caption)}</div>'
           if caption else "")

    return (f'<div><div style="width:{width};height:{height};overflow:hidden;{frame}">'
            f'{inner}</div>{cap}</div>')


def write_lines(count: int, *, label: str = "", gap: str = "0.34in") -> str:
    """Ruled write-on lines for sign-in sheets and forms. Near-zero ink."""
    lab = (f'<div style="font-family:{FONTS["headline"]};font-size:8pt;'
           f'letter-spacing:0.22em;text-transform:uppercase;color:{COLORS["sageDark"]};'
           f'margin-bottom:0.10in;">{safe(label)}</div>' if label else "")
    lines = "".join(
        f'<div style="height:{gap};border-bottom:0.5pt solid {COLORS["sageLight"]};"></div>'
        for _ in range(count)
    )
    return f'<div>{lab}{lines}</div>'


# ---------------------------------------------------------------------------
# Fold geometry
# ---------------------------------------------------------------------------

def trifold_panels(spec: PageSpec, style: str = "roll"):
    """
    Panel widths for a tri-fold, left to right as printed.

    A roll-fold tucks one panel inside the other two, so it must be slightly
    narrower or it buckles at the fold. On Letter landscape that gives
    3.66 / 3.66 / 3.68 outside, with the tucked panel first on the inside face.
    """
    total = spec.trim_w
    if style == "roll":
        tuck = total / 3 - 0.02
        rest = (total - tuck) / 2
        return [round(tuck, 3), round(rest, 3), round(rest, 3)]
    third = round(total / 3, 3)
    return [third, third, round(total - third * 2, 3)]


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def render_document(html: str, out_html, *, pdf: bool = True, quiet: bool = False):
    """
    Write a print document and, unless told otherwise, its PDF alongside.

    The PDF is the deliverable for print — it carries the page size, so it prints
    at the right dimensions without anyone touching the print dialog's scaling.
    """
    from pathlib import Path

    out_html = Path(out_html)
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")
    if not quiet:
        print(f"  + {out_html.name}")

    if not pdf:
        return out_html, None

    try:
        import browser
        out_pdf = browser.print_to_pdf(out_html, out_html.with_suffix(".pdf"))
        if not quiet:
            print(f"  + {out_pdf.name}")
        return out_html, out_pdf
    except Exception as exc:
        if not quiet:
            print(f"  ! PDF skipped ({exc.__class__.__name__}: {exc})")
            print(f"    The HTML is still valid — open it and print to PDF manually.")
        return out_html, None


def add_print_args(parser):
    """Standard CLI flags shared by every print generator."""
    parser.add_argument("--profile", choices=sorted(PROFILES), default="office",
                        help="office = in-house printer (default); press = bleed + crop marks")
    parser.add_argument("--paper", choices=sorted(PAPER_SIZES), default="letter",
                        help="paper size (default: letter)")
    parser.add_argument("--photos", choices=("embed", "none"), default="embed",
                        help="embed photos, or leave placeholder frames to save ink")
    parser.add_argument("--no-pdf", action="store_true", help="write HTML only")
    parser.add_argument("-o", "--output", default=None, help="output directory")
    return parser


def default_output_dir(*parts):
    """Output lands inside the repo, not ~/Downloads, so it can be found again."""
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    return root.joinpath("output", *parts)


def describe_profiles() -> str:
    lines = ["Print profiles:"]
    for name, p in PROFILES.items():
        lines.append(
            f"  {name:6s} bleed={p.bleed}in margin={p.margin}in "
            f"crop_marks={p.crop_marks} full_bleed={'yes' if p.allow_full_bleed else 'no'}")
    lines.append("")
    lines.append("Paper sizes: " + ", ".join(sorted(PAPER_SIZES)))
    lines.append(f"Ink budget: {INK_BUDGET:.0%} of sheet area (weighted by darkness)")
    return "\n".join(lines)


if __name__ == "__main__":
    print(describe_profiles())
    print()
    for prof in ("office", "press"):
        print(PageSpec("letter", prof).describe())
    print()
    s = PageSpec("letter-landscape", "office")
    print("tri-fold roll panels (in):", trifold_panels(s, "roll"))
