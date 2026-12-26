"""
Build 2 Print-Ready A4 Kiss-Cut Pixar 3D Collectible Sticker Sheets
  - Sheet 01: Male Delegates (11 Garuda 50 delegates)
  - Sheet 02: Female Delegates (10 Garuda 50 delegates)
Plus individual transparent die-cut PNGs & magenta kiss-cut contour PDFs.

Run:
    python build_sticker_sheets.py
"""
from __future__ import annotations
import math
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(r"D:\Haerul\AI-Agents-Pressmed\09_Sticker_Pixar_Garuda50")
CHAR_DIR = ROOT / "01_Pixar_Characters"
PRINT_DIR = ROOT / "02_Print_Ready"
INDIV_DIR = PRINT_DIR / "01_Individual_DieCut_PNGs"
PREV_DIR = ROOT / "03_Previews"
FONT_DIR = Path(r"D:\Haerul\AI-Agents-Pressmed\05_Mini_Art_Print_Indonesia\fonts")
GARUDA_LOGO_PATH = Path(r"D:\Haerul\AI-Agents-Pressmed\01_Brand_Assets\Official_Assets\1. Assets\Logo Garuda 50 (Only).png")

for d in (PRINT_DIR, INDIV_DIR, PREV_DIR):
    d.mkdir(parents=True, exist_ok=True)

# A4 Print Sheet @ 300 DPI + 3 mm bleed
DPI = 300
TRIM_W_MM, TRIM_H_MM = 210.0, 297.0
BLEED_MM = 3.0

def px(mm: float) -> int:
    return int(round(mm * DPI / 25.4))

NAVY_DARK = (11, 24, 46)
NAVY = (18, 38, 72)
GOLD = (217, 164, 65)
GOLD_LIGHT = (242, 212, 134)
RED_DEEP = (168, 28, 36)
CREAM = (248, 244, 236)
MAGENTA_CUT = (236, 0, 140)

MALE_ROSTER = [
    ("M01_Aceh_Abdullah.png", "ACEH", "Abdullah"),
    ("M02_North_Sumatra_Ainal.png", "NORTH SUMATRA", "Ainal"),
    ("M03_Riau_Islands_Awrel.png", "RIAU ISLANDS", "Awrel"),
    ("M04_Jambi_Ridho.png", "JAMBI", "Ridho"),
    ("M05_Jakarta_Bintang.png", "JAKARTA", "Bintang"),
    ("M06_Banten_Ricky.png", "BANTEN", "Ricky"),
    ("M07_East_Java_Fiki.png", "EAST JAVA", "Fiki"),
    ("M08_South_Kalimantan_Gastin.png", "SOUTH KALIMANTAN", "Gastin"),
    ("M09_West_Sulawesi_Haerul.png", "WEST SULAWESI", "Haerul"),
    ("M10_Southeast_Sulawesi_Naufal.png", "SOUTHEAST SULAWESI", "Naufal"),
    ("M11_National_Leader_Ery.png", "NATIONAL LEADER", "Ery Yudha"),
]

FEMALE_ROSTER = [
    ("F01_South_Sumatra_Andini.png", "SOUTH SUMATRA", "Andini"),
    ("F02_Bengkulu_Suri.png", "BENGKULU", "Suri"),
    ("F03_Lampung_Afifah.png", "LAMPUNG", "Afifah"),
    ("F04_West_Java_Giany.png", "WEST JAVA", "Giany"),
    ("F05_Central_Kalimantan_Avillia.png", "CENTRAL KALIMANTAN", "Avillia"),
    ("F06_East_Kalimantan_Hafizha.png", "EAST KALIMANTAN", "Hafizha"),
    ("F07_South_Sulawesi_Khodijah.png", "SOUTH SULAWESI", "Khodijah"),
    ("F08_East_Nusa_Tenggara_Ecy.png", "EAST NUSA TENGGARA", "Ecy"),
    ("F09_North_Maluku_Nadia.png", "NORTH MALUKU", "Nadia"),
    ("F10_Papua_Jesica.png", "PAPUA", "Jesica"),
]

def load_font(name: str, mm_size: float) -> ImageFont.FreeTypeFont:
    p = FONT_DIR / name
    if not p.exists():
        p = Path("C:/Windows/Fonts/arialbd.ttf")
    return ImageFont.truetype(str(p), max(10, px(mm_size)))


