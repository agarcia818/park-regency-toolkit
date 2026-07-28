# Park Regency — Marketing Toolkit

## What This Is
A generator for Park Regency marketing material: agent onboarding packages,
listing flyers, open-house handouts, brochures, the welcome guide, event
promotion, and slide decks.

Everything is plain Python 3.9+ with no dependencies. Generators emit
self-contained HTML; print pieces also emit a correctly-sized PDF. Chrome or
Chromium is needed only for PDF/PNG export.

## Ground rules

1. **Never declare a color or font outside `toolkit/brand.py`.** It is the only
   palette. If you need a new one, add a token there. Raw hex anywhere else is a
   bug — `toolkit/lint_brand.py` fails the build on it.
2. **Print pieces are built with `toolkit/printspec.py`,** never with pixel
   canvases. It carries the page geometry and the ink budget.
3. **Print stays ink-light.** See the ink budget below. Screen assets can be as
   rich as you like; paper cannot.
4. **The logo appears on every piece.** The linter checks.
5. **"PARK REGENCY" is always uppercase with wide tracking.**

## Brand tokens

Defined once in `toolkit/brand.py` — read it rather than restating values here.

| Token | Hex | Use |
|---|---|---|
| `forest` | `#37432B` | Primary — headlines, rules, logo |
| `sage` | `#8B907C` | Secondary — captions, hairlines |
| `cream` | `#F1EBDF` | Light backgrounds **on screen only** |
| `gold` | `#C4A15A` | Accent rules and eyebrows |

Also available: `forestDark`, `forestLight`, `sageDark`, `sageLight`,
`creamDark`, `goldLight`, `white`, `black`, plus `paper` and `ink` for print
work. `brand.tint(token, pct)` produces a legal tint of any token; the linter
accepts tints and rejects everything else.

**Cream is a screen color.** On white stock a full-page cream field is a flood
fill of tan toner across every sheet. Print layouts leave the paper white and
use `paper`.

**Fonts:** Josefin Sans (headlines, ALL CAPS, letter-spacing 0.2em) and
Cormorant Garamond (body). Nothing else.

**Logos:** `toolkit/brand/` — monogram and stacked/horizontal lockups in green,
white and black. `brand.load_logos()` embeds them as base64 and derives
transparent-background variants; use `brand.LOGOS[...]`, never a file path.

## Onboarding a new agent

One command:

```bash
python3 toolkit/onboard.py                            # prompts for each field
python3 toolkit/onboard.py --from agents/sofia.json   # non-interactive
python3 toolkit/onboard.py --from agents/sofia.json --brochure
```

It writes the agent JSON, generates the package, runs the brand check, and
prints what to open. Fields: `name`, `title`, `phone`, `email`, `license`,
`headshot` (image path, optional — falls back to an initial monogram), `bio`,
`specialties`, `areas`, `instagram`, `facebook`, `linkedin`. See
`sample-agent.json`.

To run the generator directly:

```bash
python3 toolkit/generate.py agent.json [output-dir]
echo '{"name":"..."}' | python3 toolkit/generate.py -
```

### What it produces — 30 files

```
output/[Agent-Name]/
├── index.html                      overview page: every asset, scaled previews
├── business-cards/                 4 files, 1126×676 (3.5×2in + 0.125in bleed, crop marks)
│   ├── card-dark-front.html   card-dark-back.html
│   └── card-light-front.html  card-light-back.html
├── social-posts/instagram/         21 posts, 1080×1080
│   └── 01-welcome … 21-commitment
├── covers/                         fb-cover.html (820×312), li-banner.html (1584×396)
├── email-signature/signature.html  paste into Gmail/Outlook
└── captions-and-copy.md            all 21 captions, hashtags, posting schedule
```

The 21 posts are defined in `POST_RENDERERS` / `POST_TITLES` near the bottom of
`toolkit/generate.py` — that registry is the source of truth for what exists.
Posts 6–10 (Just Listed, Open House, Sold, Testimonial, Market Update) are
reusable templates the agent refills for each listing.

## Print pieces

All take JSON, emit HTML + a true Letter PDF, and default to the ink-light
`office` profile.

```bash
python3 toolkit/generate_listing_flyer.py sample-listing.json
python3 toolkit/generate_open_house.py sample-listing.json      # handout + sign-in sheet
python3 toolkit/generate_brochure.py sample-agent.json          # tri-fold
python3 toolkit/generate_welcome_guide.py                       # 12-page company guide
python3 toolkit/generate_event.py sample-event.json             # flyer + IG story + post
python3 toolkit/generate_deck.py sample-deck.json               # 16:9 slides
```

