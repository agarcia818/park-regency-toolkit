#!/usr/bin/env python3
"""
Park Regency — Welcome Guide

Twelve-page agent welcome guide, 8.5×11, built ink-light for the in-house
printers and emitted as a true Letter PDF.

    python3 toolkit/generate_welcome_guide.py
    python3 toolkit/generate_welcome_guide.py --style rich      # richer, for screen/email
    python3 toolkit/generate_welcome_guide.py --profile press   # bleed + crop marks

This replaces the previous v3/v4 pair — two 1,600-line near-copies that had begun
to drift apart. Copy now lives in `welcome_guide_content.py`; this file is layout
only, so editing the guide's words never means editing HTML.

On ink
------
The previous guide measured ~47% average coverage: a 100% solid forest cover,
interior bands of 27–55% solid green, and cream filling whatever was left — which
on white stock is a second flood fill on top of the first. This rebuild targets
the 15% budget in `printspec.INK_BUDGET`: paper stays white, green is reserved
for headline type, rules, the logo and one masthead band, and panels are tints
rather than solid fills.

`--style rich` restores heavier color for on-screen reading and email, where ink
costs nothing. It is not the print default for that reason.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import brand
import printspec as ps
from brand import COLORS, FONTS, safe
from welcome_guide_content import GUIDE, TITLE


class Style:
    """How much color a page may spend. Layout is identical either way."""

    def __init__(self, name):
        self.name = name
        self.rich = (name == "rich")
        # One reversed-out masthead band is the ceiling for print.
        self.masthead_reversed = self.rich
        self.panel_tint = 16 if self.rich else 9
        self.cover_solid = self.rich


# ---------------------------------------------------------------------------
# Shared page furniture
# ---------------------------------------------------------------------------

def page_header(page: dict, style: Style, number: int) -> str:
    return ps.masthead(page.get("nav", ""), "", height=0.82,
                       reversed_out=style.masthead_reversed)


def page_footer(number: int) -> str:
    return ps.footer(note=f"{number:02d}")


def stat_block(stat, align: str = "left") -> str:
    if not stat:
        return ""
    value, label = stat
    return (f'<div style="text-align:{align};">'
            f'<div style="font-family:{FONTS["headline"]};font-size:34pt;font-weight:200;'
            f'letter-spacing:0.02em;color:{COLORS["forest"]};line-height:1;">{safe(value)}</div>'
            f'<div style="font-family:{FONTS["headline"]};font-size:7.5pt;font-weight:400;'
            f'letter-spacing:0.26em;text-transform:uppercase;color:{COLORS["sageDark"]};'
            f'margin-top:0.06in;">{safe(label)}</div></div>')


def bullet_list(items, label: str = "") -> str:
    head = ps.eyebrow(label) if label else ""
    rows = "".join(
        f'<div style="display:flex;align-items:center;gap:0.12in;padding:0.075in 0;'
        f'border-bottom:0.5pt solid {COLORS["sageLight"]};">'
        f'<div style="width:4pt;height:4pt;background:{COLORS["gold"]};'
        f'transform:rotate(45deg);flex-shrink:0;"></div>'
        f'<div style="font-family:{FONTS["headline"]};font-size:9.5pt;font-weight:300;'
        f'letter-spacing:0.18em;text-transform:uppercase;color:{COLORS["forest"]};">'
        f'{safe(i)}</div></div>'
        for i in items)
    return f'{head}<div style="margin-top:0.10in;">{rows}</div>'


def pull_quote(text: str, by: str = "") -> str:
    attrib = (f'<div style="font-family:{FONTS["headline"]};font-size:8pt;font-weight:400;'
              f'letter-spacing:0.26em;text-transform:uppercase;color:{COLORS["gold"]};'
              f'margin-top:0.10in;">— {safe(by)}</div>' if by else "")
    return (f'<div style="border-left:2.5pt solid {COLORS["gold"]};padding-left:0.20in;">'
            f'<div style="font-family:{FONTS["body"]};font-size:14pt;font-style:italic;'
            f'line-height:1.55;color:{COLORS["forest"]};">&ldquo;{safe(text)}&rdquo;</div>'
            f'{attrib}</div>')


# ---------------------------------------------------------------------------
# Page layouts
# ---------------------------------------------------------------------------

def render_cover(page: dict, style: Style, spec: ps.PageSpec, number: int) -> str:
    if style.cover_solid:
        logo = brand.LOGOS.get("stackedWhite") or brand.LOGOS.get("monogramDark", "")
        title_c, sub_c, rule_c = COLORS["cream"], COLORS["sageLight"], COLORS["gold"]
        bg = f'<div style="position:absolute;inset:0;background:{COLORS["forest"]};"></div>'
    else:
        logo = brand.LOGOS.get("stackedGreenTransp", "")
        title_c, sub_c, rule_c = COLORS["forest"], COLORS["sageDark"], COLORS["gold"]
        # A single hairline frame instead of a solid field — the whole point of
        # the rebuild. This page used to be 100% coverage on its own.
        bg = (f'<div style="position:absolute;inset:0.42in;'
              f'border:0.75pt solid {COLORS["sageLight"]};"></div>')

    content = (
        f'{bg}'
        f'<div style="position:relative;height:100%;display:flex;flex-direction:column;'
        f'align-items:center;justify-content:center;text-align:center;gap:0.34in;">'
        + (f'<img src="{logo}" style="width:2.35in;height:auto;" />' if logo else "")
        + f'<div style="width:1.3in;height:1pt;background:{rule_c};"></div>'
          f'<div>'
          f'<div style="font-family:{FONTS["headline"]};font-size:40pt;font-weight:200;'
          f'letter-spacing:0.26em;text-transform:uppercase;color:{title_c};'
          f'line-height:1.2;">{safe(page["title"])}</div>'
          f'<div style="font-family:{FONTS["body"]};font-size:15pt;font-style:italic;'
          f'color:{sub_c};margin-top:0.16in;">{safe(page["subtitle"])}</div>'
          f'</div>'
          f'</div>'
          f'<div style="position:absolute;left:0;right:0;bottom:0.62in;text-align:center;'
          f'font-family:{FONTS["headline"]};font-size:8pt;font-weight:300;'
          f'letter-spacing:0.30em;text-transform:uppercase;color:{sub_c};">'
          f'{safe(page["footer"])}</div>'
    )
    return ps.page(content, spec=spec)


def render_back(page: dict, style: Style, spec: ps.PageSpec, number: int) -> str:
    logo = brand.LOGOS.get("stackedGreenTransp", "")
    content = (
        f'<div style="height:100%;display:flex;flex-direction:column;'
        f'align-items:center;justify-content:center;text-align:center;gap:0.30in;">'
        + (f'<img src="{logo}" style="width:2.0in;height:auto;" />' if logo else "")
        + f'<div style="width:1.1in;height:1pt;background:{COLORS["gold"]};"></div>'
          f'<div style="font-family:{FONTS["headline"]};font-size:15pt;font-weight:300;'
          f'letter-spacing:0.24em;text-transform:uppercase;color:{COLORS["forest"]};">'
          f'{safe(page["title"])}</div>'
          f'<div style="font-family:{FONTS["headline"]};font-size:8pt;font-weight:300;'
          f'letter-spacing:0.30em;text-transform:uppercase;color:{COLORS["sage"]};'
          f'margin-top:0.10in;">{safe(page["footer"])}</div>'
          f'</div>'
    )
    return ps.page(content, spec=spec)


def render_feature(page: dict, style: Style, spec: ps.PageSpec, number: int) -> str:
    """Two-column editorial page: prose left, supporting material right."""
    right = ""
    if page.get("list"):
        right += bullet_list(page["list"], page.get("list_label", ""))
    if page.get("stat"):
        right += f'<div style="margin-top:0.30in;">{stat_block(page["stat"])}</div>'

    callout = ""
    if page.get("callout"):
        callout = ps.tint_panel(
            (ps.eyebrow(page.get("callout_label", ""), COLORS["forest"])
             if page.get("callout_label") else "")
            + f'<div style="font-family:{FONTS["body"]};font-size:12pt;font-style:italic;'
              f'line-height:1.55;color:{COLORS["forest"]};margin-top:0.06in;">'
              f'{safe(page["callout"])}</div>',
            pct=style.panel_tint, padding="0.20in 0.24in")

    quote = pull_quote(page["quote"], page.get("quote_by", "")) if page.get("quote") else ""

    content = (
        f'{page_header(page, style, number)}'
        f'{ps.eyebrow(page.get("eyebrow", ""))}'
        f'{ps.heading(page["title"], size="26pt", margin="0.08in 0 0.22in")}'
        f'<div style="display:flex;gap:0.36in;align-items:flex-start;">'
        f'<div style="flex:1.45;min-width:0;">'
        f'{ps.body_text(page.get("body", ""), size="11pt")}'
        + (f'<div style="margin-top:0.16in;">{ps.body_text(page["body2"], size="11pt")}</div>'
           if page.get("body2") else "")
        + (f'<div style="margin-top:0.28in;">{quote}</div>' if quote else "")
        + (f'<div style="margin-top:0.28in;">{callout}</div>' if callout else "")
        + f'</div>'
          f'<div style="flex:1;min-width:0;">{right}</div>'
          f'</div>'
          f'{page_footer(number)}'
    )
    return ps.page(content, spec=spec)


def render_stats(page: dict, style: Style, spec: ps.PageSpec, number: int) -> str:
    grid = "".join(
        f'<div style="width:50%;padding:0.18in 0.20in 0.18in 0;">'
        f'<div style="font-family:{FONTS["headline"]};font-size:24pt;font-weight:200;'
        f'color:{COLORS["forest"]};line-height:1;">{safe(v)}</div>'
        f'<div style="font-family:{FONTS["headline"]};font-size:7.5pt;font-weight:400;'
        f'letter-spacing:0.24em;text-transform:uppercase;color:{COLORS["sageDark"]};'
        f'margin-top:0.06in;">{safe(l)}</div></div>'
        for v, l in page.get("stats", []))

    services = "".join(
        f'<div style="padding:0.14in 0;border-top:0.5pt solid {COLORS["sageLight"]};">'
        f'<div style="font-family:{FONTS["headline"]};font-size:10pt;font-weight:400;'
        f'letter-spacing:0.20em;text-transform:uppercase;color:{COLORS["forest"]};">'
        f'{safe(t)}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:10.5pt;line-height:1.5;'
        f'color:{COLORS["forestDark"]};margin-top:0.03in;">{safe(d)}</div></div>'
        for t, d in page.get("items", []))

    content = (
        f'{page_header(page, style, number)}'
        f'{ps.eyebrow(page.get("eyebrow", ""))}'
        f'{ps.heading(page["title"], size="26pt", margin="0.08in 0 0.20in")}'
        f'{ps.body_text(page.get("body", ""), size="11pt")}'
        f'<div style="display:flex;flex-wrap:wrap;margin-top:0.24in;'
        f'border-top:1.5pt solid {COLORS["forest"]};">{grid}</div>'
        f'<div style="margin-top:0.30in;">{ps.eyebrow(page.get("list_label", ""))}'
        f'<div style="margin-top:0.10in;">{services}</div></div>'
        + (f'<div style="margin-top:0.34in;">{stat_block(page["stat"])}</div>'
           if page.get("stat") else "")
        + f'{page_footer(number)}'
    )
    return ps.page(content, spec=spec)


def render_cards(page: dict, style: Style, spec: ps.PageSpec, number: int) -> str:
    cols = page.get("columns", 2)
    width = 100 / cols
    cards = "".join(
        f'<div style="width:{width}%;padding:0 0.16in 0.28in 0;">'
        + ps.tint_panel(
            f'<div style="font-family:{FONTS["headline"]};font-size:10.5pt;font-weight:400;'
            f'letter-spacing:0.20em;text-transform:uppercase;color:{COLORS["forest"]};">'
            f'{safe(t)}</div>'
            f'<div style="font-family:{FONTS["body"]};font-size:10pt;line-height:1.55;'
            f'color:{COLORS["forestDark"]};margin-top:0.07in;">{safe(d)}</div>',
            pct=style.panel_tint, padding="0.18in 0.20in")
        + '</div>'
        for t, d in page.get("items", []))

    content = (
        f'{page_header(page, style, number)}'
        f'{ps.eyebrow(page.get("eyebrow", ""))}'
        f'{ps.heading(page["title"], size="26pt", margin="0.08in 0 0.26in")}'
        f'<div style="display:flex;flex-wrap:wrap;">{cards}</div>'
        f'{page_footer(number)}'
    )
    return ps.page(content, spec=spec)


def render_people(page: dict, style: Style, spec: ps.PageSpec, number: int) -> str:
    cards = "".join(
        f'<div style="width:50%;padding:0 0.20in 0.26in 0;">'
        f'<div style="display:flex;gap:0.16in;align-items:flex-start;">'
        + brand.headshot_circle({"name": name}, 54, brand.tint("cream", 45),
                                COLORS["sage"], COLORS["forest"])
        + f'<div style="min-width:0;">'
          f'<div style="font-family:{FONTS["headline"]};font-size:10.5pt;font-weight:400;'
          f'letter-spacing:0.18em;text-transform:uppercase;color:{COLORS["forest"]};">'
          f'{safe(name)}</div>'
          f'<div style="font-family:{FONTS["body"]};font-size:9.5pt;line-height:1.5;'
          f'color:{COLORS["forestDark"]};margin-top:0.05in;">{safe(bio)}</div>'
          f'</div></div></div>'
        for name, bio in page.get("people", []))

    content = (
        f'{page_header(page, style, number)}'
        f'{ps.eyebrow(page.get("eyebrow", ""))}'
        f'{ps.heading(page["title"], size="26pt", margin="0.08in 0 0.26in")}'
        f'<div style="display:flex;flex-wrap:wrap;">{cards}</div>'
        f'{page_footer(number)}'
    )
    return ps.page(content, spec=spec)


def render_quotes(page: dict, style: Style, spec: ps.PageSpec, number: int) -> str:
    cards = "".join(
        f'<div style="padding:0.18in 0;border-top:0.5pt solid {COLORS["sageLight"]};'
        f'break-inside:avoid;">'
        f'<div style="font-family:{FONTS["body"]};font-size:11pt;font-style:italic;'
        f'line-height:1.55;color:{COLORS["forest"]};">&ldquo;{safe(text)}&rdquo;</div>'
        f'<div style="font-family:{FONTS["headline"]};font-size:8pt;font-weight:400;'
        f'letter-spacing:0.24em;text-transform:uppercase;color:{COLORS["gold"]};'
        f'margin-top:0.08in;">— {safe(name)}</div></div>'
        for name, text in page.get("quotes", []))

    content = (
        f'{page_header(page, style, number)}'
        f'{ps.eyebrow(page.get("eyebrow", ""))}'
        f'{ps.heading(page["title"], size="26pt", margin="0.08in 0 0.16in")}'
        f'<div style="column-count:2;column-gap:0.36in;">{cards}</div>'
        f'{page_footer(number)}'
    )
    return ps.page(content, spec=spec)


RENDERERS = {
    "cover": render_cover, "back": render_back, "feature": render_feature,
    "stats": render_stats, "cards": render_cards, "people": render_people,
    "quotes": render_quotes,
}


def build(spec: ps.PageSpec, style: Style) -> str:
    pages = "".join(
        RENDERERS[p["kind"]](p, style, spec, n + 1)
        for n, p in enumerate(GUIDE))
    return ps.print_shell(f"Park Regency — {TITLE}", spec, pages)


def main() -> int:
    ap = argparse.ArgumentParser(description="Park Regency Welcome Guide")
    ap.add_argument("--style", choices=("print", "rich"), default="print",
                    help="print = ink-light for the in-house printers (default); "
                         "rich = heavier color for screen and email")
    ps.add_print_args(ap)
    args = ap.parse_args()

    brand.load_logos(quiet=True)
    spec = ps.PageSpec(args.paper, args.profile)
    style = Style(args.style)

    out_dir = Path(args.output) if args.output else ps.default_output_dir("welcome-guide")
    name = "park-regency-welcome-guide" + ("-rich" if style.rich else "")

    print(f"\nWelcome Guide — {len(GUIDE)} pages — {spec.describe()}")
    print(f"  style: {style.name}")
    ps.render_document(build(spec, style), out_dir / f"{name}.html",
                       pdf=not args.no_pdf)
    print(f"\n  {out_dir}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
