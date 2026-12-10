"""
Build South Kalimantan Heritage Assets (15 South Kalimantan — Gastin Gabriel — Fauna Enggang Badak / Buceros rhinoceros):
  1. hornbill_hero_plate.png              : Crisp transparent cutout of J.G. Keulemans 19th-c zoological plate Buceros rhinoceros
  2. kalsel_bg_sabilal_muhtadin_color.png : Feathered Masjid Raya Sabilal Muhtadin fallback
  3. kalsel_bg_lok_baintan_color.png      : Feathered Pasar Terapung Lok Baintan fallback
  4. kalsel_wastra_sasirangan_real.png    : Straightened, seamless (non-mirrored) Banjar gold-crimson diamond ribbon (1360x164)
  5. kalsel_wastra_watermark.png          : Crisp 2x Deep-Navy Sasirangan & Banjar Sulam Emas filigree watermark (1560x1280)
"""

import math
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

DELEGATE_DIR = Path(__file__).resolve().parents[1]
REF_DIR = DELEGATE_DIR / "references"
RAW_DIR = DELEGATE_DIR / "raw"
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


def build_hornbill_hero() -> Image.Image:
    """
    Isolate the 19th-century J.G. Keulemans zoological lithograph (Elliot's Monograph of the
    Bucerotidae, Plate IV: Buceros rhinoceros) onto clean transparent RGBA:
    - Crops strictly inside page edges, removing book clip at top & plate text captions at bottom.
    - Flood-fills pale cream archival paper + soft pale-sky wash margins around branches/leaves.
    - Applies silky luminance/chroma ramp so soft lithographic foliage blends without paper halos.
    """
    src = Image.open(REF_DIR / "hornbill_plate4.jpg").convert("RGB")
    w0, h0 = src.size
    # Strictly inside leather top clip (y>=0.13) and plate captions ("J.G.Keulemans", "BUCEROS RHINOCEROS", y<=0.935)
    im = src.crop((int(w0 * 0.08), int(h0 * 0.13), int(w0 * 0.92), int(h0 * 0.935)))
    w, h = im.size
    px = im.load()

    def is_paper_or_sky_wash(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        # Cream/warm aged archival paper or pale bluish-grey lithograph sky wash near perimeter
        if lum >= 186 and sat <= 32:
            return True
        if lum >= 175 and b >= r + 3 and sat <= 24:
            return True
        return False

    # Protect the ivory-white tail feathers & belly of both foreground & smaller hornbills
    # Tail of hero hornbill sits lower-right (x: 0.72..0.95, y: 0.60..0.98)
    # Tail of mid/left hornbills sits lower-left (x: 0.14..0.44, y: 0.56..0.95)
    # Yellow beak/casque protected by saturation > 25, plus ivory tail tip guard
    def _pt_in_poly(xf: float, yf: float, poly: list[tuple[float, float]]) -> bool:
        inside = False
        j = len(poly) - 1
        for i in range(len(poly)):
            xi, yi = poly[i]
            xj, yj = poly[j]
            if ((yi > yf) != (yj > yf)) and (xf < (xj - xi) * (yf - yi) / ((yj - yi) or 1e-9) + xi):
                inside = not inside
            j = i
        return inside

    # Tight angled tail polygon strictly inside the hero hornbill's white/black tail feathers (zero paper box!)
    hero_tail_poly = [
        (0.832, 0.61), (0.895, 0.61), (0.905, 0.74), (0.892, 0.84),
        (0.875, 0.945), (0.822, 0.955), (0.808, 0.84), (0.818, 0.72),
    ]
    small_tail_poly = [
        (0.28, 0.62), (0.36, 0.62), (0.35, 0.88), (0.27, 0.88),
    ]

    def is_protected_bird(x: int, y: int) -> bool:
        xf, yf = x / w, y / h
        if _pt_in_poly(xf, yf, hero_tail_poly):
            return True
        if 0.56 <= xf <= 0.70 and 0.54 <= yf <= 0.68:
            return True  # Hero white fluffy thigh
        if _pt_in_poly(xf, yf, small_tail_poly):
            return True  # Smaller hornbills white tail feathers
        return False

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and not is_protected_bird(sx, sy) and is_paper_or_sky_wash(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if not is_protected_bird(nx, ny) and is_paper_or_sky_wash(nx, ny):
                        bg[idx] = 1
                        q.append((nx, ny))

    # Also dissolve small enclosed sky pockets strictly above branch/between upper twigs (y < 0.46)
    for y in range(int(h * 0.10), int(h * 0.46)):
        for x in range(int(w * 0.14), int(w * 0.78)):
            idx = y * w + x
            if not bg[idx] and not is_protected_bird(x, y):
                r, g, b = px[x, y]
                lum = (r + g + b) / 3.0
                sat = max(r, g, b) - min(r, g, b)
                if lum >= 204 and sat <= 16:
                    bg[idx] = 1

    # Soft watercolor alpha ramp so lithograph sky wash edges feather delicately
    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0
            elif not is_protected_bird(x, y):
                r, g, b = px[x, y]
                lum = (r + g + b) / 3.0
                sat = max(r, g, b) - min(r, g, b)
                # Dissolve faint outer grey/cream sky shading cleanly into transparency
                if lum > 172 and sat < 30:
                    apx[x, y] = int(max(0, min(255, (198 - lum) * (255.0 / 26.0))))

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))

    rgb = ImageEnhance.Color(im).enhance(1.10)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.06)
    rgba = rgb.convert("RGBA")
    rgba.putalpha(alpha)

    # Trim any residual 2% top/bottom aged edge artifacts and dissolve outer perimeter fade
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)
    rw, rh = rgba.size
    rgba = rgba.crop((int(rw * 0.01), int(rh * 0.025), int(rw * 0.99), int(rh * 0.985)))
    # Clear any remaining detached cream paper flecks outside main lithograph cluster
    apx2 = rgba.split()[3].load()
    rpx2 = rgba.load()
    for yy in range(rgba.height):
        for xx in range(rgba.width):
            r, g, b, a = rpx2[xx, yy]
            if a > 0 and (yy < int(rgba.height * 0.035) or yy > int(rgba.height * 0.965)):
                if (r + g + b) / 3.0 > 180 and (max(r, g, b) - min(r, g, b)) < 34:
                    rpx2[xx, yy] = (0, 0, 0, 0)

    # Upscale to crisp museum plate size (~2100 px wide)
    target_w = 2100
    target_h = int(rgba.height * target_w / rgba.width)
    rgba = rgba.resize((target_w, target_h), Image.Resampling.LANCZOS)

    out_p = OUT_DIR / "hornbill_hero_plate.png"
    rgba.save(out_p, "PNG")
    print(f"Saved J.G. Keulemans Buceros rhinoceros plate cutout: {rgba.size} -> {out_p.name}")
    return rgba


