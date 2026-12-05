"""
Build 100% Real-First South Sulawesi Heritage Assets (Khodijah — Flora Borassus flabellifer / Pohon Lontar):
  1. borassus_hero_botanical.png         : Centered 19th-c. hand-colored botanical plate (Borassus flabellifer)
  2. sulsel_bg_masjid99_color.png       : Real bright daytime Masjid 99 Kubah, Makassar (Batik landmark backdrop)
  3. sulsel_bg_pakarena_color.png       : Real vibrant Tari Pakarena dancers in Baju Bodo & Lipa' Sabbe (Adat backdrop)
  4. sulsel_wastra_tenun_sulsel_real.png: Straightened seamless Bugis/Makassar Tenun Ikat ribbon (1360x164)
  5. sulsel_wastra_watermark.png        : 2x Ultra-HD diagonal Deep-Navy Tenun Sulsel filigree (1560x1280)
"""

from collections import deque
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

DELEGATE_DIR = Path(__file__).resolve().parents[1]
BASE_DIR = DELEGATE_DIR.parents[1]
sys.path.insert(0, str(BASE_DIR / "shared" / "scripts"))
from portrait_quality import decontaminate_cutout_edges  # noqa: E402

REF_DIR = DELEGATE_DIR / "references"
RAW_DIR = DELEGATE_DIR / "raw"
OUT_DIR = DELEGATE_DIR / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_feathered_real_landmark(
    im: Image.Image,
    target_w: int = 2200,
    brightness: float = 1.04,
    contrast: float = 1.12,
    color: float = 1.15,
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


def build_borassus_hero() -> Image.Image:
    """
    Extract crisp 19th-c. museum botanical lithograph & watercolor plate (Borassus flabellifer):
      - Removes pure solid white paper cleanly across outer margins & small enclosed gaps between fan fronds.
      - Preserves 100% of delicate hand-colored leaf veins, mahogany/gold Siwalan fruits, & stippled trunk vignette.
    """
    raw = Image.open(REF_DIR / "borassus_botanical_plate.jpg").convert("RGB")
    # Native 2x progressive upscale to crisp editorial size (~2000px) with luminance clarity
    work_w = 2000
    im = raw.resize((work_w, int(raw.height * work_w / raw.width)), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    def is_white_paper(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        chroma = max(r, g, b) - min(r, g, b)
        return lum >= 242 and chroma <= 12

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_white_paper(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    # Seed interior pure-white gaps cleanly between radiating petioles and pleated palmate fronds
    for y in range(int(h * 0.14), int(h * 0.72), 4):
        for x in range(int(w * 0.14), int(w * 0.86), 4):
            r, g, b = px[x, y]
            if (r + g + b) / 3.0 >= 246 and (max(r, g, b) - min(r, g, b)) <= 8:
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_white_paper(nx, ny):
                        bg_mask[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x]:
                apx[x, y] = 0
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))

    # Gentle bottom fade across trunk vignette tip
    apx = alpha.load()
    fade_y = int(h * 0.87)
    for y in range(fade_y, h):
        fac = max(0.0, 1.0 - (y - fade_y) / max(1, h - fade_y)) ** 1.4
        for x in range(w):
            apx[x, y] = int(apx[x, y] * fac)

    rgb = ImageEnhance.Color(im).enhance(1.14)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.06)
    rgba = rgb.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)
    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=4)
    out_p = OUT_DIR / "borassus_hero_botanical.png"
    rgba.save(out_p, "PNG")
    print(f"Saved Botanical 19th-c. Borassus flabellifer Hero: {rgba.size} -> {out_p.name}")
    return rgba


def _prepare_sulsel_tenun_swatch() -> Image.Image:
    """Extract spotless pure plaid Bugis-Makassar Lipa' Sabbe silk directly below Baju Bodo pearl hem."""
    im = Image.open(RAW_DIR / "HALF BODY fix Recommended .JPG").convert("RGB")
    w, h = im.size
    # Crop strictly INSIDE the silk plaid check area (zero maroon hem & zero white pearl beads)
    swatch = im.crop((int(w * 0.458), int(h * 0.865), int(w * 0.585), int(h * 0.968)))
    swatch = swatch.rotate(3.5, resample=Image.Resampling.BICUBIC)
    sw, sh = swatch.size
    swatch = swatch.crop((int(sw * 0.06), int(sh * 0.06), int(sw * 0.94), int(sh * 0.94)))
    swatch = ImageEnhance.Color(swatch).enhance(1.26)
    swatch = ImageEnhance.Contrast(swatch).enhance(1.16)
    swatch = ImageEnhance.Brightness(swatch).enhance(1.08)
    return swatch