Shared flags: `--profile office|press`, `--paper letter|letter-landscape|tabloid|…`,
`--photos embed|none`, `--no-pdf`, `-o OUTPUT_DIR`.

- `office` (default) — no bleed, 0.25in unprintable margin respected, no crop
  marks. For the in-house printers.
- `press` — 0.125in bleed and crop marks, for a commercial print shop.

The welcome guide and deck also take `--style`: `print` (ink-light) or `rich`
(heavier color, for screen and email).

The brochure takes `--proof` (panel labels and fold marks) and `--flip
short|long` for your printer's duplex setting. **Always `--proof` and fold one
before a long run** — imposition is the one thing that cannot be verified
without paper.

## Ink budget

Print pieces target **≤15% coverage** (`printspec.INK_BUDGET`), measured as
average ink weight across the sheet: white paper is 0%, solid forest green is
76%, solid black is 100%.

Measured, same 12-page welcome guide, same method:

| | Old guide | Rebuilt guide |
|---|---|---|
| Mean coverage | 39.7% | **1.9%** |
| Worst page | 72.0% | 3.1% |

Other pieces: listing flyer 2.2%, open-house handout 1.8%, sign-in sheet 1.2%,
tri-fold brochure 0.5%. Figures are for the design itself; an embedded property
photo adds its own coverage, which is the point of a listing flyer.

How to stay inside it:

- Paper stays paper — no full-page cream or `creamDark` fields.
- Green is structural: headline type, the logo, hairline rules, and at most one
  reversed-out masthead band per page (`printspec.masthead`, capped at 1.25in).
- Panels are tints, not fills — `printspec.tint_panel(html, pct=9)`.
- Photos are placed in sized boxes, never bled. `--photos none` swaps them for
  hairline frames when the piece is a high-volume handout.

## Checking work

```bash
python3 toolkit/lint_brand.py output/                  # colors, fonts, logo
python3 toolkit/lint_brand.py output/ --ink            # + measured ink coverage
python3 toolkit/preview.py output/welcome-guide/       # PNG proofs, one per page
python3 toolkit/export_png.py output/Sofia-Martinez/   # social artwork to PNG
```

The linter runs over **generated HTML**, not source, because everything is built
with f-strings — a stray literal only shows up in the output. It exits non-zero
on failure, so it can gate a build.

`preview.py` renders what the printer will actually put down: it strips the
on-screen page gutter and drop shadow, and works around Chrome shrinking a page
to fit when the viewport exactly matches the content height.

## Architecture

| File | Role |
|---|---|
| `toolkit/brand.py` | Palette, fonts, logos, HTML shell, shared snippets. The single source of truth. |
| `toolkit/printspec.py` | Paper sizes, `office`/`press` profiles, `@page` rules, ink-light primitives |
| `toolkit/browser.py` | Chrome discovery, PDF and PNG rendering |
| `toolkit/lint_brand.py` | Brand and ink enforcement |
| `toolkit/generate.py` | Agent onboarding package (the 30 files above) |
| `toolkit/generate_*.py` | One generator per print piece |
| `toolkit/welcome_guide_content.py` | The guide's copy, as data — edit here, not in layout code |
| `toolkit/onboard.py` | The one-command onboarding flow |
| `toolkit/preview.py`, `export_png.py` | Proofs and raster export |
| `toolkit/brand/` | Logo PNGs, embedded as base64 in output |
| `brand-assets/` | Source AI/EPS vectors and PNG conversions |

Everything writes to `output/` inside the repo (gitignored), never `~/Downloads`.

## Adding a new piece

1. Create `toolkit/generate_<thing>.py`.
2. `import brand` and `import printspec as ps`; take colors and fonts from
   `brand.COLORS` / `brand.FONTS` only.
3. Build a `ps.PageSpec(paper, profile)` and compose from `ps.masthead`,
   `ps.heading`, `ps.body_text`, `ps.eyebrow`, `ps.rule`, `ps.tint_panel`,
   `ps.photo_box`, `ps.write_lines`, `ps.footer`.
4. Wrap pages with `ps.page(...)` and the document with `ps.print_shell(...)`.
5. Add the standard flags with `ps.add_print_args(parser)` and write output via
   `ps.render_document(...)`.
6. Run `python3 toolkit/lint_brand.py output/... --ink` before calling it done.

Screen-only assets (social, covers, signatures) use `brand.html_shell` with a
fixed pixel canvas instead of `printspec`.
