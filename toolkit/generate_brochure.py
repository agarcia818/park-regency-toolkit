#!/usr/bin/env python3
"""
Park Regency — Tri-fold brochure

Two landscape sheets (outside and inside) that duplex into a roll-fold brochure.

    python3 toolkit/generate_brochure.py agent.json
    python3 toolkit/generate_brochure.py agent.json --proof     # panel labels + fold marks

Fold and imposition
-------------------
Roll fold: the left panel tucks inside the other two, so it is cut ~0.03in
narrower or it buckles at the fold. `printspec.trifold_panels()` returns the
widths.

The inside face is laid out mirrored — the tuck panel sits on the right — which
is what pairs with **duplex flip on short edge**, the usual setting for landscape
two-sided printing. If your printer defaults to long-edge flip, the inside will
come out upside down; switch the driver, or pass `--flip long` to have the file
match the driver instead.

Imposition is the one thing here that cannot be verified without paper. Run
`--proof` once, print a single copy, fold it, and confirm the panels land in
order 1-2-3 before committing to a run.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import brand
import printspec as ps
from brand import COLORS, FONTS, safe


def _panel(content: str, width: float, height: float, *, label: str = "",
           proof: bool = False, pad: str = "0.32in 0.28in") -> str:
    """
    One brochure panel: a flex column of fixed height, so content can push a
    block to the bottom with `margin-top:auto`.

    The height is stated explicitly rather than inherited. Relying on
    `align-items:stretch` plus a `height:100%` child does not give a definite
    content box here, and bottom-aligned blocks end up overflowing the panel and
    being clipped — losing the last line or two of every panel, quietly.
    """
    proof_css = f"outline:0.5pt dashed {COLORS['sageLight']};outline-offset:-2pt;" if proof else ""
    tag = ""
    if proof and label:
        tag = (f'<div style="position:absolute;top:0.06in;left:0.08in;'
               f'font-family:{FONTS["headline"]};font-size:7pt;letter-spacing:0.18em;'
               f'text-transform:uppercase;color:{COLORS["sageLight"]};">{safe(label)}</div>')
    return (f'<div style="width:{width}in;height:{height}in;flex-shrink:0;'
            f'position:relative;padding:{pad};{proof_css}overflow:hidden;'
            f'display:flex;flex-direction:column;justify-content:space-between;">'
            f'{tag}{content}</div>')


def _fold_marks(spec: ps.PageSpec, widths) -> str:
    """Hairline tick marks at the fold lines, in the trim margin only."""
    marks = ""
    x = 0.0
    for w in widths[:-1]:
        x += w
        for pos in ("top:0;", "bottom:0;"):
            marks += (f'<div style="position:absolute;left:{x}in;{pos}'
                      f'width:0.5pt;height:0.14in;background:{COLORS["sageLight"]};'
                      f'z-index:150;"></div>')
    return marks


# ---------------------------------------------------------------------------
# Panel content
# ---------------------------------------------------------------------------

def cover_panel(agent: dict, w: float, h: float, proof: bool) -> str:
    logo = brand.LOGOS.get("stackedGreenTransp", "")
    return _panel(
        f'<div style="flex:1;display:flex;flex-direction:column;'
        f'align-items:center;justify-content:center;text-align:center;gap:0.22in;">'
        + (f'<img src="{logo}" style="width:1.5in;height:auto;" />' if logo else "")
        + f'<div style="width:0.9in;height:0.75pt;background:{COLORS["gold"]};"></div>'
          f'<div>'
          f'<div style="font-family:{FONTS["headline"]};font-size:17pt;font-weight:300;'
          f'letter-spacing:0.16em;text-transform:uppercase;color:{COLORS["forest"]};'
          f'line-height:1.3;">{safe(agent.get("name", "Agent Name"))}</div>'
          f'<div style="font-family:{FONTS["body"]};font-size:11pt;font-style:italic;'
          f'color:{COLORS["sageDark"]};margin-top:0.06in;">'
          f'{safe(agent.get("title", ""))}</div>'
          f'</div>'
          f'<div style="font-family:{FONTS["headline"]};font-size:7.5pt;font-weight:300;'
          f'letter-spacing:0.30em;text-transform:uppercase;color:{COLORS["sage"]};'
          f'margin-top:0.10in;">{safe(agent.get("areas", ""))}</div>'
          f'</div>',
        w, h, label="Front cover", proof=proof)


def back_panel(agent: dict, w: float, h: float, proof: bool) -> str:
    logo = brand.LOGOS.get("horizontalGreenTransp", "")
    rows = [(agent.get("phone"), "Phone"), (agent.get("email"), "Email"),
            (agent.get("instagram"), "Instagram"), (agent.get("license"), "License")]
    rows = [(v, k) for v, k in rows if v]
    contact = "".join(
        f'<div style="margin-bottom:0.13in;">'
        f'<div style="font-family:{FONTS["headline"]};font-size:6.5pt;letter-spacing:0.24em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};">{safe(k)}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:10.5pt;'
        f'color:{COLORS["forestDark"]};margin-top:0.02in;">{safe(v)}</div></div>'
        for v, k in rows)

    return _panel(
        f'<div>{ps.eyebrow("Get in touch")}'
        f'<div style="margin-top:0.16in;">{contact}</div></div>'
        f'<div style="padding-top:0.3in;text-align:center;">'
        + (f'<img src="{logo}" style="width:1.5in;height:auto;margin-bottom:0.10in;" />'
           if logo else "")
        + f'<div style="font-family:{FONTS["headline"]};font-size:7pt;font-weight:300;'
          f'letter-spacing:0.26em;text-transform:uppercase;color:{COLORS["sage"]};">'
          f'{brand.COMPANY["website"]}</div>'
          f'</div>',
        w, h, label="Back panel", proof=proof)


def tuck_panel(agent: dict, w: float, h: float, proof: bool) -> str:
    """Narrow panel that folds in first — specialties, then a closing thought."""
    points = [p.strip() for p in (agent.get("specialties") or "").split(",") if p.strip()]
    items = "".join(
        f'<div style="font-family:{FONTS["body"]};font-size:10pt;line-height:1.5;'
        f'color:{COLORS["forestDark"]};margin-bottom:0.10in;">'
        f'<span style="color:{COLORS["gold"]};">·</span>&nbsp; {safe(p)}</div>'
        for p in points)
    return _panel(
        f'<div>{ps.eyebrow("Specialties")}'
        f'<div style="margin-top:0.14in;">{items}</div>'
        f'<div style="margin-top:0.22in;">{ps.rule(width="1.1in")}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:10pt;font-style:italic;'
        f'line-height:1.6;color:{COLORS["sageDark"]};margin-top:0.16in;">'
        f'Serving {safe(agent.get("areas", "your market"))}.</div></div>'
        f'<div style="padding-top:0.3in;">'
        f'<div style="font-family:{FONTS["body"]};font-size:11.5pt;font-style:italic;'
        f'line-height:1.6;color:{COLORS["forest"]};">'
        f'&ldquo;The right advice, at the moment it actually matters.&rdquo;</div>'
        f'<div style="margin-top:0.14in;">{ps.rule(width="0.7in", color=COLORS["gold"], weight="1pt")}</div>'
        f'<div style="font-family:{FONTS["headline"]};font-size:7pt;letter-spacing:0.24em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};margin-top:0.10in;">'
        f'{safe(agent.get("name", ""))}</div>'
        f'</div>',
        w, h, label="Tuck panel", proof=proof)


def inside_panels(agent: dict, widths, h: float, proof: bool) -> list:
    bio = agent.get("bio", "")
    areas = [a.strip() for a in (agent.get("areas") or "").split(",") if a.strip()]

    photo = brand.headshot_circle(agent, 86, brand.tint("cream", 45),
                                  COLORS["sage"], COLORS["forest"])
    p1 = _panel(
        f'<div>{ps.eyebrow("About")}'
        f'{ps.heading(brand.agent_first(agent), size="16pt", margin="0.08in 0 0.14in")}'
        f'<div style="margin-bottom:0.18in;">{photo}</div>'
        f'{ps.body_text(bio, size="10pt")}</div>'
        f'<div style="padding-top:0.3in;">{ps.rule(width="1.2in")}'
        f'<div style="font-family:{FONTS["headline"]};font-size:7pt;letter-spacing:0.24em;'
        f'text-transform:uppercase;color:{COLORS["sage"]};margin-top:0.12in;">'
        f'{safe(agent.get("license", ""))}</div></div>',
        widths[0], h, label="Inside 1", proof=proof)

    area_items = "".join(
        f'<div style="font-family:{FONTS["body"]};font-size:10pt;line-height:1.5;'
        f'color:{COLORS["forestDark"]};margin-bottom:0.08in;">'
        f'<span style="color:{COLORS["gold"]};">·</span>&nbsp; {safe(a)}</div>'
        for a in areas)
    stats = [("50+", "Years in business"), ("2M+", "Marketed annually"),
             ("100s", "Families served")]
    stat_html = "".join(
        f'<div style="display:flex;align-items:baseline;gap:0.14in;'
        f'padding:0.10in 0;border-top:0.5pt solid {COLORS["sageLight"]};">'
        f'<div style="font-family:{FONTS["headline"]};font-size:15pt;font-weight:300;'
        f'color:{COLORS["forest"]};width:0.75in;flex-shrink:0;">{n}</div>'
        f'<div style="font-family:{FONTS["headline"]};font-size:7.5pt;letter-spacing:0.20em;'
        f'text-transform:uppercase;color:{COLORS["sageDark"]};">{safe(t)}</div></div>'
        for n, t in stats)

    p2 = _panel(
        f'<div>{ps.eyebrow("Where I work")}'
        f'<div style="margin-top:0.14in;">{area_items}</div>'
        f'<div style="margin-top:0.22in;">'
        + ps.tint_panel(
            f'<div style="font-family:{FONTS["body"]};font-size:10pt;font-style:italic;'
            f'line-height:1.55;color:{COLORS["forestDark"]};">'
            f'Backed by Park Regency\'s in-house marketing and print departments — '
            f'every listing gets professional photography, print collateral and '
            f'campaign support from day one.</div>',
            pct=9, padding="0.16in 0.18in")
        + '</div></div>'
        f'<div style="padding-top:0.3in;">'
        f'{ps.eyebrow("The brokerage behind the name")}'
        f'<div style="margin-top:0.10in;">{stat_html}</div></div>',
        widths[1], h, label="Inside 2", proof=proof)

    steps = [("01", "Consult", "We talk through your goals, timing and the numbers."),
             ("02", "Prepare", "Staging, photography and pricing strategy."),
             ("03", "Launch", "Full marketing rollout across print and digital."),
             ("04", "Close", "Negotiation and escrow, handled end to end.")]
    step_html = "".join(
        f'<div style="display:flex;gap:0.12in;margin-bottom:0.14in;">'
        f'<div style="font-family:{FONTS["headline"]};font-size:9pt;font-weight:400;'
        f'letter-spacing:0.10em;color:{COLORS["gold"]};flex-shrink:0;">{n}</div>'
        f'<div><div style="font-family:{FONTS["headline"]};font-size:9pt;font-weight:400;'
        f'letter-spacing:0.18em;text-transform:uppercase;color:{COLORS["forest"]};">'
        f'{safe(t)}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:9.5pt;line-height:1.45;'
        f'color:{COLORS["forestDark"]};margin-top:0.02in;">{safe(d)}</div></div></div>'
        for n, t, d in steps)
    p3 = _panel(
        f'<div>{ps.eyebrow("How we work")}'
        f'<div style="margin-top:0.14in;">{step_html}</div></div>'
        f'<div style="border-top:1.5pt solid {COLORS["forest"]};'
        f'padding-top:0.16in;">'
        f'<div style="font-family:{FONTS["headline"]};font-size:11pt;font-weight:300;'
        f'letter-spacing:0.16em;text-transform:uppercase;color:{COLORS["forest"]};">'
        f'Start the conversation</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:10pt;line-height:1.5;'
        f'color:{COLORS["forestDark"]};margin-top:0.08in;">'
        f'No obligation — just a clear read on what your home is worth today.</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:11pt;'
        f'color:{COLORS["forest"]};margin-top:0.12in;">'
        f'{safe(agent.get("phone", ""))}</div>'
        f'</div>',
        widths[2], h, label="Inside 3", proof=proof)

    return [p1, p2, p3]


# ---------------------------------------------------------------------------

def build(agent: dict, spec: ps.PageSpec, *, proof: bool = False,
          flip: str = "short") -> str:
    widths = ps.trifold_panels(spec, "roll")
    tuck_w, mid_w, out_w = widths

    # Outside face, left to right: tuck | back | front cover.
    page_h = spec.sheet_h
    outside = [tuck_panel(agent, tuck_w, page_h, proof),
               back_panel(agent, mid_w, page_h, proof),
               cover_panel(agent, out_w, page_h, proof)]

    # Inside face reads 1-2-3 once opened. With a short-edge flip the sheet
    # mirrors left-right, so the file order is reversed to compensate.
    inside_widths = [out_w, mid_w, tuck_w]
    inside = inside_panels(agent, inside_widths, page_h, proof)
    if flip == "short":
        inside = list(reversed(inside))
        inside_widths = list(reversed(inside_widths))

    def face(panels, widths_):
        marks = _fold_marks(spec, widths_) if proof else ""
        # The page box is the flex row itself. Nesting a `height:100%` wrapper
        # inside it does not reliably inherit the page height, and the panels
        # end up short — so the panels are direct children and simply stretch.
        return ps.page(marks + "".join(panels), spec=spec,
                       extra_style="padding:0;display:flex;align-items:stretch;")

    return ps.print_shell(
        f'{agent.get("name", "Agent")} — Brochure', spec,
        face(outside, widths) + face(inside, inside_widths))


def main() -> int:
    ap = argparse.ArgumentParser(description="Park Regency tri-fold brochure")
    ap.add_argument("agent", help="agent JSON file")
    ap.add_argument("--proof", action="store_true",
                    help="outline panels, number them and add fold marks for a test print")
    ap.add_argument("--flip", choices=("short", "long"), default="short",
                    help="duplex flip edge your printer uses (default: short)")
    ps.add_print_args(ap)
    args = ap.parse_args()
    # Tri-folds are landscape regardless of the shared --paper default.
    if args.paper == "letter":
        args.paper = "letter-landscape"

    agent = json.loads(Path(args.agent).read_text(encoding="utf-8"))
    brand.load_logos(quiet=True)

    spec = ps.PageSpec(args.paper, args.profile)
    widths = ps.trifold_panels(spec, "roll")
    html = build(agent, spec, proof=args.proof, flip=args.flip)

    slug = brand.slugify(agent.get("name", "agent"))
    out_dir = Path(args.output) if args.output else ps.default_output_dir("brochures", slug)

    print(f"\nTri-fold brochure — {spec.describe()}")
    print(f"  panels: {' | '.join(f'{w}in' for w in widths)}  (tuck panel first)")
    print(f"  duplex: flip on {args.flip} edge")
    ps.render_document(html, out_dir / f"{slug}-brochure.html", pdf=not args.no_pdf)
    if not args.proof:
        print("\n  Before a long run: --proof, print one, fold it, check panel order.")
    print(f"\n  {out_dir}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
