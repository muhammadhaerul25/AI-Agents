"""
Upgraded 100% REAL-PHOTOGRAPH Bengkulu Heritage Assets (Opsi 1 Clean Cutouts):
  1. bengkulu_bg_fort_marlborough_color.png  — Richer real full-color Benteng Marlborough & Bengkulu Bay
  2. bengkulu_bg_rumah_bung_karno_color.png  — Richer real full-color Rumah Pengasingan Bung Karno Bengkulu
  3. bengkulu_heritage_dol_medallion.png     — Clean isolated editorial cutout of genuine painted Bengkulu Dol drum + label pill
  4. bengkulu_heritage_tabot_medallion.png   — Clean isolated daytime cutout of real Menara Tabot pagoda + label pill (NO black night hole!)
  5. bengkulu_wastra_batik_besurek_real.png  — Straightened seamless Deep-Emerald real Batik Besurek Bengkulu Wastra Ribbon
"""

import math
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

REF_DIR = Path(r"d:\Haerul\AI-Agents-Pressmed\Design_Guardians\references\bengkulu")
OUT_DIR = Path(r"d:\Haerul\AI-Agents-Pressmed\Design_Guardians\assets_provinces\05_Bengkulu_Rafflesia")
FONTS_DIR = Path(r"d:\Haerul\AI-Agents-Pressmed\Design_Guardians\fonts")

NAVY = (18, 59, 93, 255)
GOLD = (217, 164, 65, 255)
WHITE = (255, 255, 255, 255)


def make_feathered_real_landmark(im: Image.Image, target_w: int = 1180) -> Image.Image:
    """Keep 100% REAL natural full colors with crisp architectural contrast & smooth soft oval feathering."""
    im = im.convert("RGB")
    ratio = target_w / im.width
    im = im.resize((target_w, int(im.height * ratio)), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.04)
    im = ImageEnhance.Brightness(im).enhance(1.02)
    rgba = im.convert("RGBA")

    w, h = rgba.size
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    px, py = int(w * 0.17), int(h * 0.16)
    d.ellipse([px, py, w - px, h - py], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(max(55, int(min(w, h) * 0.10))))
    # Force outermost 6px border strictly 0 so feathered oval never shows a rectangular edge
    md = ImageDraw.Draw(mask)
    for b_i in range(6):
        md.rectangle([b_i, b_i, w - 1 - b_i, h - 1 - b_i], outline=0)
    rgba.putalpha(mask)
    return rgba


