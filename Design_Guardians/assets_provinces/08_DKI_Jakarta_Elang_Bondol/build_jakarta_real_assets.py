"""
Build 100% Real-First DKI Jakarta Heritage Assets (Bintang Akbar — Fauna Elang Bondol / Haliastur indus):
  1. jakarta_hero_real.png            : High-res real wildlife photograph of Elang Bondol (Haliastur indus)
  2. jakarta_bg_monas_color.png       : Real bright daytime Aerial Monumen Nasional (Monas) & Merdeka Park (Batik BG)
  3. jakarta_bg_ondel_betawi_color.png: Real vibrant Ondel-Ondel Betawi cultural gallery/parade (Adat BG)
  4. jakarta_wastra_batik_betawi_real.png: Straightened seamless Batik Betawi floral & tumpal ribbon (1360x164)
  5. jakarta_wastra_watermark.png     : 2x Ultra-HD diagonal Deep-Navy Batik Betawi filigree matching center pill (1560x1280)
"""

from collections import deque
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

BASE_DIR = Path(r"d:\Haerul\AI-Agents-Pressmed\Design_Guardians")
sys.path.insert(0, str(BASE_DIR / "photos_delegates"))
from portrait_quality import decontaminate_cutout_edges  # noqa: E402

REF_DIR = BASE_DIR / "references" / "jakarta"
OUT_DIR = BASE_DIR / "assets_provinces" / "08_DKI_Jakarta_Elang_Bondol"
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


