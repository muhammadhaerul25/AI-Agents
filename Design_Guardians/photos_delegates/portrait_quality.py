"""
Shared Photographic Portrait Enhancement & Halo Decontamination for Garuda 50 Delegate Cutouts.
Improves perceptual crispness, noise cleanliness, tonal balance, and boundary edge purity
without distorting facial identity or textile details.
"""

from PIL import Image, ImageChops, ImageEnhance, ImageFilter


def chroma_denoise(im: Image.Image, radius: float = 0.85) -> Image.Image:
    """Smooth compressed chroma blotches in YCbCr color channels while keeping Y luminance 100% crisp."""
    y, cb, cr = im.convert("YCbCr").split()
    cb = cb.filter(ImageFilter.GaussianBlur(radius))
    cr = cr.filter(ImageFilter.GaussianBlur(radius))
    return Image.merge("YCbCr", (y, cb, cr)).convert("RGB")


def sharpen_luminance(im: Image.Image, radius: float = 1.2, percent: int = 45, threshold: int = 4) -> Image.Image:
    """Sharpen strictly the Y luminance channel with skin-safe threshold (zero chroma haloing)."""
    y, cb, cr = im.convert("YCbCr").split()
    y = y.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=threshold))
    return Image.merge("YCbCr", (y, cb, cr)).convert("RGB")


def enhance_studio_portrait(
    im: Image.Image,
    target_h: int,
    contrast: float = 1.05,
    brightness: float = 1.01,
    color: float = 1.05,
    clarity_pct: int = 48,
) -> Image.Image:
    """
    Studio-grade non-destructive portrait enhancement + progressive Lanczos scaling:
      1. YCbCr chroma denoise removes JPEG/PNG blotches before any scaling.
      2. Multi-stage <=1.45x Lanczos progressive scaling (when source < target_h) with subtle Y detail recovery.
      3. Gentle macro-contrast + luminance micro-clarity (pop on eyes, hair, embroidery, and weave).
    """
    cur = chroma_denoise(im.convert("RGB"), radius=0.85)

    # Gradual progressive upscale in <=1.45x steps preserves natural contour continuity on sub-2K inputs
    while cur.height < target_h:
        next_h = min(target_h, int(round(cur.height * 1.42)))
        next_w = max(1, int(round(cur.width * next_h / cur.height)))
        cur = cur.resize((next_w, next_h), Image.Resampling.LANCZOS)
        cur = sharpen_luminance(cur, radius=0.95, percent=36, threshold=4)

    if cur.height > target_h:
        cur = cur.resize((max(1, int(round(cur.width * target_h / cur.height))), target_h), Image.Resampling.LANCZOS)

    # Balanced studio tone + subtle local midtone contrast without harsh shadows
    cur = ImageEnhance.Contrast(cur).enhance(contrast)
    cur = ImageEnhance.Brightness(cur).enhance(brightness)
    cur = ImageEnhance.Color(cur).enhance(color)
    cur = sharpen_luminance(cur, radius=1.35, percent=clarity_pct, threshold=4)
    return cur


def decontaminate_cutout_edges(rgba: Image.Image, core_alpha: int = 232, search_r: int = 5) -> Image.Image:
    """
    Remove studio backdrop spill (white/gray/cyan rim halo) from semi-transparent border pixels
    by replacing border RGB with the mean RGB of nearby strictly-interior foreground pixels.
    """
    out = rgba.copy().convert("RGBA")
    w, h = out.size
    px = out.load()
    r_c, g_c, b_c, a_c = out.split()
    ap = a_c.load()
    orig = rgba.convert("RGB").load()

    for y in range(h):
        for x in range(w):
            a = ap[x, y]
            if a < 8:
                px[x, y] = (0, 0, 0, 0)
                continue
            if a >= core_alpha:
                continue
            sr = sg = sb = cnt = 0
            y0, y1 = max(0, y - search_r), min(h - 1, y + search_r)
            x0, x1 = max(0, x - search_r), min(w - 1, x + search_r)
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    if ap[xx, yy] >= core_alpha:
                        rr, gg, bb = orig[xx, yy]
                        sr += rr
                        sg += gg
                        sb += bb
                        cnt += 1
            if cnt > 0:
                px[x, y] = (sr // cnt, sg // cnt, sb // cnt, a)
    return out
