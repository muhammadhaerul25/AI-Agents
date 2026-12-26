"""
Combine all 3 Garuda 50 Mini Art Print Series into one Complete Collection:
  1. Top 10 Destinations of Indonesia (10 cards / 20 pages)
  2. Indonesian Fauna — 11 Guardians (11 cards / 22 pages)
  3. Indonesian Flora — 10 Botanical Guardians (10 cards / 20 pages)
Total: 31 Cards (62 Pages: Front & Back duplex @ 154x111 mm, 600 DPI)

Outputs in 10_Mini_Art_Print_Complete_Collection/:
  - 01_Print_Ready/MiniArt_Complete_Collection_All_31_Cards_62_Pages_600dpi.pdf  (lossless 600 DPI master PDF)
  - 02_Previews/Preview_Complete_All_31_FRONT.jpg
  - 02_Previews/Preview_Complete_All_31_BACK.jpg
  - 02_Previews/Preview_Complete_All_31_FRONT_and_BACK_All_In_One.jpg
  - 02_Previews/Preview_Catalogue_All_31_Cards_Screen.pdf (lightweight screen flipbook PDF)
"""
from __future__ import annotations

from pathlib import Path
import pikepdf
from PIL import Image, ImageDraw, ImageFont

WS = Path(r"D:\Haerul\AI-Agents-Pressmed")
OUT_ROOT = WS / "10_Mini_Art_Print_Complete_Collection"
PRINT_DIR = OUT_ROOT / "01_Print_Ready"
PREV_DIR = OUT_ROOT / "02_Previews"
FONT_DIR = WS / "02_Guardians_of_Nusantara" / "shared" / "fonts"
LOGO_PATH = WS / "01_Brand_Assets" / "Official_Assets" / "1. Assets" / "Logo Garuda 50 (Only).png"

for d in (PRINT_DIR, PREV_DIR):
    d.mkdir(parents=True, exist_ok=True)

SERIES = [
    {
        "title": "01  ·  TOP 10 WONDERS OF INDONESIA  (10 CARDS)",
        "dir": WS / "05_Mini_Art_Print_Indonesia" / "02_Print_Ready",
        "pdf": WS / "05_Mini_Art_Print_Indonesia" / "02_Print_Ready" / "MiniArt_Set_Indonesia_Top10_All_Cards_600dpi.pdf",
        "front_glob": "MiniArt_*_FRONT_*.png",
        "back_glob": "MiniArt_*_BACK_*.png",
        "rows": [5, 5],
    },
    {
        "title": "02  ·  INDONESIAN FAUNA — 11 GUARDIANS  (11 CARDS)",
        "dir": WS / "06_Mini_Art_Print_Fauna_Indonesia" / "02_Print_Ready",
        "pdf": WS / "06_Mini_Art_Print_Fauna_Indonesia" / "02_Print_Ready" / "MiniArt_Set_Indonesia_Fauna_All_11_Cards_600dpi.pdf",
        "front_glob": "FaunaArt_*_FRONT_*.png",
        "back_glob": "FaunaArt_*_BACK_*.png",
        "rows": [6, 5],
    },
    {
        "title": "03  ·  INDONESIAN FLORA — 10 BOTANICAL GUARDIANS  (10 CARDS)",
        "dir": WS / "07_Mini_Art_Print_Flora_Indonesia" / "02_Print_Ready",
        "pdf": WS / "07_Mini_Art_Print_Flora_Indonesia" / "02_Print_Ready" / "MiniArt_Set_Indonesia_Flora_All_10_Cards_600dpi.pdf",
        "front_glob": "FloraArt_*_FRONT_*.png",
        "back_glob": "FloraArt_*_BACK_*.png",
        "rows": [5, 5],
    },
]

NAVY_BG = (11, 24, 46)
NAVY_BOT = (7, 15, 30)
GOLD = (217, 164, 65)
GOLD_LIGHT = (242, 212, 134)
IVORY = (250, 248, 243)
SLATE = (180, 192, 210)


def load_font(name: str, px_size: int) -> ImageFont.FreeTypeFont:
    p = FONT_DIR / name
    if not p.exists():
        p = Path("C:/Windows/Fonts/arialbd.ttf")
    return ImageFont.truetype(str(p), px_size)


