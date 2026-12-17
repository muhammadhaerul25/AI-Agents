"""
Scalable Data-Driven Design Engine — GARUDA 50 CIPY SSEAYP 2027 (Master Standard v2)
Concept: "THE GUARDIANS OF NUSANTARA" (Signature Flora/Fauna Hero Centerpiece + Luxury Editorial Full-Bleed Triptych)

Usage:
    python 02_Guardians_of_Nusantara/render_delegate.py --id bengkulu
    python 02_Guardians_of_Nusantara/render_delegate.py --id sulbar

Master Standard v2 Visual Architecture (Strictly aligned with Brand Guideline Garuda 50 CIPY SSEAYP 2027):
    - NO top-left / top-right corner wing shapes (clean, timeless breathing room)
    - Full-bleed rectangular outer-edge backgrounds (Tile 1 Landmark / Tile 3 Culture) with:
        * Unified editorial color grading & warm-ivory atmospheric harmony + subtle outer vignette
        * Selective depth-of-field lens blur (crisper in hero middle band, softer over top/bottom edges)
        * Ultra-silky progressive watercolor mist dissolve into Tile 2 (2D bowed cosine-power fade + progressive blur)
    - 4-corner provincial Wastra filigree watermark (bottom anchor + lighter flipped upper-corner echo)
      + bottom Nusantara Kawung Curve + inner-tapered Garuda Wave Line
    - Tile 2 Diplomatic Luxury Lockup:
        * Optically balanced 3-logo header with thin Deep-Navy vertical dividers (Brand Guideline p.3)
        * Warm museum-lit Rafflesia/Fauna medallion ring with optically centered flanking Kawung
        * Embossed vertical-gradient crimson province ribbon + elevated Wastra divider ribbon
        * Sleek Anniversary-Gold trimmed social media pill with subtle vertical account dividers
    - Studio-to-Location Portrait Integration:
        * Fast half-res photographic edge light-wrap + 2-tier cinematic drop-shadow
    - Single Feed Luxury Editorial:
        * Unified Playfair Display Bold Italic species badge (replaces Lobster Two)
        * Radial luminous veil behind Hero Flora/Fauna + soft dark-navy contrast cushion behind Name/Province plaques

Generates for each delegate (in native 2x Ultra-HD for razor-sharp zoom clarity):
    1. Grid 3x1 Full Panorama (6480 x 2880px) — with delegate photos
    2. Grid 3x1 Clean Template (6480 x 2880px) — without photos (ready for Canva/Photoshop)
    3. Grid 3x1 Tile Guides Preview (6480 x 2880px) — dashed Instagram split lines
    4. 3 Ready-to-Post Instagram Tiles (2160 x 2880px each: tile_1_left, tile_2_center, tile_3_right)
    5. Single Feed (2160 x 2880px) — Adat, Batik (_Batik), and Clean Template (_No_Photo)
"""

import argparse
import json
import math
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

BASE_DIR = Path(__file__).resolve().parent
LAYERS_DIR = BASE_DIR / "shared" / "layers"
FONTS_DIR = BASE_DIR / "shared" / "fonts"
CONFIG_PATH = BASE_DIR / "config" / "delegates.json"

S = 2  # Native 2x Ultra-HD Supersampling (6480x2880 panorama / 2160x2880 tiles & single feed)


def sc(v: float) -> int:
    return int(round(v * S))


# Official Brand Guideline Garuda 50 CIPY SSEAYP 2027 Colors
NAVY = (18, 59, 93, 255)         # #123B5D
NAVY_DARK = (12, 42, 68, 255)
RED = (215, 25, 32, 255)         # #D71920
RED_DEEP = (176, 26, 34, 255)    # Rich crimson accent
GOLD = (217, 164, 65, 255)       # #D9A441 (accent only, never dominant)
GOLD_SOFT = (217, 164, 65, 130)
WHITE = (255, 255, 255, 255)
SLATE = (74, 104, 130, 255)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS_DIR / name), size)


def load_img(rel_path: str) -> Image.Image:
    p = BASE_DIR / rel_path
    return Image.open(p).convert("RGBA")


def _resize_crisp(im: Image.Image, size: tuple[int, int]) -> Image.Image:
    out = im.resize(size, Image.Resampling.LANCZOS)
    if size[0] > im.width * 1.15 or size[1] > im.height * 1.15:
        out = out.filter(ImageFilter.UnsharpMask(radius=1.1, percent=45, threshold=3))
    return out


def resize_h(im: Image.Image, target_h: int) -> Image.Image:
    ratio = target_h / im.height
    return _resize_crisp(im, (max(1, int(im.width * ratio)), target_h))


def resize_w(im: Image.Image, target_w: int) -> Image.Image:
    ratio = target_w / im.width
    return _resize_crisp(im, (target_w, max(1, int(im.height * ratio))))


def fit_box(im: Image.Image, max_w: int, max_h: int) -> Image.Image:
    ratio = min(max_w / im.width, max_h / im.height)
    return _resize_crisp(im, (max(1, int(im.width * ratio)), max(1, int(im.height * ratio))))


def set_opacity(im: Image.Image, factor: float) -> Image.Image:
    out = im.copy()
    a = out.split()[3].point(lambda p: int(p * factor))
    out.putalpha(a)
    return out


