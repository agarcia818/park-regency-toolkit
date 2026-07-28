#!/usr/bin/env python3
"""
Park Regency — Open House package

Two pieces from one listing file: the handout buyers take away, and the sign-in
sheet they fill in on the way through.

    python3 toolkit/generate_open_house.py sample-listing.json
    python3 toolkit/generate_open_house.py listing.json --copies 3

These are the highest-volume things a brokerage prints, so they are the most
worth keeping light. The sign-in sheet is ruled lines and type — it runs at
about one percent coverage.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import brand
import printspec as ps
from brand import COLORS, FONTS, safe


def handout(listing: dict, spec: ps.PageSpec, *, photos: str = "embed") -> str:
    """Single-sheet takeaway: photo, the numbers, and how to reach the agent."""
    agent = listing.get("agent", {})
    if photos == "embed":
        brand.load_headshot(agent, quiet=True)
    photo_paths = listing.get("photos") or []
    hero = brand.embed_image(photo_paths[0]) if (photos == "embed" and photo_paths) else ""

    oh = listing.get("open_house") or {}
    when = safe(oh.get("date", ""))
    if oh.get("time"):
        when += f' &nbsp;·&nbsp; {safe(oh["time"])}'

    facts = [(listing.get("beds"), "Beds"), (listing.get("baths"), "Baths"),
             (listing.get("sqft"), "Sq Ft"), (listing.get("lot"), "Lot")]
    facts = [(v, k) for v, k in facts if v]
    fact_html = "".join(
        f'<div style="flex:1;text-align:center;'
        + (f'border-left:0.5pt solid {COLORS["sageLight"]};' if i else "")
        + f'"><div style="font-family:{FONTS["headline"]};font-size:16pt;font-weight:300;'
          f'color:{COLORS["forest"]};">{safe(v)}</div>'
          f'<div style="font-family:{FONTS["headline"]};font-size:7pt;letter-spacing:0.24em;'
          f'text-transform:uppercase;color:{COLORS["sageDark"]};margin-top:0.03in;">'
          f'{safe(k)}</div></div>'
        for i, (v, k) in enumerate(facts)
    )

    features = listing.get("features") or []
    feat_html = "".join(
        f'<div style="font-family:{FONTS["body"]};font-size:10pt;line-height:1.55;'
        f'color:{COLORS["forestDark"]};break-inside:avoid;">'
        f'<span style="color:{COLORS["gold"]};">·</span>&nbsp; {safe(f)}</div>'
        for f in features[:8])

    content = f'''
    {ps.masthead("Open House", when, reversed_out=False)}

    {ps.photo_box(hero, height="3.3in")}

    <div style="margin-top:0.22in;display:flex;align-items:flex-end;
                justify-content:space-between;gap:0.24in;">
      <div style="min-width:0;">
        <div style="font-family:{FONTS["headline"]};font-size:22pt;font-weight:300;
                    letter-spacing:0.10em;text-transform:uppercase;
                    color:{COLORS["forest"]};line-height:1.15;">
          {safe(listing.get("address", "Address"))}</div>
        <div style="font-family:{FONTS["body"]};font-size:11pt;font-style:italic;
                    color:{COLORS["sageDark"]};margin-top:0.04in;">
          {safe(listing.get("city", ""))}</div>
      </div>
      <div style="font-family:{FONTS["headline"]};font-size:20pt;font-weight:300;
                  color:{COLORS["forest"]};white-space:nowrap;">
        {safe(listing.get("price", ""))}</div>
    </div>

    <div style="display:flex;padding:0.15in 0;margin:0.18in 0;
                border-top:0.5pt solid {COLORS["sageLight"]};
                border-bottom:0.5pt solid {COLORS["sageLight"]};">{fact_html}</div>

    <div style="display:flex;gap:0.30in;align-items:flex-start;">
      <div style="flex:1.3;min-width:0;">
        {ps.body_text(listing.get("description", ""), size="10.5pt")}
      </div>
      <div style="flex:1;min-width:0;">{ps.eyebrow("Features")}
        <div style="margin-top:0.08in;">{feat_html}</div>
      </div>
    </div>

    <div style="display:flex;align-items:center;gap:0.20in;
                border-top:1.5pt solid {COLORS["forest"]};
                padding-top:0.16in;margin-top:0.24in;">
      {brand.headshot_circle(agent, 58, brand.tint("cream", 45),
                             COLORS["sage"], COLORS["forest"])}
      <div style="flex:1;min-width:0;">
        <div style="font-family:{FONTS["headline"]};font-size:12.5pt;font-weight:300;
                    letter-spacing:0.16em;text-transform:uppercase;color:{COLORS["forest"]};">
          {safe(agent.get("name", ""))}</div>
        <div style="font-family:{FONTS["body"]};font-size:9.5pt;font-style:italic;
                    color:{COLORS["sageDark"]};">{safe(agent.get("title", ""))}</div>
      </div>
      <div style="font-family:{FONTS["body"]};font-size:9.5pt;line-height:1.45;
                  text-align:right;color:{COLORS["forestDark"]};">
        {"<br>".join(safe(v) for v in (agent.get("phone"), agent.get("email"),
                                       agent.get("license")) if v)}
      </div>
    </div>

    {ps.footer(note=listing.get("mls", ""))}
    '''
    return ps.page(content, spec=spec)


def signin_sheet(listing: dict, spec: ps.PageSpec, rows: int = 14,
                 page_no: int = 1) -> str:
    """Ruled sign-in sheet. Type and hairlines only — about 1% coverage."""
    agent = listing.get("agent", {})
    oh = listing.get("open_house") or {}

    # Widths total the 8.0in safe area. "Pre-Approved" needs room for one line —
    # wrapped, it collides with the rule beneath the header row.
    headers = [("Name", 2.10), ("Phone", 1.40), ("Email", 2.30),
               ("Agent?", 0.80), ("Pre-Approved", 1.40)]
    head_html = "".join(
        f'<div style="width:{w}in;flex-shrink:0;font-family:{FONTS["headline"]};'
        f'font-size:7.5pt;font-weight:400;letter-spacing:0.20em;text-transform:uppercase;'
        f'color:{COLORS["forest"]};padding:0 0.06in;">{safe(label)}</div>'
        for label, w in headers)

    cells = "".join(
        f'<div style="width:{w}in;flex-shrink:0;height:100%;'
        + (f'border-left:0.5pt solid {COLORS["sageLight"]};' if i else "")
        + '"></div>'
        for i, (_, w) in enumerate(headers))
    row_html = "".join(
        f'<div style="display:flex;height:0.46in;'
        f'border-bottom:0.5pt solid {COLORS["sageLight"]};">{cells}</div>'
        for _ in range(rows))

    content = f'''
    {ps.masthead("Open House — Sign In", safe(listing.get("address", "")),
                 reversed_out=False)}

    <div style="display:flex;justify-content:space-between;align-items:baseline;
                margin-bottom:0.18in;">
      <div style="font-family:{FONTS["body"]};font-size:11pt;font-style:italic;
                  color:{COLORS["sageDark"]};">
        {safe(oh.get("date", ""))}{f' &nbsp;·&nbsp; {safe(oh["time"])}' if oh.get("time") else ""}
      </div>
      <div style="font-family:{FONTS["headline"]};font-size:8pt;letter-spacing:0.20em;
                  text-transform:uppercase;color:{COLORS["sageDark"]};">
        Page {page_no}
      </div>
    </div>

    <div style="display:flex;padding-bottom:0.07in;
                border-bottom:1.25pt solid {COLORS["forest"]};">{head_html}</div>
    {row_html}

    <div style="margin-top:0.20in;font-family:{FONTS["body"]};font-size:8.5pt;
                font-style:italic;color:{COLORS["sageDark"]};line-height:1.5;">
      By signing in you consent to be contacted about this property and others
      like it. Your information is not sold or shared outside Park Regency.
    </div>

    {ps.footer(agent)}
    '''
    return ps.page(content, spec=spec)


def main() -> int:
    ap = argparse.ArgumentParser(description="Park Regency open house package")
    ap.add_argument("listing", help="listing JSON file")
    ap.add_argument("--copies", type=int, default=2,
                    help="sign-in sheet pages (default: 2)")
    ap.add_argument("--rows", type=int, default=14,
                    help="sign-in rows per page (default: 14)")
    ps.add_print_args(ap)
    args = ap.parse_args()

    listing = json.loads(Path(args.listing).read_text(encoding="utf-8"))
    brand.load_logos(quiet=True)

    spec = ps.PageSpec(args.paper, args.profile)
    slug = brand.slugify(listing.get("address", "listing"))
    out_dir = Path(args.output) if args.output else ps.default_output_dir("open-house", slug)

    print(f"\nOpen house package — {spec.describe()}")

    ps.render_document(
        ps.print_shell(f'Open House — {listing.get("address", "")}', spec,
                       handout(listing, spec, photos=args.photos)),
        out_dir / f"{slug}-handout.html", pdf=not args.no_pdf)

    sheets = "".join(signin_sheet(listing, spec, args.rows, n + 1)
                     for n in range(max(1, args.copies)))
    ps.render_document(
        ps.print_shell(f'Sign In — {listing.get("address", "")}', spec, sheets),
        out_dir / f"{slug}-sign-in.html", pdf=not args.no_pdf)

    print(f"\n  {out_dir}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