def load_crest(target_h: int) -> Image.Image:
    im = Image.open(LOGO_PATH).convert("RGB")
    w, h = im.size
    pix = im.load()
    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        for x in range(w):
            r, g, b = pix[x, y]
            mn, mx = min(r, g, b), max(r, g, b)
            sat = mx - mn
            if mn > 236 and sat < 18:
                apx[x, y] = 0
            elif mn > 210 and sat < 30:
                apx[x, y] = int(max(0, min(255, round(255 * (236 - mn) / 26.0))))
    out = im.convert("RGBA")
    out.putalpha(alpha)
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    tw = int(round(out.width * (target_h / out.height)))
    return out.resize((tw, target_h), Image.LANCZOS)


def trim_bleed(im: Image.Image) -> Image.Image:
    """Crop 3mm bleed off 154x111mm print file to show exact 148x105mm trimmed card."""
    w, h = im.size
    bx = int(round(w * (3.0 / 154.0)))
    by = int(round(h * (3.0 / 111.0)))
    return im.crop((bx, by, w - bx, h - by))


def merge_master_pdf() -> Path:
    out_pdf = PRINT_DIR / "MiniArt_Complete_Collection_All_31_Cards_62_Pages_600dpi.pdf"
    merged = pikepdf.Pdf.new()
    total_pages = 0
    for s in SERIES:
        with pikepdf.open(s["pdf"]) as src:
            merged.pages.extend(src.pages)
            total_pages += len(src.pages)
            print(f"  + Merged {s['pdf'].name} ({len(src.pages)} pages)")
    merged.save(out_pdf)
    print(f"Saved lossless 600 DPI Master PDF ({total_pages} pages): {out_pdf}")
    return out_pdf


