#!/usr/bin/env python3
"""
Park Regency / Jorge Yupari — Market Snapshot asset preparation

One-time extraction of the two photographic assets used by
`generate_market_snapshot.py`, pulled out of the scanned copy of Jorge's
existing Canyon Country mailer:

    1. His headshot  — deskewed, tight-cropped off the scan border.
    2. The neighborhood map — duotoned from the original red/blue Google
       styling into the Park Regency palette, with the four comp pins
       recolored to gold.

Both land in `toolkit/agents/jorge-yupari/`. Re-run only if the source scan
changes; the generator reads the committed output, not the PDF.

Usage:
    python3 toolkit/prepare_jorge_assets.py path/to/Scan.pdf
"""

import math
import sys
from pathlib import Path

try:
    import fitz  # PyMuPDF
    from PIL import Image, ImageFilter, ImageOps
except ImportError:
    sys.exit("Install dependencies first:  pip3 install PyMuPDF Pillow")

TOOLKIT_DIR = Path(__file__).resolve().parent
OUT_DIR = TOOLKIT_DIR / "agents" / "jorge-yupari"

FOREST = (0x37, 0x43, 0x2B)
CREAM = (0xF1, 0xEB, 0xDF)
GOLD = (0xC4, 0xA1, 0x5A)

# The scan preview these crop boxes were measured against, in points-at-130dpi.
PREVIEW_DPI = 130
PAGE_PT_W = 572
PAPER_THRESH = 205  # paper scans ~240+; the photo backdrop ~110-150


# ---------------------------------------------------------------------------
# Scan helpers
# ---------------------------------------------------------------------------
def page_image(doc, index: int) -> Image.Image:
    """The single embedded JPEG that makes up a scanned page."""
    images = doc[index].get_images(full=True)
    if not images:
        raise SystemExit(f"No embedded image on page {index + 1}")
    data = doc.extract_image(images[0][0])
    tmp = OUT_DIR / f".raw-page{index + 1}.{data['ext']}"
    tmp.write_bytes(data["image"])
    img = Image.open(tmp).convert("RGB")
    tmp.unlink()
    return img


def crop_preview(img: Image.Image, box) -> Image.Image:
    """Crop using coordinates measured on the 130-dpi page preview."""
    scale = img.size[0] / (PAGE_PT_W / 72 * PREVIEW_DPI)
    return img.crop(tuple(int(v * scale) for v in box))