def build_sulsel_wastra_ribbon():
    """
    Create a straight, seamlessly tiled 1360x164 South Sulawesi Tenun capsule-pill ribbon
    using one-way translational crossfade (zero mirror pinch).
    """
    swatch = _prepare_sulsel_tenun_swatch()
    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120

    # Normalize column luminance gently to remove fabric fold shadows
    col_means = []
    bpx = swatch.load()
    for x in range(swatch.width):
        s = sum(sum(bpx[x, y]) for y in range(swatch.height)) / (swatch.height * 3.0)
        col_means.append(max(1.0, s))
    target_m = (sum(col_means) / len(col_means)) * 1.12
    for x in range(swatch.width):
        gain = min(1.42, max(0.78, target_m / col_means[x]))
        for y in range(swatch.height):
            r, g, b = bpx[x, y]
            bpx[x, y] = (min(255, int(r * gain)), min(255, int(g * gain)), min(255, int(b * gain)))

    tile_w = max(240, int(swatch.width * rib_h / swatch.height))
    tile = swatch.resize((tile_w, rib_h), Image.Resampling.LANCZOS).convert("RGBA")

    blend_w = min(96, tile_w // 3)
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
                for by in range(part.height):
                    ap[bx, by] = a_val
            part.putalpha(am)
        band.alpha_composite(part, (x_pos, 0))
        x_pos += tile_w - blend_w
        first = False

    mask = Image.new("L", (rib_w, rib_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, rib_w - 1, rib_h - 1], radius=rib_h // 2, fill=255)
    band.putalpha(mask)

    canvas = Image.new("RGBA", (w_out, h_out), (0, 0, 0, 0))
    px0, py0 = (w_out - rib_w) // 2, (h_out - rib_h) // 2
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([px0 - 5, py0 - 5, px0 + rib_w + 4, py0 + rib_h + 4], radius=(rib_h + 10) // 2, fill=(18, 59, 93, 255))
    d.rounded_rectangle([px0 - 2, py0 - 2, px0 + rib_w + 1, py0 + rib_h + 1], radius=(rib_h + 4) // 2, outline=(217, 164, 65, 255), width=3)
    canvas.alpha_composite(band, (px0, py0))

    for dx in (px0 - 30, px0 + rib_w + 30):
        cy = h_out // 2
        d.polygon([(dx, cy - 8), (dx + 8, cy), (dx, cy + 8), (dx - 8, cy)], fill=(18, 59, 93, 255), outline=(217, 164, 65, 255))

    out_p = OUT_DIR / "sulsel_wastra_tenun_sulsel_real.png"
    canvas.save(out_p, "PNG")
    print(f"Saved seamless South Sulawesi Tenun ribbon: {band.size}")
    return canvas


def _draw_bugis_sabbe_motif(d: ImageDraw.ImageDraw, cx: int, cy: int, size: int, col: int):
    """Draw an authentic Bugis Sengkang Lipa' Sabbe geometric floral-diamond motif."""
    pts_out = [(cx, cy - size), (cx + size, cy), (cx, cy + size), (cx - size, cy)]
    d.polygon(pts_out, outline=col, width=4)
    s2 = int(size * 0.64)
    pts_mid = [(cx, cy - s2), (cx + s2, cy), (cx, cy + s2), (cx - s2, cy)]
    d.polygon(pts_mid, outline=col, width=4)
    s3 = int(size * 0.28)
    pts_in = [(cx, cy - s3), (cx + s3, cy), (cx, cy + s3), (cx - s3, cy)]
    d.polygon(pts_in, fill=col)
    r_dot = max(4, size // 10)
    for dx, dy in ((0, -size - r_dot * 2), (size + r_dot * 2, 0), (0, size + r_dot * 2), (-size - r_dot * 2, 0)):
        d.ellipse([cx + dx - r_dot, cy + dy - r_dot, cx + dx + r_dot, cy + dy + r_dot], fill=col)


def build_wastra_watermark_texture() -> Image.Image:
    """
    2x Ultra-HD crisp Deep-Navy Bugis Lipa' Sabbe (Sengkang) plaid & Bunga Sabbe filigree watermark (1560x1280)
    matched directly to Khodijah's center pill weave so pattern reads vividly behind Mist & Portraits.
    """
    out_w, out_h = 1560, 1280
    cw, ch = out_w * 2, out_h * 2
    sheet = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(sheet)

    pitch = 420
    c_bold, c_mid, c_fine = 240, 185, 130

    for pos in range(-pitch, max(cw, ch) + pitch, pitch):
        for dx, w_l, col in ((-34, 5, c_bold), (-16, 4, c_mid), (0, 5, c_fine), (16, 4, c_mid), (34, 5, c_bold)):
            d.line([(pos + dx, 0), (pos + dx, ch)], fill=col, width=w_l)
        for dy, w_l, col in ((-34, 5, c_bold), (-16, 4, c_mid), (0, 5, c_fine), (16, 4, c_mid), (34, 5, c_bold)):
            d.line([(0, pos + dy), (cw, pos + dy)], fill=col, width=w_l)

    for yi, y_c in enumerate(range(pitch // 2, ch + pitch, pitch)):
        for xi, x_c in enumerate(range(pitch // 2, cw + pitch, pitch)):
            if (xi + yi) % 2 == 0:
                _draw_bugis_sabbe_motif(d, x_c, y_c, size=82, col=c_bold)
            else:
                _draw_bugis_sabbe_motif(d, x_c, y_c, size=48, col=c_mid)
        for x_l in range(0, cw + pitch, pitch):
            _draw_bugis_sabbe_motif(d, x_l, y_c, size=24, col=c_bold)

    rot = sheet.rotate(-42, resample=Image.Resampling.BICUBIC)
    rx0 = (rot.width - cw) // 2
    ry0 = (rot.height - ch) // 2
    crop_hi = rot.crop((rx0, ry0, rx0 + cw, ry0 + ch))
    alpha_mask = crop_hi.resize((out_w, out_h), Image.Resampling.LANCZOS)

    rmask = Image.new("L", (out_w, out_h), 0)
    ImageDraw.Draw(rmask).ellipse(
        [int(out_w * 0.08), int(out_h * 0.08), int(out_w * 0.92), int(out_h * 0.92)],
        fill=255,
    )
    rmask = rmask.filter(ImageFilter.GaussianBlur(130))
    rm_px = rmask.load()
    apx = alpha_mask.load()
    for y in range(out_h):
        for x in range(out_w):
            apx[x, y] = (apx[x, y] * rm_px[x, y]) // 255

    wm = Image.new("RGBA", (out_w, out_h), (18, 59, 93, 255))
    wm.putalpha(alpha_mask)
    out_p = OUT_DIR / "sulsel_wastra_watermark.png"
    wm.save(out_p, "PNG")
    print(f"Saved crisp 2x Ultra-HD Lipa' Sabbe watermark: {wm.size}")
    return wm


def main():
    build_borassus_hero()

    # 1. Landmark Backdrop (Batik): Bright sunlit Masjid 99 Kubah, Makassar
    m99 = Image.open(REF_DIR / "masjid_99_kubah_makassar.jpg")
    mw, mh = m99.size
    m99_crop = m99.crop((int(mw * 0.07), int(mh * 0.08), int(mw * 0.92), int(mh * 0.88)))
    make_feathered_real_landmark(m99_crop, target_w=2200, brightness=1.02, contrast=1.10, color=1.14).save(
        OUT_DIR / "sulsel_bg_masjid99_color.png"
    )

    # 2. Culture Backdrop (Baju Adat): Vibrant Tari Pakarena dancers (Baju Bodo & Lipa' Sabbe)
    pak = Image.open(REF_DIR / "tari_pakarena_sulsel.jpg")
    pw, ph = pak.size
    pak_crop = pak.crop((int(pw * 0.02), int(ph * 0.00), int(pw * 0.96), int(ph * 0.88)))
    make_feathered_real_landmark(pak_crop, target_w=2200, brightness=1.06, contrast=1.06, color=1.10).save(
        OUT_DIR / "sulsel_bg_pakarena_color.png"
    )

    build_sulsel_wastra_ribbon()
    build_wastra_watermark_texture()
    print("All 5 South Sulawesi heritage assets built cleanly!")


if __name__ == "__main__":
    main()
