"""
Build Aceh Heritage Assets (20 Aceh — Abdullah Antoni — Fauna Elephas maximus sumatranus / Gajah Sumatera):
  1. gajah_sumatera_hero_plate.png        : Crisp transparent cutout of 19th-c style zoological plate Elephas maximus sumatranus
  2. aceh_bg_baiturrahman_color.png       : Feathered Masjid Raya Baiturrahman Banda Aceh fallback
  3. aceh_bg_rumoh_aceh_color.png         : Feathered Rumoh Aceh / Museum Aceh fallback
  4. aceh_wastra_kerawang_aceh_real.png   : Seamless gold-maroon-slate Batik Aceh capsule ribbon (1360x164)
  5. aceh_wastra_watermark.png            : Crisp 2x Deep-Navy Pinto Aceh & Kerawang Gayo filigree watermark (1560x1280)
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


def build_gajah_sumatera_hero() -> Image.Image:
    im = Image.open(REF_DIR / "gajah_sumatera_plate.jpg").convert("RGB")
    w, h = im.size
    px = im.load()

    def is_white_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        # Warm ivory tusks have sat >= 20 (r > b + 20), so sat <= 14 protects tusks 100%
        return lum >= 236 and sat <= 14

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

    # Seed enclosed pure-white spaces strictly between the elephant's legs & ferns (below y=0.56 so tusks are 100% solid!)
    for y in range(int(h * 0.56), int(h * 0.85), 4):
        for x in range(int(w * 0.24), int(w * 0.85), 4):
            r, g, b = px[x, y]
            if (r + g + b) / 3.0 >= 245 and (max(r, g, b) - min(r, g, b)) <= 8:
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
                # Only soften edge anti-aliasing below y=0.55 (never punch highlights inside ivory tusks!)
                if y > int(h * 0.58):
                    r, g, b = px[x, y]
                    lum = (r + g + b) / 3.0
                    sat = max(r, g, b) - min(r, g, b)
                    if lum > 232 and sat < 12:
                        apx[x, y] = int(max(0, min(255, (246 - lum) * (255.0 / 14.0))))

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

    out_p = OUT_DIR / "gajah_sumatera_hero_plate.png"
    rgba.save(out_p, "PNG")
    print(f"Saved Gajah Sumatera (Elephas maximus sumatranus) hero cutout: {rgba.size} -> {out_p.name}")
    return rgba


def build_aceh_wastra_ribbon() -> Image.Image:
    """Seamless 1360x164 ornate ochre-gold, maroon & slate Batik Aceh capsule ribbon from Abdullah's Batik shirt."""
    im = ImageOps.exif_transpose(Image.open(RAW_DIR / "IMG_5158.JPG")).convert("RGB")
    w, h = im.size
    # Rich intricate gold-maroon-slate Batik Aceh panel across mid-torso (flat, ultra-crisp DSLR)
    swatch = im.crop((int(w * 0.40), int(h * 0.56), int(w * 0.68), int(h * 0.68)))
    swatch = ImageEnhance.Color(swatch).enhance(1.18)
    swatch = ImageEnhance.Contrast(swatch).enhance(1.14)

    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120
    tile_w = max(180, int(swatch.width * rib_h / swatch.height))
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

    out_p = OUT_DIR / "aceh_wastra_kerawang_aceh_real.png"
    out.save(out_p, "PNG")
    print(f"Saved Batik Aceh ribbon: {out.size} -> {out_p.name}")
    return out


def _draw_pinto_aceh(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, col: int):
    """Stylized Pinto Aceh / Kerawang Gayo geometric arch-and-scroll diamond motif."""
    d.polygon([
        (cx, cy - r), (cx + r * 0.72, cy - r * 0.22),
        (cx + r * 0.50, cy + r * 0.85), (cx, cy + r * 0.55),
        (cx - r * 0.50, cy + r * 0.85), (cx - r * 0.72, cy - r * 0.22),
    ], fill=col)
    d.polygon([
        (cx, cy - r * 0.52), (cx + r * 0.34, cy),
        (cx, cy + r * 0.36), (cx - r * 0.34, cy),
    ], fill=0)
    d.ellipse([cx - r * 0.14, cy - r * 0.14, cx + r * 0.14, cy + r * 0.14], fill=col)


def build_wastra_watermark_texture() -> Image.Image:
    out_w, out_h = 1560, 1280
    cw, ch = 4400, 4400
    c_full, c_mid, c_soft, c_fine = 255, 190, 130, 86

    sheet = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(sheet)

    band_unit, motif_pitch, band_idx = 340, 230, 0
    for base_y in range(-300, ch + 400, band_unit):
        by = base_y + 85
        stagger = (motif_pitch // 2) if (band_idx % 2 == 1) else 0
        col_m = c_full if (band_idx % 2 == 0) else c_mid
        for bx in range(-motif_pitch + stagger, cw + motif_pitch, motif_pitch):
            _draw_pinto_aceh(d, bx, by, r=54, col=col_m)
            mx = bx + motif_pitch // 2
            d.ellipse([mx - 9, by - 9, mx + 9, by + 9], fill=c_soft)
        d.line([(0, by - 68), (cw, by - 68)], fill=c_fine, width=3)
        d.line([(0, by + 68), (cw, by + 68)], fill=c_fine, width=3)

        # Emun Berangkat (Kerawang Gayo rolling cloud scroll)
        sy = base_y + 245
        pts = [(x, sy + math.sin((x / 120.0) * math.pi) * 22.0) for x in range(0, cw + 16, 16)]
        d.line(pts, fill=c_mid, width=5)
        for x in range(60, cw, 120):
            d.ellipse([x - 6, sy - 30, x + 6, sy - 18], fill=c_fine)
            d.ellipse([x - 6, sy + 18, x + 6, sy + 30], fill=c_fine)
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
    out_p = OUT_DIR / "aceh_wastra_watermark.png"
    wm.save(out_p, "PNG")
    print(f"Saved Aceh Pinto Aceh & Kerawang watermark: {wm.size} -> {out_p.name}")
    return wm


def main():
    hero = build_gajah_sumatera_hero()
    make_feathered_real_landmark(Image.open(REF_DIR / "masjid_raya_baiturrahman_aceh.jpg")).save(OUT_DIR / "aceh_bg_baiturrahman_color.png")
    make_feathered_real_landmark(Image.open(REF_DIR / "rumoh_aceh.jpg")).save(OUT_DIR / "aceh_bg_rumoh_aceh_color.png")
    rib = build_aceh_wastra_ribbon()
    build_wastra_watermark_texture()

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    ih = hero.resize((900, int(hero.height * 900 / hero.width)), Image.Resampling.LANCZOS)
    ir = rib.resize((int(rib.width * 110 / rib.height), 110), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (max(ih.width, ir.width) + 80, ih.height + ir.height + 100), (18, 59, 93, 255))
    qa.alpha_composite(ih, ((qa.width - ih.width) // 2, 30))
    qa.alpha_composite(ir, ((qa.width - ir.width) // 2, ih.height + 60))
    qa.convert("RGB").save(scratch / "qa_aceh_hero_wastra.jpg", quality=93)
    print("All 5 Aceh assets built!")


if __name__ == "__main__":
    main()