def load_garuda50_crest() -> Image.Image:
    im = Image.open(GARUDA_LOGO_PATH).convert("RGB")
    w, h = im.size
    pix = im.load()
    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        for x in range(w):
            r, g, b = pix[x, y]
            mn = min(r, g, b)
            mx = max(r, g, b)
            sat = mx - mn
            if mn > 236 and sat < 18:
                apx[x, y] = 0
            elif mn > 210 and sat < 30:
                t = (236 - mn) / 26.0
                apx[x, y] = int(max(0, min(255, round(255 * t))))
    out = im.convert("RGBA")
    out.putalpha(alpha)
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out


def cutout_white_bg(im_rgb: Image.Image) -> Image.Image:
    """
    Clean border-seeded flood-fill background removal for pure white (#FFFFFF) Pixar renders,
    preserving white shirt collars/accents inside the character silhouette!
    """
    w, h = im_rgb.size
    pix = im_rgb.load()
    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def is_bg_pixel(r: int, g: int, b: int) -> bool:
        return r > 236 and g > 236 and b > 236 and (max(r, g, b) - min(r, g, b)) < 16

    for x in range(w):
        for y in (0, h - 1):
            idx = y * w + x
            if not visited[idx] and is_bg_pixel(*pix[x, y]):
                visited[idx] = 1
                bg[idx] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            idx = y * w + x
            if not visited[idx] and is_bg_pixel(*pix[x, y]):
                visited[idx] = 1
                bg[idx] = 1
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_bg_pixel(*pix[nx, ny]):
                        bg[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        row_off = y * w
        for x in range(w):
            if bg[row_off + x]:
                apx[x, y] = 0

    # Slight 1px anti-alias feather on cutout edge
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=0.7))
    rgba = im_rgb.convert("RGBA")
    rgba.putalpha(alpha)
    bbox = rgba.getbbox()
    return rgba.crop(bbox) if bbox else rgba


