"""
Build Banten Heritage Assets (12 Banten — Ricky Mushoffa — Fauna Rhinoceros sondaicus / Badak Jawa):
  1. badak_jawa_hero_plate.png            : Crisp transparent cutout of 19th-c style zoological plate Rhinoceros sondaicus
  2. banten_bg_masjid_agung_color.png     : Feathered Menara Masjid Agung Banten fallback
  3. banten_bg_kaibon_color.png           : Feathered Keraton Kaibon Banten fallback
  4. banten_wastra_batik_banten_real.png  : Seamless royal-blue & deep-navy Batik Banten capsule ribbon (1360x164)
  5. banten_wastra_watermark.png          : Crisp 2x Deep-Navy Batik Banten Surosowan/Datulaya filigree watermark (1560x1280)
"""

import math
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

DELEGATE_DIR = Path(__file__).resolve().parents[1]
REF_DIR = DELEGATE_DIR / "references"
RAW_DIR = DELEGATE_DIR / "raw"
OUT_DIR = DELEGATE_DIR / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_feathered_real_landmark(im: Image.Image, target_w: int = 2200) -> Image.Image:
    im = im.convert("RGB")
    ratio = target_w / im.width
    im = im.resize((target_w, int(im.height * ratio)), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = ImageEnhance.Color(im).enhance(1.10)
    w, h = im.size
    mask = Image.new("L", (w, h), 0)
    mx, my = int(w * 0.17), int(h * 0.17)
    ImageDraw.Draw(mask).ellipse([mx, my, w - mx, h - my], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=max(65, int(min(w, h) * 0.11))))
    md = ImageDraw.Draw(mask)
    for b_i in range(8):
        md.rectangle([b_i, b_i, w - 1 - b_i, h - 1 - b_i], outline=0)
    rgba = im.convert("RGBA")
    rgba.putalpha(mask)
    return rgba


def build_badak_jawa_hero() -> Image.Image:
    im = Image.open(REF_DIR / "badak_jawa_plate.jpg").convert("RGB")
    w, h = im.size
    px = im.load()

    def is_white_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        return lum >= 234 and sat <= 18

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_white_bg(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)

    # Also seed enclosed pure-white spaces between the rhinoceros legs & tropical fern fronds
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            r, g, b = px[x, y]
            if (r + g + b) / 3.0 >= 244 and (max(r, g, b) - min(r, g, b)) <= 10:
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_white_bg(nx, ny):
                        bg[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0
            else:
                r, g, b = px[x, y]
                lum = (r + g + b) / 3.0
                sat = max(r, g, b) - min(r, g, b)
                if lum > 226 and sat < 18:
                    apx[x, y] = int(max(0, min(255, (244 - lum) * (255.0 / 18.0))))

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgb = ImageEnhance.Color(im).enhance(1.10)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.06)
    rgba = rgb.convert("RGBA")
    rgba.putalpha(alpha)

    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    target_w = 2150
    target_h = int(rgba.height * target_w / rgba.width)
    rgba = rgba.resize((target_w, target_h), Image.Resampling.LANCZOS)

    out_p = OUT_DIR / "badak_jawa_hero_plate.png"
    rgba.save(out_p, "PNG")
    print(f"Saved Badak Jawa (Rhinoceros sondaicus) hero cutout: {rgba.size} -> {out_p.name}")
    return rgba