def _prepare_banjar_sulam_swatch() -> Image.Image:
    """
    Extract the dead-straight, gleaming crimson-velvet & gold-diamond vertical border strip directly
    from Gastin's authentic Banjar Adat suit (right chest panel x=56.8%..61.8%, y=25.5%..41.5%).
    """
    src = RAW_DIR / "Full Body - Gastin Gabriel J.png"
    im = Image.open(src).convert("RGB")
    w, h = im.size
    swatch = im.crop((int(w * 0.555), int(h * 0.250), int(w * 0.600), int(h * 0.425)))
    # Level slight fabric drape angle so crimson-gold Banjar diamonds match seamlessly left-to-right
    swatch = swatch.rotate(-1.6, resample=Image.Resampling.BICUBIC)
    sw, sh = swatch.size
    swatch = swatch.crop((int(sw * 0.14), int(sh * 0.08), int(sw * 0.80), int(sh * 0.92)))
    swatch = ImageEnhance.Color(swatch).enhance(1.10)
    swatch = ImageEnhance.Contrast(swatch).enhance(1.10)
    return swatch


def build_kalsel_wastra_ribbon() -> Image.Image:
    """
    Build a straight, seamlessly tiled 1360x164 South Kalimantan capsule-pill divider ribbon
    using translational crossfade (NEVER mirror pinch!) from Gastin's authentic crimson-gold Banjar trim.
    """
    swatch = _prepare_banjar_sulam_swatch()
    h_tile = swatch.rotate(90, expand=True)
    # Crop strictly to 5 exact diamond periods (period = 31 px -> 155 px) for phase-locked seamless tiling!
    period_raw = 31
    h_tile = h_tile.crop((18, 0, 18 + period_raw * 5, h_tile.height))
    tw, th = h_tile.size

    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120
    scale = rib_h / th
    period_px = max(24, int(round(period_raw * scale)))
    tile_w = period_px * 5
    tile = h_tile.resize((tile_w, rib_h), Image.Resampling.LANCZOS).convert("RGBA")

    # Crossfade across exactly 1 full diamond period so every diamond aligns 100% in phase!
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

    out_p = OUT_DIR / "kalsel_wastra_sasirangan_real.png"
    out.save(out_p, "PNG")
    print(f"Saved seamless Banjar crimson-gold wastra ribbon: {out.size} -> {out_p.name}")
    return out