def paste_centered(canvas: Image.Image, fg: Image.Image, cx: int, cy: int):
    canvas.alpha_composite(fg, (cx - fg.width // 2, cy - fg.height // 2))


def paste_soft_shadow(
    canvas: Image.Image,
    fg: Image.Image,
    xy: tuple[int, int],
    alpha_scale: float = 0.22,
    blur: int = 14,
    offset=(0, 8),
):
    a = fg.split()[3].point(lambda p: int(p * alpha_scale))
    pad = blur * 2 + 12
    sh = Image.new("RGBA", (fg.width + pad * 2, fg.height + pad * 2), (0, 0, 0, 0))
    solid = Image.new("RGBA", fg.size, (12, 38, 64, 255))
    solid.putalpha(a)
    sh.paste(solid, (pad, pad))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(sh, (xy[0] - pad + offset[0], xy[1] - pad + offset[1]))
    canvas.alpha_composite(fg, xy)


def make_mist_canvas(w: int, h: int, tone: str = "warm_flora") -> Image.Image:
    """Luminous multi-tone watercolor mist matching Garuda 50 brand atmosphere (white center + warm/cool harmony)."""
    canvas = Image.new("RGBA", (w, h), (253, 253, 254, 255))
    mist = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(mist)

    if tone == "warm_flora":
        d.ellipse([int(w * 0.28), int(h * 0.14), int(w * 0.72), int(h * 0.78)], fill=(242, 206, 194, 88))
        d.ellipse([int(w * 0.58), int(h * 0.08), int(w * 1.06), int(h * 0.66)], fill=(208, 226, 222, 82))
        d.ellipse([-int(w * 0.08), int(h * 0.08), int(w * 0.42), int(h * 0.62)], fill=(244, 226, 206, 75))
        d.ellipse([-int(w * 0.08), int(h * 0.62), int(w * 1.08), int(h * 1.15)], fill=(186, 212, 232, 118))
    elif tone == "warm_fauna":
        d.ellipse([int(w * 0.48), int(h * 0.08), int(w * 1.05), int(h * 0.72)], fill=(238, 198, 178, 82))
        d.ellipse([int(w * 0.15), int(h * 0.12), int(w * 0.68), int(h * 0.65)], fill=(242, 224, 186, 68))
        d.ellipse([-int(w * 0.10), -int(h * 0.12), int(w * 0.42), int(h * 0.50)], fill=(192, 214, 232, 95))
        d.ellipse([-int(w * 0.08), int(h * 0.60), int(w * 1.10), int(h * 1.15)], fill=(184, 210, 230, 115))
    else:
        d.ellipse([int(w * 0.48), int(h * 0.10), int(w * 1.08), int(h * 0.74)], fill=(208, 228, 216, 86))
        d.ellipse([-int(w * 0.12), int(h * 0.16), int(w * 0.48), int(h * 0.76)], fill=(242, 220, 212, 74))
        d.ellipse([-int(w * 0.08), int(h * 0.64), int(w * 1.08), int(h * 1.15)], fill=(186, 212, 230, 112))

    d.ellipse([int(w * 0.24), int(h * 0.12), int(w * 0.76), int(h * 0.84)], fill=(255, 255, 255, 175))
    mist = mist.filter(ImageFilter.GaussianBlur(max(55, int(min(w, h) * 0.075))))
    canvas.alpha_composite(mist)
    return canvas


def soft_halo(canvas: Image.Image, cx: int, cy: int, rx: int, ry: int, color=(255, 255, 255, 175)):
    halo = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color)
    halo = halo.filter(ImageFilter.GaussianBlur(max(36, rx // 3)))
    canvas.alpha_composite(halo)


def prepare_editorial_tile_bg(
    src_path: Path,
    crop_box_norm: tuple[float, float, float, float],
    target_w: int,
    target_h: int,
    mid_blur: float = 1.6,
    edge_blur: float = 3.4,
    desat_color: float = 0.84,
    contrast: float = 1.05,
    brightness: float = 1.06,
    warm_tint_strength: float = 0.12,
) -> Image.Image:
    """
    Unified luxury-editorial full-bleed photographic backdrop with selective depth-of-field:
    - Exact 3:4 aspect cover crop (zero stretching)
    - Harmonized saturation & warm-ivory atmospheric tone matching Garuda 50 mist
    - Selective lens depth-of-field: crisper in hero middle band (y=28%..72%), softer bokeh near top/bottom edges
    - Subtle calm outer vignette
    """
    im = Image.open(src_path).convert("RGB")
    iw, ih = im.size
    im = im.crop((
        int(iw * crop_box_norm[0]),
        int(ih * crop_box_norm[1]),
        int(iw * crop_box_norm[2]),
        int(ih * crop_box_norm[3]),
    ))
    im = ImageOps.fit(im, (target_w, target_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))

    im = ImageEnhance.Color(im).enhance(desat_color)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Brightness(im).enhance(brightness)

    ivory_veil = Image.new("RGB", (target_w, target_h), (247, 245, 240))
    im = Image.blend(im, ivory_veil, warm_tint_strength)

    im_mid = im.filter(ImageFilter.GaussianBlur(radius=mid_blur)) if mid_blur > 0 else im
    im_soft = im.filter(ImageFilter.GaussianBlur(radius=edge_blur)) if edge_blur > 0 else im
    dof_mask = Image.new("L", (1, target_h), 0)
    dpx = dof_mask.load()
    y_top_end = int(target_h * 0.28)
    y_bot_start = int(target_h * 0.72)
    for y in range(target_h):
        if y < y_top_end:
            t = 1.0 - (y / max(1, y_top_end))
            s = t * t * (3.0 - 2.0 * t)
            dpx[0, y] = int(round(255 * s))
        elif y > y_bot_start:
            t = (y - y_bot_start) / max(1, target_h - y_bot_start)
            s = t * t * (3.0 - 2.0 * t)
            dpx[0, y] = int(round(255 * s))
        else:
            dpx[0, y] = 0
    dof_mask_full = dof_mask.resize((target_w, target_h), Image.Resampling.NEAREST)
    im = Image.composite(im_soft, im_mid, dof_mask_full)

    rgba = im.convert("RGBA")

    vig = Image.new("RGBA", (target_w, target_h), (18, 45, 72, 24))
    vmask = Image.new("L", (target_w, target_h), 255)
    vd = ImageDraw.Draw(vmask)
    vd.ellipse(
        [int(target_w * 0.06), int(target_h * 0.08), int(target_w * 0.94), int(target_h * 0.90)],
        fill=0,
    )
    vmask = vmask.filter(ImageFilter.GaussianBlur(max(80, target_w // 7)))
    vig.putalpha(vmask.point(lambda p: int(p * 0.13)))
    rgba.alpha_composite(vig)

    return rgba


def apply_atmospheric_fades(
    bg_rgba: Image.Image,
    top_fade_h: int = 0,
    top_min_ratio: float = 0.42,
    bottom_fade_h: int = 0,
    bottom_min_ratio: float = 0.06,
    fade_right_w: int = 0,
    fade_left_w: int = 0,
    inner_mist_blur: float = 0.0,
) -> Image.Image:
    """
    Ultra-silky atmospheric dissolve:
    - Top & bottom smooth ease-in-out mist fades.
    - Inner horizontal dissolve combining wider gentle cosine-power ramp, subtle organic 2D bow,
      and progressive extra Gaussian watercolor blur across the inner transition zone.
    """
    w, h = bg_rgba.size
    out = bg_rgba.copy()

    if inner_mist_blur > 0 and (fade_right_w > 0 or fade_left_w > 0):
        blurred_rgb = out.convert("RGB").filter(ImageFilter.GaussianBlur(radius=inner_mist_blur))
        b_ramp = Image.new("L", (w, 1), 0)
        bpx = b_ramp.load()
        if fade_right_w > 0:
            lim = min(fade_right_w, w)
            sx = w - lim
            for i in range(lim):
                t = i / max(1, lim - 1)
                bpx[sx + i, 0] = int(round(255 * (t * t * (3.0 - 2.0 * t))))
        if fade_left_w > 0:
            lim = min(fade_left_w, w)
            for i in range(lim):
                t = 1.0 - (i / max(1, lim - 1))
                bpx[i, 0] = max(bpx[i, 0], int(round(255 * (t * t * (3.0 - 2.0 * t)))))
        b_mask = b_ramp.resize((w, h), Image.Resampling.NEAREST)
        blended_rgb = Image.composite(blurred_rgb, out.convert("RGB"), b_mask)
        orig_a = out.split()[3]
        out = blended_rgb.convert("RGBA")
        out.putalpha(orig_a)

    alpha = out.split()[3]

    row_mult = [1.0] * h
    if top_fade_h > 0:
        lim = min(top_fade_h, h)
        for y in range(lim):
            t = y / max(1, lim - 1)
            smooth = t * t * (3.0 - 2.0 * t)
            row_mult[y] *= top_min_ratio + (1.0 - top_min_ratio) * smooth
    if bottom_fade_h > 0:
        lim = min(bottom_fade_h, h)
        start_y = h - lim
        for i in range(lim):
            t = i / max(1, lim - 1)
            smooth = t * t * (3.0 - 2.0 * t)
            row_mult[start_y + i] *= 1.0 - (1.0 - bottom_min_ratio) * smooth

    v_ramp = Image.new("L", (1, h), 255)
    vpx = v_ramp.load()
    for y in range(h):
        vpx[0, y] = max(0, min(255, int(round(255 * row_mult[y]))))
    v_full = v_ramp.resize((w, h), Image.Resampling.NEAREST)
    new_alpha = ImageChops.multiply(alpha, v_full)

    if fade_right_w > 0 or fade_left_w > 0:
        mw, mh = max(64, w // 8), max(64, h // 8)
        h_mask = Image.new("L", (mw, mh), 255)
        mpx = h_mask.load()
        fr = fade_right_w / w
        fl = fade_left_w / w
        for my in range(mh):
            yn = (my / max(1, mh - 1)) * 2.0 - 1.0
            bow = 1.0 + 0.16 * (yn * yn)
            for mx in range(mw):
                xn = mx / max(1, mw - 1)
                val = 1.0
                if fr > 0:
                    eff_fr = min(0.72, fr * bow)
                    dist = 1.0 - xn
                    if dist < eff_fr:
                        t = max(0.0, dist / max(1e-6, eff_fr))
                        val *= (0.5 * (1.0 - math.cos(math.pi * t))) ** 1.35
                if fl > 0:
                    eff_fl = min(0.72, fl * bow)
                    dist = xn
                    if dist < eff_fl:
                        t = max(0.0, dist / max(1e-6, eff_fl))
                        val *= (0.5 * (1.0 - math.cos(math.pi * t))) ** 1.35
                mpx[mx, my] = max(0, min(255, int(round(255 * val))))
        for my in range(mh):
            if fr > 0:
                mpx[mw - 1, my] = 0
            if fl > 0:
                mpx[0, my] = 0
        h_full = h_mask.resize((w, h), Image.Resampling.BICUBIC)
        new_alpha = ImageChops.multiply(new_alpha, h_full)

    out.putalpha(new_alpha)
    return out


def taper_horizontal_alpha(im: Image.Image, fade_right_ratio: float = 0.0, fade_left_ratio: float = 0.0) -> Image.Image:
    """Smoothly taper alpha along the inner tail of an ornament so strokes dissolve gracefully into mist."""
    out = im.copy().convert("RGBA")
    w, h = out.size
    col_mult = [1.0] * w
    if fade_right_ratio > 0:
        lim = max(1, int(w * fade_right_ratio))
        start_x = w - lim
        for i in range(lim):
            t = i / max(1, lim - 1)
            s = t * t * (3.0 - 2.0 * t)
            col_mult[start_x + i] *= (1.0 - s)
    if fade_left_ratio > 0:
        lim = max(1, int(w * fade_left_ratio))
        for i in range(lim):
            t = i / max(1, lim - 1)
            s = t * t * (3.0 - 2.0 * t)
            col_mult[i] *= s
    ramp = Image.new("L", (w, 1), 255)
    rpx = ramp.load()
    for x in range(w):
        rpx[x, 0] = max(0, min(255, int(round(255 * col_mult[x]))))
    ramp_full = ramp.resize((w, h), Image.Resampling.NEAREST)
    out.putalpha(ImageChops.multiply(out.split()[3], ramp_full))
    return out


def apply_edge_lightwrap(
    canvas: Image.Image,
    fg: Image.Image,
    xy: tuple[int, int],
    strength: float = 0.14,
    rim_px: int = 4,
) -> Image.Image:
    """Fast photographic edge light-wrap sampling live ambient backdrop light around the outer silhouette rim."""
    x, y = xy
    cw, ch = canvas.size
    bx1, by1 = max(0, x), max(0, y)
    bx2, by2 = min(cw, x + fg.width), min(ch, y + fg.height)
    if bx2 <= bx1 or by2 <= by1:
        return fg

    bg_patch = Image.new("RGB", fg.size, (246, 245, 242))
    bg_crop = canvas.crop((bx1, by1, bx2, by2)).convert("RGB")
    bg_patch.paste(bg_crop, (bx1 - x, by1 - y))
    bg_bounce = bg_patch.filter(ImageFilter.GaussianBlur(radius=sc(12)))
    bg_bounce = ImageEnhance.Brightness(bg_bounce).enhance(1.06)

    alpha = fg.split()[3]
    hw, hh = max(1, fg.width // 2), max(1, fg.height // 2)
    a_half = alpha.resize((hw, hh), Image.Resampling.BILINEAR)
    half_r = max(1, rim_px // 2)
    eroded_half = a_half.filter(ImageFilter.MinFilter(half_r * 2 + 1))
    rim_mask = ImageChops.subtract(a_half, eroded_half).filter(ImageFilter.GaussianBlur(radius=max(0.8, half_r * 0.6)))
    rim_mask = rim_mask.resize(fg.size, Image.Resampling.BILINEAR)
    rim_mask = ImageChops.multiply(rim_mask, alpha)
    rim_mask = rim_mask.point(lambda p: int(p * strength))

    fg_rgb = fg.convert("RGB")
    blended_rgb = Image.composite(bg_bounce, fg_rgb, rim_mask)
    out = blended_rgb.convert("RGBA")
    out.putalpha(alpha)
    return out


def paste_cinematic_portrait(canvas: Image.Image, fg: Image.Image, xy: tuple[int, int]):
    """Two-tier studio-to-location portrait shadow (tight grounding + wide depth separation)."""
    a_base = fg.split()[3]
    for alpha_scale, blur, offset in [
        (0.14, sc(32), (0, sc(14))),
        (0.16, sc(10), (0, sc(5))),
    ]:
        a = a_base.point(lambda p, sc_f=alpha_scale: int(p * sc_f))
        pad = blur * 2 + 12
        sh = Image.new("RGBA", (fg.width + pad * 2, fg.height + pad * 2), (0, 0, 0, 0))
        solid = Image.new("RGBA", fg.size, (14, 38, 62, 255))
        solid.putalpha(a)
        sh.paste(solid, (pad, pad))
        sh = sh.filter(ImageFilter.GaussianBlur(blur))
        canvas.alpha_composite(sh, (xy[0] - pad + offset[0], xy[1] - pad + offset[1]))
    canvas.alpha_composite(fg, xy)


def draw_official_logo_header(canvas: Image.Image, cx: int, top_y: int, scale: float = 1.0):
    """Official 3-logo lockup with optically balanced diplomatic vertical hairlines (Brand Guideline p.3)."""
    l_kem = resize_h(load_img("shared/layers/logo_kemenpora_horizontal.png"), int(72 * scale))
    l_sse = resize_h(load_img("shared/layers/logo_sseayp_indonesia.png"), int(84 * scale))
    l_g50 = resize_h(load_img("shared/layers/logo_garuda50_vertical.png"), int(88 * scale))

    gap = int(40 * scale)
    total_w = l_kem.width + l_sse.width + l_g50.width + gap * 2
    max_h = max(l_kem.height, l_sse.height, l_g50.height)

    x = cx - total_w // 2
    canvas.alpha_composite(l_kem, (x, top_y + (max_h - l_kem.height) // 2))
    div1_x = x + l_kem.width + gap // 2 - int(3 * scale)
    x += l_kem.width + gap
    canvas.alpha_composite(l_sse, (x, top_y + (max_h - l_sse.height) // 2))
    div2_x = x + l_sse.width + gap // 2
    x += l_sse.width + gap
    canvas.alpha_composite(l_g50, (x, top_y + (max_h - l_g50.height) // 2))

    div_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(div_layer)
    dy1 = top_y + int(max_h * 0.22)
    dy2 = top_y + int(max_h * 0.78)
    line_w = max(1, int(round(1.2 * S)))
    for dx in (div1_x, div2_x):
        dd.line([(dx, dy1), (dx, dy2)], fill=(18, 59, 93, 62), width=line_w)
    canvas.alpha_composite(div_layer)


def draw_title_with_gold_accents(
    canvas: Image.Image,
    cx: int,
    y_title: int,
    title: str,
    subtitle: str,
    title_size: int = 92,
    sub_size: int = 22,
):
    d = ImageDraw.Draw(canvas)
    f_title = font("BebasNeue-Regular.ttf", title_size)
    f_sub = font("Montserrat-500.ttf", sub_size)

    tb = d.textbbox((0, 0), title, font=f_title)
    tw = tb[2] - tb[0]
    tx = cx - tw // 2
    top_ink = y_title + tb[1]
    bot_ink = y_title + tb[3]

    d.line([(tx + int(tw * 0.65), top_ink - sc(11)), (tx + tw, top_ink - sc(11))], fill=GOLD, width=sc(4))
    d.text((tx - tb[0], y_title), title, font=f_title, fill=NAVY)
    d.line([(tx, bot_ink + sc(11)), (tx + int(tw * 0.34), bot_ink + sc(11))], fill=GOLD, width=sc(4))

    sb = d.textbbox((0, 0), subtitle, font=f_sub)
    sw = sb[2] - sb[0]
    d.text((cx - sw // 2, bot_ink + sc(22)), subtitle, font=f_sub, fill=NAVY_DARK)


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    cx: int,
    y: int,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill,
    tracking: float = 4.0,
) -> float:
    """Draw optically & ink-centered uppercase/display text with smooth tracking; returns visual ink width."""
    if not text:
        return 0.0
    advs = [draw.textlength(ch, font=fnt) + tracking for ch in text]
    first_x0 = draw.textbbox((0, 0), text[0], font=fnt)[0]
    last_x2 = draw.textbbox((0, 0), text[-1], font=fnt)[2]
    ink_span = (sum(advs[:-1]) + last_x2) - first_x0
    x = cx - ink_span / 2.0 - first_x0
    top_off = draw.textbbox((0, 0), text, font=fnt)[1]
    for ch, adv in zip(text, advs):
        draw.text((x, y - top_off), ch, font=fnt, fill=fill)
        x += adv
    return ink_span


def _cap_bbox_metrics(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    """Measure flat uppercase cap-height (ignoring descender tails like Cinzel 'J'/'Q') for centered plaques."""
    cap_txt = "".join("H" if ch in "JQ" else ch for ch in text)
    bb = draw.textbbox((0, 0), cap_txt, font=fnt)
    return bb[1], bb[3] - bb[1]


def make_enamel_crimson_ribbon(pw: int, ph: int, radius: int, border_w: int) -> Image.Image:
    """Embossed vertical crimson gradient pill with Anniversary Gold outline & subtle top specular hairline."""
    rib = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    grad = Image.new("RGBA", (1, ph), (0, 0, 0, 0))
    gpx = grad.load()
    for y in range(ph):
        t = y / max(1, ph - 1)
        r = int(round(196 + (155 - 196) * t))
        g = int(round(29 + (20 - 29) * t))
        b = int(round(37 + (28 - 37) * t))
        gpx[0, y] = (r, g, b, 255)
    grad = grad.resize((pw, ph), Image.Resampling.NEAREST)

    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=radius, fill=255)
    grad.putalpha(mask)
    rib.alpha_composite(grad)

    rd_d = ImageDraw.Draw(rib)
    inset = border_w + max(1, S)
    rd_d.rounded_rectangle(
        [inset, inset, pw - 1 - inset, ph - 1 - inset],
        radius=max(2, radius - inset),
        outline=(255, 238, 205, 58),
        width=max(1, S // 2),
    )
    rd_d.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=radius, outline=GOLD, width=border_w)
    return rib


def draw_royal_identity_grid(canvas: Image.Image, cx: int, name: str, province: str, species: str):
    """Royal Nusantara Serif Lockup: Cinzel Bold Name + Embossed Crimson-Gold Province Ribbon + Playfair Italic Species."""
    d = ImageDraw.Draw(canvas)

    f_name = font("Cinzel-700.ttf", sc(70))
    nw = draw_tracked_text(d, cx, sc(880), name.upper(), f_name, NAVY, tracking=4.5 * S)
    rule_half = max(int(nw / 2) + sc(18), sc(230))
    d.line([(cx - rule_half, sc(954)), (cx + rule_half, sc(954))], fill=GOLD, width=sc(3))
    d.polygon([(cx, sc(948)), (cx + sc(6), sc(954)), (cx, sc(960)), (cx - sc(6), sc(954))], fill=RED_DEEP, outline=GOLD)

    f_prov = font("Montserrat-700.ttf", sc(27))
    prov_txt = province.upper()
    advs = [d.textlength(ch, font=f_prov) + 7.0 * S for ch in prov_txt]
    ptw = sum(advs) - 7.0 * S
    pw = max(sc(310), int(ptw) + sc(84))
    ph = sc(54)
    rib = make_enamel_crimson_ribbon(pw, ph, radius=sc(12), border_w=sc(3))
    rd_d = ImageDraw.Draw(rib)
    _, pth = _cap_bbox_metrics(rd_d, prov_txt, f_prov)
    draw_tracked_text(rd_d, pw // 2, round((ph - pth) / 2.0), prov_txt, f_prov, WHITE, tracking=7.0 * S)
    paste_soft_shadow(canvas, rib, (cx - pw // 2, sc(976)), alpha_scale=0.22, blur=sc(10), offset=(0, sc(5)))

    d = ImageDraw.Draw(canvas)
    sp_sz = 40
    f_species = font("PlayfairDisplay-Italic-700.ttf", sc(sp_sz))
    sb = d.textbbox((0, 0), species, font=f_species)
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]
    while sw > sc(760) and sp_sz > 26:
        sp_sz -= 2
        f_species = font("PlayfairDisplay-Italic-700.ttf", sc(sp_sz))
        sb = d.textbbox((0, 0), species, font=f_species)
        sw, sh = sb[2] - sb[0], sb[3] - sb[1]
    sx = cx - sw // 2
    sy = sc(1066) + (sc(40 - sp_sz) // 3)
    d.text((sx - sb[0], sy - sb[1]), species, font=f_species, fill=NAVY)
    line_y = sy + sh // 2 + sc(2)
    wing_len = sc(92) if sw <= sc(680) else sc(56)
    d.line([(sx - wing_len, line_y), (sx - sc(24), line_y)], fill=GOLD, width=sc(3))
    d.line([(sx + sw + sc(24), line_y), (sx + sw + wing_len, line_y)], fill=GOLD, width=sc(3))
    for dx in (sx - sc(15), sx + sw + sc(15)):
        d.polygon([(dx, line_y - sc(5)), (dx + sc(5), line_y), (dx, line_y + sc(5)), (dx - sc(5), line_y)], fill=RED_DEEP)


def draw_royal_identity_single(canvas: Image.Image, cx: int, name: str, province: str, y_offset: int = 0):
    """Single Feed Royal Serif Crest Card + Embossed Crimson-Gold Ribbon with soft dark-navy contrast cushion."""
    cushion = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(cushion).ellipse([cx - sc(310), sc(1062) + y_offset, cx + sc(310), sc(1262) + y_offset], fill=(14, 38, 62, 68))
    cushion = cushion.filter(ImageFilter.GaussianBlur(sc(42)))
    canvas.alpha_composite(cushion)

    f_name = font("Cinzel-700.ttf", sc(52))
    tmp = ImageDraw.Draw(canvas)
    advs = [tmp.textlength(ch, font=f_name) + 3.5 * S for ch in name.upper()]
    ntw = sum(advs) - 3.5 * S
    nw = max(sc(460), int(ntw) + sc(84))
    nh = sc(80)
    plaque = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plaque)
    pd.rounded_rectangle([0, 0, nw - 1, nh - 1], radius=sc(16), fill=(255, 255, 255, 245), outline=GOLD, width=sc(3))
    pd.rounded_rectangle([sc(6), sc(6), nw - 1 - sc(6), nh - 1 - sc(6)], radius=sc(12), outline=(18, 59, 93, 55), width=max(1, S))
    _, nth = _cap_bbox_metrics(pd, name.upper(), f_name)
    draw_tracked_text(pd, nw // 2, round((nh - nth) / 2.0), name.upper(), f_name, NAVY, tracking=3.5 * S)
    paste_soft_shadow(canvas, plaque, (cx - nw // 2, sc(1094) + y_offset), alpha_scale=0.24, blur=sc(14), offset=(0, sc(6)))

    f_prov = font("Montserrat-700.ttf", sc(24))
    prov_txt = province.upper()
    advs_p = [tmp.textlength(ch, font=f_prov) + 6.0 * S for ch in prov_txt]
    ptw = sum(advs_p) - 6.0 * S
    pw = max(sc(270), int(ptw) + sc(74))
    ph = sc(48)
    rib = make_enamel_crimson_ribbon(pw, ph, radius=sc(11), border_w=sc(2))
    rd_d = ImageDraw.Draw(rib)
    _, pth = _cap_bbox_metrics(rd_d, prov_txt, f_prov)
    draw_tracked_text(rd_d, pw // 2, round((ph - pth) / 2.0), prov_txt, f_prov, WHITE, tracking=6.0 * S)
    paste_soft_shadow(canvas, rib, (cx - pw // 2, sc(1192) + y_offset), alpha_scale=0.24, blur=sc(10), offset=(0, sc(4)))


def draw_social_pill(
    canvas: Image.Image,
    cx: int,
    center_y: int,
    pill_w: int = 920,
    pill_h: int = 64,
    ig_handle: str = "@sseaypindonesia",
    font_name: str = "Montserrat-600.ttf",
    max_allowed_ratio: float = 0.87,
):
    """Sleek Anniversary-Gold trimmed vector social bar with soft elevation shadow & subtle vertical dividers."""
    pill_box = Image.new("RGBA", (pill_w + sc(40), pill_h + sc(40)), (0, 0, 0, 0))
    px0, py0 = sc(20), sc(20)
    d = ImageDraw.Draw(pill_box)
    x1, y1 = px0, py0
    x2, y2 = px0 + pill_w, py0 + pill_h

    d.rounded_rectangle([x1, y1, x2, y2], radius=pill_h // 2, fill=(255, 255, 255, 250), outline=GOLD, width=max(2, sc(1.5)))
    ins = sc(3)
    d.rounded_rectangle([x1 + ins, y1 + ins, x2 - ins, y2 - ins], radius=(pill_h // 2) - ins, outline=(18, 59, 93, 38), width=max(1, S // 2))

    ic = int(pill_h * 0.40)
    font_sz = int(pill_h * 0.245)
    f_in = font("Montserrat-800.ttf", int(ic * 0.62))
    f_fb = font("Montserrat-800.ttf", int(ic * 0.78))

    items = [
        ("in", "SSEAYP International Indonesia"),
        ("ig", ig_handle),
        ("fb", "SSEAYP International Indonesia"),
    ]
    icon_gap = int(ic * 0.36)
    item_gap = int(pill_w * 0.034)

    max_allowed = int(pill_w * max_allowed_ratio)
    while font_sz > 10:
        f_soc = font(font_name, font_sz)
        widths = [ic + icon_gap + (d.textbbox((0, 0), txt, font=f_soc)[2] - d.textbbox((0, 0), txt, font=f_soc)[0]) for _, txt in items]
        total_w = sum(widths) + item_gap * (len(items) - 1)
        if total_w <= max_allowed:
            break
        font_sz -= max(1, S)

    local_cx = px0 + pill_w // 2
    local_cy = py0 + pill_h // 2
    x = local_cx - total_w // 2

    for idx, ((kind, txt), iw) in enumerate(zip(items, widths)):
        iy1 = local_cy - ic // 2
        iy2 = iy1 + ic
        ix2 = x + ic
        r_ic = max(4, ic // 5)
        if kind == "in":
            d.rounded_rectangle([x, iy1, ix2, iy2], radius=r_ic, fill=NAVY)
            bb_in = d.textbbox((0, 0), "in", font=f_in)
            tw_i, th_i = bb_in[2] - bb_in[0], bb_in[3] - bb_in[1]
            d.text((x + (ic - tw_i) // 2 - bb_in[0], iy1 + (ic - th_i) // 2 - bb_in[1] - 1), "in", font=f_in, fill=WHITE)
        elif kind == "ig":
            st = max(2, ic // 9)
            d.rounded_rectangle([x, iy1, ix2, iy2], radius=int(ic * 0.28), outline=NAVY, width=st)
            lcx, lcy = x + ic // 2, local_cy
            lr = int(ic * 0.23)
            d.ellipse([lcx - lr, lcy - lr, lcx + lr, lcy + lr], outline=NAVY, width=st)
            dr = max(2, ic // 12)
            dx_c, dy_c = x + int(ic * 0.74), iy1 + int(ic * 0.26)
            d.ellipse([dx_c - dr, dy_c - dr, dx_c + dr, dy_c + dr], fill=NAVY)
        else:
            d.rounded_rectangle([x, iy1, ix2, iy2], radius=r_ic, fill=NAVY)
            bb_f = d.textbbox((0, 0), "f", font=f_fb)
            tw_f, th_f = bb_f[2] - bb_f[0], bb_f[3] - bb_f[1]
            d.text((x + (ic - tw_f) // 2 - bb_f[0] + max(1, ic // 12), iy2 - th_f - bb_f[1] - max(1, ic // 14)), "f", font=f_fb, fill=WHITE)

        tbb = d.textbbox((0, 0), txt, font=f_soc)
        tth = tbb[3] - tbb[1]
        d.text((x + ic + icon_gap - tbb[0], local_cy - tth // 2 - tbb[1]), txt, font=f_soc, fill=NAVY_DARK)

        if idx < len(items) - 1:
            sep_x = x + iw + item_gap // 2
            d.line([(sep_x, local_cy - int(ic * 0.42)), (sep_x, local_cy + int(ic * 0.42))], fill=(18, 59, 93, 62), width=max(1, S // 2))
        x += iw + item_gap

    paste_soft_shadow(canvas, pill_box, (cx - pill_box.width // 2, center_y - pill_box.height // 2), alpha_scale=0.30, blur=sc(10), offset=(0, sc(4)))


def draw_signature_emblem_ring(canvas: Image.Image, cx: int, cy: int, radius: int = 226):
    """Museum-lit Garuda 50 golden-hairline medallion ring with warm champagne outer aura & outer hairline ring."""
    soft_halo(canvas, cx, cy, int(radius * 1.38), int(radius * 1.38), color=(248, 232, 204, 52))
    soft_halo(canvas, cx, cy, int(radius * 1.20), int(radius * 1.20), color=(255, 253, 249, 215))

    ring = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)

    r_out = radius + sc(16)
    d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], outline=(217, 164, 65, 86), width=max(1, sc(1)))
    d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(255, 255, 255, 178))
    d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=GOLD, width=sc(3))
    r_in = radius - sc(14)
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=(18, 59, 93, 62), width=sc(2))

    for ang_deg in (0, 90, 180, 270):
        rad = math.radians(ang_deg)
        tx = cx + math.cos(rad) * radius
        ty = cy + math.sin(rad) * radius
        s = sc(7)
        pts = [(tx, ty - s), (tx + s, ty), (tx, ty + s), (tx - s, ty)]
        d.polygon(pts, fill=GOLD if ang_deg in (90, 270) else RED)

    canvas.alpha_composite(ring)


def render_grid_3x1(cfg: dict, out_dir: Path, include_photos: bool = True) -> Path:
    """Render 6480 x 2880 (2x Ultra-HD) Master Standard v2 Grid 3x1 + three 2160 x 2880 IG tiles."""
    W, H = sc(3240), sc(1440)
    TW = sc(1080)
    cx_mid = W // 2
    canvas = make_mist_canvas(W, H, tone=cfg["mist_tone"])

    edition = cfg["edition"]
    hero_art = load_img(cfg["hero_asset"])

    # 1. FULL-BLEED EDITORIAL RECTANGULAR BACKGROUNDS WITH SILKY PROGRESSIVE MIST DISSOLVE
    # (Falls back gracefully to legacy landscape_left/right if bg_left_raw/bg_right_raw not configured yet)
    bg_op_l = cfg.get("bg_left_opacity_v2", cfg.get("bg_opacity_v2", 0.52))
    bg_op_r = cfg.get("bg_right_opacity_v2", cfg.get("bg_opacity_v2", 0.52))

    if cfg.get("bg_left_raw"):
        crop_l = tuple(cfg.get("bg_left_crop", [0.0, 0.0, 1.0, 1.0]))
        bg_left = prepare_editorial_tile_bg(
            BASE_DIR / cfg["bg_left_raw"],
            crop_box_norm=crop_l,
            target_w=TW,
            target_h=H,
            mid_blur=1.6 * S,
            edge_blur=3.4 * S,
            desat_color=cfg.get("bg_left_desat", 0.84),
            contrast=cfg.get("bg_left_contrast", 1.05),
            brightness=cfg.get("bg_left_brightness", 1.06),
            warm_tint_strength=cfg.get("bg_left_tint", 0.12),
        )
        bg_left = set_opacity(bg_left, bg_op_l)
        bg_left = apply_atmospheric_fades(
            bg_left,
            top_fade_h=sc(290),
            top_min_ratio=0.34,
            bottom_fade_h=sc(460),
            bottom_min_ratio=0.06,
            fade_right_w=sc(460),
            inner_mist_blur=8.5 * S,
        )
        canvas.alpha_composite(bg_left, (0, 0))
    elif cfg.get("landscape_left"):
        ls_op = cfg.get("landscape_opacity", 0.35)
        ls_left = set_opacity(resize_w(load_img(cfg["landscape_left"]), sc(1180)), ls_op)
        canvas.alpha_composite(ls_left, (sc(-30), sc(140)))

    if cfg.get("bg_right_raw"):
        crop_r = tuple(cfg.get("bg_right_crop", [0.0, 0.0, 1.0, 1.0]))
        bg_right = prepare_editorial_tile_bg(
            BASE_DIR / cfg["bg_right_raw"],
            crop_box_norm=crop_r,
            target_w=TW,
            target_h=H,
            mid_blur=1.6 * S,
            edge_blur=3.2 * S,
            desat_color=cfg.get("bg_right_desat", 0.82),
            contrast=cfg.get("bg_right_contrast", 1.04),
            brightness=cfg.get("bg_right_brightness", 1.06),
            warm_tint_strength=cfg.get("bg_right_tint", 0.11),
        )
        bg_right = set_opacity(bg_right, bg_op_r)
        bg_right = apply_atmospheric_fades(
            bg_right,
            top_fade_h=sc(270),
            top_min_ratio=0.38,
            bottom_fade_h=sc(480),
            bottom_min_ratio=0.05,
            fade_left_w=sc(460),
            inner_mist_blur=8.5 * S,
        )
        canvas.alpha_composite(bg_right, (TW * 2, 0))
    elif cfg.get("landscape_right"):
        ls_op = cfg.get("landscape_opacity", 0.35)
        ls_right = set_opacity(resize_w(load_img(cfg["landscape_right"]), sc(1140)), ls_op)
        canvas.alpha_composite(ls_right, (sc(2130), sc(175)))

    # 1b. 4-CORNER REGIONAL WASTRA FILIGREE (strictly non-overlapping with bottom-inner Kawung Curve!)
    # Outer corners: wm_bot (x <= 580 on Tile 1, x >= 2660 on Tile 3) & wm_top (symmetrical 680w flipped)
    # Inner bottom: nusantara_kawung_curve (x = 640..1060 on Tile 1, x = 2180..2600 on Tile 3) -> 60px clean separation!
    # Clashing garuda_wave_line removed so zero ornaments ever cross over the regional batik/wastra pattern.
    if cfg.get("wastra_watermark"):
        wm_raw = load_img(cfg["wastra_watermark"])
        wm_bot_op = cfg.get("wastra_watermark_opacity_v2", 0.24)
        wm_top_op = cfg.get("wastra_watermark_top_opacity_v2", round(wm_bot_op * 0.75, 3))
        wm_bot = set_opacity(resize_w(wm_raw, sc(680)), wm_bot_op)
        canvas.alpha_composite(wm_bot, (sc(-100), sc(760)))
        canvas.alpha_composite(ImageOps.mirror(wm_bot), (W - wm_bot.width + sc(100), sc(760)))

        wm_top = set_opacity(ImageOps.flip(resize_w(wm_raw, sc(680))), wm_top_op)
        canvas.alpha_composite(wm_top, (sc(-115), sc(-150)))
        canvas.alpha_composite(ImageOps.mirror(wm_top), (W - wm_top.width + sc(115), sc(-150)))

    kc = set_opacity(resize_w(load_img("shared/layers/nusantara_kawung_curve.png"), sc(420)), 0.19)
    canvas.alpha_composite(ImageOps.mirror(kc), (sc(640), sc(1020)))
    canvas.alpha_composite(kc, (sc(2180), sc(1020)))

    # Center Tile (Tile 2): Kawung motifs optically centered on the exact hero medallion vertical axis
    medallion_cy = sc(cfg["hero_y_grid"])
    kaw = set_opacity(resize_w(load_img("shared/layers/nusantara_kawung.png"), sc(320)), 0.095)
    paste_centered(canvas, kaw, cx_mid - sc(355), medallion_cy - sc(10))
    paste_centered(canvas, kaw, cx_mid + sc(355), medallion_cy - sc(10))

    # 2. Symmetrical Mirrored Garuda Feathers flanking center headline — Female: feather_1, Male: wing_cluster
    # (NO top-left / top-right corner wing shapes in Master Standard v2!)
    gender = cfg.get("gender", "female" if edition == "flora" else "male")
    if gender == "male":
        raw_wing = load_img("shared/layers/garuda_wing_cluster.png")
        w_alpha = raw_wing.split()[3].point(lambda p: 255 if p > 25 else 0)
        w_bb = w_alpha.getbbox()
        if w_bb:
            raw_wing = raw_wing.crop(w_bb)
        feather_r = set_opacity(resize_h(raw_wing, sc(132)), 0.88)
        wing_offset_x = sc(436)
        feather_y = sc(148)
    else:
        raw_wing = load_img("shared/layers/garuda_feather_1.png")
        feather_r = set_opacity(resize_h(raw_wing, sc(142)), 0.86)
        wing_offset_x = sc(432)
        feather_y = sc(146)
    feather_l = ImageOps.mirror(feather_r)
    canvas.alpha_composite(feather_l, (cx_mid - wing_offset_x - feather_l.width // 2, feather_y))
    canvas.alpha_composite(feather_r, (cx_mid + wing_offset_x - feather_r.width // 2, feather_y))

    # 3. TILE 2 (CENTER) — Diplomatic 3-Logo Lockup + Header + Museum-Lit Hero Medallion
    draw_official_logo_header(canvas, cx=cx_mid, top_y=sc(36), scale=1.10 * S)
    draw_title_with_gold_accents(
        canvas,
        cx=cx_mid,
        y_title=sc(158),
        title="THE GUARDIANS OF NUSANTARA",
        subtitle="The 50th Ship for Southeast Asian and Japanese Youth Program 2027",
        title_size=sc(74),
        sub_size=sc(19),
    )

    draw_signature_emblem_ring(canvas, cx=cx_mid, cy=medallion_cy, radius=sc(226))

    hero_gx_off = sc(cfg.get("hero_grid_cx_offset", 10))
    hero_center = fit_box(hero_art, sc(cfg["hero_scale_grid"] + 108), sc(cfg["hero_scale_grid"]))
    paste_soft_shadow(
        canvas,
        hero_center,
        (cx_mid - hero_center.width // 2 + hero_gx_off, medallion_cy - hero_center.height // 2 - sc(4)),
        alpha_scale=0.19,
        blur=sc(16),
        offset=(0, sc(10)),
    )

    # 4. Royal Nusantara Serif Typography + Elevated Regional Wastra Ribbon
    draw_royal_identity_grid(canvas, cx=cx_mid, name=cfg["name"], province=cfg["province"], species=cfg["guardian_subtitle"])

    batik_path = cfg.get("batik_divider", "shared/layers/nusantara_divider.png")
    div = resize_w(load_img(batik_path), sc(640))
    paste_soft_shadow(
        canvas,
        div,
        (cx_mid - div.width // 2, sc(1192) - div.height // 2),
        alpha_scale=0.14,
        blur=sc(7),
        offset=(0, sc(3)),
    )

    # 5. Prepare Bottom Ocean Wave FIRST so Grid portraits clip cleanly along the EXACT top crest curve
    wave_src = load_img("shared/layers/garuda_bottom_wave_wide.png")
    wave_wide = wave_src if wave_src.size == (W, sc(250)) else _resize_crisp(wave_src, (W, sc(250)))
    wave_layer_g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wave_oy_g = H - wave_wide.height + sc(16)
    wave_layer_g.alpha_composite(wave_wide, (0, wave_oy_g))

    gw_alpha = wave_layer_g.split()[3].load()
    g_wave_top_y = []
    for x_i in range(W):
        found_y = sc(1260)
        for y_i in range(max(wave_oy_g, sc(1180)), H):
            if gw_alpha[x_i, y_i] > 25:
                found_y = y_i
                break
        g_wave_top_y.append(found_y)

    # 6. Tile 1 & Tile 3 Delegate Portraits with Edge Light-Wrap + 2-Tier Cinematic Depth Shadow
    l_cx = sc(cfg.get("left_cx_grid", 540))
    r_cx = sc(cfg.get("right_cx_grid", 2700))
    if include_photos:
        p_left = load_img(cfg["photo_left"])
        p_right = load_img(cfg["photo_right"])
        lh = sc(cfg.get("left_height_grid", 1175))
        rh = sc(cfg.get("right_height_grid", 1235))
        lb = sc(cfg.get("left_bottom_grid", 1485))
        rb = sc(cfg.get("right_bottom_grid", 1415))

        soft_halo(canvas, l_cx, sc(540), sc(245), sc(295), color=(255, 254, 250, 54))
        soft_halo(canvas, r_cx, sc(520), sc(250), sc(310), color=(255, 254, 250, 50))

        fg_grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for cutout, pcx, pb, ph, mir in [
            (p_left, l_cx, lb, lh, False),
            (p_right, r_cx, rb, rh, cfg.get("mirror_right_photo", False)),
        ]:
            fg_p = ImageOps.mirror(cutout) if mir else cutout
            fg_p = resize_h(fg_p, ph)
            px = pcx - fg_p.width // 2
            py = pb - fg_p.height
            fg_p_wrapped = apply_edge_lightwrap(canvas, fg_p, (px, py), strength=0.14, rim_px=max(3, sc(2)))
            paste_cinematic_portrait(fg_grid, fg_p_wrapped, (px, py))

        cm_g = fg_grid.split()[3]
        cm_gpx = cm_g.load()
        for x_i in range(W):
            cut_y = min(H, g_wave_top_y[x_i] + sc(2))
            for y_i in range(cut_y, H):
                cm_gpx[x_i, y_i] = 0
        fg_grid.putalpha(cm_g)
        canvas.alpha_composite(fg_grid)

    # 7. Bottom Ocean Wave + Sleek Anniversary-Gold Trimmed Social Pill
    canvas.alpha_composite(wave_layer_g)
    draw_social_pill(canvas, cx=cx_mid, center_y=sc(1335), pill_w=sc(920), pill_h=sc(64))

    final_rgb = canvas.convert("RGB")
    if include_photos:
        tiles_dir = out_dir / "01_Grid_3x1_Tiles"
        prev_dir = out_dir / "03_Previews"
        tiles_dir.mkdir(parents=True, exist_ok=True)
        prev_dir.mkdir(parents=True, exist_ok=True)

        out_path = prev_dir / f"{cfg['slug']}_Grid_3x1_Panorama_{W}x{H}.png"
        final_rgb.save(out_path, "PNG")

        for idx, label in enumerate(["Tile_1_Left", "Tile_2_Center", "Tile_3_Right"]):
            tile = final_rgb.crop((idx * TW, 0, (idx + 1) * TW, H))
            tile.save(tiles_dir / f"{cfg['slug']}_{label}_{TW}x{H}.png", "PNG")

        guide = final_rgb.copy()
        gd = ImageDraw.Draw(guide)
        for gx in (TW, TW * 2):
            for gy in range(0, H, sc(28)):
                gd.line([(gx, gy), (gx, min(H, gy + sc(14)))], fill=(215, 25, 32), width=sc(3))
        guide.save(prev_dir / f"{cfg['slug']}_Grid_3x1_Tile_Guides.png", "PNG")
    else:
        tpl_dir = out_dir / "04_Templates_No_Photo"
        tpl_dir.mkdir(parents=True, exist_ok=True)
        out_path = tpl_dir / f"{cfg['slug']}_Grid_3x1_No_Photo_{W}x{H}.png"
        final_rgb.save(out_path, "PNG")

    print("Saved Grid 3x1:", out_path)
    return out_path


def render_single_feed(
    cfg: dict,
    out_dir: Path,
    include_photo: bool = True,
    photo_override: str | None = None,
    name_suffix: str = "",
) -> Path:
    """Render 2160 x 2880 (2x Ultra-HD) Master Standard v2 Single Feed."""
    W, H = sc(1080), sc(1440)
    cx = W // 2
    canvas = make_mist_canvas(W, H, tone=cfg["mist_tone"])

    edition = cfg["edition"]
    hero_art = load_img(cfg["hero_asset"])
    is_batik_variant = (name_suffix == "_Batik")

    # 1. Outfit-Matched Full-Bleed Rectangular Editorial Backdrop (Batik -> Landmark, Adat -> Culture)
    raw_key = "bg_left_raw" if is_batik_variant else "bg_right_raw"
    crop_key = "bg_left_crop" if is_batik_variant else "bg_right_crop"
    if cfg.get(raw_key):
        bg_img = prepare_editorial_tile_bg(
            BASE_DIR / cfg[raw_key],
            crop_box_norm=tuple(cfg.get(crop_key, [0.0, 0.0, 1.0, 1.0])),
            target_w=W,
            target_h=H,
            mid_blur=2.2 * S,
            edge_blur=3.8 * S,
            desat_color=cfg.get("bg_left_desat" if is_batik_variant else "bg_right_desat", 0.82),
            contrast=cfg.get("bg_left_contrast" if is_batik_variant else "bg_right_contrast", 1.04),
            brightness=cfg.get("bg_left_brightness" if is_batik_variant else "bg_right_brightness", 1.07),
            warm_tint_strength=0.14,
        )
        bg_op_sf = cfg.get("bg_single_opacity_v2", 0.37)
        bg_img = set_opacity(bg_img, bg_op_sf)
        bg_img = apply_atmospheric_fades(
            bg_img,
            top_fade_h=sc(430),
            top_min_ratio=0.14,
            bottom_fade_h=sc(380),
            bottom_min_ratio=0.10,
        )
        canvas.alpha_composite(bg_img, (0, 0))
    else:
        bg_key = "landscape_left" if is_batik_variant else "landscape_right"
        bg_path = cfg.get(bg_key) or cfg.get("landscape_left") or cfg.get("landscape_right")
        if bg_path:
            ls = set_opacity(resize_w(load_img(bg_path), sc(1180)), 0.34)
            canvas.alpha_composite(ls, (sc(-50), sc(205)))

    # 1b. 4-Corner Wastra Watermark Echo (bottom + far outer top corners well clear of logos)
    if cfg.get("wastra_watermark"):
        wm_raw = load_img(cfg["wastra_watermark"])
        wm_sf_bot_op = cfg.get("wastra_watermark_single_v2", 0.18)
        wm_sf_top_op = cfg.get("wastra_watermark_single_top_v2", round(wm_sf_bot_op * 0.70, 3))
        wm_bot = set_opacity(resize_w(wm_raw, sc(560)), wm_sf_bot_op)
        canvas.alpha_composite(wm_bot, (sc(-180), sc(740)))
        canvas.alpha_composite(ImageOps.mirror(wm_bot), (sc(700), sc(740)))

        wm_top = set_opacity(ImageOps.flip(resize_w(wm_raw, sc(460))), wm_sf_top_op)
        canvas.alpha_composite(wm_top, (sc(-185), sc(-150)))
        canvas.alpha_composite(ImageOps.mirror(wm_top), (W - wm_top.width + sc(185), sc(-150)))

    # 2. Radial Luminous Veil + Centered Signature Flora/Fauna Hero Backdrop
    is_flora = (edition == "flora")
    hy_c = cfg.get("hero_single_cy", 685 if is_flora else 635)
    hx_off = cfg.get("hero_single_cx_offset", 26 if is_flora else 0)
    soft_halo(canvas, cx, sc(hy_c), sc(415), sc(365), color=(255, 254, 251, 142))

    box_w = cfg.get("hero_single_max_w", 1020 if is_flora else 1030)
    box_h = cfg.get("hero_single_max_h", 820 if is_flora else 670)
    h_op = cfg.get("hero_single_opacity", 0.50 if is_flora else 0.46)
    f_center = set_opacity(fit_box(hero_art, sc(box_w), sc(box_h)), h_op)
    canvas.alpha_composite(f_center, (cx - f_center.width // 2 + sc(hx_off), sc(hy_c) - f_center.height // 2))

    # 3. Diplomatic 3-Logo Lockup (NO top corner wings!) + Title + Unified Playfair Display Badge
    header_on_top = bool(cfg.get("single_header_on_top", False)) and include_photo and not is_batik_variant
    if not header_on_top:
        draw_official_logo_header(canvas, cx=cx, top_y=sc(36), scale=0.86 * S)
        draw_title_with_gold_accents(
            canvas,
            cx=cx,
            y_title=sc(140),
            title="THE GUARDIANS OF NUSANTARA",
            subtitle="The 50th Ship for Southeast Asian and Japanese Youth Program 2027",
            title_size=sc(76),
            sub_size=sc(19),
        )

    ed_sz, sp_b_sz = 16, 24
    f_ed = font("Montserrat-700.ttf", sc(ed_sz))
    f_sp = font("PlayfairDisplay-Italic-700.ttf", sc(sp_b_sz))
    role_lbl = cfg.get("guardian_role_label", "BOTANICAL GUARDIAN" if is_flora else "WILDLIFE GUARDIAN")
    sp_lbl = cfg.get("guardian_subtitle", cfg["guardian_badge"].split("•")[-1].strip())
    d = ImageDraw.Draw(canvas)
    b1 = d.textbbox((0, 0), role_lbl, font=f_ed)
    b2 = d.textbbox((0, 0), sp_lbl, font=f_sp)
    w1, h1 = b1[2] - b1[0], b1[3] - b1[1]
    w2, h2 = b2[2] - b2[0], b2[3] - b2[1]
    gap = sc(30)
    total_w = w1 + gap + w2
    while total_w + sc(62) > sc(940) and sp_b_sz > 16:
        sp_b_sz -= 1
        ed_sz = max(13, int(round(sp_b_sz * 16 / 24)))
        f_ed = font("Montserrat-700.ttf", sc(ed_sz))
        f_sp = font("PlayfairDisplay-Italic-700.ttf", sc(sp_b_sz))
        b1 = d.textbbox((0, 0), role_lbl, font=f_ed)
        b2 = d.textbbox((0, 0), sp_lbl, font=f_sp)
        w1, h1 = b1[2] - b1[0], b1[3] - b1[1]
        w2, h2 = b2[2] - b2[0], b2[3] - b2[1]
        gap = sc(24)
        total_w = w1 + gap + w2
    pw, ph = total_w + sc(62), sc(44)
    cy_b = sc(304)

    badge = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    bd = ImageDraw.Draw(badge)
    bd.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=ph // 2, fill=(255, 255, 255, 244), outline=GOLD, width=sc(2))
    x0 = (pw - total_w) // 2
    b_cy = ph // 2
    bd.text((x0 - b1[0], b_cy - h1 // 2 - b1[1]), role_lbl, font=f_ed, fill=NAVY)
    dx = x0 + w1 + gap // 2
    bd.polygon([(dx, b_cy - sc(4.5)), (dx + sc(4.5), b_cy), (dx, b_cy + sc(4.5)), (dx - sc(4.5), b_cy)], fill=RED_DEEP)
    bd.text((x0 + w1 + gap - b2[0], b_cy - h2 // 2 - b2[1] - sc(1)), sp_lbl, font=f_sp, fill=RED_DEEP)
    if not header_on_top and not cfg.get("single_badge_on_top", False):
        paste_soft_shadow(canvas, badge, (cx - pw // 2, cy_b - ph // 2), alpha_scale=0.12, blur=sc(8), offset=(0, sc(3)))

    # 4. Prepare Bottom Tall Ocean Wave FIRST so foreground portrait clips cleanly along its exact curve
    wave_tall = resize_w(load_img("shared/layers/garuda_bottom_wave_tall.png"), W + sc(40))
    wave_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wave_oy = H - int(wave_tall.height * 0.72)
    wave_layer.alpha_composite(wave_tall, (sc(-20), wave_oy))

    w_alpha = wave_layer.split()[3].load()
    wave_top_y = []
    for x_i in range(W):
        found_y = sc(1340)
        for y_i in range(max(wave_oy, sc(1180)), H):
            if w_alpha[x_i, y_i] > 25:
                found_y = y_i
                break
        wave_top_y.append(found_y)

    # 5. Center Foreground Delegate Cutout with Edge Light-Wrap + 2-Tier Cinematic Shadow
    if include_photo:
        p_rel = photo_override if photo_override else cfg["photo_single"]
        sh = sc(cfg.get("single_alt_height", 1005) if photo_override else cfg.get("single_height", 1095))
        sb = sc(cfg.get("single_alt_bottom", 1415) if photo_override else cfg.get("single_bottom", 1425))
        cx_off = sc(cfg.get("single_alt_cx_offset", 0) if photo_override else cfg.get("single_cx_offset", 0))
        fg_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fg_p = resize_h(load_img(p_rel), sh)
        px_sf = cx + cx_off - fg_p.width // 2
        py_sf = sb - fg_p.height
        fg_p_wrapped = apply_edge_lightwrap(canvas, fg_p, (px_sf, py_sf), strength=0.14, rim_px=max(3, sc(2)))
        paste_cinematic_portrait(fg_layer, fg_p_wrapped, (px_sf, py_sf))
        clip_m = fg_layer.split()[3]
        cm_px = clip_m.load()
        for x_i in range(W):
            cut_y = min(H, wave_top_y[x_i] + sc(1))
            for y_i in range(cut_y, H):
                cm_px[x_i, y_i] = 0
        fg_layer.putalpha(clip_m)
        canvas.alpha_composite(fg_layer)

    canvas.alpha_composite(wave_layer)
    if header_on_top:
        # Soft luminous veil strictly behind header typography so dark feather tips behind text remain crisp & legible
        soft_halo(canvas, cx, sc(195), sc(430), sc(82), color=(252, 252, 254, 155))
        draw_official_logo_header(canvas, cx=cx, top_y=sc(36), scale=0.86 * S)
        draw_title_with_gold_accents(
            canvas,
            cx=cx,
            y_title=sc(140),
            title="THE GUARDIANS OF NUSANTARA",
            subtitle="The 50th Ship for Southeast Asian and Japanese Youth Program 2027",
            title_size=sc(76),
            sub_size=sc(19),
        )
        paste_soft_shadow(canvas, badge, (cx - pw // 2, cy_b - ph // 2), alpha_scale=0.16, blur=sc(10), offset=(0, sc(4)))
    elif cfg.get("single_badge_on_top", False):
        paste_soft_shadow(canvas, badge, (cx - pw // 2, cy_b - ph // 2), alpha_scale=0.16, blur=sc(10), offset=(0, sc(4)))
    draw_royal_identity_single(canvas, cx=cx, name=cfg["name"], province=cfg["province"])
    draw_social_pill(canvas, cx=cx, center_y=sc(1364), pill_w=sc(870), pill_h=sc(58))

    if include_photo:
        sub_dir = out_dir / "02_Single_Feed"
        suffix = name_suffix if name_suffix else "_Adat"
    else:
        sub_dir = out_dir / "04_Templates_No_Photo"
        suffix = "_No_Photo"
    sub_dir.mkdir(parents=True, exist_ok=True)
    out_path = sub_dir / f"{cfg['slug']}_Single_Feed{suffix}_{W}x{H}.png"
    canvas.convert("RGB").save(out_path, "PNG")
    print("Saved Single Feed:", out_path)
    return out_path


def render_reels_cover_9x16(tile_2_rgb: Image.Image, cfg: dict, out_dir: Path) -> Path:
    """
    Build a native 9:16 (2160 x 3840, 2x Ultra-HD) Instagram Reels Cover wrapping
    Tile 2 Center (2160 x 2880, 3:4) in the EXACT vertical center (y = 480..3360,
    bit-for-bit identical) so Instagram's 3:4 Profile Grid aligns 100% seamlessly with
    Tile 1 Left and Tile 3 Right, while extending:
      - Top (+480 px): seamless watercolor mist + subtle corner Wastra filigree (ZERO text above logos)
      - Bottom (+480 px): seamless Deep Navy ocean continuation + faint gold Wastra + delicate wave echo.
    """
    RW, TH = tile_2_rgb.size    # 2160, 2880
    RH = sc(1920)               # 3840 (exact 9:16)
    PAD_TOP = (RH - TH) // 2    # 480
    PAD_BOT = RH - TH - PAD_TOP # 480

    # --- 1. TOP EXTENSION (y = 0..480): Seamless mist + subtle top corner Wastra (NO text above logos!) ---
    top_row = tile_2_rgb.crop((0, 0, RW, 1))
    top_base = top_row.resize((RW, PAD_TOP), Image.Resampling.NEAREST).convert("RGBA")
    top_ivory = Image.new("RGBA", (RW, PAD_TOP), (252, 252, 254, 255))
    top_ramp = Image.new("L", (1, PAD_TOP), 0)
    trpx = top_ramp.load()
    for y in range(PAD_TOP):
        t = 1.0 - (y / max(1, PAD_TOP - 1))
        trpx[0, y] = int(round(255 * 0.62 * (t * t)))
    top_panel = Image.composite(top_ivory, top_base, top_ramp.resize((RW, PAD_TOP), Image.Resampling.NEAREST)).convert("RGBA")

    tone = cfg.get("mist_tone", "warm_flora")
    blush = Image.new("RGBA", (RW, PAD_TOP), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blush)
    if tone == "warm_flora":
        bd.ellipse([-sc(80), -sc(90), sc(420), sc(180)], fill=(242, 214, 200, 62))
        bd.ellipse([RW - sc(420), -sc(90), RW + sc(80), sc(180)], fill=(208, 226, 224, 58))
    elif tone == "warm_fauna":
        bd.ellipse([-sc(80), -sc(90), sc(420), sc(180)], fill=(196, 218, 234, 62))
        bd.ellipse([RW - sc(420), -sc(90), RW + sc(80), sc(180)], fill=(240, 212, 192, 58))
    else:
        bd.ellipse([-sc(80), -sc(90), sc(420), sc(180)], fill=(240, 222, 212, 56))
        bd.ellipse([RW - sc(420), -sc(90), RW + sc(80), sc(180)], fill=(208, 228, 218, 58))
    blush = blush.filter(ImageFilter.GaussianBlur(sc(55)))
    blush_fade = Image.new("L", (1, PAD_TOP), 255)
    bfpx = blush_fade.load()
    fade_start = int(PAD_TOP * 0.45)
    for y in range(fade_start, PAD_TOP):
        t = (y - fade_start) / max(1, PAD_TOP - 1 - fade_start)
        s = t * t * (3.0 - 2.0 * t)
        bfpx[0, y] = int(round(255 * (1.0 - s)))
    blush.putalpha(ImageChops.multiply(blush.split()[3], blush_fade.resize((RW, PAD_TOP), Image.Resampling.NEAREST)))
    top_panel.alpha_composite(blush)

    if cfg.get("wastra_watermark"):
        wm_raw = load_img(cfg["wastra_watermark"])
        wm_top = set_opacity(ImageOps.flip(resize_w(wm_raw, sc(460))), 0.13)
        wm_layer = Image.new("RGBA", (RW, PAD_TOP), (0, 0, 0, 0))
        wm_layer.alpha_composite(wm_top, (sc(-105), sc(-110)))
        wm_layer.alpha_composite(ImageOps.mirror(wm_top), (RW - wm_top.width + sc(105), sc(-110)))
        wm_fade = Image.new("L", (1, PAD_TOP), 255)
        wfpx = wm_fade.load()
        w_start = int(PAD_TOP * 0.55)
        for y in range(w_start, PAD_TOP):
            t = (y - w_start) / max(1, PAD_TOP - 1 - w_start)
            s = t * t * (3.0 - 2.0 * t)
            wfpx[0, y] = int(round(255 * (1.0 - s)))
        wm_layer.putalpha(ImageChops.multiply(wm_layer.split()[3], wm_fade.resize((RW, PAD_TOP), Image.Resampling.NEAREST)))
        top_panel.alpha_composite(wm_layer)

    # --- 2. BOTTOM EXTENSION (y = 3360..3840): Seamless Deep Navy Ocean Continuation ---
    bot_row = tile_2_rgb.crop((0, TH - 1, RW, TH))
    bot_base = bot_row.resize((RW, PAD_BOT), Image.Resampling.NEAREST).convert("RGBA")
    abyss = Image.new("RGBA", (RW, PAD_BOT), (7, 22, 38, 255))
    bot_ramp = Image.new("L", (1, PAD_BOT), 0)
    brpx = bot_ramp.load()
    for y in range(PAD_BOT):
        t = y / max(1, PAD_BOT - 1)
        brpx[0, y] = int(round(255 * 0.78 * (t * t)))
    bot_panel = Image.composite(abyss, bot_base, bot_ramp.resize((RW, PAD_BOT), Image.Resampling.NEAREST)).convert("RGBA")

    if cfg.get("wastra_watermark"):
        wm_raw = load_img(cfg["wastra_watermark"])
        wm_alpha = wm_raw.split()[3]
        wm_gold = Image.new("RGBA", wm_raw.size, (226, 198, 138, 255))
        wm_gold.putalpha(wm_alpha)
        wm_b = set_opacity(resize_w(wm_gold, sc(460)), 0.055)
        wm_blayer = Image.new("RGBA", (RW, PAD_BOT), (0, 0, 0, 0))
        wm_blayer.alpha_composite(wm_b, (sc(-95), PAD_BOT - wm_b.height + sc(105)))
        wm_blayer.alpha_composite(ImageOps.mirror(wm_b), (RW - wm_b.width + sc(95), PAD_BOT - wm_b.height + sc(105)))
        wb_fade = Image.new("L", (1, PAD_BOT), 255)
        wbfpx = wb_fade.load()
        for y in range(min(sc(65), PAD_BOT)):
            t = y / max(1, sc(65) - 1)
            wbfpx[0, y] = int(round(255 * (t * t * (3.0 - 2.0 * t))))
        wm_blayer.putalpha(ImageChops.multiply(wm_blayer.split()[3], wb_fade.resize((RW, PAD_BOT), Image.Resampling.NEAREST)))
        bot_panel.alpha_composite(wm_blayer)

    wave_echo = Image.new("RGBA", (RW, PAD_BOT), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wave_echo)
    pts_gold = []
    pts_white = []
    for x in range(0, RW + 1, sc(6)):
        xn = x / max(1, RW)
        pts_gold.append((x, sc(54) + sc(22) * math.sin(xn * math.pi * 1.45 - 0.35)))
        pts_white.append((x, sc(74) + sc(18) * math.sin(xn * math.pi * 1.35 + 0.40)))
    wd.line(pts_gold, fill=(217, 164, 65, 118), width=sc(2))
    wd.line(pts_white, fill=(255, 255, 255, 42), width=max(1, sc(1.2)))
    wave_echo = taper_horizontal_alpha(wave_echo, fade_right_ratio=0.14, fade_left_ratio=0.14)
    bot_panel.alpha_composite(wave_echo)

    # --- 3. ASSEMBLE FINAL 9:16 REELS COVER (Tile 2 Center pasted 1:1 verbatim in exact center!) ---
    reels = Image.new("RGB", (RW, RH), (253, 253, 254))
    reels.paste(top_panel.convert("RGB"), (0, 0))
    reels.paste(bot_panel.convert("RGB"), (0, PAD_TOP + TH))
    reels.paste(tile_2_rgb, (0, PAD_TOP))  # 100% bit-for-bit identical 3:4 center safe zone!

    sub_dir = out_dir / "05_Reels_Cover_9x16"
    sub_dir.mkdir(parents=True, exist_ok=True)
    out_path = sub_dir / f"{cfg['slug']}_Reels_Cover_9x16_{RW}x{RH}.png"
    reels.save(out_path, "PNG")
    print("Saved Reels Cover 9:16:", out_path)
    return out_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", required=True, help="Delegate key in config/delegates.json (e.g. bengkulu, sulbar)")
    parser.add_argument("--reels-only", action="store_true", help="Build ONLY the 9:16 Reels Cover (2160x3840) from existing Tile 2 Center")
    args = parser.parse_args()

    all_cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    if args.id not in all_cfg:
        raise SystemExit(f"Unknown delegate id '{args.id}'. Available: {list(all_cfg.keys())}")

    cfg = all_cfg[args.id]
    out_dir = BASE_DIR / "outputs" / "01_Delegates" / cfg["slug"]
    out_dir.mkdir(parents=True, exist_ok=True)

    t2_path = out_dir / "01_Grid_3x1_Tiles" / f"{cfg['slug']}_Tile_2_Center_{sc(1080)}x{sc(1440)}.png"
    if args.reels_only:
        if not t2_path.exists():
            render_grid_3x1(cfg, out_dir, include_photos=True)
        render_reels_cover_9x16(Image.open(t2_path).convert("RGB"), cfg, out_dir)
        return

    render_grid_3x1(cfg, out_dir, include_photos=True)
    render_grid_3x1(cfg, out_dir, include_photos=False)
    render_single_feed(cfg, out_dir, include_photo=True)
    if cfg.get("photo_single_alt"):
        render_single_feed(cfg, out_dir, include_photo=True, photo_override=cfg["photo_single_alt"], name_suffix="_Batik")
    render_single_feed(cfg, out_dir, include_photo=False)
    render_reels_cover_9x16(Image.open(t2_path).convert("RGB"), cfg, out_dir)
    print(f"Done rendering all Master Standard v2 formats for {cfg['name']} ({cfg['province']}) in {out_dir}")


if __name__ == "__main__":
    main()
