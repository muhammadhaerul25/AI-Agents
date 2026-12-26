"""
Mini Art Print Series — "Indonesian Flora" (The Guardians of Nusantara)
Reuses the exact finalized visual system from 05_Mini_Art_Print_Indonesia and 06_Mini_Art_Print_Fauna_Indonesia:
  - A6 Landscape 148 x 105 mm (+ 3 mm bleed = 154 x 111 mm) @ 600 DPI (3638 x 2622 px)
  - 10 Cards: All 10 Delegate Botanical Guardians (ordered West -> East, Sumatra -> Papua)
  - 100% Real, Authentic, Full-Color, Vibrant Non-AI Photography (CC licenses logged in data/sources.md)
  - Front: Option 2 Minimal Text-Only (NO bottom navy footer, NO '50th SSEAYP 2027', NO logos),
           symmetric 4-sided mitered gold frame, delicate astrolabe ring & sparkles,
           seamless adaptive light/dark top sky/canopy treatment keeping every bloom crisp & centered.
  - Back: 'THE GUARDIANS OF NUSANTARA' header, minimal text-only Latin name flanked by gold hairlines,
          botanical/heritage metadata, italic quote, balanced 3-line story paragraph,
          open space for personal note/signature, solid Midnight Navy wave footer
          'INDONESIA · 50th SSEAYP 2027'.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
WS = ROOT.parent
sys.path.insert(0, str(WS / "05_Mini_Art_Print_Indonesia"))
sys.path.insert(0, str(WS / "06_Mini_Art_Print_Fauna_Indonesia"))
import render_mini_art as base  # noqa: E402
import render_fauna_art as fauna_mod  # noqa: E402

SRC_DIR = ROOT / "01_Source_Photos"
DATA_PATH = ROOT / "data" / "flora.json"
OUT_DIR = ROOT / "02_Print_Ready"
PREV_DIR = ROOT / "03_Previews"

DPI = base.DPI
TRIM_W, TRIM_H, BLEED = base.TRIM_W, base.TRIM_H, base.BLEED
px, font = base.px, base.font
NAVY, GOLD, GOLD_LIGHT, RED_DEEP = base.NAVY, base.GOLD, base.GOLD_LIGHT, base.RED_DEEP
WHITE, IVORY_TEXT, INK, SLATE = base.WHITE, base.IVORY_TEXT, base.INK, base.SLATE


def render_front_flora(item: dict) -> Image.Image:
    # Delegate to the exact unified front renderer using flora SRC_DIR & Flora eyebrow
    orig_src = fauna_mod.SRC_DIR
    fauna_mod.SRC_DIR = SRC_DIR
    try:
        return fauna_mod.render_front_fauna(item, series_eyebrow="FLORA OF NUSANTARA")
    finally:
        fauna_mod.SRC_DIR = orig_src


def render_back_flora(item: dict) -> Image.Image:
    return fauna_mod.render_back_fauna(item)


def save_studio_preview(fr: Image.Image, bk: Image.Image, slug: str, idx: int) -> Path:
    s = 0.30
    f2 = fr.resize((int(fr.width * s), int(fr.height * s)), Image.LANCZOS)
    b2 = bk.resize((int(bk.width * s), int(bk.height * s)), Image.LANCZOS)
    pad, gap = 42, 36
    bg = Image.new("RGBA", (pad * 2 + f2.width + gap + b2.width, pad * 2 + f2.height + 48), (18, 28, 42, 255))

    def paste_sh(im: Image.Image, x: int, y: int):
        sh = Image.new("RGBA", (im.width + 44, im.height + 44), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([22, 22, 22 + im.width - 1, 22 + im.height - 1], fill=(0, 0, 0, 125))
        sh = sh.filter(ImageFilter.GaussianBlur(13))
        bg.alpha_composite(sh, (x - 22, y - 15))
        bg.alpha_composite(im.convert("RGBA"), (x, y))

    paste_sh(f2, pad, pad)
    paste_sh(b2, pad + f2.width + gap, pad)
    d = ImageDraw.Draw(bg)
    f_lbl = ImageFont.truetype(str(base.FONTS / "Montserrat-600.ttf"), 17)
    for lbl, x_c in (("FRONT  ·  148 × 105 MM (A6 LANDSCAPE)", pad + f2.width // 2),
                     ("BACK  ·  THE GUARDIANS OF NUSANTARA", pad + f2.width + gap + b2.width // 2)):
        tb = d.textbbox((0, 0), lbl, font=f_lbl)
        d.text((x_c - (tb[2] - tb[0]) // 2, pad + f2.height + 20), lbl, font=f_lbl, fill=(217, 198, 152))

    p = PREV_DIR / f"FloraArt_{idx:02d}_{slug}_preview.jpg"
    bg.convert("RGB").save(p, quality=92)
    return p


def build_overview_sheet(images: list[Image.Image], side_name: str) -> Path:
    """Balanced 5x2 gallery contact sheet matching 05_Mini_Art_Print_Indonesia."""
    tw, th = 680, 490
    pad, hdr = 22, 88
    n = len(images)
    row_counts = [5, n - 5] if n == 10 else [min(5, n), max(0, n - 5)]
    max_cols = max(row_counts)
    sheet_w = max_cols * tw + (max_cols + 1) * pad
    sheet_h = hdr + len(row_counts) * th + (len(row_counts) + 1) * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (12, 22, 36))
    d = ImageDraw.Draw(sheet)
    f_hdr = ImageFont.truetype(str(base.FONTS / "BebasNeue-Regular.ttf"), 48)
    title = f"MINI ART PRINT SERIES  ·  INDONESIAN FLORA ({n} BOTANICAL GUARDIANS)  ·  {side_name} OVERVIEW"
    tb = d.textbbox((0, 0), title, font=f_hdr)
    d.text(((sheet_w - (tb[2] - tb[0])) // 2, 22), title, font=f_hdr, fill=GOLD)

    idx = 0
    for r, rc in enumerate(row_counts):
        if rc <= 0:
            continue
        row_w = rc * tw + (rc - 1) * pad
        x_start = (sheet_w - row_w) // 2
        y = hdr + pad + r * (th + pad)
        for c in range(rc):
            sheet.paste(images[idx].resize((tw, th), Image.LANCZOS), (x_start + c * (tw + pad), y))
            idx += 1

    p = PREV_DIR / f"Overview_{side_name}_All_{n}_Flora.jpg"
    sheet.save(p, quality=92)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="")
    args = ap.parse_args()

    items = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PREV_DIR.mkdir(parents=True, exist_ok=True)

    pages, fronts, backs = [], [], []
    for idx, item in enumerate(items, 1):
        if args.slug and item["slug"].lower() != args.slug.lower():
            continue
        fr = render_front_flora(item).convert("RGB")
        bk = render_back_flora(item).convert("RGB")
        fr_p = OUT_DIR / f"FloraArt_{idx:02d}_{item['slug']}_FRONT_154x111mm_600dpi.png"
        bk_p = OUT_DIR / f"FloraArt_{idx:02d}_{item['slug']}_BACK_154x111mm_600dpi.png"
        fr.save(fr_p, dpi=(DPI, DPI))
        bk.save(bk_p, dpi=(DPI, DPI))
        save_studio_preview(fr, bk, item["slug"], idx)
        pages += [fr, bk]
        fronts.append(fr)
        backs.append(bk)
        print(f"[{idx:02d}/{len(items)}] rendered {item['slug']} ({item['header_mode']})")

    if pages and not args.slug:
        pdf_path = OUT_DIR / f"MiniArt_Set_Indonesia_Flora_All_{len(items)}_Cards_600dpi.pdf"
        pages[0].save(pdf_path, save_all=True, append_images=pages[1:], resolution=DPI)
        ov_f = build_overview_sheet(fronts, "FRONT")
        ov_b = build_overview_sheet(backs, "BACK")
        print("Saved PDF:", pdf_path.name)
        print("Saved Overviews:", ov_f.name, "|", ov_b.name)


if __name__ == "__main__":
    main()