def _draw_banjar_iris_diamond(d: ImageDraw.ImageDraw, cx: float, cy: float, rx: float, ry: float, col: int):
    """Banjar hollow lozenge + jewel center matching the gold embroidery on Gastin's Adat suit."""
    d.polygon([(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)], fill=col)
    d.polygon([(cx, cy - ry * 0.56), (cx + rx * 0.56, cy), (cx, cy + ry * 0.56), (cx - rx * 0.56, cy)], fill=0)
    d.polygon([(cx, cy - ry * 0.24), (cx + rx * 0.24, cy), (cx, cy + ry * 0.24), (cx - rx * 0.24, cy)], fill=col)


def build_wastra_watermark_texture() -> Image.Image:
    """
    Crisp 2x Ultra-HD (1560x1280) diagonal Deep-Navy Sasirangan & Banjar Sulam Emas filigree:
    - Gently undulating Ombak Sinampur Karang (flowing river waves of Banjarmasin),
    - Rhythmic Banjar hollow lozenge diamonds (Iris Pudak) echoing Gastin's crimson-gold suit & divider ribbon.
    """
    out_w, out_h = 1560, 1280
    cw, ch = 4400, 4400
    c_full = 255
    c_mid = 190
    c_soft = 132
    c_fine = 88

    sheet = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(sheet)

    band_unit = 360
    motif_pitch = 230
    band_idx = 0

    for base_y in range(-300, ch + 400, band_unit):
        # 1. Flowing Sasirangan "Ombak Sinampur Karang" sinusoidal ripple ribbon
        wy = base_y + 48
        for dy_off, wl, cl in ((-24, 5, c_mid), (0, 6, c_full), (24, 5, c_mid)):
            pts = []
            for x in range(0, cw + 16, 16):
                ang = (x / 180.0) * math.pi
                pts.append((x, wy + dy_off + math.sin(ang) * 14.0))
            d.line(pts, fill=cl, width=wl)

        # Tiny stitch dots (traditional Sasirangan jelujur resist dots!) along wave troughs
        for x in range(45, cw, 90):
            ang = (x / 180.0) * math.pi
            yy = wy + math.sin(ang) * 14.0
            d.ellipse([x - 4, yy - 42, x + 4, yy - 34], fill=c_fine)
            d.ellipse([x - 4, yy + 34, x + 4, yy + 42], fill=c_fine)

        # 2. Banjar Iris Pudak lozenge diamond corridor (matches the divider strip 1:1)
        by = base_y + 225
        stagger = (motif_pitch // 2) if (band_idx % 2 == 1) else 0
        col_m = c_full if (band_idx % 2 == 0) else c_mid
        for bx in range(-motif_pitch + stagger, cw + motif_pitch, motif_pitch):
            _draw_banjar_iris_diamond(d, bx, by, rx=56, ry=44, col=col_m)
            # Flanking pearl bead between lozenges
            mx = bx + motif_pitch // 2
            d.ellipse([mx - 9, by - 9, mx + 9, by + 9], fill=c_soft)
        d.line([(0, by - 66), (cw, by - 66)], fill=c_fine, width=3)
        d.line([(0, by + 66), (cw, by + 66)], fill=c_fine, width=3)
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

    out_p = OUT_DIR / "kalsel_wastra_watermark.png"
    wm.save(out_p, "PNG")
    print(f"Saved crisp 2x Sasirangan & Banjar filigree watermark: {wm.size} -> {out_p.name}")
    return wm


def main():
    build_hornbill_hero()

    sabilal = Image.open(REF_DIR / "sabilal_muhtadin_front.jpg")
    make_feathered_real_landmark(sabilal, target_w=2200).save(OUT_DIR / "kalsel_bg_sabilal_muhtadin_color.png")

    lok = Image.open(REF_DIR / "lok_baintan_4.jpg")
    make_feathered_real_landmark(lok, target_w=2200).save(OUT_DIR / "kalsel_bg_lok_baintan_color.png")

    build_kalsel_wastra_ribbon()
    build_wastra_watermark_texture()
    print("All 5 South Kalimantan assets built successfully!")


if __name__ == "__main__":
    main()