def add_editorial_object_label(obj_rgba: Image.Image, label: str, canvas_w: int = 340, canvas_h: int = 340, obj_max_h: int = 278, shadow_pad: int = 10) -> Image.Image:
    """Place an isolated clean cultural cutout above a subtle ground shadow & Garuda 50 micro-pill label (Opsi 1)."""
    ratio = min((canvas_w - 30) / obj_rgba.width, obj_max_h / obj_rgba.height)
    nw, nh = max(1, int(obj_rgba.width * ratio)), max(1, int(obj_rgba.height * ratio))
    obj_r = obj_rgba.resize((nw, nh), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    cx = canvas_w // 2

    # Soft studio floor shadow right beneath the isolated object
    sh_layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    sh_w = max(80, int(nw * 0.72))
    bot_y = obj_max_h + 4
    ImageDraw.Draw(sh_layer).ellipse([cx - sh_w // 2, bot_y - 9, cx + sh_w // 2, bot_y + 7], fill=(18, 45, 72, 68))
    sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(9))
    out.alpha_composite(sh_layer)

    ox = cx - nw // 2
    oy = bot_y - nh - shadow_pad // 2
    out.alpha_composite(obj_r, (ox, max(4, oy)))

    # Crisp Garuda 50 micro-pill label
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(str(FONTS_DIR / "Montserrat-700.ttf"), 18)
    bb = d.textbbox((0, 0), label, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    bw, bh = tw + 34, th + 15
    bx1, by1 = cx - bw // 2, canvas_h - bh - 4
    d.rounded_rectangle([bx1, by1, bx1 + bw, by1 + bh], radius=bh // 2, fill=NAVY, outline=GOLD, width=2)
    d.text((bx1 + 17 - bb[0], by1 + 7 - bb[1]), label, font=f, fill=WHITE)
    return out


def build_clean_dol_drum_cutout() -> Image.Image:
    """Extract genuine unobstructed painted Bengkulu Dol drum from real photo (bujang_gadis_bengkulu.jpg)."""
    src = Image.open(REF_DIR / "bujang_gadis_bengkulu.jpg").convert("RGB")
    w, h = src.size
    crop = src.crop((int(w * 0.63), int(h * 0.58), int(w * 0.79), int(h * 0.84)))
    # Upscale 3x with Lanczos + crisp UnsharpMask before cutting smooth contour
    S = 3
    up = crop.resize((crop.width * S, crop.height * S), Image.Resampling.LANCZOS)
    up = up.filter(ImageFilter.UnsharpMask(radius=1.2, percent=95, threshold=3))
    up = ImageEnhance.Contrast(up).enhance(1.06)
    up = ImageEnhance.Color(up).enhance(1.05)

    poly = [
        (48, 66), (68, 64), (105, 63), (145, 63), (185, 64), (218, 65), (233, 68),
        (238, 79), (242, 99), (245, 120), (249, 136), (247, 146), (244, 165),
        (240, 185), (232, 205), (218, 224), (200, 240), (183, 250),
        (177, 259), (155, 263), (120, 263), (95, 259), (90, 250),
        (73, 241), (58, 224), (47, 204), (40, 182), (37, 160), (37, 140),
        (34, 132), (38, 122), (40, 100), (44, 80),
    ]
    poly_s = [(x * S, y * S) for (x, y) in poly]
    mask = Image.new("L", up.size, 0)
    ImageDraw.Draw(mask).polygon(poly_s, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.8))

    rgba = up.convert("RGBA")
    rgba.putalpha(mask)
    bb = rgba.getbbox()
    dol_obj = rgba.crop(bb)
    return add_editorial_object_label(dol_obj, "ALAT MUSIK DOL", canvas_w=340, canvas_h=340, obj_max_h=276)


def build_clean_tabot_tower_cutout() -> Image.Image:
    """Extract clean daytime Menara Tabot pagoda from real Mengarak Tabot photo (zero night-sky black hole!)."""
    im = Image.open(REF_DIR / "mengarak_tabot.jpg").convert("RGBA")
    w, h = im.size
    crop = im.crop((int(w * 0.24), int(h * 0.06), int(w * 0.76), int(h * 0.445))).copy()
    cw, ch = crop.size
    px = crop.load()

    # Clear background radio spire at lower left before flood-fill
    for y in range(int(ch * 0.62), ch):
        for x in range(int(cw * 0.05), int(cw * 0.30)):
            r, g, b, _ = px[x, y]
            if abs(r - g) < 12 and abs(g - b) < 12 and r > 125:
                px[x, y] = (232, 234, 236, 255)

    visited = bytearray(cw * ch)
    q = deque()

    def is_sky(x, y):
        r, g, b, _ = px[x, y]
        return ((r + g + b) / 3) > 175 and (max(r, g, b) - min(r, g, b)) < 22

    for x in range(cw):
        for y in (0, ch - 1):
            if is_sky(x, y):
                visited[y * cw + x] = 1
                q.append((x, y))
    for y in range(ch):
        for x in (0, cw - 1):
            if is_sky(x, y) and not visited[y * cw + x]:
                visited[y * cw + x] = 1
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        px[cx, cy] = (0, 0, 0, 0)
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < cw and 0 <= ny < ch:
                idx = ny * cw + nx
                if not visited[idx] and is_sky(nx, ny):
                    visited[idx] = 1
                    q.append((nx, ny))

    for y in range(ch):
        for x in range(cw):
            r, g, b, a = px[x, y]
            if a > 0 and ((r + g + b) / 3) > 208 and (max(r, g, b) - min(r, g, b)) < 14:
                px[x, y] = (0, 0, 0, 0)

    for y in range(ch - 22, ch):
        fac = max(0.0, (ch - y) / 22.0)
        for x in range(cw):
            r, g, b, a = px[x, y]
            if a > 0:
                px[x, y] = (r, g, b, int(a * fac))

    # Keep only central pagoda tower (excludes side background finials)
    clean = crop.crop((int(cw * 0.26), 0, int(cw * 0.77), ch))
    bb = clean.getbbox()
    clean = clean.crop(bb)
    clean_rgb = ImageEnhance.Color(clean.convert("RGB")).enhance(1.08)
    clean_rgb = ImageEnhance.Contrast(clean_rgb).enhance(1.06)
    r_c, g_c, b_c = clean_rgb.split()
    tabot_obj = Image.merge("RGBA", (r_c, g_c, b_c, clean.split()[3]))
    return add_editorial_object_label(tabot_obj, "MENARA TABOT", canvas_w=260, canvas_h=385, obj_max_h=326, shadow_pad=2)


def build_wastra_watermark_texture() -> Image.Image:
    """
    Extract real Batik Besurek wax motifs (Rafflesia + Kaligrafi + Relung Paku) as a subtle
    Deep-Navy monochrome filigree watermark with soft oval radial feathering for Tile 1 & Tile 3 backgrounds.
    """
    cloth = Image.open(REF_DIR / "batik_besurek.jpg").convert("L")
    cloth = ImageEnhance.Contrast(cloth).enhance(1.55)
    # Crop rich center featuring Rafflesia flower + Relung Paku + Kaligrafi
    cw, ch = cloth.size
    sw = cloth.crop((int(cw * 0.04), int(ch * 0.12), int(cw * 0.96), int(ch * 0.92)))
    sw = sw.resize((1520, 1240), Image.Resampling.LANCZOS)

    # Radial feather so outer edges dissolve seamlessly into the mist canvas
    w, h = sw.size
    rmask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(rmask).ellipse([int(w * 0.14), int(h * 0.14), int(w * 0.86), int(h * 0.86)], fill=255)
    rmask = rmask.filter(ImageFilter.GaussianBlur(130))

    # Convert bright wax motifs (luma > 115) into Deep Navy alpha, dark fabric -> transparent
    luma_px = sw.load()
    rm_px = rmask.load()
    out = Image.new("RGBA", (w, h), (18, 59, 93, 255))
    alpha_img = Image.new("L", (w, h), 0)
    apx = alpha_img.load()
    for y in range(h):
        for x in range(w):
            v = luma_px[x, y]
            # Extract white/pink wax pattern strongly over dark cloth
            motif_a = max(0, min(255, int((v - 108) * 1.9)))
            apx[x, y] = int(motif_a * (rm_px[x, y] / 255.0))
    out.putalpha(alpha_img)
    return out


def build_real_wastra_batik_besurek_ribbon() -> Image.Image:
    """
    Clean, unwarped, seamless Deep-Emerald real Batik Besurek Bengkulu Wastra Ribbon:
    - Rotated to -47.4 deg so the geometric Belah Ketupat + Relung Paku band is horizontal.
    - Gently de-curves the slight natural cloth drape per 2px column slice.
    - Tiles via exact lattice-node TRANSLATION + soft 20px linear crossfade (ZERO ImageOps.mirror pinching!).
    """
    cloth = Image.open(REF_DIR / "batik_besurek.jpg").convert("RGB")
    cloth = ImageEnhance.Brightness(cloth).enhance(0.86)
    cloth = ImageEnhance.Contrast(cloth).enhance(1.24)
    cloth = ImageEnhance.Color(cloth).enhance(1.10)

    rot = cloth.rotate(-47.4, resample=Image.Resampling.BICUBIC, expand=True)

    # Smoothly flatten the gentle ~12px fabric drape across x=180..800 (4 clean Belah Ketupat diamonds)
    # Measured vertical center of the geometric band: y=514 at x=207, rising ~14px to y=500 at x=770
    x_node_l, x_node_r = 207, 770
    bleed_orig = 6
    x_start, x_end = x_node_l - bleed_orig, x_node_r + bleed_orig
    sw_w = x_end - x_start
    band_h = 176
    straight = Image.new("RGB", (sw_w, band_h))
    for i in range(sw_w):
        x = x_start + i
        t = (x - x_node_l) / (x_node_r - x_node_l)
        # Smooth linear+quadratic curve matching the actual fabric border
        y_center = 531 - 16 * t - 4 * math.sin(math.pi * t)
        y0 = int(round(y_center - band_h / 2))
        col = rot.crop((x, y0, x + 1, y0 + band_h))
        straight.paste(col, (i, 0))

    # Render 2x Ultra-HD ribbon (1360 x 164) so zoomed weave & gold borders stay razor crisp!
    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120
    scale = rib_h / band_h
    sw_s = straight.resize((int(round(sw_w * scale)), rib_h), Image.Resampling.LANCZOS).convert("RGBA")

    bleed = max(4, int(round(bleed_orig * scale)))
    period = int(round((x_node_r - x_node_l) * scale))
    overlap = bleed * 2

    strip = Image.new("RGBA", (rib_w, rib_h), (0, 0, 0, 0))
    # Build feathered segment mask on left & right bleed edges for invisible X-node crossfade
    seg = sw_s.copy()
    alpha_ramp = Image.new("L", seg.size, 255)
    ad = ImageDraw.Draw(alpha_ramp)
    for ox_i in range(overlap):
        val = int(255 * (ox_i + 1) / (overlap + 1))
        ad.line([(ox_i, 0), (ox_i, rib_h)], fill=val)
    seg_feathered = seg.copy()
    seg_feathered.putalpha(alpha_ramp)

    # First copy starts shifted so left edge hits x=0 (offset inside segment = bleed)
    strip.paste(sw_s.crop((bleed, 0, sw_s.width, rib_h)), (0, 0))
    x_pos = period - bleed
    while x_pos < rib_w:
        strip.alpha_composite(seg_feathered, (x_pos, 0))
        x_pos += period

    rmask = Image.new("L", (rib_w, rib_h), 0)
    ImageDraw.Draw(rmask).rounded_rectangle([0, 0, rib_w - 1, rib_h - 1], radius=rib_h // 2, fill=255)
    strip.putalpha(rmask)

    out = Image.new("RGBA", (w_out, h_out), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    ox, oy = (w_out - rib_w) // 2, (h_out - rib_h) // 2

    d.rounded_rectangle([ox - 8, oy - 8, ox + rib_w + 6, oy + rib_h + 6], radius=(rib_h + 16) // 2, fill=WHITE, outline=GOLD, width=6)
    out.alpha_composite(strip, (ox, oy))
    d.rounded_rectangle([ox, oy, ox + rib_w - 1, oy + rib_h - 1], radius=rib_h // 2, outline=(217, 164, 65, 225), width=4)

    cy = h_out // 2
    for side in (-1, 1):
        cx_end = (ox - 38) if side == -1 else (ox + rib_w + 38)
        d.polygon([(cx_end, cy - 18), (cx_end + 22, cy), (cx_end, cy + 18), (cx_end - 22, cy)], fill=NAVY, outline=GOLD)

    out_path = OUT_DIR / "bengkulu_wastra_batik_besurek_real.png"
    out.save(out_path, "PNG")
    print("Saved seamless straightened Batik Besurek Wastra ribbon:", out.size)
    return out


def main():
    # 1. Real Full-Color Aerial Benteng Marlborough + Bengkulu Bay (2x Ultra-HD ready)
    fort = Image.open(REF_DIR / "fort_marlborough_aerial.jpg")
    fw, fh = fort.size
    fort_crop = fort.crop((int(fw * 0.22), int(fh * 0.28), int(fw * 0.96), int(fh * 0.86)))
    make_feathered_real_landmark(fort_crop, target_w=2200).save(OUT_DIR / "bengkulu_bg_fort_marlborough_color.png")

    # 2. Tile 3 Cultural Backdrop (for Baju Adat): Real Festival Tabot Bengkulu towers (2x Ultra-HD ready)
    tabot_bg = Image.open(REF_DIR / "tabot_tebuang.jpg")
    tbw, tbh = tabot_bg.size
    tabot_scene = tabot_bg.crop((int(tbw * 0.02), int(tbh * 0.02), int(tbw * 0.99), int(tbh * 0.63)))
    make_feathered_real_landmark(tabot_scene, target_w=2200).save(OUT_DIR / "bengkulu_bg_tabot_culture_color.png")

    # 3. Richer Deep-Emerald Wastra Batik Besurek Ribbon + Subtle Wastra Watermark Texture
    build_real_wastra_batik_besurek_ribbon()
    build_wastra_watermark_texture().save(OUT_DIR / "bengkulu_wastra_watermark.png")
    print("All 4 active Bengkulu assets built successfully!")


if __name__ == "__main__":
    main()