def build_elang_bondol_hero() -> Image.Image:
    """
    Extract crisp 100% authentic wildlife photograph of Elang Bondol (Haliastur indus) perched on mahogany fruit:
      - Flood-fills overcast white sky while protecting white crown/breast feathers with an inset silhouette polygon.
      - Removes out-of-focus background palm bokeh around the base and gently vignettes the mahogany perch.
    """
    raw = Image.open(REF_DIR / "haliastur_real_mahogany.jpg").convert("RGB")
    rw, rh = raw.size
    # Frame bird + mahogany fruit perch tightly with breathing room
    im = raw.crop((int(rw * 0.05), int(rh * 0.13), int(rw * 0.62), int(rh * 0.94)))
    work_w = 2200
    im = im.resize((work_w, int(im.height * work_w / im.width)), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Protective inset mask inside eagle head, neck, breast, and wings so bright ivory feathers stay 100% opaque
    protect = Image.new("L", (w, h), 0)
    poly_frac = [
        (0.58, 0.05), (0.69, 0.05), (0.76, 0.14), (0.75, 0.36),
        (0.72, 0.56), (0.62, 0.65), (0.56, 0.86), (0.37, 0.86),
        (0.24, 0.76), (0.14, 0.86), (0.08, 0.84), (0.21, 0.58),
        (0.35, 0.32), (0.48, 0.18), (0.55, 0.08),
    ]
    ImageDraw.Draw(protect).polygon([(int(fx * w), int(fy * h)) for fx, fy in poly_frac], fill=255)
    pr_px = protect.load()

    def is_bg(x: int, y: int) -> bool:
        if pr_px[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        chroma = max(r, g, b) - min(r, g, b)
        # Pure overcast sky + soft neutral bokeh around feathers
        if lum >= 218 and chroma <= 18:
            return True
        # Pale blurred bokeh palm rays strictly in lower background gaps
        if y > int(h * 0.65) and x < int(w * 0.42) and (g >= r - 2) and lum >= 145 and chroma <= 36:
            return True
        if y > int(h * 0.56) and x > int(w * 0.65) and lum >= 170:
            return True
        return False

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_bg(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    # Seed isolated sky pockets between tail/legs & mahogany fruits
    for y in range(int(h * 0.56), int(h * 0.96), 4):
        for x in range(int(w * 0.10), int(w * 0.92), 4):
            r, g, b = px[x, y]
            if (r + g + b) / 3.0 >= 222 and (max(r, g, b) - min(r, g, b)) <= 16:
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_bg(nx, ny):
                        bg_mask[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x]:
                apx[x, y] = 0
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.9))

    # Soft feathered keep-mask (NO hard cookie-cutter edge!) so distant right leaves & bottom perch dissolve into mist
    soft_keep = Image.new("L", (w, h), 255)
    sd = ImageDraw.Draw(soft_keep)
    # Fade lower-right cropped leaf edge gently & bottom edge smoothly
    sd.rectangle([0, int(h * 0.87), w, h], fill=0)
    sd.polygon([(int(w * 0.66), int(h * 0.54)), (w, int(h * 0.54)), (w, h), (int(w * 0.64), h)], fill=0)
    soft_keep = soft_keep.filter(ImageFilter.GaussianBlur(radius=68))
    sk_px = soft_keep.load()
    apx = alpha.load()
    for y in range(int(h * 0.48), h):
        for x in range(w):
            apx[x, y] = (apx[x, y] * sk_px[x, y]) // 255

    # Remove tiny isolated sky-halo dots or stray pixels cleanly via BFS component size check
    seen = bytearray(w * h)
    for sy in range(h):
        for sx in range(w):
            idx0 = sy * w + sx
            if not seen[idx0] and apx[sx, sy] > 18:
                comp = []
                cq = deque([(sx, sy)])
                seen[idx0] = 1
                while cq:
                    cx0, cy0 = cq.popleft()
                    comp.append((cx0, cy0))
                    for nx, ny in ((cx0 - 1, cy0), (cx0 + 1, cy0), (cx0, cy0 - 1), (cx0, cy0 + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if not seen[nidx] and apx[nx, ny] > 18:
                                seen[nidx] = 1
                                cq.append((nx, ny))
                if len(comp) < 400:
                    for cx0, cy0 in comp:
                        apx[cx0, cy0] = 0

    rgb = ImageEnhance.Color(im).enhance(1.10)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.07)
    rgb = ImageEnhance.Brightness(rgb).enhance(1.02)
    rgba = rgb.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)
    rgba = decontaminate_cutout_edges(rgba, core_alpha=230, search_r=4)
    out_p = OUT_DIR / "jakarta_hero_real.png"
    rgba.save(out_p, "PNG")
    print(f"Saved Real Elang Bondol Hero: {rgba.size} -> {out_p.name}")
    return rgba


def _prepare_betawi_swatch() -> Image.Image:
    """Extract spotless flat floral-butterfly section of real Batik Betawi (Tapak Kebo & Kupu-Kupu)."""
    im = Image.open(REF_DIR / "batik_betawi_tapak.jpg").convert("RGB")
    w, h = im.size
    # Cleanest flat middle-right panel rich with golden butterflies, orange flowers, and indigo-olive weave
    crop = im.crop((int(w * 0.50), int(h * 0.48), int(w * 0.74), int(h * 0.72)))
    crop = ImageEnhance.Color(crop).enhance(1.22)
    crop = ImageEnhance.Contrast(crop).enhance(1.14)
    crop = ImageEnhance.Brightness(crop).enhance(1.06)
    return crop


def build_jakarta_wastra_ribbon() -> Image.Image:
    """Create a 1360x164 seam-free flat-lit translational-tiled Batik Betawi floral-gold capsule divider."""
    sw = _prepare_betawi_swatch()
    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120

    # Use crisp, fold-free left/middle flat section & normalize vertical fold shadows before tiling
    band_src = sw.crop((int(sw.width * 0.04), int(sw.height * 0.24), int(sw.width * 0.72), int(sw.height * 0.68)))
    # Smoothly equalize horizontal column brightness so slight cloth fold dims vanish
    col_means = []
    bpx = band_src.load()
    for x in range(band_src.width):
        s = sum(sum(bpx[x, y]) for y in range(band_src.height)) / (band_src.height * 3.0)
        col_means.append(max(1.0, s))
    target_m = (sum(col_means) / len(col_means)) * 1.24
    for x in range(band_src.width):
        gain = min(1.55, max(0.76, target_m / col_means[x]))
        for y in range(band_src.height):
            r, g, b = bpx[x, y]
            bpx[x, y] = (min(255, int(r * gain)), min(255, int(g * gain)), min(255, int(b * gain)))

    tile_w = max(240, int(band_src.width * rib_h / band_src.height))
    tile = band_src.resize((tile_w, rib_h), Image.Resampling.LANCZOS).convert("RGBA")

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

    out_path = OUT_DIR / "jakarta_wastra_batik_betawi_real.png"
    out.save(out_path, "PNG")
    print(f"Saved seamless Batik Betawi ribbon: {out.size}")
    return out


def build_wastra_watermark_texture() -> Image.Image:
    """
    Create a crisp 2x Ultra-HD (1560x1280) seamless diagonal Deep-Navy Batik Betawi watermark
    from ONE continuous flat textile region of batik_betawi_tapak.jpg (zero tile grid cuts!).
    """
    im = Image.open(REF_DIR / "batik_betawi_tapak.jpg").convert("RGB")
    w, h = im.size
    # Single continuous large floral-and-butterfly section (no dark wall borders, no tiling seams!)
    crop = im.crop((int(w * 0.34), int(h * 0.08), int(w * 0.82), int(h * 0.72)))
    rot = crop.rotate(44, resample=Image.Resampling.BICUBIC, expand=True)
    out_w, out_h = 1560, 1280
    cx, cy = rot.width // 2, rot.height // 2
    span_w = int(min(rot.width, rot.height) * 0.68)
    span_h = int(span_w * out_h / out_w)
    core = rot.crop((cx - span_w // 2, cy - span_h // 2, cx + span_w // 2, cy + span_h // 2))
    core = core.resize((out_w, out_h), Image.Resampling.LANCZOS)

    # Extract warm golden/crimson Batik floral & butterfly motifs selectively against dark olive ground
    cpx = core.load()
    alpha = Image.new("L", (out_w, out_h), 0)
    apx = alpha.load()
    rmask = Image.new("L", (out_w, out_h), 0)
    ImageDraw.Draw(rmask).ellipse([int(out_w * 0.12), int(out_h * 0.12), int(out_w * 0.88), int(out_h * 0.88)], fill=255)
    rmask = rmask.filter(ImageFilter.GaussianBlur(135))
    rm_px = rmask.load()

    for y in range(out_h):
        for x in range(out_w):
            r, g, b = cpx[x, y]
            gold_floral = (r * 0.58 + g * 0.42) - b * 0.40
            motif_a = max(0, min(255, int((gold_floral - 55) * 3.1)))
            apx[x, y] = int(motif_a * (rm_px[x, y] / 255.0))

    wm = Image.new("RGBA", (out_w, out_h), (18, 59, 93, 255))
    wm.putalpha(alpha)
    out_p = OUT_DIR / "jakarta_wastra_watermark.png"
    wm.save(out_p, "PNG")
    print(f"Saved seamless 2x Ultra-HD Batik Betawi watermark: {wm.size}")
    return wm


def main():
    build_elang_bondol_hero()

    # 1. Landmark Backdrop (Batik): Offset Monas cleanly to the left of Bintang's curls while keeping Istiqlal visible!
    monas = Image.open(REF_DIR / "monas_day.jpg")
    mw, mh = monas.size
    monas_crop = monas.crop((int(mw * 0.28), int(mh * 0.14), int(mw * 0.88), int(mh * 0.85)))
    make_feathered_real_landmark(monas_crop, target_w=2200, brightness=0.96, contrast=1.18, color=1.20).save(
        OUT_DIR / "jakarta_bg_monas_color.png"
    )

    # 2. Culture Backdrop (Baju Adat): Bright vibrant Ondel-Ondel Betawi cultural gallery parade
    ondel = Image.open(REF_DIR / "ondel_ondel_jakarta.jpg")
    ow, oh = ondel.size
    ondel_crop = ondel.crop((int(ow * 0.12), int(oh * 0.01), int(ow * 0.94), int(oh * 0.88)))
    make_feathered_real_landmark(ondel_crop, target_w=2200, brightness=1.06, contrast=1.08, color=1.12).save(
        OUT_DIR / "jakarta_bg_ondel_betawi_color.png"
    )

    build_jakarta_wastra_ribbon()
    build_wastra_watermark_texture()
    print("All 5 DKI Jakarta heritage assets built cleanly!")


if __name__ == "__main__":
    main()
