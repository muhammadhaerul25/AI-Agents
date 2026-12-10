"""
Build 100% Real-First North Maluku Heritage Assets (19 North Maluku — Nadia — Flora Syzygium aromaticum / Cengkih):
  1. clove_hero_plate.png                  : Crisp transparent cutout of 19th-c BHL Medical Botany Plate XXXVII (Syzygium aromaticum)
  2. malut_bg_maitara_tidore_color.png     : Feathered Maitara & Tidore (Benteng Kalamata) fallback
  3. malut_bg_kedaton_ternate_color.png    : Feathered Kedaton Sultan Ternate fallback
  4. malut_wastra_batik_ternate_real.png   : Seamless pill-framed Batik Maluku Utara ribbon (1360x164)
  5. malut_wastra_watermark.png            : Crisp 2x Deep-Navy Cengkih & Spice Islands filigree watermark (1560x1280)
"""

from collections import deque
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

DELEGATE_DIR = Path(__file__).resolve().parents[1]
REF_DIR = DELEGATE_DIR / "references"
OUT_DIR = DELEGATE_DIR / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_feathered_real_landmark(im: Image.Image, target_w: int = 2200) -> Image.Image:
    im = im.convert("RGB")
    ratio = target_w / im.width
    im = im.resize((target_w, int(im.height * ratio)), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.10)
    im = ImageEnhance.Color(im).enhance(1.12)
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


