"""
Build 100% Real-First Lampung Heritage Assets (Afifah Rahmadini — Flora Bunga Ashar / Mirabilis jalapa):
  1. lampung_hero_1797.png             : Crisp full-color botanical lithograph Mirabilis jalapa (Curtis Pl. 371, 1797)
  2. lampung_bg_menara_siger_color.png : Real daytime Golden Menara Siger & Sunda Strait bay (Batik landmark backdrop)
  3. lampung_bg_tari_melinting_color.png: Real bright daytime Tari Melinting Lampung ceremonial dance (Adat backdrop)
  4. lampung_wastra_tapis_real.png     : Straightened, seamless 19th-c. MET Kain Tapis Lampung ribbon (1360x164)
  5. lampung_wastra_watermark.png      : 2x Ultra-HD diagonal Deep-Navy Kain Tapis filigree matching center pill (1560x1280)
"""

from collections import deque
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

BASE_DIR = Path(r"d:\Haerul\AI-Agents-Pressmed\Design_Guardians")
sys.path.insert(0, str(BASE_DIR / "photos_delegates"))
from portrait_quality import decontaminate_cutout_edges  # noqa: E402

REF_DIR = BASE_DIR / "references" / "lampung"
OUT_DIR = BASE_DIR / "assets_provinces" / "07_Lampung_Bunga_Ashar"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_feathered_real_landmark(
    im: Image.Image,
    target_w: int = 2200,
    brightness: float = 1.04,
    contrast: float = 1.10,
    color: float = 1.14,
) -> Image.Image:
    """Crisp real full-color landscape/culture with deep oval feathering & strict 0-alpha perimeter."""
    im = im.convert("RGB")
    ratio = target_w / im.width
    im = im.resize((target_w, int(im.height * ratio)), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(color)
    im = ImageEnhance.Brightness(im).enhance(brightness)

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


def build_mirabilis_hero() -> Image.Image:
    """
    Extract crisp 1797 Curtis Botanical Magazine Plate 371 (Mirabilis jalapa / Bunga Ashar):
      - Erases engraving plate number ('No. 371') & bottom publisher imprint before cutout.
      - Flood-fills pale cream rag paper from perimeter & enclosed calyx/petal gaps.
      - Decontaminates thin edge pixels so crimson blossoms & deep forest leaves pop cleanly.
    """
    im = Image.open(REF_DIR / "mirabilis_curtis_1797.png").convert("RGB")
    w, h = im.size
    px = im.load()

    # Neutralize 'No 371' upper-right mark, left/right foxing edges & bottom imprint text to true paper cream
    bg_sample = px[30, 30]
    d = ImageDraw.Draw(im)
    d.rectangle([int(w * 0.72), 0, w, int(h * 0.11)], fill=bg_sample)
    d.rectangle([0, int(h * 0.90), w, h], fill=bg_sample)
    d.rectangle([0, 0, int(w * 0.03), h], fill=bg_sample)
    d.rectangle([0, 0, w, int(h * 0.025)], fill=bg_sample)
    # Remove isolated ink/foxing dots in lower paper corners safely outside leaves & stem
    d.rectangle([0, int(h * 0.72), int(w * 0.34), h], fill=bg_sample)
    d.rectangle([int(w * 0.56), int(h * 0.68), w, h], fill=bg_sample)

    def is_cream_paper(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        # Cream aged paper: warm pale yellowish-cream (r >= g > b), never deep green leaf (g > r + 4) or crimson blossom (r - g > 38)
        if g > r + 4 or (r - g) > 36:
            return False
        return lum >= 164 and (r >= 172 and g >= 158 and b >= 110)

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_cream_paper(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    # Seed tiny interior enclosed cream paper pockets between flower stems, buds & leaf petioles
    for y in range(int(h * 0.12), int(h * 0.65), 4):
        for x in range(int(w * 0.18), int(w * 0.85), 4):
            r, g, b = px[x, y]
            if (r + g + b) / 3.0 >= 198 and (r - g) <= 28 and (g - r) <= 2 and (r - b) <= 68:
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_cream_paper(nx, ny):
                        bg_mask[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x]:
                apx[x, y] = 0
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.85))

    rgb = ImageEnhance.Color(im).enhance(1.10)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.06)
    rgba = rgb.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)
    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=4)
    out_p = OUT_DIR / "lampung_hero_1797.png"
    rgba.save(out_p, "PNG")
    print(f"Saved 1797 Curtis Bunga Ashar Hero: {rgba.size} -> {out_p.name}")
    return rgba


