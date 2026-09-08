# Park Regency Brand Guidelines

## Color Palette

| Color Name       | Hex       | RGB              | Usage                                                    |
|------------------|-----------|------------------|----------------------------------------------------------|
| Forest Green     | `#37432B` | 55, 67, 43       | Primary brand color. Logo, headers, dark backgrounds     |
| Sage Green       | `#8B907C` | 139, 144, 124    | Secondary/muted. Accents, borders, subtle text           |
| Warm Cream       | `#F1EBDF` | 241, 235, 223    | Light backgrounds, cards, contrast against greens        |
| Pure White       | `#FFFFFF` | 255, 255, 255    | Clean backgrounds, reverse logo applications             |
| Pure Black       | `#000000` | 0, 0, 0          | One-color print applications only                        |

### Color Pairing Rules

Contrast ratios are measured; the WCAG AA bar is **4.5:1 for normal text** and
**3:1 for large text** (24px+, or 18.7px+ bold) and for non-text UI.

| Pairing | Ratio | Use for |
|---|---|---|
| **Primary** — Forest `#37432B` on Warm Cream `#F1EBDF` | **8.84** | anything, including body copy |
| Forest `#37432B` on White | **10.50** | anything |
| **Reverse** — Warm Cream or White on Forest | **8.84 / 10.50** | dark bands, filled buttons |
| **Muted** — Sage `#8B907C` on Warm Cream | **2.77** | ⚠️ **decoration only — never text** |
| White on Sage | **3.29** | ⚠️ large text and icons only, never body |
| Sage on Forest | **3.19** | ❌ never — as previously noted |

> ⚠️ **The muted combo cannot carry text.** Sage on cream measures 2.77:1, which
> fails AA for normal *and* large text. Sage is a colour for **rules, borders,
> icons and dividers** — not for words. Where a muted text colour is needed, use
> **sageDark `#6E7363`** (4.12:1 on cream — passes for large text) or Forest.
>
> This is not a theoretical concern: the website shipped its section labels in
> sage on cream, and its primary "Schedule a Consultation" button in white on
> sage at 3.29:1, before this was measured.

**Dark bands:** use **Forest**, not sage or sageDark. Forest takes cream at
8.84:1; sageDark only reaches 4.12:1, which fails for label-sized text, and two
different greens a few sections apart read as a clash rather than a system.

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

### Type roles — read this before setting any headline

**Uppercase + wide tracking is the LABEL role, not the headline role.** This is
the single most important thing on this page. The marketing pieces in
`toolkit/js/renderer.js` have always worked this way; it was simply never
written down, and applying "uppercase, 0.2em–0.3em" to a sentence-length
headline turns it into shouting.

| Role | Size | Weight | Case | Tracking |
|---|---|---|---|---|
| **Display** — headlines, page titles, a person's name | 28–54px | 200–300 | **sentence case, as written** | 0.005–0.02em |
| **Label** — eyebrows, kickers, card and step titles, nav, buttons | 9–14px | 300–400 | **UPPERCASE** | 0.18–0.30em |
| **Body** | 18–20px | 400 | sentence case | ~0.01em |

Rules of thumb:
- If it is a **sentence**, it is display — set it in sentence case.
- If it is **≤4 words and ≤32 characters**, it is a label — caps and tracking.
- An **`h1` is always display**, however short. "Ada Peña" is a name, not a kicker.
- **Never set the company name as PARK REGENCY inside running copy.** The
  wordmark is locked up in caps; the words in a sentence are "Park Regency".
- Caps read as considered because they are used sparingly. Applied to everything,
  they read as a template.

### Fonts
- **Headlines / labels**: `Josefin Sans` — Light (300) or ExtraLight (200) at display sizes
- **Body text**: `Cormorant Garamond` — the **text** cut. Plain "Cormorant" is
  the display cut: higher stroke contrast, smaller x-height, and it goes thin and
  hard to read at paragraph sizes. This distinction matters and is easy to miss
  when picking the family from a font menu.
- **Measure**: cap body copy at **~68 characters** per line.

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

---

## Applying this on the website

The brand was written for print and social pieces. A few things only surface on
a site, and are settled here so they are not re-litigated:

- **Motion**: entrance animation is fine, but keep it short and close — ~14px of
  travel, ~700ms, and no more than three staggered steps. The site originally
  shipped 200/400/600ms cascades, which read as clunky rather than considered.
  Always honour `prefers-reduced-motion`, and never let content depend on a
  script to become visible.
- **Type over photography**: white or cream text on an unscrimmed photo is
  legible or not depending on which frame is showing. Any hero carrying text
  needs a tint — a forest-dark gradient, strongest where the type sits.
- **Backgrounds**: white is the default ground. Colour is carried by type and
  1px hairlines in creamDark `#E4DCCB`, not by filled blocks. Ken's standing
  direction on the design agent — **"more white, less color"** — applies here too.
- **The guidelines serve the design, not the other way round.** Where a rule
  makes something look worse on screen, the look wins and the rule gets amended
  here.

## Brand Personality
- **Luxury** - refined, not flashy
- **Nature-inspired** - greens evoke parklands, estates, organic sophistication
- **Trustworthy** - clean lines, balanced composition
- **Modern classic** - contemporary execution of timeless design principles