# ---------------------------------------------------------------------------
# 1. Headshot — deskew + tight crop
# ---------------------------------------------------------------------------
def _top_edge_slope(region: Image.Image) -> float:
    """Least-squares slope of the photo's top edge, outliers trimmed."""
    gray = region.convert("L")
    px = gray.load()
    w, h = region.size
    pts = []
    for x in range(int(w * 0.12), int(w * 0.88), 8):
        for y in range(h):
            if px[x, y] < PAPER_THRESH:
                pts.append((x, y))
                break
    if len(pts) < 8:
        return 0.0
    ys = sorted(p[1] for p in pts)
    keep = [p for p in pts if abs(p[1] - ys[len(ys) // 2]) < 60]
    n = len(keep)
    if n < 8:
        return 0.0
    sx = sum(p[0] for p in keep)
    sy = sum(p[1] for p in keep)
    den = n * sum(p[0] * p[0] for p in keep) - sx * sx
    return 0.0 if den == 0 else (n * sum(p[0] * p[1] for p in keep) - sx * sy) / den


def build_headshot(page1: Image.Image) -> Path:
    region = crop_preview(page1, (50, 40, 405, 505))
    angle = math.degrees(math.atan(_top_edge_slope(region)))

    # PIL rotates counter-clockwise for positive angles; a top edge rising to
    # the right carries a negative slope, so rotating by `angle` levels it.
    level = region.rotate(angle, resample=Image.BICUBIC, expand=True,
                          fillcolor=(255, 255, 255))

    mask = level.convert("L").point(lambda v: 255 if v < PAPER_THRESH else 0)
    photo = level.crop(mask.getbbox())

    inset = 10  # shed the compression fringe along the photo's cut edge
    photo = photo.crop((inset, inset, photo.width - inset, photo.height - inset))

    # 4:5 portrait anchored at the top so the crop stays on his face.
    pw, ph = photo.size
    if pw / ph > 0.8:
        nw = int(ph * 0.8)
        photo = photo.crop(((pw - nw) // 2, 0, (pw - nw) // 2 + nw, ph))
    else:
        photo = photo.crop((0, 0, pw, min(int(pw / 0.8), ph)))

    photo.thumbnail((1200, 1500), Image.LANCZOS)
    out = OUT_DIR / "headshot.jpg"
    photo.save(out, quality=92, optimize=True)
    print(f"  headshot      {photo.size[0]}x{photo.size[1]}  skew {angle:+.2f}deg  -> {out.name}")
    return out


# ---------------------------------------------------------------------------
# 2. Map — duotone into brand, pins to gold
# ---------------------------------------------------------------------------
def _pin_blobs(mask: Image.Image, min_area: int = 400):
    """Connected components of the pin mask, as (tip_x, tip_y) in pixels.

    A map pin points at its address with the bottom vertex, so the tip — not
    the centroid — is the coordinate worth keeping.
    """
    w, h = mask.size
    px = mask.load()
    seen = [[False] * w for _ in range(h)]
    blobs = []
    for sy in range(h):
        for sx in range(w):
            if px[sx, sy] == 0 or seen[sy][sx]:
                continue
            stack, cells = [(sx, sy)], []
            seen[sy][sx] = True
            while stack:
                x, y = stack.pop()
                cells.append((x, y))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and px[nx, ny]:
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            if len(cells) < min_area:
                continue
            bottom = max(c[1] for c in cells)
            tip_xs = [c[0] for c in cells if c[1] >= bottom - 2]
            blobs.append((sum(tip_xs) / len(tip_xs), bottom, len(cells)))
    return blobs


def build_map(page2: Image.Image) -> Path:
    src = crop_preview(page2, (194, 141, 883, 685))
    w, h = src.size

    # Google's map pins are the only strongly-red thing in the frame.
    px = src.load()
    pin_mask = Image.new("L", src.size, 0)
    mpx = pin_mask.load()
    for y in range(h):
        for x in range(w):
            pr, pg, pb = px[x, y]
            if pr - max(pg, pb) > 45 and pr > 90:
                mpx[x, y] = 255

    blobs = _pin_blobs(pin_mask)
    blobs.sort(key=lambda b: (b[1], b[0]))

    # Flatten the scan's paper cast, then map dark->forest, light->cream.
    gray = ImageOps.autocontrast(src.convert("L"), cutoff=1)
    duo = ImageOps.colorize(gray, black=FOREST, white=CREAM)

    # Lift the whole plate toward the cream page so streets read as a whisper.
    duo = Image.blend(duo, Image.new("RGB", src.size, CREAM), 0.34)

    # Erase Google's pins rather than recolor them: their numerals are hairline
    # strokes that no duotone keeps legible. The generator redraws each pin in
    # brand type, positioned from the coordinates printed below.
    erase = pin_mask.filter(ImageFilter.MaxFilter(9))
    duo.paste(Image.new("RGB", src.size, CREAM), mask=erase)

    # Trim the pin-free margins top and bottom. The plate lands on the page in
    # a wide, shallow well, so every row of empty street grid costs width.
    # HEADROOM has to clear the drawn pin, which rises above the tip it marks.
    HEADROOM, FOOTROOM = 120, 90
    if blobs:
        top = max(0, int(min(b[1] for b in blobs)) - HEADROOM)
        bottom = min(h, int(max(b[1] for b in blobs)) + FOOTROOM)
    else:
        top, bottom = 0, h
    duo = duo.crop((0, top, w, bottom))
    crop_h = bottom - top

    duo.thumbnail((1600, 1600), Image.LANCZOS)
    out = OUT_DIR / "map-canyon-country.jpg"
    duo.save(out, quality=92, optimize=True)
    print(f"  map           {duo.size[0]}x{duo.size[1]}"
          f"  (trimmed rows {top}-{bottom} of {h})  -> {out.name}")
    print(f"  pin tips ({len(blobs)}) — as % of the trimmed map, for the JSON:")
    for bx, by, area in blobs:
        print(f'      {{"x": {bx / w * 100:.1f}, "y": {(by - top) / crop_h * 100:.1f}}}'
              f'   (area {area})')
    return out


# ---------------------------------------------------------------------------
def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__.strip().splitlines()[-1])
    pdf = Path(sys.argv[1]).expanduser()
    if not pdf.exists():
        sys.exit(f"Scan not found: {pdf}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf)
    print(f"Preparing Jorge Yupari assets from {pdf.name}")
    build_headshot(page_image(doc, 0))
    build_map(page_image(doc, 1))
    print(f"Done -> {OUT_DIR}")


if __name__ == "__main__":
    main()