def build_banten_wastra_ribbon() -> Image.Image:
    """Seamless 1360x164 royal-blue & deep-navy Batik Banten capsule ribbon from Ricky's Batik Banten shirt."""
    im = ImageOps.exif_transpose(Image.open(RAW_DIR / "Half body - samping.png")).convert("RGB")
    w, h = im.size
    # Crisp unobstructed royal-blue & deep-navy Batik Banten panel on viewer-left torso (trimmed clear of sleeve seam)
    swatch = im.crop((int(w * 0.305), int(h * 0.46), int(w * 0.435), int(h * 0.72)))
    swatch = swatch.rotate(90, expand=True)
    swatch = ImageEnhance.Color(swatch).enhance(1.16)
    swatch = ImageEnhance.Contrast(swatch).enhance(1.14)

    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120
    tile_w = max(160, int(swatch.width * rib_h / swatch.height))
    tile = swatch.resize((tile_w, rib_h), Image.Resampling.LANCZOS).convert("RGBA")

    blend_w = min(46, tile_w // 3)
    band = Image.new("RGBA", (rib_w, rib_h), (0, 0, 0, 255))
    x_pos = 0
    first = True
    while x_pos < rib_w:
        part = tile.copy()
        if not first:
            am = Image.new("L", part.size, 255)
            ap = am.load()
            for bx in range(blend_w):
                t = bx / max(1, blend_w - 1)
                a_val = int(round(255 * (t * t * (3.0 - 2.0 * t))))
                for by in range(rib_h):
                    ap[bx, by] = a_val
            part.putalpha(am)
        band.alpha_composite(part, (x_pos, 0))
        x_pos += tile_w - blend_w
        first = False

    rmask = Image.new("L", (rib_w, rib_h), 0)
    ImageDraw.Draw(rmask).rounded_rectangle([0, 0, rib_w - 1, rib_h - 1], radius=rib_h // 2, fill=255)
    band.putalpha(rmask)

    out = Image.new("RGBA", (w_out, h_out), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    navy, gold, white = (18, 59, 93, 255), (217, 164, 65, 255), (255, 255, 255, 255)
    ox, oy = (w_out - rib_w) // 2, (h_out - rib_h) // 2
    d.rounded_rectangle([ox - 8, oy - 8, ox + rib_w + 6, oy + rib_h + 6], radius=(rib_h + 16) // 2, fill=white, outline=gold, width=6)
    out.alpha_composite(band, (ox, oy))
    d.rounded_rectangle([ox, oy, ox + rib_w - 1, oy + rib_h - 1], radius=rib_h // 2, outline=(217, 164, 65, 225), width=4)

    cy = h_out // 2
    for side in (-1, 1):
        cx_end = (ox - 38) if side == -1 else (ox + rib_w + 38)
        d.polygon([(cx_end, cy - 18), (cx_end + 22, cy), (cx_end, cy + 18), (cx_end - 22, cy)], fill=navy, outline=gold)

    out_p = OUT_DIR / "banten_wastra_batik_banten_real.png"
    out.save(out_p, "PNG")
    print(f"Saved Batik Banten ribbon: {out.size} -> {out_p.name}")
    return out


def _draw_surosowan_rosette(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, col: int):
    """Stylized Batik Banten Surosowan/Datulaya architectural diamond-rosette motif."""
    pts_outer = []
    for k in range(8):
        ang = math.radians(k * 45)
        rad = r if (k % 2 == 0) else r * 0.56
        pts_outer.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    d.polygon(pts_outer, fill=col)
    d.polygon([
        (cx, cy - r * 0.42), (cx + r * 0.42, cy),
        (cx, cy + r * 0.42), (cx - r * 0.42, cy),
    ], fill=0)
    d.ellipse([cx - r * 0.17, cy - r * 0.17, cx + r * 0.17, cy + r * 0.17], fill=col)


def build_wastra_watermark_texture() -> Image.Image:
    out_w, out_h = 1560, 1280
    cw, ch = 4400, 4400
    c_full, c_mid, c_soft, c_fine = 255, 190, 130, 84

    sheet = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(sheet)

    band_unit, motif_pitch, band_idx = 340, 230, 0
    for base_y in range(-300, ch + 400, band_unit):
        by = base_y + 85
        stagger = (motif_pitch // 2) if (band_idx % 2 == 1) else 0
        col_m = c_full if (band_idx % 2 == 0) else c_mid
        for bx in range(-motif_pitch + stagger, cw + motif_pitch, motif_pitch):
            _draw_surosowan_rosette(d, bx, by, r=56, col=col_m)
            mx = bx + motif_pitch // 2
            d.polygon([(mx, by - 14), (mx + 14, by), (mx, by + 14), (mx - 14, by)], fill=c_soft)
        # Double Batik Banten tumpal chevron border rails
        d.line([(0, by - 70), (cw, by - 70)], fill=c_fine, width=3)
        d.line([(0, by + 70), (cw, by + 70)], fill=c_fine, width=3)

        sy = base_y + 245
        zig = []
        step = 58
        for xi, x in enumerate(range(0, cw + step, step)):
            zig.append((x, sy - 20 if xi % 2 == 0 else sy + 20))
        d.line(zig, fill=c_mid, width=4)
        for xi, x in enumerate(range(0, cw + step, step)):
            if xi % 2 == 0:
                d.ellipse([x - 6, sy + 14, x + 6, sy + 26], fill=c_fine)
        band_idx += 1

    rot = sheet.rotate(44, resample=Image.Resampling.BICUBIC)
    rx0, ry0 = (rot.width - out_w * 2) // 2, (rot.height - out_h * 2) // 2
    alpha_mask = rot.crop((rx0, ry0, rx0 + out_w * 2, ry0 + out_h * 2)).resize((out_w, out_h), Image.Resampling.LANCZOS)

    rmask = Image.new("L", (out_w, out_h), 0)
    ImageDraw.Draw(rmask).ellipse([int(out_w * 0.08), int(out_h * 0.08), int(out_w * 0.92), int(out_h * 0.92)], fill=255)
    rmask = rmask.filter(ImageFilter.GaussianBlur(135))
    rm_px, apx = rmask.load(), alpha_mask.load()
    for y in range(out_h):
        for x in range(out_w):
            apx[x, y] = int(apx[x, y] * (rm_px[x, y] / 255.0))

    wm = Image.new("RGBA", (out_w, out_h), (18, 59, 93, 255))
    wm.putalpha(alpha_mask)
    out_p = OUT_DIR / "banten_wastra_watermark.png"
    wm.save(out_p, "PNG")
    print(f"Saved Banten Surosowan watermark: {wm.size} -> {out_p.name}")
    return wm


def main():
    hero = build_badak_jawa_hero()
    make_feathered_real_landmark(Image.open(REF_DIR / "menara_masjid_agung_banten.jpg")).save(OUT_DIR / "banten_bg_masjid_agung_color.png")
    make_feathered_real_landmark(Image.open(REF_DIR / "keraton_kaibon_banten.jpg")).save(OUT_DIR / "banten_bg_kaibon_color.png")
    rib = build_banten_wastra_ribbon()
    build_wastra_watermark_texture()

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    ih = hero.resize((900, int(hero.height * 900 / hero.width)), Image.Resampling.LANCZOS)
    ir = rib.resize((int(rib.width * 110 / rib.height), 110), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (max(ih.width, ir.width) + 80, ih.height + ir.height + 100), (18, 59, 93, 255))
    qa.alpha_composite(ih, ((qa.width - ih.width) // 2, 30))
    qa.alpha_composite(ir, ((qa.width - ir.width) // 2, ih.height + 60))
    qa.convert("RGB").save(scratch / "qa_banten_hero_wastra.jpg", quality=93)
    print("All 5 Banten assets built!")


if __name__ == "__main__":
    main()
