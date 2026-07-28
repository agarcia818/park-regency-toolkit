#!/usr/bin/env python3
"""
Park Regency — Event promotion package

One JSON in; a print flyer plus matching social artwork out.

    python3 toolkit/generate_event.py sample-event.json
    python3 toolkit/generate_event.py event.json --no-social

Produces:
    <slug>-flyer.html / .pdf     8.5×11 print flyer, ink-light
    <slug>-story.html            1080×1920 Instagram story
    <slug>-post.html             1080×1080 Instagram feed post

This replaces the two hardcoded Cinco de Mayo scripts, which had a single
event's dates, times and address baked in and introduced an off-brand terracotta
palette. The same content now lives in `sample-event.json`, and the artwork
stays on the brand palette.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import brand
import printspec as ps
from brand import COLORS, FONTS, safe


def _detail_rows(event: dict, dark: bool) -> list:
    label_c = COLORS["gold"] if dark else COLORS["sageDark"]
    value_c = COLORS["cream"] if dark else COLORS["forest"]
    rows = [("When", event.get("date"), event.get("time")),
            ("Where", event.get("venue"), event.get("address")),
            ("RSVP", event.get("rsvp"), None)]
    return [(l, v, s, label_c, value_c) for l, v, s in rows if v]


# ---------------------------------------------------------------------------
# Print flyer
# ---------------------------------------------------------------------------

def build_flyer(event: dict, spec: ps.PageSpec, *, photos: str = "embed") -> str:
    hero = brand.embed_image(event.get("image")) if photos == "embed" else ""

    details = "".join(
        f'<div style="padding:0.16in 0;border-top:0.5pt solid {COLORS["sageLight"]};">'
        f'<div style="font-family:{FONTS["headline"]};font-size:7.5pt;font-weight:400;'
        f'letter-spacing:0.26em;text-transform:uppercase;color:{lc};">{safe(label)}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:13pt;color:{vc};'
        f'margin-top:0.04in;">{safe(value)}</div>'
        + (f'<div style="font-family:{FONTS["body"]};font-size:10.5pt;font-style:italic;'
           f'color:{COLORS["sageDark"]};margin-top:0.02in;">{safe(sub)}</div>' if sub else "")
        + '</div>'
        for label, value, sub, lc, vc in _detail_rows(event, dark=False))

    note = ""
    if event.get("note"):
        note = ps.tint_panel(
            f'<div style="font-family:{FONTS["body"]};font-size:11pt;font-style:italic;'
            f'line-height:1.55;color:{COLORS["forest"]};">{safe(event["note"])}</div>',
            pct=9, padding="0.18in 0.20in")

    content = f'''
    {ps.masthead(event.get("kicker", "You're Invited"), event.get("host", ""),
                 reversed_out=False)}

    <div style="text-align:center;margin-top:0.30in;">
      <div style="font-family:{FONTS["headline"]};font-size:40pt;font-weight:200;
                  letter-spacing:0.14em;text-transform:uppercase;color:{COLORS["forest"]};
                  line-height:1.15;">{safe(event.get("title", "Event"))}</div>
      {f'<div style="font-family:{FONTS["body"]};font-size:15pt;font-style:italic;color:{COLORS["sageDark"]};margin-top:0.10in;">{safe(event["subtitle"])}</div>' if event.get("subtitle") else ""}
      <div style="width:1.4in;height:1pt;background:{COLORS["gold"]};margin:0.24in auto;"></div>
    </div>

    {ps.photo_box(hero, height="3.0in") if (hero or photos == "embed") else ""}

    <div style="display:flex;gap:0.36in;align-items:flex-start;margin-top:0.28in;">
      <div style="flex:1;min-width:0;">{details}</div>
      <div style="flex:1.1;min-width:0;">
        {ps.body_text(event.get("description", ""), size="11pt")}
        {f'<div style="margin-top:0.20in;">{note}</div>' if note else ""}
      </div>
    </div>

    {ps.footer(event.get("contact"), note=event.get("rsvp", ""))}
    '''
    return ps.print_shell(f'{event.get("title", "Event")} — Park Regency', spec,
                          ps.page(content, spec=spec))


# ---------------------------------------------------------------------------
# Social artwork (screen — dark treatment is fine, no ink involved)
# ---------------------------------------------------------------------------

def build_social(event: dict, w: int, h: int, *, story: bool) -> str:
    logo = brand.LOGOS.get("stackedWhite") or brand.LOGOS.get("monogramDark", "")
    title_size = 96 if story else 72
    pad = 110 if story else 88

    details = "".join(
        f'<div style="margin-bottom:{28 if story else 20}px;">'
        f'<div style="font-family:{FONTS["headline"]};font-size:{18 if story else 15}px;'
        f'font-weight:400;letter-spacing:0.30em;text-transform:uppercase;color:{lc};">'
        f'{safe(label)}</div>'
        f'<div style="font-family:{FONTS["body"]};font-size:{34 if story else 27}px;'
        f'color:{vc};margin-top:6px;">{safe(value)}</div>'
        + (f'<div style="font-family:{FONTS["body"]};font-size:{24 if story else 20}px;'
           f'font-style:italic;color:{COLORS["sageLight"]};">{safe(sub)}</div>'
           if sub else "")
        + '</div>'
        for label, value, sub, lc, vc in _detail_rows(event, dark=True))

    body = (
        f'<div style="width:{w}px;height:{h}px;background:{COLORS["forest"]};'
        f'position:relative;overflow:hidden;display:flex;flex-direction:column;'
        f'align-items:center;justify-content:center;text-align:center;'
        f'padding:{pad}px;">'
        + brand.vignette()
        + f'<div style="position:relative;z-index:1;display:flex;flex-direction:column;'
          f'align-items:center;gap:{34 if story else 24}px;">'
        + (f'<img src="{logo}" style="width:{190 if story else 150}px;height:auto;" />'
           if logo else "")
        + f'<div style="font-family:{FONTS["headline"]};font-size:{16 if story else 14}px;'
          f'font-weight:300;letter-spacing:0.38em;text-transform:uppercase;'
          f'color:{COLORS["gold"]};">{safe(event.get("kicker", "You are invited"))}</div>'
          f'<div style="font-family:{FONTS["headline"]};font-size:{title_size}px;'
          f'font-weight:200;letter-spacing:0.10em;text-transform:uppercase;'
          f'color:{COLORS["cream"]};line-height:1.1;">{safe(event.get("title", "Event"))}</div>'
        + (f'<div style="font-family:{FONTS["body"]};font-size:{34 if story else 28}px;'
           f'font-style:italic;color:{COLORS["sageLight"]};">{safe(event["subtitle"])}</div>'
           if event.get("subtitle") else "")
        + f'<div style="width:{160 if story else 120}px;height:1px;'
          f'background:{COLORS["gold"]};margin:{10 if story else 4}px 0;"></div>'
          f'<div>{details}</div>'
          f'</div>'
        + brand.brand_bar(COLORS["forest"], w)
        + '</div>'
    )
    return brand.html_shell(f'{event.get("title", "Event")} — Park Regency', w, h, body)


def main() -> int:
    ap = argparse.ArgumentParser(description="Park Regency event package")
    ap.add_argument("event", help="event JSON file (see sample-event.json)")
    ap.add_argument("--no-social", action="store_true", help="print flyer only")
    ps.add_print_args(ap)
    args = ap.parse_args()

    event = json.loads(Path(args.event).read_text(encoding="utf-8"))
    brand.load_logos(quiet=True)

    spec = ps.PageSpec(args.paper, args.profile)
    slug = brand.slugify(event.get("title", "event"))
    out_dir = Path(args.output) if args.output else ps.default_output_dir("events", slug)

    print(f"\nEvent package — {spec.describe()}")
    ps.render_document(build_flyer(event, spec, photos=args.photos),
                       out_dir / f"{slug}-flyer.html", pdf=not args.no_pdf)

    if not args.no_social:
        for name, (w, h), story in (("story", (1080, 1920), True),
                                    ("post", (1080, 1080), False)):
            out = out_dir / f"{slug}-{name}.html"
            out.write_text(build_social(event, w, h, story=story), encoding="utf-8")
            print(f"  + {out.name}  ({w}×{h})")
        print("\n  Export social artwork to PNG:")
        print(f"    python3 toolkit/export_png.py {out_dir} --all")

    print(f"\n  {out_dir}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
