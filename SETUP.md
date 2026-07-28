# Park Regency — Marketing Toolkit Setup

Clone this repo and open the folder in **Claude Code**. `CLAUDE.md` loads
automatically each session, so the brand system and workflow don't need
re-explaining.

---

## Requirements

**Python 3.9+.** That's it — the generators use only the standard library, so
there is nothing to `pip install`.

**Chrome or Chromium** is needed to export PDFs and PNGs. The toolkit finds it
automatically on macOS, Linux and Windows; if it's somewhere unusual, set
`CHROME_PATH`. Check with:

```bash
python3 toolkit/browser.py
```

---

## Quick start

**Onboard a new agent** — one command, start to finish:

```bash
python3 toolkit/onboard.py
```

It prompts for the agent's details, writes `agents/<name>.json`, generates all
30 files, runs the brand check, and tells you what to open. Already have a JSON?

```bash
python3 toolkit/onboard.py --from agents/sofia.json --brochure
```

**Make a listing flyer:**

```bash
cp sample-listing.json listings/1247-beverly-grove.json   # edit it
python3 toolkit/generate_listing_flyer.py listings/1247-beverly-grove.json
```

**Print an open house:**

```bash
python3 toolkit/generate_open_house.py listings/1247-beverly-grove.json
```

Both write HTML and a print-ready PDF into `output/`.

---

## What's in this repo

| Path | Purpose |
|---|---|
| `CLAUDE.md` | Brand system and workflow, loaded by Claude Code |
| `toolkit/brand.py` | The palette, fonts and logos — the single source of truth |
| `toolkit/printspec.py` | Page geometry, print profiles, ink-light components |
| `toolkit/browser.py` | Chrome discovery, PDF/PNG rendering |
| `toolkit/lint_brand.py` | Brand + ink-coverage enforcement |
| `toolkit/onboard.py` | One-command agent onboarding |
| `toolkit/generate.py` | Agent package: cards, 21 social posts, covers, signature, captions |
| `toolkit/generate_listing_flyer.py` | 8.5×11 property flyer |
| `toolkit/generate_open_house.py` | Open-house handout + sign-in sheet |
| `toolkit/generate_brochure.py` | Tri-fold brochure |
| `toolkit/generate_welcome_guide.py` | 12-page company welcome guide |
| `toolkit/generate_event.py` | Event flyer + Instagram story and post |
| `toolkit/generate_deck.py` | 16:9 slide deck |
| `toolkit/preview.py` | PNG proofs of print pieces, one per page |
| `toolkit/export_png.py` | Social artwork and cards to PNG |
| `toolkit/brand/` | Logo PNGs, base64-embedded into output |
| `brand-assets/` | Source AI/EPS vectors and PNG conversions |
| `sample-*.json` | Template inputs for each generator |

Generated work lands in `output/`, which is gitignored.

---

## Printing

Print pieces come out as PDFs at a real page size — 8.5×11in for flyers and the
guide, 11×8.5in for the tri-fold — so they print without touching the scaling
settings in the print dialog. Choose **Actual Size** (not "Fit to page") and
they will land correctly.

Two profiles:

- **`office`** (default) — designed for the in-house printers. No bleed, and
  nothing within 0.25in of the sheet edge, because office lasers cannot image
  there.
- **`press`** — adds 0.125in bleed and crop marks for jobs going to a commercial
  print shop: `--profile press`.

Print pieces are built ink-light. The welcome guide went from 39.7% average
toner coverage to 1.9%; flyers and handouts run 1–2%. See the ink budget section
in `CLAUDE.md` for how that is maintained and measured.

**Before a long tri-fold run,** print one proof and fold it:

```bash
python3 toolkit/generate_brochure.py sample-agent.json --proof
```

That marks the fold lines and numbers the panels. Confirm they land in order,
and that your duplex setting matches (`--flip short` by default). Imposition is
the one thing that cannot be verified without paper.

---

## Brand identity

The palette, fonts and logo rules live in `toolkit/brand.py` and are documented
in `CLAUDE.md`. Nothing else may declare a color — `toolkit/lint_brand.py` fails
the build on any hex that is not a brand token or a tint of one:

```bash
python3 toolkit/lint_brand.py output/
python3 toolkit/lint_brand.py output/ --ink     # also measures toner coverage
```

Run it before anything goes out the door.
