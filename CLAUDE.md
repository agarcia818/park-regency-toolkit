# Park Regency — Agent Onboarding Toolkit

## What This Is
A marketing material generator for onboarding new real estate agents to Park Regency. When a new agent joins, this toolkit generates their complete branding package: business cards, social media posts, email signature, cover images, and all caption/copy text.

## Brand Identity (MUST follow exactly)

**Source of truth: `brand-assets/BRAND-GUIDELINES.md`** (amended 2026-09-08; parkregency.com follows it). If this summary and the guidelines disagree, the guidelines win.

### Colors
- **Forest Green** `#37432B` — primary brand color: text, headlines, logo, dark bands
- **Warm Cream** `#F1EBDF` — light bands and cards; text on Forest
- **White** `#FFFFFF` — the default ground on web pieces ("more white, less color")
- **Sage Green** `#8B907C` — rules, borders, icons and dividers only. **Never text** (2.77:1 on cream fails contrast)
- **sageDark** `#6E7363` — muted text when one is needed
- Extended: forestDark `#2a331f`, forestLight `#4a5c3a`, sageLight `#a5a99a`, creamDark `#e4dccb` (1px hairlines)

### Typography
- **Display** (headlines, page titles, a person's name): `Josefin Sans` Light/ExtraLight, **sentence case as written**, almost no tracking (0.005–0.02em)
- **Label** (eyebrows, kickers, card titles, nav, buttons; ≤4 words): `Josefin Sans`, ALL CAPS, tracking 0.18–0.30em
- **Body**: `Cormorant Garamond` Regular (the text cut, not plain "Cormorant"), ~68 characters per line
- Brand name: `PARK REGENCY` in caps only in the logo lockup. In running copy write "Park Regency"

### Logo Assets
Located in `toolkit/brand/`:
- `PR-monogram-green.png` — primary icon (green on white)
- `PR-monogram-white.png` — for dark backgrounds
- `PR-monogram-black.png` — one-color print
- `PR-logo-stacked-green.png` — full logo stacked (green)
- `PR-logo-stacked-white.png` — full logo stacked (for dark bg)
- `PR-logo-horizontal-green.png` — horizontal signage layout

## Onboarding Workflow

When asked to onboard a new agent, follow these steps:

### Step 1: Collect Agent Information
Ask for all of these fields (use AskUserQuestion with a structured form):
- Full Name
- Title/Role (e.g., "Luxury Property Specialist")
- Phone number
- Email address
- License number (e.g., "DRE #02145678")
- Headshot photo (file path)
- Bio (2-3 sentences)
- Specialties (comma-separated, e.g., "Luxury Estates, Waterfront")
- Service Areas (e.g., "Beverly Hills, Bel Air")
- Social media handles (Instagram, Facebook, LinkedIn)

### Step 2: Create Agent JSON
Write the collected data to a JSON file:
```json
{
  "name": "Sofia Martínez",
  "title": "Luxury Property Specialist",
  "phone": "(310) 555-0142",
  "email": "sofia@parkregency.com",
  "license": "DRE #02145678",
  "bio": "With 12 years of experience...",
  "specialties": "Luxury Estates, Waterfront Properties, Investment",
  "areas": "Beverly Hills, Bel Air",
  "instagram": "@sofia.realestate",
  "facebook": "facebook.com/sofiarealestate",
  "linkedin": "linkedin.com/in/sofia-martinez"
}
```

### Step 3: Run the Generator
```bash
python3 toolkit/generate.py agent.json
```

This produces a complete output folder:
```
output/[Agent-Name]/
├── business-cards/
│   ├── card-dark-front.html       (1050×600, forest green)
│   ├── card-dark-back.html        (1050×600, logo centered)
│   ├── card-light-front.html      (1050×600, cream)
│   └── card-light-back.html       (1050×600, logo centered)
├── social-posts/
│   └── instagram/
│       ├── 01-welcome-instagram.html          (1080×1080)
│       ├── 02-introduction-instagram.html
│       ├── 03-why-pr-instagram.html
│       ├── 04-expertise-instagram.html
│       ├── 05-area-spotlight-instagram.html
│       ├── 06-just-listed-instagram.html
│       ├── 07-open-house-instagram.html
│       ├── 08-sold-instagram.html
│       ├── 09-testimonial-instagram.html
│       └── 10-market-update-instagram.html
├── covers/
│   ├── fb-cover.html              (820×312)
│   └── li-banner.html             (1584×396)
├── email-signature/
│   └── signature.html             (paste into Gmail/Outlook)
└── captions-and-copy.md           (all 10 captions + hashtags + schedule)
```

Every HTML file is **self-contained** — no server needed. Logos are base64-embedded, fonts load from Google Fonts CDN. Open any file in Chrome and it renders at exact export dimensions.

### Step 4: Review with User
Open a few key templates in Chrome for the user to review:
```bash
open -a "Google Chrome" "output/[Agent-Name]/social-posts/instagram/01-welcome-instagram.html"
open -a "Google Chrome" "output/[Agent-Name]/business-cards/card-dark-front.html"
```

### Step 5: Export to PNG (if needed)
For PNG export, the user can:
- Right-click the rendered page in Chrome → "Save as Image" or use a screenshot tool
- Use macOS screenshot (Cmd+Shift+4) to capture the exact template area

## Template Design System

### 10 Social Media Posts
| # | Post | Background | Voice | Purpose |
|---|------|-----------|-------|---------|
| 1 | Welcome to the Team | Cream | Company | Company introduces the new agent |
| 2 | Agent Introduction | Forest Green | Agent | Agent announces they've joined |
| 3 | Why I Chose Park Regency | Forest Green | Agent | Quote post about values |
| 4 | My Expertise | Cream | Agent | Specialties + areas list |
| 5 | Market Area Spotlight | Sage Green | Agent | Neighborhood feature |
| 6 | Just Listed | Forest Green | Agent | Reusable listing template |
| 7 | Open House | Cream | Agent | Reusable event template |
| 8 | Sold | Forest Green | Agent | Reusable sold template |
| 9 | Client Testimonial | Cream | Client | Reusable review template |
| 10 | Market Update | Forest Green | Agent | Monthly stats template |

### Architecture
- `toolkit/generate.py` — Main Python generator (standalone, no dependencies)
- `toolkit/brand/` — Logo PNG files (embedded as base64 in output)
- `toolkit/js/` — Original JS template modules (reference/alternate rendering)
- `brand-assets/` — Source AI/EPS vector files and converted PNGs

## Important Rules
- NEVER use colors outside the brand palette above (Forest, Cream, White, Sage, sageDark and the extended shades)
- NEVER set text in Sage; on a Sage background, white is for large text and icons only
- NEVER use fonts other than Josefin Sans and Cormorant Garamond
- Logo must appear on every social post and business card
- Caps + wide tracking is for short labels only; headlines are sentence case. "PARK REGENCY" in caps only in the logo
- Maintain luxury, refined aesthetic — no flashy elements
