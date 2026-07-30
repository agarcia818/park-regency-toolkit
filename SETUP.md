# Park Regency — Marketing Toolkit Setup

Clone this repo and open the folder in **Claude Code**. The `CLAUDE.md` file
loads automatically every session, giving Claude the full Park Regency brand
system, color palette, logo locations, and workflow — no re-explaining needed.

---

## Requirements

Python 3.9+ (macOS ships with it) plus two libraries:

```bash
pip3 install Pillow PyMuPDF
```

Google Chrome must be installed (used for headless HTML→PNG rendering).

---

## What's in this repo

| Path | Purpose |
|------|---------|
| `CLAUDE.md` | Brand spec + agent workflow instructions loaded by Claude Code |
| `toolkit/generate.py` | Agent onboarding package generator (business cards, social posts, etc.) |
| `toolkit/generate_welcome_guide.py` | 12-page agent Welcome Guide generator |
| `toolkit/preview_welcome_guide.py` | Single-scroll preview of all Welcome Guide pages |
| `toolkit/generate_seller_seminar.py` | Seller seminar slide deck generator |
| `toolkit/preview_seller_seminar.py` | Single-scroll preview of seminar slides |
| `toolkit/export_seller_seminar_pdf.py` | Export seminar slides to PDF |
| `toolkit/generate_market_snapshot.py` | Two-page neighborhood market snapshot mailer |
| `toolkit/export_market_snapshot.py` | Export mailer pages to 300-DPI PNGs |
| `toolkit/agents/` | Per-agent photography (headshots, neighborhood maps) |
| `toolkit/brand/` | Logo PNGs used by all generators (base64-embedded in output) |
| `brand-assets/` | Source AI/EPS vector files + converted PNGs |
| `sample-agent.json` | Template for agent onboarding data |

---

## Quick start

**Onboard a new agent:**
```bash
# 1. Copy the template and fill in the agent's info
cp sample-agent.json agents/jane-doe.json
# edit jane-doe.json

# 2. Run the generator
python3 toolkit/generate.py agents/jane-doe.json

# 3. Open the output folder in Chrome
open output/Jane-Doe/index.html
```

**Generate or update the Welcome Guide:**
```bash
python3 toolkit/generate_welcome_guide.py
python3 toolkit/preview_welcome_guide.py
open ~/Downloads/park-regency-welcome-guide/_preview.html
```

**Generate a seller seminar:**
```bash
python3 toolkit/generate_seller_seminar.py
python3 toolkit/preview_seller_seminar.py
open ~/Downloads/park-regency-fredy-seminar/_preview.html
```

**Generate a neighborhood market snapshot mailer:**
```bash
# Everything on the page comes from the JSON — stats, comps, map pins, copy
python3 toolkit/generate_market_snapshot.py market-snapshot-jorge-yupari.json
python3 toolkit/export_market_snapshot.py          # 2550x3300 PNGs, 300 DPI
open ~/Downloads/park-regency-market-snapshot/Jorge-Yupari/page-1-market-snapshot.html
```

To start a new farming piece, copy `market-snapshot-jorge-yupari.json`, swap in
that month's numbers and comps, and re-run. Map pin coordinates are percentages
of the map artwork, so they stay registered to the streets at any page size.

---

## Brand identity (quick reference)

| Token | Hex | Use |
|-------|-----|-----|
| Forest Green | `#37432B` | Primary — backgrounds, headers |
| Sage Green | `#8B907C` | Secondary — accents, captions |
| Warm Cream | `#F1EBDF` | Light backgrounds, body areas |
| Gold | `#C4A15A` | Accent lines, rules, highlights |

**Fonts:** Josefin Sans (headlines, all-caps) · Cormorant Garamond (body, italic)

All generated HTML files are **self-contained** — logos are base64-embedded,
fonts load from Google Fonts CDN. Open any file in Chrome and it renders at
exact export dimensions. Internet required only for fonts.