def build_overview(side: str) -> Image.Image:
    """Build a unified, consistent-scale overview poster for FRONT or BACK across all 31 cards."""
    assert side in ("FRONT", "BACK")
    W = 4200
    card_w, card_h = 636, 451  # exact 148:105 A6 ratio, uniform across all 3 series
    gap_x, gap_y = 28, 28
    sec_hdr_h = 84
    sec_gap = 62
    header_h = 330
    footer_h = 110

    # Compute exact canvas height
    body_h = 0
    for s in SERIES:
        n_rows = len(s["rows"])
        body_h += sec_hdr_h + n_rows * card_h + (n_rows - 1) * gap_y + sec_gap
    H = header_h + body_h + footer_h

    canvas = Image.new("RGBA", (W, H), NAVY_BG + (255,))
    draw = ImageDraw.Draw(canvas)
    for y in range(H):
        t = y / float(H - 1)
        c = tuple(int(round(NAVY_BG[i] * (1 - t) + NAVY_BOT[i] * t)) for i in range(3))
        draw.line([(0, y), (W, y)], fill=c + (255,))

    # Outer luxury gold border
    m = 36
    draw.rounded_rectangle([m, m, W - m, H - m], radius=24, outline=GOLD + (165,), width=3)

    # Header crest & typography
    cx = W // 2
    crest = load_crest(94)
    canvas.alpha_composite(crest, (cx - crest.width // 2, 66))

    f_ey = load_font("Montserrat-700.ttf", 28)
    f_title = load_font("BebasNeue-Regular.ttf", 92)
    f_sub = load_font("Montserrat-600.ttf", 26)
    f_sec = load_font("BebasNeue-Regular.ttf", 48)
    f_foot = load_font("Montserrat-600.ttf", 24)

    def draw_center(y_pos: int, txt: str, fnt: ImageFont.FreeTypeFont, col: tuple):
        bb = draw.textbbox((0, 0), txt, font=fnt)
        tw = bb[2] - bb[0]
        draw.text((cx - tw // 2, y_pos), txt, font=fnt, fill=col)

    draw_center(172, "THE GUARDIANS OF NUSANTARA  ·  50th SSEAYP 2027", f_ey, GOLD_LIGHT)
    draw_center(208, f"MINI ART PRINT COMPLETE COLLECTION — {side} OVERVIEW (31 CARDS)", f_title, IVORY)
    draw_center(302, "TOP 10 DESTINATIONS  ·  11 INDONESIAN FAUNA  ·  10 INDONESIAN FLORA  ·  A6 (148 × 105 mm) @ 600 DPI", f_sub, GOLD)

    cur_y = header_h + 24
    glob_key = "front_glob" if side == "FRONT" else "back_glob"

    for s in SERIES:
        files = sorted(s["dir"].glob(s[glob_key]))
        # Section divider + title
        draw.line([(96, cur_y + 28), (W - 96, cur_y + 28)], fill=GOLD + (95,), width=2)
        bb = draw.textbbox((0, 0), s["title"], font=f_sec)
        tw = bb[2] - bb[0]
        pad_box = 28
        draw.rectangle([cx - tw // 2 - pad_box, cur_y, cx + tw // 2 + pad_box, cur_y + 56], fill=NAVY_BG + (255,))
        draw.text((cx - tw // 2, cur_y + 2), s["title"], font=f_sec, fill=GOLD_LIGHT)
        cur_y += sec_hdr_h

        idx = 0
        for r_count in s["rows"]:
            row_files = files[idx : idx + r_count]
            idx += r_count
            row_w = len(row_files) * card_w + max(0, len(row_files) - 1) * gap_x
            x0 = (W - row_w) // 2
            for ci, fp in enumerate(row_files):
                im = trim_bleed(Image.open(fp).convert("RGB")).resize((card_w, card_h), Image.LANCZOS)
                px_x = x0 + ci * (card_w + gap_x)
                # Subtle drop shadow frame
                draw.rectangle([px_x + 5, cur_y + 6, px_x + card_w + 5, cur_y + card_h + 6], fill=(3, 7, 16, 170))
                canvas.paste(im.convert("RGBA"), (px_x, cur_y))
                draw.rectangle([px_x, cur_y, px_x + card_w, cur_y + card_h], outline=GOLD + (110,), width=2)
            cur_y += card_h + gap_y

        cur_y += sec_gap - gap_y

    # Footer
    draw_center(H - 80, "GARUDA 50  ·  INDONESIA CONTINGENT  ·  COMPLETE 31-CARD MINI ART PRINT COLLECTION (62 PAGES PRINT-READY)", f_foot, SLATE)

    rgb = canvas.convert("RGB")
    out_jpg = PREV_DIR / f"Preview_Complete_All_31_{side}.jpg"
    rgb.save(out_jpg, "JPEG", quality=92)
    print(f"Saved {out_jpg} ({rgb.size})")
    return rgb


def build_all_in_one_preview(front_im: Image.Image, back_im: Image.Image) -> Path:
    """Stack FRONT and BACK overviews cleanly into one single unified preview JPG."""
    target_w = 2800
    f_s = front_im.resize((target_w, int(round(front_im.height * target_w / front_im.width))), Image.LANCZOS)
    b_s = back_im.resize((target_w, int(round(back_im.height * target_w / back_im.width))), Image.LANCZOS)
    gap = 24
    comb = Image.new("RGB", (target_w, f_s.height + b_s.height + gap), NAVY_BG)
    comb.paste(f_s, (0, 0))
    comb.paste(b_s, (0, f_s.height + gap))
    out = PREV_DIR / "Preview_Complete_All_31_FRONT_and_BACK_All_In_One.jpg"
    comb.save(out, "JPEG", quality=90)
    print(f"Saved All-in-One Preview: {out} ({comb.size})")
    return out


def build_screen_catalogue_pdf() -> Path:
    """Create a lightweight screen-ready 62-page PDF (~180 DPI trimmed) for quick browsing on mobile/desktop."""
    pages: list[Image.Image] = []
    for s in SERIES:
        fronts = sorted(s["dir"].glob(s["front_glob"]))
        backs = sorted(s["dir"].glob(s["back_glob"]))
        for f_p, b_p in zip(fronts, backs):
            for p in (f_p, b_p):
                im = trim_bleed(Image.open(p).convert("RGB")).resize((1184, 840), Image.LANCZOS)
                pages.append(im)
    out_pdf = PREV_DIR / "Preview_Catalogue_All_31_Cards_62_Pages_Screen.pdf"
    pages[0].save(out_pdf, "PDF", resolution=200, save_all=True, append_images=pages[1:])
    print(f"Saved lightweight screen catalogue PDF ({len(pages)} pages): {out_pdf}")
    return out_pdf


def main():
    print("1. Merging lossless 600 DPI Master Print-Ready PDF...")
    merge_master_pdf()
    print("2. Building unified FRONT & BACK master overview posters...")
    front_im = build_overview("FRONT")
    back_im = build_overview("BACK")
    print("3. Building single All-in-One FRONT + BACK showcase image...")
    build_all_in_one_preview(front_im, back_im)
    print("4. Building lightweight 62-page screen preview PDF...")
    build_screen_catalogue_pdf()
    print("ALL DONE!")


if __name__ == "__main__":
    main()