def _prepare_tapis_band_strip() -> Image.Image:
    """Extract spotless high-res right half of the 19th-c. MET Kain Tapis Lampung ornamental waistband."""
    im = Image.open(REF_DIR / "tapis_met_2000.jpg").convert("RGB")
    w, h = im.size
    # Spotless ornamental Tapis waistband with red-gold striped rails (avoids minor left-side historic patch)
    crop = im.crop((int(w * 0.435), int(h * 0.452), int(w * 0.855), int(h * 0.562)))
    cw, ch = crop.size
    # Gently de-tilt slight ~8px horizontal curvature from museum photography
    straight = Image.new("RGB", (cw, ch - 12))
    for x in range(cw):
        t = x / max(1, cw - 1)
        dy = int(round(4.0 * math.sin(math.pi * t)))
        col = crop.crop((x, 6 + dy, x + 1, ch - 6 + dy))
        straight.paste(col, (x, 0))
    straight = ImageEnhance.Color(straight).enhance(1.16)
    straight = ImageEnhance.Contrast(straight).enhance(1.12)
    straight = ImageEnhance.Brightness(straight).enhance(1.05)
    return straight


def build_lampung_wastra_ribbon() -> Image.Image:
    """Create a 1360x164 seam-free translational-tiled MET Kain Tapis Lampung pill divider."""
    strip_src = _prepare_tapis_band_strip()
    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120

    tile_w = int(strip_src.width * rib_h / strip_src.height)
    tile = strip_src.resize((tile_w, rib_h), Image.Resampling.LANCZOS).convert("RGBA")

    blend_w = min(44, tile_w // 4)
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

    out_path = OUT_DIR / "lampung_wastra_tapis_real.png"
    out.save(out_path, "PNG")
    print(f"Saved seamless MET Kain Tapis Lampung ribbon: {out.size}")
    return out


def build_wastra_watermark_texture() -> Image.Image:
    """
    Create a crisp 2x Ultra-HD (1560x1280) diagonal Deep-Navy Kain Tapis Lampung watermark
    directly repeating the exact MET Tapis ornamental band + golden striped borders (+44 deg fade).
    """
    strip_src = _prepare_tapis_band_strip()
    strip_l = ImageEnhance.Contrast(strip_src.convert("L")).enhance(1.55)

    # Tile seamlessly horizontally & space 4 parallel ornamental bands vertically on a large square canvas
    tile_w = strip_l.width
    tile_h = strip_l.height
    cw, ch = 3600, 3600
    sheet = Image.new("L", (cw, ch), 0)
    bpx = strip_l.load()

    # Convert bright ivory-gold Tapis motifs directly into ink density (0..255) before clean band assembly
    motif_band = Image.new("L", (tile_w, tile_h), 0)
    mbpx = motif_band.load()
    for y in range(tile_h):
        for x in range(tile_w):
            v = bpx[x, y]
            mbpx[x, y] = max(0, min(255, int((v - 105) * 2.1)))

    # Softly crossfade left/right edges so repeated strip is completely seamless along diagonal sweep
    blend_w = 60
    strip_row = Image.new("L", (cw, tile_h), 0)
    x_pos = 0
    first = True
    while x_pos < cw:
        part = motif_band.copy()
        if not first:
            am = Image.new("L", part.size, 255)
            ap = am.load()
            for bx in range(blend_w):
                fac = bx / blend_w
                for by in range(tile_h):
                    ap[bx, by] = int(255 * fac)
            # Blend into strip_row seamlessly
            existing = strip_row.crop((x_pos, 0, min(cw, x_pos + blend_w), tile_h))
            ep = existing.load()
            pp = part.load()
            for by in range(tile_h):
                for bx in range(min(blend_w, existing.width)):
                    fac = bx / blend_w
                    pp[bx, by] = int(ep[bx, by] * (1.0 - fac) + pp[bx, by] * fac)
        strip_row.paste(part, (x_pos, 0))
        x_pos += tile_w - blend_w
        first = False

    # Also build warm upper-field Tapis gold Pucuk Rebung scroll spacers from MET tapestry
    im_full = Image.open(REF_DIR / "tapis_met_2000.jpg").convert("RGB")
    fw, fh = im_full.size
    field = im_full.crop((int(fw * 0.44), int(fh * 0.16), int(fw * 0.85), int(fh * 0.43)))
    field_r = field.resize((tile_w, int(field.height * tile_w / field.width)), Image.Resampling.LANCZOS)
    # Extract golden-tan couched embroidery selectively (r - b separates warm gold thread from dark terracotta!)
    fpx = field_r.load()
    f_l = Image.new("L", field_r.size, 0)
    flpx = f_l.load()
    for y in range(field_r.height):
        for x in range(field_r.width):
            r, g, b = fpx[x, y]
            gold_sig = (r * 0.55 + g * 0.45) - b * 0.65
            flpx[x, y] = max(0, min(255, int((gold_sig - 46) * 3.4)))

    field_row = Image.new("L", (cw, field_r.height), 0)
    x_pos = 0
    first_f = True
    while x_pos < cw:
        part_f = f_l.copy()
        if not first_f:
            existing_f = field_row.crop((x_pos, 0, min(cw, x_pos + blend_w), field_r.height))
            efp = existing_f.load()
            pfp = part_f.load()
            for by in range(field_r.height):
                for bx in range(min(blend_w, existing_f.width)):
                    fac = bx / blend_w
                    pfp[bx, by] = int(efp[bx, by] * (1.0 - fac) + pfp[bx, by] * fac)
        field_row.paste(part_f, (x_pos, 0))
        x_pos += tile_w - blend_w
        first_f = False

    period = tile_h + field_r.height + 24
    for y_base in range(-200, ch + 400, period):
        sheet.paste(strip_row, (0, y_base))
        sheet.paste(field_row, (0, y_base + tile_h + 12))

    # Rotate +44 deg cleanly matching Bengkulu & Sulbar diagonal sweep direction
    rot = sheet.rotate(44, resample=Image.Resampling.BICUBIC)
    out_w, out_h = 1560, 1280
    cx, cy = rot.width // 2, rot.height // 2
    alpha = rot.crop((cx - out_w // 2, cy - out_h // 2, cx + out_w // 2, cy + out_h // 2))

    rmask = Image.new("L", (out_w, out_h), 0)
    ImageDraw.Draw(rmask).ellipse([int(out_w * 0.10), int(out_h * 0.10), int(out_w * 0.90), int(out_h * 0.90)], fill=255)
    rmask = rmask.filter(ImageFilter.GaussianBlur(135))
    rm_px = rmask.load()
    apx = alpha.load()
    for y in range(out_h):
        for x in range(out_w):
            apx[x, y] = int(apx[x, y] * (rm_px[x, y] / 255.0))

    wm = Image.new("RGBA", (out_w, out_h), (18, 59, 93, 255))
    wm.putalpha(alpha)
    out_p = OUT_DIR / "lampung_wastra_watermark.png"
    wm.save(out_p, "PNG")
    print(f"Saved 2x Ultra-HD Kain Tapis Lampung watermark: {wm.size}")
    return wm


def main():
    build_mirabilis_hero()

    # 1. Landmark Backdrop (Batik): Golden Menara Siger & Sunda Strait coastal vista
    siger = Image.open(REF_DIR / "siger_bakauheni.jpg").convert("RGB")
    sw, sh = siger.size
    # Cleanly cover the two small roadside commercial billboards on the hillside using adjacent tree foliage
    foliage_l = siger.crop((int(sw * 0.22), int(sh * 0.48), int(sw * 0.30), int(sh * 0.57)))
    siger.paste(foliage_l, (int(sw * 0.15), int(sh * 0.52)))
    foliage_r = siger.crop((int(sw * 0.44), int(sh * 0.53), int(sw * 0.54), int(sh * 0.62)))
    siger.paste(foliage_r, (int(sw * 0.56), int(sh * 0.54)))
    siger_crop = siger.crop((int(sw * 0.17), int(sh * 0.18), int(sw * 0.83), int(sh * 0.89)))
    make_feathered_real_landmark(siger_crop, target_w=2200, brightness=1.06, contrast=1.10, color=1.14).save(
        OUT_DIR / "lampung_bg_menara_siger_color.png"
    )

    # 2. Culture Backdrop (Baju Adat): Bright daylight Tari Melinting ceremonial dance (preserve pure highlights)
    melinting = Image.open(REF_DIR / "tari_melinting_3.jpg")
    mw, mh = melinting.size
    melinting_crop = melinting.crop((int(mw * 0.12), int(mh * 0.01), int(mw * 0.96), int(mh * 0.96)))
    make_feathered_real_landmark(melinting_crop, target_w=2200, brightness=1.00, contrast=1.03, color=1.07).save(
        OUT_DIR / "lampung_bg_tari_melinting_color.png"
    )

    build_lampung_wastra_ribbon()
    build_wastra_watermark_texture()
    print("All 5 Lampung Heritage assets built cleanly!")


if __name__ == "__main__":
    main()
