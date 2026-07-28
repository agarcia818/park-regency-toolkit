# Park Regency Brand Guidelines

> **The machine-readable palette is `toolkit/brand.py`.** It is what the
> generators use and what `toolkit/lint_brand.py` enforces. This document is the
> human-facing companion — when the two disagree, `brand.py` wins, and this file
> should be corrected.

## Color Palette

| Color Name       | Token        | Hex       | RGB              | Usage                                                    |
|------------------|--------------|-----------|------------------|----------------------------------------------------------|
| Forest Green     | `forest`     | `#37432B` | 55, 67, 43       | Primary brand color. Logo, headers, dark backgrounds     |
| Sage Green       | `sage`       | `#8B907C` | 139, 144, 124    | Secondary/muted. Accents, borders, subtle text           |
| Warm Cream       | `cream`      | `#F1EBDF` | 241, 235, 223    | Light backgrounds — **screen only**, see below           |
| Antique Gold     | `gold`       | `#C4A15A` | 196, 161, 90     | Accent rules, eyebrows, pull-quote marks                 |
| Pure White       | `white`      | `#FFFFFF` | 255, 255, 255    | Clean backgrounds, reverse logo applications             |
| Pure Black       | `black`      | `#000000` | 0, 0, 0          | One-color print applications only                        |

Extended tokens — `forestDark`, `forestLight`, `sageDark`, `sageLight`,
`creamDark`, `goldLight` — plus `paper` and `ink` for print work. Tints of any
token are legal and are produced with `brand.tint(token, pct)`; arbitrary hex is
not.

### Color Pairing Rules
- **Primary combo**: Forest Green (#37432B) on Warm Cream (#F1EBDF) - luxury, warmth
- **Reverse combo**: Warm Cream or White on Forest Green - bold, dramatic
- **Muted combo**: Sage Green (#8B907C) on Warm Cream - subtle, understated
- **Never**: Sage on Forest (low contrast), bright colors, gradients

### Print vs. Screen

Cream is a **screen** background. On white stock, a full-page cream field is a
flood fill of tan toner on every sheet — the single most expensive habit in the
old templates.

On paper: leave the sheet white, use green for headline type, hairline rules and
the logo, allow at most one reversed-out band per page, and make panels tints
rather than solid fills. Print pieces target ≤15% ink coverage; see the ink
budget section of `CLAUDE.md`.

---

## Logo System

### PR Monogram (Icon Only)
The PR monogram combines P and R into a unified structure within a square frame. Used where the full name isn't needed or space is limited.

| File | Description | Use Case |
|------|-------------|----------|
| `logo-mark/PR-monogram-green.png` | Forest Green on white | Primary icon, favicons, watermarks |
| `logo-mark/PR-monogram-black.png` | Black on white | One-color print, fax, stamps |
| `logo-mark/PR-monogram-white.png` | White (transparent bg) | On dark/green backgrounds, overlays |

### Full Logo (Stacked - Monogram + "PARK REGENCY" below)
| File | Description | Use Case |
|------|-------------|----------|
| `logo/PR-logo-stacked-green.png` | Forest Green on white | Primary full logo for light backgrounds |
| `logo/PR-logo-stacked-grey.png` | Grey on white | Subdued applications, behind content |
| `logo/PR-logo-stacked-white.png` | White (transparent bg) | On dark/green backgrounds |
| `logo-mark/PR-logo-stacked-black.png` | Black on white | One-color print applications |

### Horizontal Logo (Monogram + "PARK REGENCY" side by side)
| File | Description | Use Case |
|------|-------------|----------|
| `signage/PR-logo-horizontal-green.png` | Forest Green, horizontal | Signage, banners, email signatures, business cards |

---

## Typography

### Wordmark Font
- **Style**: Clean, modern sans-serif with wide letter-spacing (tracked out)
- **Case**: ALL CAPS for "PARK REGENCY"
- **Character**: Thin, elegant strokes - luxury positioning
- **Closest match for digital**: Use `Josefin Sans` (Light or Regular weight) or `Cormorant Garamond` for serif contexts

### Recommended Web Fonts (for templates)
- **Headlines**: `Josefin Sans` Light/Regular, uppercase, letter-spacing: 0.2em-0.3em
- **Body text**: `Cormorant Garamond` or `EB Garamond` Regular
- **Accent/small text**: `Josefin Sans` Light, uppercase, letter-spacing: 0.15em

---

## Source Files (Vector/Print)

### Logo Mark (AI format)
- `Park Regency_Files/Logo Mark/park-regency-logo-mark-full-colour-rgb.ai` - Green monogram
- `Park Regency_Files/Logo Mark/park-regency-logo-mark-one-colour-rgb.ai` - Black monogram
- `Park Regency_Files/Logo Mark/park-regency-logo-mark-reverse-rgb.ai` - White/reverse monogram
- `Park Regency_Files/Logo Mark/park-regency-logo-one-colour-rgb.ai` - Black full logo (stacked)

### Full Logo (AI/EPS format)
- `Park Regency_Files/Logo/park-regency-logo-inverted-rgb.ai` - Green full logo
- `Park Regency_Files/Logo/park-regency-logo-greyscale-rgb.ai` - Grey full logo
- `Park Regency_Files/Logo/park-regency-logo-reverse-rgb.ai` - White/reverse full logo
- `Park Regency_Files/Logo/park-regency-logo-inverted-rgb.eps` - Green full logo (EPS)

### Signage (AI/EPS format)
- `Park Regency_Files/Signage 1/Park Regency.ai` - Horizontal layout
- `Park Regency_Files/Signage 1/Park Regency.eps` - Horizontal layout (EPS)

---

## Brand Personality
- **Luxury** - refined, not flashy
- **Nature-inspired** - greens evoke parklands, estates, organic sophistication
- **Trustworthy** - clean lines, balanced composition
- **Modern classic** - contemporary execution of timeless design principles