def build_clove_hero() -> Image.Image:
    """
    Isolate the genuine 19th-century Biodiversity Heritage Library color botanical lithograph
    of Syzygium aromaticum (Plate XXXVII — Eugenia caryophyllata) onto crisp transparent RGBA,
    trimming out the plate frame/title and keying the aged cream parchment cleanly!
    """
    src = Image.open(REF_DIR / "clove_plate_hi_1.jpg").convert("RGB")
    w0, h0 = src.size
    # Trim strictly inside the plate border & strictly above "EUGENIA CARYOPHYLLATA." and below "Plate XXXVII"
    im = src.crop((int(w0 * 0.06), int(h0 * 0.105), int(w0 * 0.96), int(h0 * 0.895)))
    w, h = im.size
    px = im.load()

    # Sample average parchment color from the 4 clean corners of the cropped plate
    corners = [px[10, 10], px[w - 11, 10], px[10, h - 11], px[w - 11, h - 11]]
    pr = sum(c[0] for c in corners) / 4.0
    pg = sum(c[1] for c in corners) / 4.0
    pb = sum(c[2] for c in corners) / 4.0

    # Protect the delicate golden-yellow starry stamen puffs around top flowers (y = 3%..24%, x = 28%..72%)
    # while still allowing parchment around them to flood cleanly!
    def is_parchment(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        # Color distance to aged cream parchment (which is ~230, 222, 198)
        dist = math.sqrt((r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2)
        lum = (r + g + b) / 3.0
        # Keep emerald leaves (g >= r - 2 and lum < 195), burgundy clove buds (r - g > 14 and lum < 185)
        if lum < 162:
            return False
        if (g - b) > 34 and g >= r - 2:
            return False
        if y < int(h * 0.24) and (r - g) > 18 and lum < 210:
            return False
        # Below the flower zone (y >= 0.24), warm tan/yellow aged paper foxing stains have r > g > b & lum >= 165
        if y >= int(h * 0.24) and r > g + 3 and g > b + 10 and lum >= 165:
            return True
        if dist <= 46 and lum >= 174:
            return True
        return False

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_parchment(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)

    # Seed enclosed parchment pockets between leaf petioles & stem (below flower zone, y > 24%)
    for y in range(int(h * 0.24), h - 8, 5):
        for x in range(8, w - 8, 5):
            r, g, b = px[x, y]
            dist = math.sqrt((r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2)
            if dist <= 20 and (r + g + b) / 3.0 >= 198:
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_parchment(nx, ny):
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
                # Smooth fade on faint cream parchment inside stamen puffs so golden stamens float cleanly!
                r, g, b = px[x, y]
                dist = math.sqrt((r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2)
                if dist < 24 and y < int(h * 0.26):
                    apx[x, y] = int(max(0, min(255, (dist / 24.0) * 255)))

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.85))
    # Brighten & enrich botanical greens and crimson clove buds so they shine on the white-gold medallion
    rgb = ImageEnhance.Color(im).enhance(1.28)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.12)
    rgb = ImageEnhance.Brightness(rgb).enhance(1.03)
    rgba = rgb.convert("RGBA")
    rgba.putalpha(alpha)

    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    target_h = 2000
    target_w = int(rgba.width * target_h / rgba.height)
    rgba = rgba.resize((target_w, target_h), Image.Resampling.LANCZOS)

    out_p = OUT_DIR / "clove_hero_plate.png"
    rgba.save(out_p, "PNG")
    print(f"Saved 19th-c BHL Syzygium aromaticum cutout: {rgba.size} -> {out_p.name}")
    return rgba


def build_malut_wastra_ribbon() -> Image.Image:
    """
    Extract crisp, straight, seamlessly tiled 1360x164 Batik Maluku Utara (vivid cobalt-blue & crimson-gold
    palm/archipelago motif) capsule-pill divider directly from Nadia's authentic Batik Maluku Utara blouse!
    """
    src = DELEGATE_DIR / "raw" / "Full Body_Nadia.jpg"
    im = Image.open(src).convert("RGB")
    w, h = im.size
    # Clean flat torso panel of Nadia's vivid royal-blue & crimson Batik Maluku Utara
    swatch = im.crop((int(w * 0.415), int(h * 0.300), int(w * 0.585), int(h * 0.415)))
    swatch = ImageEnhance.Color(swatch).enhance(1.10)
    swatch = ImageEnhance.Contrast(swatch).enhance(1.08)
    tw, th = swatch.size

    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120
    tile_w = max(180, int(tw * rib_h / th))
    tile = swatch.resize((tile_w, rib_h), Image.Resampling.LANCZOS).convert("RGBA")

    blend_w = min(42, tile_w // 3)
    band = Image.new("RGBA", (rib_w, rib_h), (0, 0, 0, 255))
    x_pos = 0
    first = True
    while x_pos < rib_w:
        part = tile.copy()
        if not first:
            am = Image.new("L", part.size, 255)
            ap = am.load()
            for bx in range(blend_w):
                a_val = int(255 * bx / blend_w)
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
    navy = (18, 59, 93, 255)
    gold = (217, 164, 65, 255)
    white = (255, 255, 255, 255)
    ox, oy = (w_out - rib_w) // 2, (h_out - rib_h) // 2

    d.rounded_rectangle([ox - 8, oy - 8, ox + rib_w + 6, oy + rib_h + 6], radius=(rib_h + 16) // 2, fill=white, outline=gold, width=6)
    out.alpha_composite(band, (ox, oy))
    d.rounded_rectangle([ox, oy, ox + rib_w - 1, oy + rib_h - 1], radius=rib_h // 2, outline=(217, 164, 65, 225), width=4)

    cy = h_out // 2
    for side in (-1, 1):
        cx_end = (ox - 38) if side == -1 else (ox + rib_w + 38)
        d.polygon([(cx_end, cy - 18), (cx_end + 22, cy), (cx_end, cy + 18), (cx_end - 22, cy)], fill=navy, outline=gold)

    out_p = OUT_DIR / "malut_wastra_batik_ternate_real.png"
    out.save(out_p, "PNG")
    print(f"Saved seamless Batik Maluku Utara ribbon: {out.size} -> {out_p.name}")
    return out


def _draw_clove_rosette(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, col: int):
    """Stylized 4-petal Bunga Cengkih (Clove Star) & Spice Islands compass rosette."""
    for ang_deg in (0, 90, 180, 270):
        ang = math.radians(ang_deg)
        tx = cx + math.cos(ang) * r
        ty = cy + math.sin(ang) * r
        px1 = cx + math.cos(ang + 0.42) * (r * 0.44)
        py1 = cy + math.sin(ang + 0.42) * (r * 0.44)
        px2 = cx + math.cos(ang - 0.42) * (r * 0.44)
        py2 = cy + math.sin(ang - 0.42) * (r * 0.44)
        d.polygon([(cx, cy), (px1, py1), (tx, ty), (px2, py2)], fill=col)
    # Diagonal nutmeg/clove bud rays
    for ang_deg in (45, 135, 225, 315):
        ang = math.radians(ang_deg)
        d.line([(cx, cy), (cx + math.cos(ang) * r * 0.72, cy + math.sin(ang) * r * 0.72)], fill=col, width=5)
        bx, by = cx + math.cos(ang) * r * 0.76, cy + math.sin(ang) * r * 0.76
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=col)
    # Hollow center ring + spice pearl
    d.ellipse([cx - r * 0.24, cy - r * 0.24, cx + r * 0.24, cy + r * 0.24], fill=0)
    d.ellipse([cx - r * 0.11, cy - r * 0.11, cx + r * 0.11, cy + r * 0.11], fill=col)


def build_wastra_watermark_texture() -> Image.Image:
    """Crisp 2x Ultra-HD (1560x1280) diagonal Deep-Navy Bunga Cengkih & Ternate filigree watermark."""
    out_w, out_h = 1560, 1280
    cw, ch = 4400, 4400
    c_full, c_mid, c_soft = 255, 190, 132

    sheet = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(sheet)

    band_unit = 360
    pitch = 260
    band_idx = 0

    for base_y in range(-300, ch + 400, band_unit):
        sy = base_y + 42
        d.line([(0, sy - 30), (cw, sy - 30)], fill=c_full, width=5)
        d.line([(0, sy + 30), (cw, sy + 30)], fill=c_full, width=5)
        for gx in range(0, cw, 30):
            d.ellipse([gx - 5, sy - 5, gx + 5, sy + 5], fill=c_mid)

        by = base_y + 220
        stagger = (pitch // 2) if (band_idx % 2 == 1) else 0
        col_m = c_full if (band_idx % 2 == 0) else c_mid
        for bx in range(-pitch + stagger, cw + pitch, pitch):
            _draw_clove_rosette(d, bx, by, r=66, col=col_m)
            mx = bx + pitch // 2
            d.polygon([(mx, by - 16), (mx + 16, by), (mx, by + 16), (mx - 16, by)], fill=c_soft)
        band_idx += 1

    rot = sheet.rotate(44, resample=Image.Resampling.BICUBIC)
    rx0 = (rot.width - out_w * 2) // 2
    ry0 = (rot.height - out_h * 2) // 2
    alpha_mask = rot.crop((rx0, ry0, rx0 + out_w * 2, ry0 + out_h * 2)).resize((out_w, out_h), Image.Resampling.LANCZOS)

    rmask = Image.new("L", (out_w, out_h), 0)
    ImageDraw.Draw(rmask).ellipse([int(out_w * 0.08), int(out_h * 0.08), int(out_w * 0.92), int(out_h * 0.92)], fill=255)
    rmask = rmask.filter(ImageFilter.GaussianBlur(135))
    rm_px = rmask.load()
    apx = alpha_mask.load()
    for y in range(out_h):
        for x in range(out_w):
            apx[x, y] = int(apx[x, y] * (rm_px[x, y] / 255.0))

    wm = Image.new("RGBA", (out_w, out_h), (18, 59, 93, 255))
    wm.putalpha(alpha_mask)
    out_p = OUT_DIR / "malut_wastra_watermark.png"
    wm.save(out_p, "PNG")
    print(f"Saved crisp 2x Bunga Cengkih Maluku Utara watermark: {wm.size} -> {out_p.name}")
    return wm


def main():
    build_clove_hero()
    make_feathered_real_landmark(Image.open(REF_DIR / "maitara_tidore_ternate.jpg"), target_w=2200).save(
        OUT_DIR / "malut_bg_maitara_tidore_color.png"
    )
    make_feathered_real_landmark(Image.open(REF_DIR / "kedaton_sultan_ternate.jpg"), target_w=2200).save(
        OUT_DIR / "malut_bg_kedaton_ternate_color.png"
    )
    build_malut_wastra_ribbon()
    build_wastra_watermark_texture()
    print("All North Maluku assets built successfully!")


if __name__ == "__main__":
    main()
