"""
Build 100% Real-First East Nusa Tenggara Heritage Assets (14 NTT — Ecy — Flora Delonix regia / Flamboyan):
  1. delonix_hero_1880.png               : Crisp transparent cutout of 1880 Blanco Flora de Filipinas Delonix regia plate
  2. ntt_bg_danau_kelimutu_color.png     : Feathered Danau Kelimutu fallback
  3. ntt_bg_tari_caci_color.png          : Feathered Tari Caci NTT fallback
  4. ntt_wastra_tenun_rote_real.png      : Seamless pill-framed Tenun Ikat Rote ribbon (1360x164)
  5. ntt_wastra_watermark.png            : Crisp 2x Deep-Navy Tenun Ikat NTT stepped-diamond filigree watermark (1560x1280)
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


def build_delonix_hero() -> Image.Image:
    """
    Isolate the vivid hand-colored 1880 Blanco Flora de Filipinas Delonix regia flowering branch
    (vermilion Flamboyan blossoms + rich emerald bipinnate foliage), cleanly removing the monochrome
    uncolored background pod & leaf sketch so the vibrant botanical spray gleams inside the medallion!
    """
    im = Image.open(REF_DIR / "delonix_regia_blanco.jpg").convert("RGB")
    w, h = im.size
    px = im.load()

    # Softly remove the uncolored grayscale background pod (top-left) and uncolored right-hand leaf outline,
    # keeping all vivid hand-colored vermilion petals, orange stamens, green buds, stems & green leaflets!
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            sat = max(r, g, b) - min(r, g, b)
            lum = (r + g + b) / 3.0
            # Uncolored monochrome gray pencil/lithograph lines have very low chroma (sat <= 20)
            # Keep dark colored shadow outlines ONLY immediately adjacent to strong color, or erase gray sketch
            if sat <= 18 and lum >= 65:
                px[x, y] = (255, 255, 255)
            elif y < int(h * 0.25) and sat <= 28:
                px[x, y] = (255, 255, 255)
            elif x > int(w * 0.62) and y < int(h * 0.85) and sat <= 26:
                px[x, y] = (255, 255, 255)

    # Erase any remaining isolated monochrome pod outline specks in upper-left (y < 0.24)
    ImageDraw.Draw(im).rectangle([0, 0, w, int(h * 0.23)], fill=(255, 255, 255))

    def is_white(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        return r >= 234 and g >= 234 and b >= 234 and (max(r, g, b) - min(r, g, b)) <= 16

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_white(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for y in range(6, h - 6, 4):
        for x in range(6, w - 6, 4):
            if is_white(x, y):
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_white(nx, ny):
                        bg[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0

    # Keep only meaningful colored components (>= 120 px) to eliminate tiny dust flecks from removed sketch
    fg_vis = bytearray(w * h)
    keep_a = Image.new("L", (w, h), 0)
    kpx = keep_a.load()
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
                if len(comp) >= 180:
                    for cx, cy in comp:
                        kpx[cx, cy] = 255

    keep_a = keep_a.filter(ImageFilter.GaussianBlur(0.8))
    rgb = ImageEnhance.Color(im).enhance(1.06)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.05)
    rgba = rgb.convert("RGBA")
    rgba.putalpha(keep_a)

    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    target_h = 2000
    target_w = int(rgba.width * target_h / rgba.height)
    rgba = rgba.resize((target_w, target_h), Image.Resampling.LANCZOS)

    out_p = OUT_DIR / "delonix_hero_1880.png"
    rgba.save(out_p, "PNG")
    print(f"Saved 1880 Blanco Delonix regia cutout: {rgba.size} -> {out_p.name}")
    return rgba


def build_ntt_wastra_ribbon() -> Image.Image:
    """
    Extract crisp, straight, seamlessly tiled 1360x164 Tenun Ikat Rote (black-white-crimson-gold diamonds)
    capsule-pill divider directly from Ecy's authentic Tenun Rote border panel!
    """
    src = DELEGATE_DIR / "raw" / "Full body - Baju Adat Rote NTT.png"
    im = Image.open(src).convert("RGB")
    w, h = im.size
    # Rich horizontal geometric diamond hem band of Ecy's authentic Tenun Ikat Rote skirt!
    swatch = im.crop((int(w * 0.405), int(h * 0.745), int(w * 0.600), int(h * 0.818)))
    swatch = ImageEnhance.Color(swatch).enhance(1.16)
    swatch = ImageEnhance.Contrast(swatch).enhance(1.12)
    tw, th = swatch.size

    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120
    tile_w = max(180, int(tw * rib_h / th))
    tile = swatch.resize((tile_w, rib_h), Image.Resampling.LANCZOS).convert("RGBA")

    blend_w = min(40, tile_w // 3)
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

    out_p = OUT_DIR / "ntt_wastra_tenun_rote_real.png"
    out.save(out_p, "PNG")
    print(f"Saved seamless Tenun Rote NTT ribbon: {out.size} -> {out_p.name}")
    return out


def _draw_ikat_ntt_diamond(d: ImageDraw.ImageDraw, cx: float, cy: float, rx: float, ry: float, col: int):
    """Authentic stepped Tenun Ikat Rote/NTT double-diamond & central star motif."""
    pts = [
        (cx, cy - ry),
        (cx + rx * 0.42, cy - ry * 0.58),
        (cx + rx * 0.72, cy - ry * 0.28),
        (cx + rx, cy),
        (cx + rx * 0.72, cy + ry * 0.28),
        (cx + rx * 0.42, cy + ry * 0.58),
        (cx, cy + ry),
        (cx - rx * 0.42, cy + ry * 0.58),
        (cx - rx * 0.72, cy + ry * 0.28),
        (cx - rx, cy),
        (cx - rx * 0.72, cy - ry * 0.28),
        (cx - rx * 0.42, cy - ry * 0.58),
    ]
    d.polygon(pts, fill=col)
    d.polygon([(cx, cy - ry * 0.54), (cx + rx * 0.54, cy), (cx, cy + ry * 0.54), (cx - rx * 0.54, cy)], fill=0)
    # Central 4-point weaver's star
    s = min(rx, ry) * 0.28
    d.polygon([(cx, cy - s), (cx + s * 0.35, cy - s * 0.35), (cx + s, cy), (cx + s * 0.35, cy + s * 0.35),
               (cx, cy + s), (cx - s * 0.35, cy + s * 0.35), (cx - s, cy), (cx - s * 0.35, cy - s * 0.35)], fill=col)


def build_wastra_watermark_texture() -> Image.Image:
    """Crisp 2x Ultra-HD (1560x1280) diagonal Deep-Navy Tenun Ikat NTT stepped-diamond watermark."""
    out_w, out_h = 1560, 1280
    cw, ch = 4400, 4400
    c_full, c_mid, c_soft = 255, 192, 138

    sheet = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(sheet)

    band_unit = 360
    pitch = 260
    band_idx = 0

    for base_y in range(-300, ch + 400, band_unit):
        sy = base_y + 42
        d.line([(0, sy - 32), (cw, sy - 32)], fill=c_full, width=5)
        d.line([(0, sy + 32), (cw, sy + 32)], fill=c_full, width=5)
        for gx in range(0, cw, 36):
            d.polygon([(gx, sy - 14), (gx + 14, sy), (gx, sy + 14), (gx - 14, sy)], fill=c_mid)

        by = base_y + 220
        stagger = (pitch // 2) if (band_idx % 2 == 1) else 0
        col_m = c_full if (band_idx % 2 == 0) else c_mid
        for bx in range(-pitch + stagger, cw + pitch, pitch):
            _draw_ikat_ntt_diamond(d, bx, by, rx=72, ry=54, col=col_m)
            d.ellipse([bx + pitch // 2 - 7, by - 7, bx + pitch // 2 + 7, by + 7], fill=c_soft)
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
    out_p = OUT_DIR / "ntt_wastra_watermark.png"
    wm.save(out_p, "PNG")
    print(f"Saved crisp 2x Tenun Ikat NTT watermark: {wm.size} -> {out_p.name}")
    return wm


def main():
    build_delonix_hero()
    make_feathered_real_landmark(Image.open(REF_DIR / "danau_kelimutu_ntt.jpg"), target_w=2200).save(
        OUT_DIR / "ntt_bg_danau_kelimutu_color.png"
    )
    make_feathered_real_landmark(Image.open(REF_DIR / "tari_caci_ntt.jpg"), target_w=2200).save(
        OUT_DIR / "ntt_bg_tari_caci_color.png"
    )
    build_ntt_wastra_ribbon()
    build_wastra_watermark_texture()
    print("All NTT assets built successfully!")


if __name__ == "__main__":
    main()
