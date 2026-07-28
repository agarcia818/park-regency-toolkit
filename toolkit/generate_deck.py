#!/usr/bin/env python3
"""
Park Regency — Slide deck

16:9 presentation deck driven by JSON. Replaces the hardcoded seller-seminar
script, which had one agent's name, dates and photo paths baked into 900 lines
and pointed at an image file outside the repository.

    python3 toolkit/generate_deck.py sample-deck.json
    python3 toolkit/generate_deck.py deck.json --paper letter-landscape   # handout

Slide kinds: cover, agenda, people, stats, points, quote, cta.

Decks are shown on a screen, so they default to the richer treatment — ink costs
nothing on a projector. Pass `--style print` when the deck is going out as a
paper handout and the ink budget applies.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import brand
import printspec as ps
from brand import COLORS, FONTS, safe


class Style:
    def __init__(self, name):
        self.name = name
        self.rich = (name == "rich")
        self.panel_tint = 16 if self.rich else 9


def _slide(content: str, spec: ps.PageSpec, *, dark: bool = False) -> str:
    bg = (f'<div style="position:absolute;inset:0;background:{COLORS["forest"]};"></div>'
          if dark else "")
    return ps.page(f'{bg}<div style="position:relative;height:100%;">{content}</div>',
                   spec=spec)


def _slide_number(n: int, dark: bool = False) -> str:
    c = COLORS["sageLight"] if dark else COLORS["sage"]
    return (f'<div style="position:absolute;right:0;bottom:0;'
            f'font-family:{FONTS["headline"]};font-size:8pt;letter-spacing:0.24em;'
            f'color:{c};">{n:02d}</div>')


def render_cover(s: dict, style: Style, spec, n: int) -> str:
    dark = style.rich
    logo = brand.LOGOS.get("stackedWhite" if dark else "stackedGreenTransp", "")
    title_c = COLORS["cream"] if dark else COLORS["forest"]
    sub_c = COLORS["sageLight"] if dark else COLORS["sageDark"]
    return _slide(
        f'<div style="height:100%;display:flex;flex-direction:column;'
        f'align-items:center;justify-content:center;text-align:center;gap:0.26in;">'
        + (f'<img src="{logo}" style="width:1.9in;height:auto;" />' if logo else "")
        + f'<div style="width:1.1in;height:1pt;background:{COLORS["gold"]};"></div>'
          f'<div style="font-family:{FONTS["headline"]};font-size:34pt;font-weight:200;'
          f'letter-spacing:0.20em;text-transform:uppercase;color:{title_c};line-height:1.2;">'
          f'{safe(s.get("title", ""))}</div>'
        + (f'<div style="font-family:{FONTS["body"]};font-size:15pt;font-style:italic;'
           f'color:{sub_c};">{safe(s["subtitle"])}</div>' if s.get("subtitle") else "")
        + (f'<div style="font-family:{FONTS["headline"]};font-size:9pt;font-weight:300;'
           f'letter-spacing:0.28em;text-transform:uppercase;color:{sub_c};'
           f'margin-top:0.14in;">{safe(s["footer"])}</div>' if s.get("footer") else "")
        + '</div>', spec, dark=dark)


def render_agenda(s: dict, style: Style, spec, n: int) -> str:
    rows = "".join(
        f'<div style="display:flex;gap:0.22in;align-items:baseline;padding:0.16in 0;'
        f'border-bottom:0.5pt solid {COLORS["sageLight"]};">'
        f'<div style="font-family:{FONTS["headline"]};font-size:13pt;font-weight:300;'
        f'color:{COLORS["gold"]};width:0.5in;flex-shrink:0;">{i + 1:02d}</div>'
        f'<div style="font-family:{FONTS["headline"]};font-size:14pt;font-weight:300;'
        f'letter-spacing:0.16em;text-transform:uppercase;color:{COLORS["forest"]};">'
        f'{safe(item)}</div></div>'
        for i, item in enumerate(s.get("items", [])))
    return _slide(
        f'{ps.eyebrow(s.get("eyebrow", ""))}'
        f'{ps.heading(s.get("title", ""), size="24pt", margin="0.06in 0 0.18in")}'
        f'{rows}{_slide_number(n)}', spec)


def render_people(s: dict, style: Style, spec, n: int) -> str:
    cards = "".join(
        f'<div style="width:{100 // max(1, min(3, len(s.get("people", []))))}%;'
        f'padding:0 0.20in;text-align:center;">'
        + brand.headshot_circle({"name": p.get("name", "")}, 92,
                                brand.tint("cream", 45), COLORS["sage"], COLORS["forest"])
        .replace("<div style=\"width:", "<div style=\"margin:0 auto 0.14in;width:", 1)
        + f'<div style="font-family:{FONTS["headline"]};font-size:12pt;font-weight:400;'
          f'letter-spacing:0.18em;text-transform:uppercase;color:{COLORS["forest"]};">'
          f'{safe(p.get("name", ""))}</div>'
          f'<div style="font-family:{FONTS["body"]};font-size:10.5pt;font-style:italic;'
          f'color:{COLORS["sageDark"]};margin-top:0.03in;">{safe(p.get("role", ""))}</div>'
        + (f'<div style="font-family:{FONTS["body"]};font-size:10pt;line-height:1.5;'
           f'color:{COLORS["forestDark"]};margin-top:0.08in;">{safe(p["bio"])}</div>'
           if p.get("bio") else "")
        + '</div>'
        for p in s.get("people", []))
    return _slide(
        f'{ps.eyebrow(s.get("eyebrow", ""))}'
        f'{ps.heading(s.get("title", ""), size="24pt", margin="0.06in 0 0.26in")}'
        f'<div style="display:flex;align-items:flex-start;justify-content:center;">'
        f'{cards}</div>{_slide_number(n)}', spec)


def render_stats(s: dict, style: Style, spec, n: int) -> str:
    cells = "".join(
        f'<div style="flex:1;text-align:center;padding:0 0.16in;'
        + (f'border-left:0.5pt solid {COLORS["sageLight"]};' if i else "")
        + f'"><div style="font-family:{FONTS["headline"]};font-size:38pt;font-weight:200;'
          f'color:{COLORS["forest"]};line-height:1;">{safe(v)}</div>'
          f'<div style="font-family:{FONTS["headline"]};font-size:8pt;letter-spacing:0.24em;'
          f'text-transform:uppercase;color:{COLORS["sageDark"]};margin-top:0.08in;">'
          f'{safe(l)}</div></div>'
        for i, (v, l) in enumerate(
            (x if isinstance(x, (list, tuple)) else (x.get("value"), x.get("label")))
            for x in s.get("stats", [])))
    return _slide(
        f'{ps.eyebrow(s.get("eyebrow", ""))}'
        f'{ps.heading(s.get("title", ""), size="24pt", margin="0.06in 0 0.14in")}'
        + (f'{ps.body_text(s["body"], size="12pt")}' if s.get("body") else "")
        + f'<div style="display:flex;align-items:flex-end;margin-top:0.40in;">{cells}</div>'
          f'{_slide_number(n)}', spec)


def render_points(s: dict, style: Style, spec, n: int) -> str:
    items = s.get("items", [])
    cards = "".join(
        f'<div style="width:{100 // max(1, s.get("columns", 2))}%;padding:0 0.16in 0.20in 0;">'
        + ps.tint_panel(
            f'<div style="font-family:{FONTS["headline"]};font-size:11pt;font-weight:400;'
            f'letter-spacing:0.18em;text-transform:uppercase;color:{COLORS["forest"]};">'
            f'{safe(t)}</div>'
            f'<div style="font-family:{FONTS["body"]};font-size:10.5pt;line-height:1.5;'
            f'color:{COLORS["forestDark"]};margin-top:0.06in;">{safe(d)}</div>',
            pct=style.panel_tint, padding="0.16in 0.18in")
        + '</div>'
        for t, d in ((x if isinstance(x, (list, tuple))
                      else (x.get("title"), x.get("body"))) for x in items))
    return _slide(
        f'{ps.eyebrow(s.get("eyebrow", ""))}'
        f'{ps.heading(s.get("title", ""), size="24pt", margin="0.06in 0 0.22in")}'
        f'<div style="display:flex;flex-wrap:wrap;">{cards}</div>{_slide_number(n)}', spec)


def render_quote(s: dict, style: Style, spec, n: int) -> str:
    return _slide(
        f'<div style="height:100%;display:flex;flex-direction:column;'
        f'justify-content:center;max-width:8in;margin:0 auto;text-align:center;">'
        f'<div style="font-family:{FONTS["body"]};font-size:22pt;font-style:italic;'
        f'line-height:1.5;color:{COLORS["forest"]};">&ldquo;{safe(s.get("text", ""))}&rdquo;</div>'
        f'<div style="width:1in;height:1pt;background:{COLORS["gold"]};'
        f'margin:0.24in auto;"></div>'
        f'<div style="font-family:{FONTS["headline"]};font-size:9pt;font-weight:400;'
        f'letter-spacing:0.26em;text-transform:uppercase;color:{COLORS["sageDark"]};">'
        f'{safe(s.get("by", ""))}</div></div>{_slide_number(n)}', spec)


def render_cta(s: dict, style: Style, spec, n: int) -> str:
    dark = style.rich
    logo = brand.LOGOS.get("stackedWhite" if dark else "stackedGreenTransp", "")
    title_c = COLORS["cream"] if dark else COLORS["forest"]
    body_c = COLORS["sageLight"] if dark else COLORS["forestDark"]
    contact = s.get("contact", {})
    lines = "  ·  ".join(safe(v) for v in
                         (contact.get("name"), contact.get("phone"),
                          contact.get("email")) if v)
    return _slide(
        f'<div style="height:100%;display:flex;flex-direction:column;'
        f'align-items:center;justify-content:center;text-align:center;gap:0.22in;">'
        + (f'<img src="{logo}" style="width:1.6in;height:auto;" />' if logo else "")
        + f'<div style="font-family:{FONTS["headline"]};font-size:28pt;font-weight:200;'
          f'letter-spacing:0.18em;text-transform:uppercase;color:{title_c};">'
          f'{safe(s.get("title", ""))}</div>'
        + (f'<div style="font-family:{FONTS["body"]};font-size:14pt;line-height:1.5;'
           f'color:{body_c};max-width:6.5in;">{safe(s["body"])}</div>'
           if s.get("body") else "")
        + (f'<div style="font-family:{FONTS["headline"]};font-size:10pt;font-weight:300;'
           f'letter-spacing:0.20em;text-transform:uppercase;color:{body_c};'
           f'margin-top:0.10in;">{lines}</div>' if lines else "")
        + '</div>', spec, dark=dark)


RENDERERS = {"cover": render_cover, "agenda": render_agenda, "people": render_people,
             "stats": render_stats, "points": render_points, "quote": render_quote,
             "cta": render_cta}


def build(deck: dict, spec: ps.PageSpec, style: Style) -> str:
    slides = deck.get("slides", [])
    unknown = {s.get("kind") for s in slides} - set(RENDERERS)
    if unknown:
        raise SystemExit(f"Unknown slide kind(s): {', '.join(sorted(map(str, unknown)))}\n"
                         f"Available: {', '.join(sorted(RENDERERS))}")
    html = "".join(RENDERERS[s["kind"]](s, style, spec, i + 1)
                   for i, s in enumerate(slides))
    return ps.print_shell(deck.get("title", "Park Regency Deck"), spec, html)


def main() -> int:
    ap = argparse.ArgumentParser(description="Park Regency slide deck")
    ap.add_argument("deck", help="deck JSON file (see sample-deck.json)")
    ap.add_argument("--style", choices=("rich", "print"), default="rich",
                    help="rich = for screen/projector (default); print = ink-light handout")
    ps.add_print_args(ap)
    args = ap.parse_args()
    if args.paper == "letter":
        args.paper = "slide-16x9"

    deck = json.loads(Path(args.deck).read_text(encoding="utf-8"))
    brand.load_logos(quiet=True)

    spec = ps.PageSpec(args.paper, args.profile)
    slug = brand.slugify(deck.get("title", "deck"))
    out_dir = Path(args.output) if args.output else ps.default_output_dir("decks", slug)

    print(f"\nDeck — {len(deck.get('slides', []))} slides — {spec.describe()}")
    ps.render_document(build(deck, spec, Style(args.style)),
                       out_dir / f"{slug}.html", pdf=not args.no_pdf)
    print(f"\n  {out_dir}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
