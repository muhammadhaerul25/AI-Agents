"""
Build Southeast Sulawesi Heritage Assets (18 Southeast Sulawesi — Naufal — Fauna Mountain Anoa / Bubalus quarlesi):
  1. anoa_hero_plate.png                  : Crisp transparent cutout of 19th-c museum zoological plate Bubalus quarlesi
  2. sultra_bg_masjid_al_alam_color.png   : Feathered Masjid Al-Alam Kendari fallback
  3. sultra_bg_tari_bosu_color.png        : Feathered Tari Bosu Buton fallback
  4. sultra_wastra_tenun_buton_real.png   : Straightened, seamless (non-mirrored) Tenun Buton ribbon (1360x164)
  5. sultra_wastra_watermark.png          : Crisp 2x Deep-Navy Tenun Buton regional filigree watermark (1560x1280)
"""

from collections import deque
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
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.14)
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


def build_anoa_hero() -> Image.Image:
    """
    Isolate the 19th-century zoological lithograph Bubalus quarlesi cleanly onto transparent RGBA:
    - Trims away outer physical paper border margins cleanly.
    - Flood-fills connected off-white archival paper background & interior leg-gap paper pockets.
    - Applies silky luminance-based watercolor alpha ramp along mossy ground & delicate fern edges
      so zero creamy paper halo remains on the luminous Garuda 50 medallion.
    """
    src = Image.open(REF_DIR / "anoa_zoological_plate.jpg").convert("RGB")
    w0, h0 = src.size
    # Trim physical sheet border cleanly (inside paper edge shadows)
    im = src.crop((int(w0 * 0.05), int(h0 * 0.05), int(w0 * 0.95), int(h0 * 0.95)))
    w, h = im.size
    px = im.load()

    def is_paper(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        return lum >= 224 and sat <= 18

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_paper(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)

    # Also seed enclosed pure-paper pockets between legs / behind fern fronds (y = 55%..80%)
    for y in range(int(h * 0.50), int(h * 0.80), 4):
        for x in range(int(w * 0.22), int(w * 0.78), 4):
            r, g, b = px[x, y]
            if (r + g + b) / 3.0 >= 235 and (max(r, g, b) - min(r, g, b)) <= 12:
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_paper(nx, ny):
                        bg[idx] = 1
                        q.append((nx, ny))

    # Build soft watercolor-friendly alpha: hard-zero paper, smooth feather on pale washes near perimeter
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
                # Gently fade very pale cream watercolor washes into transparency so edges melt seamlessly
                if lum > 208 and sat < 24:
                    apx[x, y] = int(max(0, min(255, (238 - lum) * (255.0 / 30.0))))

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.9))

    # Subtle archival color richness to harmonize with Maleo & Rafflesia medallions
    rgb = ImageEnhance.Color(im).enhance(1.08)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.04)
    rgba = rgb.convert("RGBA")
    rgba.putalpha(alpha)

    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    # Upscale crisply to 2x museum hero resolution (~2000px wide)
    target_w = 2000
    target_h = int(rgba.height * target_w / rgba.width)
    rgba = rgba.resize((target_w, target_h), Image.Resampling.LANCZOS)

    out_p = OUT_DIR / "anoa_hero_plate.png"
    rgba.save(out_p, "PNG")
    print(f"Saved museum zoological plate Anoa cutout: {rgba.size} -> {out_p.name}")
    return rgba


def _prepare_tenun_buton_swatch() -> Image.Image:
    """Extract clean straightened woven Tenun Buton swatch directly from Naufal's authentic Adat jacket."""
    src = DELEGATE_DIR / "raw" / "Samping.png"
    im = Image.open(src).convert("RGB")
    w, h = im.size
    # Clean flat left-chest panel of Naufal's gold-crimson-black striped Tenun Buton jacket (strictly clear of sleeve seam)
    swatch = im.crop((int(w * 0.305), int(h * 0.435), int(w * 0.455), int(h * 0.655)))
    # Slight straightening so vertical warp stripes run dead plumb
    swatch = swatch.rotate(-3.6, resample=Image.Resampling.BICUBIC).crop(
        (16, 16, swatch.width - 16, swatch.height - 16)
    )
    swatch = ImageEnhance.Color(swatch).enhance(1.16)
    swatch = ImageEnhance.Contrast(swatch).enhance(1.12)
    return swatch


