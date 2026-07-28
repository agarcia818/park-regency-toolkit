#!/usr/bin/env python3
"""
Park Regency — Listing Flyer

Single-sheet 8.5×11 property flyer, built ink-light for the in-house printers.

    python3 toolkit/generate_listing_flyer.py sample-listing.json
    python3 toolkit/generate_listing_flyer.py listing.json --profile press
    python3 toolkit/generate_listing_flyer.py listing.json --photos none

The design leaves the paper white and spends ink on the property photo, the
address, and hairline structure. Everything else is type. With `--photos none`
the whole sheet runs at a few percent coverage, which is what you want for a
hundred handouts at an open house.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import brand
import printspec as ps
from brand import COLORS, FONTS, safe


def spec_row(listing: dict) -> str:
    """Beds / baths / sqft / lot, separated by hairlines rather than fills."""
    items = [(listing.get("beds"), "Beds"),
             (listing.get("baths"), "Baths"),
             (listing.get("sqft"), "Sq Ft"),
             (listing.get("lot"), "Lot")]
    items = [(v, label) for v, label in items if v]
    if not items:
        return ""

    cells = []
    for i, (value, label) in enumerate(items):
        border = (f'border-left:0.5pt solid {COLORS["sageLight"]};' if i else "")
        cells.append(
            f'<div style="flex:1;text-align:center;padding:0 0.10in;{border}">'
            f'<div style="font-family:{FONTS["headline"]};font-size:17pt;font-weight:300;'
            f'letter-spacing:0.04em;color:{COLORS["forest"]};">{safe(value)}</div>'
            f'<div style="font-family:{FONTS["headline"]};font-size:7.5pt;font-weight:400;'
            f'letter-spacing:0.24em;text-transform:uppercase;color:{COLORS["sageDark"]};'
            f'margin-top:0.03in;">{safe(label)}</div>'
            f'</div>'
        )
    return (f'<div style="display:flex;align-items:center;'
            f'padding:0.16in 0;border-top:0.5pt solid {COLORS["sageLight"]};'
            f'border-bottom:0.5pt solid {COLORS["sageLight"]};margin:0.20in 0;">'
            + "".join(cells) + '</div>')


def feature_list(features) -> str:
    if not features:
        return ""
    cells = "".join(
        f'<div style="font-family:{FONTS["body"]};font-size:10pt;line-height:1.5;'
        f'color:{COLORS["forestDark"]};break-inside:avoid;">'
        f'<span style="color:{COLORS["gold"]};">·</span>&nbsp; {safe(f)}</div>'
        for f in features
    )
    return (f'<div style="column-count:2;column-gap:0.34in;margin-top:0.10in;">'
            f'{cells}</div>')


def agent_block(agent: dict) -> str:
    """Agent identity strip above the footer — headshot, name, contact."""
    if not agent:
        return ""
    photo = brand.headshot_circle(agent, 62, brand.tint("cream", 45),
                                  COLORS["sage"], COLORS["forest"])
    contact = "<br>".join(
        safe(v) for v in (agent.get("phone"), agent.get("email"), agent.get("license")) if v)
    return (
        f'<div style="display:flex;align-items:center;gap:0.20in;'
        f'border-top:1.5pt solid {COLORS["forest"]};padding-top:0.16in;margin-top:0.20in;">'
        f'{photo}'
        f'<div style="flex:1;min-width:0;">'
        f'<div style="font-family:{FONTS["headline"]};font-size:13pt;font-weight:300;'
        f'letter-spacing:0.16em;text-transform:uppercase;color:{COLORS["forest"]};">'
        f'{safe(agent.get("name", ""))}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:9.5pt;font-style:italic;'
        f'color:{COLORS["sageDark"]};margin-top:0.02in;">'
        f'{safe(agent.get("title", ""))}</div>'
        f'</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:9.5pt;line-height:1.45;'
        f'text-align:right;color:{COLORS["forestDark"]};">{contact}</div>'
        f'</div>'
    )


def build_flyer(listing: dict, spec: ps.PageSpec, *, photos: str = "embed") -> str:
    agent = listing.get("agent", {})
    if photos == "embed":
        brand.load_headshot(agent, quiet=True)

    photo_paths = listing.get("photos") or []
    hero_uri = brand.embed_image(photo_paths[0]) if (photos == "embed" and photo_paths) else ""
    extra_uris = [brand.embed_image(p) for p in photo_paths[1:3]] if photos == "embed" else []
    extra_uris = [u for u in extra_uris if u]

    price = listing.get("price", "")
    status = listing.get("status", "For Sale")
    open_house = listing.get("open_house") or {}

    # Secondary photos sit in a thin strip; with none, the space collapses.
    if extra_uris:
        strip = ('<div style="display:flex;gap:0.14in;margin-top:0.14in;">'
                 + "".join(f'<div style="flex:1;">{ps.photo_box(u, height="1.5in")}</div>'
                           for u in extra_uris)
                 + '</div>')
    else:
        strip = ""

    oh = ""
    if open_house.get("date"):
        oh = ps.tint_panel(
            f'<div style="font-family:{FONTS["headline"]};font-size:8pt;font-weight:400;'
            f'letter-spacing:0.28em;text-transform:uppercase;color:{COLORS["forest"]};">'
            f'Open House</div>'
            f'<div style="font-family:{FONTS["body"]};font-size:11pt;'
            f'color:{COLORS["forestDark"]};margin-top:0.03in;">'
            f'{safe(open_house.get("date", ""))}'
            + (f' &nbsp;·&nbsp; {safe(open_house["time"])}' if open_house.get("time") else "")
            + '</div>',
            pct=9, padding="0.13in 0.18in")

    content = f'''
    {ps.masthead(status, listing.get("city", ""), reversed_out=False)}

    {ps.photo_box(hero_uri, height="3.55in")}
    {strip}

    <div style="margin-top:0.24in;display:flex;align-items:flex-end;
                justify-content:space-between;gap:0.24in;">
      <div style="min-width:0;">
        <div style="font-family:{FONTS["headline"]};font-size:23pt;font-weight:300;
                    letter-spacing:0.10em;text-transform:uppercase;
                    color:{COLORS["forest"]};line-height:1.15;">
          {safe(listing.get("address", "Address"))}</div>
        <div style="font-family:{FONTS["body"]};font-size:11.5pt;font-style:italic;
                    color:{COLORS["sageDark"]};margin-top:0.04in;">
          {safe(listing.get("city", ""))}</div>
      </div>
      <div style="font-family:{FONTS["headline"]};font-size:21pt;font-weight:300;
                  letter-spacing:0.05em;color:{COLORS["forest"]};white-space:nowrap;">
        {safe(price)}</div>
    </div>

    {spec_row(listing)}

    <div style="display:flex;gap:0.30in;align-items:flex-start;">
      <div style="flex:1.35;min-width:0;">
        {ps.body_text(listing.get("description", ""), size="10.5pt")}
      </div>
      <div style="flex:1;min-width:0;">
        {ps.eyebrow("Features")}
        {feature_list(listing.get("features"))}
      </div>
    </div>

    {f'<div style="margin-top:0.20in;">{oh}</div>' if oh else ""}

    {agent_block(agent)}
    {ps.footer(note=listing.get("mls", ""))}
    '''
    return ps.print_shell(
        f'{listing.get("address", "Listing")} — Park Regency', spec,
        ps.page(content, spec=spec))


def main() -> int:
    ap = argparse.ArgumentParser(description="Park Regency listing flyer")
    ap.add_argument("listing", help="listing JSON file (see sample-listing.json)")
    ps.add_print_args(ap)
    args = ap.parse_args()

    listing = json.loads(Path(args.listing).read_text(encoding="utf-8"))
    brand.load_logos(quiet=True)

    spec = ps.PageSpec(args.paper, args.profile)
    html = build_flyer(listing, spec, photos=args.photos)

    slug = brand.slugify(listing.get("address", "listing"))
    out_dir = Path(args.output) if args.output else ps.default_output_dir("listings", slug)

    print(f"\nListing flyer — {spec.describe()}")
    ps.render_document(html, out_dir / f"{slug}-flyer.html", pdf=not args.no_pdf)
    print(f"\n  {out_dir}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
