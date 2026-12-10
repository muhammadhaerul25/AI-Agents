"""
Build East Kalimantan Heritage Assets (08 East Kalimantan — Hafizhatunnisa — Flora Anggrek Hitam / Coelogyne pandurata):
  1. coelogyne_hero_plate.png             : Crisp transparent cutout of 1883 The Orchid Album Plate 63 Coelogyne pandurata
                                            (authentic vivid apple-green sepals/petals + velvety jet-black lip markings)
  2. kaltim_bg_islamic_center_color.png   : Feathered Masjid Islamic Center Samarinda fallback
  3. kaltim_bg_tari_enggang_color.png     : Feathered Tari Enggang & Lamin Dayak fallback
  4. kaltim_wastra_batik_kaltim_real.png  : Straightened, phase-locked seamless East Kalimantan green-gold geometric diamond ribbon (1360x164)
  5. kaltim_wastra_watermark.png          : Crisp 2x Deep-Navy Kaltim Diamond & Dayak Spiral filigree watermark (1560x1280)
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


def build_coelogyne_hero() -> Image.Image:
    """
    Isolate the 5 cascading apple-green & velvety-black Coelogyne pandurata blossoms from
    R. Warner & B.S. Williams' The Orchid Album Vol. 2 Plate 63 (1883, J. Nugent Fitch),
    cleanly removing cream archival paper, bottom plate text, and lower-right pencil inset.
    """
    src = Image.open(REF_DIR / "coelogyne_orchid_album_1883.jpg").convert("RGB")
    w0, h0 = src.size
    # Trim right binding crease & bottom text ("COELOGYNE PANDURATA" / "J.Nugent Fitch")
    im = src.crop((int(w0 * 0.015), int(h0 * 0.008), int(w0 * 0.992), int(h0 * 0.952)))
    w, h = im.size
    px = im.load()

    def is_pencil_inset(x: int, y: int) -> bool:
        """Mask out the monochrome grey pencil plant-habit & spray inset in the lower-right corner."""
        xf, yf = x / w, y / h
        if yf > 0.64 and xf > 0.36:
            r, g, b = px[x, y]
            # Colored green orchid petals always have g > r + 3 and g - b >= 28; grey pencil sketch never does!
            if (g - r) < 3 or (g - b) < 28:
                # Only mask if strictly inside the lower-right inset zone (below the 5th blossom's petals)
                if (yf > 0.65 and xf > 0.67) or (yf > 0.78 and xf > 0.56) or (yf > 0.83 and xf > 0.36):
                    return True
        return False

    def is_paper(x: int, y: int) -> bool:
        if is_pencil_inset(x, y):
            return True
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        # Trim dark beige book-gutter crease along the far right margin (x > 0.965)
        if x / w > 0.965 and (g - r) < 4:
            return True
        # 1. Vivid apple-green sepals, petals, stem & ruffled lip (g > r + 2 and g - b >= 24)
        if (g - r) >= 2 and (g - b) >= 24:
            return False
        # 2. Velvety black lip markings, botanical ink outlines & warm brown bracts (lum < 176)
        if lum < 176:
            return False
        # 3. Aged 1883 cream archival paper (always warm r - g >= 5 and lum >= 180)
        if lum >= 180 and (r - g) >= 5:
            return True
        if lum >= 205:
            return True
        return False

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

    # Also seed enclosed cream paper pockets between arching petals & stem
    for y in range(0, h, 5):
        for x in range(0, w, 5):
            r, g, b = px[x, y]
            if (r + g + b) / 3.0 >= 195 and (r - g) >= 7:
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

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0

    # Keep only the single main connected botanical spray (eliminates any stray pencil specks!)
    fg_vis = bytearray(w * h)
    best_comp = []
    for sy in range(0, h, 3):
        for sx in range(0, w, 3):
            idx0 = sy * w + sx
            if apx[sx, sy] > 0 and not fg_vis[idx0]:
                comp = []
                cq = deque([(sx, sy)])
                fg_vis[idx0] = 1
                while cq:
                    cx, cy = cq.popleft()
                    comp.append((cx, cy))
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if not fg_vis[nidx] and apx[nx, ny] > 0:
                                fg_vis[nidx] = 1
                                cq.append((nx, ny))
                if len(comp) > len(best_comp):
                    best_comp = comp

    clean_a = Image.new("L", (w, h), 0)
    capx = clean_a.load()
    for cx, cy in best_comp:
        capx[cx, cy] = 255

    # Crisp edge refinement (removes 1px cream outline fringe)
    clean_a = clean_a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.9))

    rgb = ImageEnhance.Color(im).enhance(1.16)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.07)
    rgba = rgb.convert("RGBA")
    rgba.putalpha(clean_a)

    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    # Upscale cleanly to museum plate size (~2100 px tall)
    target_h = 2100
    target_w = int(rgba.width * target_h / rgba.height)
    rgba = rgba.resize((target_w, target_h), Image.Resampling.LANCZOS)

    out_p = OUT_DIR / "coelogyne_hero_plate.png"
    rgba.save(out_p, "PNG")
    print(f"Saved 1883 Coelogyne pandurata botanical plate cutout: {rgba.size} -> {out_p.name}")
    return rgba


def _prepare_kaltim_batik_swatch() -> tuple[Image.Image, int]:
    """
    Extract the authentic deep-forest-green & pale-gold Dayak/Kaltim geometric diamond border
    straight from the bottom hem of Hafizha's Batik Kaltim (IMG_8086 (1).jpg).
    Automatically detects exact diamond repeat period via autocorrelation for 100% phase-locked tiling.
    """
    im = ImageOps.exif_transpose(Image.open(RAW_DIR / "IMG_8086 (1).jpg")).convert("RGB")
    w, h = im.size
    # Bottom horizontal geometric diamond hem band (slopes down-right -> rotate CCW +6.8 deg to level dead-flat!)
    sw = im.crop((int(w * 0.285), int(h * 0.935), int(w * 0.720), int(h * 0.999)))
    sw = sw.rotate(6.8, resample=Image.Resampling.BICUBIC)
    sw_w, sw_h = sw.size
    # Crop strictly inside the symmetric emerald-green & pale-gold diamond lattice band!
    sw = sw.crop((int(sw_w * 0.14), int(sw_h * 0.42), int(sw_w * 0.86), int(sw_h * 0.84)))
    sw = ImageEnhance.Color(sw).enhance(1.18)
    sw = ImageEnhance.Contrast(sw).enhance(1.14)

    # Detect exact horizontal diamond period via autocorrelation
    tw, th = sw.size
    px = sw.load()
    prof = [sum(px[x, y][0] + px[x, y][1] for y in range(int(th * 0.2), int(th * 0.8))) for x in range(tw)]
    mean_p = sum(prof) / len(prof)
    prof = [v - mean_p for v in prof]
    best_lag, best_corr = 110, -1e18
    for lag in range(60, min(220, tw // 3)):
        c = sum(prof[i] * prof[i + lag] for i in range(tw - lag)) / (tw - lag)
        if c > best_corr:
            best_corr, best_lag = c, lag
    print(f"Kaltim Batik hem swatch: {tw}x{th}, detected diamond period = {best_lag} px")
    return sw, best_lag


def build_kaltim_wastra_ribbon() -> Image.Image:
    """Build a phase-locked seamless 1360x164 East Kalimantan green-gold diamond divider ribbon."""
    h_tile, period_raw = _prepare_kaltim_batik_swatch()
    n_periods = max(3, min(6, (h_tile.width - 40) // period_raw))
    x0 = (h_tile.width - n_periods * period_raw) // 2
    h_tile = h_tile.crop((x0, 0, x0 + n_periods * period_raw, h_tile.height))
    tw, th = h_tile.size

    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120
    scale = rib_h / th
    period_px = max(24, int(round(period_raw * scale)))
    tile_w = period_px * n_periods
    tile = h_tile.resize((tile_w, rib_h), Image.Resampling.LANCZOS).convert("RGBA")

    blend_w = period_px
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

    out_p = OUT_DIR / "kaltim_wastra_batik_kaltim_real.png"
    out.save(out_p, "PNG")
    print(f"Saved seamless East Kalimantan Batik divider ribbon: {out.size} -> {out_p.name}")
    return out


def _draw_dayak_diamond_star(d: ImageDraw.ImageDraw, cx: float, cy: float, rx: float, ry: float, col: int):
    """East Kalimantan Batik / Ulap Doyo double-nested diamond + central seed dot."""
    d.polygon([(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)], fill=col)
    d.polygon([(cx, cy - ry * 0.62), (cx + rx * 0.62, cy), (cx, cy + ry * 0.62), (cx - rx * 0.62, cy)], fill=0)
    d.polygon([(cx, cy - ry * 0.30), (cx + rx * 0.30, cy), (cx, cy + ry * 0.30), (cx - rx * 0.30, cy)], fill=col)


def build_wastra_watermark_texture() -> Image.Image:
    """
    Crisp 2x Ultra-HD (1560x1280) diagonal Deep-Navy East Kalimantan Batik / Dayak filigree:
    - Rhythmic nested Ulap Doyo / Batik Kaltim diamond lattice echoing Hafizha's Batik hem,
    - Delicate interlocking Dayak scroll tendrils (Kalung / Sulur) between corridors.
    """
    out_w, out_h = 1560, 1280
    cw, ch = 4400, 4400
    c_full, c_mid, c_soft, c_fine = 255, 192, 134, 86

    sheet = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(sheet)

    band_unit = 340
    motif_pitch = 210
    band_idx = 0

    for base_y in range(-300, ch + 400, band_unit):
        # 1. Nested Kaltim Diamond Lattice Corridor (matches hem border 1:1)
        by = base_y + 72
        stagger = (motif_pitch // 2) if (band_idx % 2 == 1) else 0
        col_m = c_full if (band_idx % 2 == 0) else c_mid
        for bx in range(-motif_pitch + stagger, cw + motif_pitch, motif_pitch):
            _draw_dayak_diamond_star(d, bx, by, rx=58, ry=46, col=col_m)
            mx = bx + motif_pitch // 2
            d.polygon([(mx, by - 14), (mx + 14, by), (mx, by + 14), (mx - 14, by)], fill=c_soft)
        d.line([(0, by - 62), (cw, by - 62)], fill=c_fine, width=3)
        d.line([(0, by + 62), (cw, by + 62)], fill=c_fine, width=3)

        # 2. Flowing Dayak Sulur (twin wave vine + tendril curls)
        sy = base_y + 235
        for phase, col_w in ((0.0, c_mid), (math.pi, c_soft)):
            pts = []
            for x in range(0, cw + 16, 16):
                ang = (x / 160.0) * math.pi + phase
                pts.append((x, sy + math.sin(ang) * 20.0))
            d.line(pts, fill=col_w, width=5)
        for x in range(80, cw, 160):
            d.ellipse([x - 10, sy - 10, x + 10, sy + 10], outline=c_fine, width=3)
        band_idx += 1

    rot = sheet.rotate(44, resample=Image.Resampling.BICUBIC)
    rx0 = (rot.width - out_w * 2) // 2
    ry0 = (rot.height - out_h * 2) // 2
    alpha_mask = rot.crop((rx0, ry0, rx0 + out_w * 2, ry0 + out_h * 2)).resize((out_w, out_h), Image.Resampling.LANCZOS)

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

    out_p = OUT_DIR / "kaltim_wastra_watermark.png"
    wm.save(out_p, "PNG")
    print(f"Saved crisp 2x East Kalimantan Batik filigree watermark: {wm.size} -> {out_p.name}")
    return wm


def main():
    hero = build_coelogyne_hero()

    mosque = Image.open(REF_DIR / "islamic_center_samarinda_1.jpg")
    make_feathered_real_landmark(mosque, target_w=2200).save(OUT_DIR / "kaltim_bg_islamic_center_color.png")

    tari = Image.open(REF_DIR / "tari_enggang_kaltim.jpg")
    make_feathered_real_landmark(tari, target_w=2200).save(OUT_DIR / "kaltim_bg_tari_enggang_color.png")

    rib = build_kaltim_wastra_ribbon()
    build_wastra_watermark_texture()

    # Save dark-navy QA sheet for hero plate + divider ribbon
    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    ih = hero.resize((int(hero.width * 950 / hero.height), 950), Image.Resampling.LANCZOS)
    ir = rib.resize((int(rib.width * 110 / rib.height), 110), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (max(ih.width, ir.width) + 80, ih.height + ir.height + 100), (18, 59, 93, 255))
    qa.alpha_composite(ih, ((qa.width - ih.width) // 2, 30))
    qa.alpha_composite(ir, ((qa.width - ir.width) // 2, ih.height + 60))
    qa.convert("RGB").save(scratch / "qa_kaltim_hero_wastra.jpg", quality=93)
    print("All 5 East Kalimantan assets built + QA saved!")


if __name__ == "__main__":
    main()