def build_sultra_wastra_ribbon() -> Image.Image:
    """
    Create a straight, seamlessly tiled 1360x164 Tenun Buton capsule-pill divider ribbon
    using translational crossfade (NEVER mirror pinch!) from Naufal's own Tenun Buton fabric.
    """
    swatch = _prepare_tenun_buton_swatch()
    # Rotate 90 deg so the rich gold-crimson-black Tenun Buton bands flow horizontally along the ribbon
    h_tile = swatch.rotate(90, expand=True)
    tw, th = h_tile.size

    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120
    tile_w = max(120, int(tw * rib_h / th))
    tile = h_tile.resize((tile_w, rib_h), Image.Resampling.LANCZOS).convert("RGBA")

    blend_w = min(44, tile_w // 3)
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

    out_p = OUT_DIR / "sultra_wastra_tenun_buton_real.png"
    out.save(out_p, "PNG")
    print(f"Saved seamless Tenun Buton ribbon: {out.size} -> {out_p.name}")
    return out


def _draw_buton_pine_diamond(d: ImageDraw.ImageDraw, cx: float, cy: float, rx: float, ry: float, col: int):
    """Traditional Tenun Buton (Kampurui / Kasopa) stepped lozenge + woven starburst motif."""
    pts = [
        (cx, cy - ry),
        (cx + rx * 0.45, cy - ry * 0.55),
        (cx + rx, cy),
        (cx + rx * 0.45, cy + ry * 0.55),
        (cx, cy + ry),
        (cx - rx * 0.45, cy + ry * 0.55),
        (cx - rx, cy),
        (cx - rx * 0.45, cy - ry * 0.55),
    ]
    d.polygon(pts, fill=col)
    # Hollow inner diamond + center bead for airy filigree delicacy
    d.polygon([(cx, cy - ry * 0.52), (cx + rx * 0.52, cy), (cx, cy + ry * 0.52), (cx - rx * 0.52, cy)], fill=0)
    d.polygon([(cx, cy - ry * 0.24), (cx + rx * 0.24, cy), (cx, cy + ry * 0.24), (cx - rx * 0.24, cy)], fill=col)


def build_wastra_watermark_texture() -> Image.Image:
    """
    Crisp 2x Ultra-HD (1560x1280) diagonal Deep-Navy Tenun Buton geometric weave watermark:
    alternating fine striped Bheta/Tenun Buton warp corridors & golden-braid zigzag Kampurui borders
    with delicate woven diamond lozenges — harmonizes with Naufal's Tenun Buton attire & center ribbon.
    """
    out_w, out_h = 1560, 1280
    cw, ch = 4400, 4400
    c_full = 255
    c_mid = 190
    c_soft = 135
    c_fine = 92

    sheet = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(sheet)

    band_unit = 360
    motif_pitch = 260
    band_idx = 0

    for base_y in range(-300, ch + 400, band_unit):
        # 1. Crisp Tenun Buton pinstripe corridor + subtle zigzag Kampurui trim (matching Naufal's headdress gold trim!)
        sy = base_y + 44
        for edge_y in (sy - 36, sy + 36):
            d.line([(0, edge_y), (cw, edge_y)], fill=c_full, width=5)
        # Micro Kampurui chevron weave along the stripe border
        step = 32
        chev = []
        for x in range(0, cw + step, step):
            chev.append((x, sy - 18 if (x // step) % 2 == 0 else sy + 18))
        d.line(chev, fill=c_mid, width=4)

        for dy, wl, cl in ((-24, 3, c_soft), (0, 3, c_fine), (24, 3, c_soft)):
            d.line([(0, sy + dy), (cw, sy + dy)], fill=cl, width=wl)

        # 2. Wide woven motif corridor with alternating Tenun Buton lozenges & fine vertical weave ticks
        by = base_y + 220
        stagger = (motif_pitch // 2) if (band_idx % 2 == 1) else 0
        col_m = c_full if (band_idx % 2 == 0) else c_mid
        for bx in range(-motif_pitch + stagger, cw + motif_pitch, motif_pitch):
            _draw_buton_pine_diamond(d, bx, by, rx=64, ry=46, col=col_m)
            # Small twin flanking diamond dots
            for dx in (-motif_pitch // 2,):
                mx = bx + dx
                d.polygon([(mx, by - 14), (mx + 14, by), (mx, by + 14), (mx - 14, by)], fill=c_soft)
        band_idx += 1

    rot = sheet.rotate(44, resample=Image.Resampling.BICUBIC)
    rx0 = (rot.width - out_w * 2) // 2
    ry0 = (rot.height - out_h * 2) // 2
    crop_hi = rot.crop((rx0, ry0, rx0 + out_w * 2, ry0 + out_h * 2))
    alpha_mask = crop_hi.resize((out_w, out_h), Image.Resampling.LANCZOS)

    rmask = Image.new("L", (out_w, out_h), 0)
    ImageDraw.Draw(rmask).ellipse(
        [int(out_w * 0.08), int(out_h * 0.08), int(out_w * 0.92), int(out_h * 0.92)],
        fill=255,
    )
    rmask = rmask.filter(ImageFilter.GaussianBlur(135))
    rm_px = rmask.load()
    apx = alpha_mask.load()
    for y in range(out_h):
        for x in range(out_w):
            apx[x, y] = int(apx[x, y] * (rm_px[x, y] / 255.0))

    wm = Image.new("RGBA", (out_w, out_h), (18, 59, 93, 255))
    wm.putalpha(alpha_mask)

    out_p = OUT_DIR / "sultra_wastra_watermark.png"
    wm.save(out_p, "PNG")
    print(f"Saved crisp 2x Tenun Buton watermark: {wm.size} -> {out_p.name}")
    return wm


def main():
    build_anoa_hero()

    # Fallback feathered assets (Master v2 uses raw full-bleed crops directly)
    al_alam = Image.open(REF_DIR / "masjid_al_alam_kendari.jpg")
    make_feathered_real_landmark(al_alam, target_w=2200).save(OUT_DIR / "sultra_bg_masjid_al_alam_color.png")

    bosu = Image.open(REF_DIR / "tari_bosu_buton.jpg")
    make_feathered_real_landmark(bosu, target_w=2200).save(OUT_DIR / "sultra_bg_tari_bosu_color.png")

    build_sultra_wastra_ribbon()
    build_wastra_watermark_texture()
    print("All 5 Southeast Sulawesi assets built successfully!")


if __name__ == "__main__":
    main()