def make_diecut_sticker(char_rgba: Image.Image, target_h_px: int, border_px: int = 24) -> tuple[Image.Image, Image.Image]:
    """
    Scale character to target_h_px, add a crisp smooth white die-cut sticker border,
    and return (sticker_rgba, silhouette_mask_L) for cutline generation.
    """
    cw, ch = char_rgba.size
    inner_h = max(10, target_h_px - 2 * border_px)
    scale = inner_h / float(ch)
    nw = max(10, int(round(cw * scale)))
    nh = inner_h
    resized = char_rgba.resize((nw, nh), Image.LANCZOS)

    pad = border_px + 10
    W, H = nw + 2 * pad, nh + 2 * pad
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    base.paste(resized, (pad, pad))

    # Build smooth dilated white sticker border
    a = base.split()[3]
    # Threshold to solid silhouette, blur smoothly, threshold back for organic die-cut contour
    solid = a.point(lambda v: 255 if v > 80 else 0)
    # Multi-pass max filter + gaussian smooth gives ultra-smooth rounded sticker contour
    dil = solid
    steps = max(1, border_px // 4)
    for _ in range(steps):
        dil = dil.filter(ImageFilter.MaxFilter(9))
    dil = dil.filter(ImageFilter.GaussianBlur(radius=max(2, border_px // 5)))
    contour = dil.point(lambda v: 255 if v > 95 else 0)
    contour_aa = contour.filter(ImageFilter.GaussianBlur(radius=0.8))

    white_layer = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    white_layer.putalpha(contour_aa)
    sticker = Image.alpha_composite(white_layer, base)
    return sticker, contour


def render_sheet(sheet_title: str, subtitle: str, roster: list[tuple[str, str, str]],
                 out_stem: str, accent_col: tuple[int, int, int]) -> Path | None:
    W = px(TRIM_W_MM + 2 * BLEED_MM)
    H = px(TRIM_H_MM + 2 * BLEED_MM)
    B = px(BLEED_MM)
    cx = W // 2

    # Clean ink-saving pure white backdrop
    sheet = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    draw = ImageDraw.Draw(sheet)

    # Cutline canvas (pure white with magenta contour lines for print-shop plotter)
    cut_sheet = Image.new("RGB", (W, H), (255, 255, 255))
    cut_draw = ImageDraw.Draw(cut_sheet)

    GOLD_DARK = (168, 120, 32)
    SLATE_DARK = (68, 78, 94)
    SLATE_MUTED = (115, 124, 138)
    BORDER_GRAY = (210, 215, 224)

    # Subtle outer frame inside A4 trim
    m = B + px(6.5)
    draw.rounded_rectangle([m, m, W - m, H - m], radius=px(4.0), outline=GOLD + (210,), width=max(2, px(0.4)))

    # Header: Garuda 50 Crest + Title
    crest = load_garuda50_crest()
    ch_px = px(13.0)
    cw_px = int(round(crest.width * (ch_px / crest.height)))
    crest_s = crest.resize((cw_px, ch_px), Image.LANCZOS)
    sheet.alpha_composite(crest_s, (cx - cw_px // 2, B + px(9.5)))

    f_ey = load_font("Montserrat-700.ttf", 2.4)
    f_title = load_font("BebasNeue-Regular.ttf", 9.8)
    f_sub = load_font("Montserrat-600.ttf", 2.6)
    f_lbl = load_font("Montserrat-700.ttf", 2.15)
    f_name = load_font("Montserrat-600.ttf", 1.9)

    def draw_center(d: ImageDraw.ImageDraw, y_mm: float, txt: str, fnt: ImageFont.FreeTypeFont, col: tuple):
        bb = d.textbbox((0, 0), txt, font=fnt)
        tw = bb[2] - bb[0]
        d.text((cx - tw // 2, B + px(y_mm)), txt, font=fnt, fill=col)

    draw_center(draw, 24.5, "THE GUARDIANS OF NUSANTARA  ·  50th SSEAYP 2027", f_ey, GOLD_DARK)
    draw_center(draw, 29.0, sheet_title, f_title, accent_col)
    draw_center(draw, 40.5, subtitle, f_sub, GOLD_DARK)

    # Subtle gold header divider line
    draw.line([(B + px(24), B + px(46.2)), (W - B - px(24), B + px(46.2))], fill=GOLD + (200,), width=max(1, px(0.3)))

    # Layout grid: 11 items -> rows of 4, 4, 3; 10 items -> rows of 4, 3, 3 (generous 68mm tall stickers!)
    n = len(roster)
    if n == 11:
        row_splits = [roster[0:4], roster[4:8], roster[8:11]]
    else:
        row_splits = [roster[0:4], roster[4:7], roster[7:10]]

    top_y = B + px(51.0)
    bot_y = H - B - px(16.0)
    row_h = (bot_y - top_y) // len(row_splits)
    sticker_h_px = int(row_h * 0.84)
    border_px = px(2.5)

    present_count = 0
    for r_idx, row_items in enumerate(row_splits):
        cols = len(row_items)
        usable_w = W - 2 * (B + px(11.0))
        cell_w = usable_w // cols
        x_start = B + px(11.0)
        cy_row = top_y + r_idx * row_h

        for c_idx, (fname, prov, short_name) in enumerate(row_items):
            cell_cx = x_start + c_idx * cell_w + cell_w // 2
            p = CHAR_DIR / fname
            if p.exists():
                present_count += 1
                raw = Image.open(p).convert("RGB")
                cutout = cutout_white_bg(raw)
                sticker, contour = make_diecut_sticker(cutout, sticker_h_px, border_px=border_px)

                # Save individual transparent die-cut PNG (bonus!)
                indiv_path = INDIV_DIR / fname.replace(".png", "_DieCut.png")
                sticker.save(indiv_path, "PNG", dpi=(DPI, DPI))

                # Subtle kiss-cut guide hairline + ultra-light drop shadow so white die-cut border pops cleanly on white sheet
                sw, sh = sticker.size
                sx = cell_cx - sw // 2
                sy = cy_row + (int(row_h * 0.86) - sh) // 2

                sh_layer = Image.new("RGBA", (sw + 20, sh + 20), (0, 0, 0, 0))
                sh_alpha = contour.point(lambda v: 42 if v > 0 else 0)
                sh_fill = Image.new("RGBA", (sw, sh), (30, 40, 60, 255))
                sh_fill.putalpha(sh_alpha)
                sh_layer.paste(sh_fill, (10, 12))
                sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=5))
                sheet.alpha_composite(sh_layer, (sx - 10, sy - 10))
                sheet.alpha_composite(sticker, (sx, sy))

                # Subtle light-gray kiss-cut contour hairline around white sticker border
                edge = contour.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))
                m_mask = edge.point(lambda v: 255 if v > 60 else 0)
                guide = Image.new("RGBA", (sw, sh), BORDER_GRAY + (255,))
                guide.putalpha(m_mask)
                sheet.alpha_composite(guide, (sx, sy))

                # Draw 2px magenta kiss-cut contour onto cut_sheet
                mag = Image.new("RGB", (sw, sh), MAGENTA_CUT)
                cut_sheet.paste(mag, (sx, sy), m_mask)
            else:
                # Clean light placeholder while awaiting quota reset
                ph_w, ph_h = int(cell_w * 0.72), int(sticker_h_px * 0.85)
                px0, py0 = cell_cx - ph_w // 2, cy_row + (int(row_h * 0.86) - ph_h) // 2
                draw.rounded_rectangle([px0, py0, px0 + ph_w, py0 + ph_h], radius=px(4),
                                       outline=GOLD + (180,), width=2)
                bb = draw.textbbox((0, 0), "PENDING", font=f_lbl)
                draw.text((cell_cx - (bb[2] - bb[0]) // 2, py0 + ph_h // 2 - 12), "PENDING",
                          font=f_lbl, fill=GOLD_DARK)

            # Province & Delegate Name beneath sticker
            ly = cy_row + int(row_h * 0.87)
            bb1 = draw.textbbox((0, 0), prov, font=f_lbl)
            draw.text((cell_cx - (bb1[2] - bb1[0]) // 2, ly), prov, font=f_lbl, fill=accent_col)
            bb2 = draw.textbbox((0, 0), short_name, font=f_name)
            draw.text((cell_cx - (bb2[2] - bb2[0]) // 2, ly + px(3.0)), short_name, font=f_name, fill=SLATE_DARK)

    # Footer
    draw_center(draw, TRIM_H_MM - 11.5, "GARUDA 50  ·  INDONESIA CONTINGENT  ·  KISS-CUT VINYL STICKER SHEET (A4)", f_name, SLATE_MUTED)

    out_png = PRINT_DIR / f"{out_stem}_A4_300dpi.png"
    out_pdf = PRINT_DIR / f"{out_stem}_A4_300dpi.pdf"
    cut_pdf = PRINT_DIR / f"{out_stem}_CUTLINE_A4.pdf"
    prev_jpg = PREV_DIR / f"Preview_{out_stem}.jpg"

    rgb = sheet.convert("RGB")
    rgb.save(out_png, "PNG", dpi=(DPI, DPI))
    rgb.save(out_pdf, "PDF", resolution=DPI)
    cut_sheet.save(cut_pdf, "PDF", resolution=DPI)
    rgb.resize((1240, 1754), Image.LANCZOS).save(prev_jpg, "JPEG", quality=92)
    print(f"Built {out_stem}: {present_count}/{n} characters rendered -> {prev_jpg}")
    return out_pdf


def main():
    p1 = render_sheet(
        "GARUDA 50 MALE DELEGATES",
        "PIXAR 3D COLLECTIBLE STICKER EDITION  ·  11 CHARACTERS",
        MALE_ROSTER,
        "Sticker_Sheet_01_Male_Delegates",
        accent_col=(18, 38, 72),
    )
    p2 = render_sheet(
        "GARUDA 50 FEMALE DELEGATES",
        "PIXAR 3D COLLECTIBLE STICKER EDITION  ·  10 CHARACTERS",
        FEMALE_ROSTER,
        "Sticker_Sheet_02_Female_Delegates",
        accent_col=(118, 26, 52),
    )
    # Combined 2-page A4 PDF
    im1 = Image.open(PRINT_DIR / "Sticker_Sheet_01_Male_Delegates_A4_300dpi.png").convert("RGB")
    im2 = Image.open(PRINT_DIR / "Sticker_Sheet_02_Female_Delegates_A4_300dpi.png").convert("RGB")
    comb = PRINT_DIR / "Sticker_Sheets_Both_Male_Female_Garuda50_A4_300dpi.pdf"
    im1.save(comb, "PDF", resolution=DPI, save_all=True, append_images=[im2])
    print("Saved combined 2-page PDF:", comb)


if __name__ == "__main__":
    main()
