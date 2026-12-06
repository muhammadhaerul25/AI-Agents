"""
Premium Editorial Experiment v3 — 05 Bengkulu (Suri Aisyah)
100% isolated duplicate: leaves original master files & outputs/05_Bengkulu_Suri_Aisyah/ untouched.

Strictly aligned with Brand Guideline Garuda 50 CIPY SSEAYP 2027 (ZERO added text):
  - Indonesia Red (#D71920 / deep crimson), Deep Navy (#123B5D), Anniversary Gold (#D9A441 accent only), White (#FFFFFF)
  - Montserrat geometric sans + unified Royal Editorial Serif (Cinzel + Playfair Display Bold Italic)

Holistic Pure-Visual Refinements:
  1. No top-corner wing shapes & no extra location text pills — pure, timeless visual framing.
  2. Delicate upper-corner Batik/Wastra echo (softer than bottom to preserve visual gravity) over soft corner mist.
  3. Full-bleed rectangular outer corners + silky quintic smootherstep inner-edge dissolve into Tile 2 mist.
  4. Selective depth-of-field background blur (crisper in the landmark/Tabot middle band, softer over top roofs/canopy)
     + unified editorial color grading & subtle outer vignette.
  5. Two-tier cinematic portrait drop-shadow (tight edge grounding + wide atmospheric depth) + cleaned Batik arm cutout.
  6. Tile 2 luxury micro-symmetry: optically balanced 3-logo vertical hairlines, centered Kawung axis aligned to medallion,
     warm museum glow behind Rafflesia medallion, embossed crimson-gold province ribbon, subtle elevation shadow under
     Batik Besurek wastra ribbon, and sleek Gold-trimmed social media pill.
  7. Single Feed unified Playfair Display Bold Italic badge, radial luminous veil behind Rafflesia, and subtle far-corner wastra echo.
"""

import argparse
import json
import math
import sys
from collections import deque
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

SCRIPT_DIR = Path(__file__).resolve().parent
DELEGATE_DIR = SCRIPT_DIR.parent
BASE_DIR = DELEGATE_DIR.parents[1]
REF_DIR = DELEGATE_DIR / "references"

sys.path.insert(0, str(BASE_DIR))
import render_delegate as rd  # noqa: E402

S = rd.S
sc = rd.sc

NAVY = rd.NAVY
NAVY_DARK = rd.NAVY_DARK
RED = rd.RED
RED_DEEP = rd.RED_DEEP
GOLD = rd.GOLD
WHITE = rd.WHITE


def clean_batik_arm_gap(im: Image.Image) -> Image.Image:
    """Clean tiny enclosed cool-white studio background triangle between viewer-right elbow and torso."""
    out = im.copy().convert("RGBA")
    w, h = out.size
    if w != 1804 or h != 3068:
        return out
    px = out.load()
    x0, y0, x1, y1 = 1355, 1470, 1500, 1635
    seed = (1430, 1560)
    r0, g0, b0, a0 = px[seed]
    if a0 == 0 or b0 < 200:
        return out

    def is_studio_white(x: int, y: int) -> bool:
        r, g, b, a = px[x, y]
        if a < 30:
            return False
        return b >= 200 and g >= 195 and r >= 182 and (b - r) >= -4

    visited = {seed}
    q = deque([seed])
    removed = []
    while q:
        cx, cy = q.popleft()
        removed.append((cx, cy))
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if x0 <= nx <= x1 and y0 <= ny <= y1 and (nx, ny) not in visited:
                if is_studio_white(nx, ny):
                    visited.add((nx, ny))
                    q.append((nx, ny))

    hole_mask = Image.new("L", (w, h), 0)
    hm_px = hole_mask.load()
    for rx, ry in removed:
        hm_px[rx, ry] = 255
    hole_mask = hole_mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.1))
    alpha = out.split()[3]
    a_px = alpha.load()
    hm_px = hole_mask.load()
    for y in range(y0 - 3, y1 + 4):
        for x in range(x0 - 3, x1 + 4):
            m = hm_px[x, y]
            if m > 0:
                a_px[x, y] = max(0, int(a_px[x, y] * (1.0 - m / 255.0)))
    out.putalpha(alpha)
    return out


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
    - Selective lens depth-of-field: crisper in the hero landmark middle band (y=24%..72%),
      softer bokeh near top rooftops/canopy and bottom edge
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

    # Unified editorial color grade
    im = ImageEnhance.Color(im).enhance(desat_color)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Brightness(im).enhance(brightness)

    ivory_veil = Image.new("RGB", (target_w, target_h), (247, 245, 240))
    im = Image.blend(im, ivory_veil, warm_tint_strength)

    # Selective depth-of-field composite (mid_blur in center hero band -> edge_blur at top & bottom)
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

    # Subtle outer vignette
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
    - Inner horizontal dissolve combining:
        1) Wider gentle cosine-power curve (eliminates steep middle slope of S-curves)
        2) Subtle organic bow (wider fade near top/bottom so the eye never sees a ruler-straight vertical curtain)
        3) Progressive extra Gaussian blur across the inner fade band so details melt into watercolor fog
           BEFORE alpha reaches zero — completely seamless transition into Tile 2!
    """
    w, h = bg_rgba.size
    out = bg_rgba.copy()

    # Optional progressive inner watercolor blur (melts photo details into fog as they approach Tile 2)
    if inner_mist_blur > 0 and (fade_right_w > 0 or fade_left_w > 0):
        blurred_rgb = out.convert("RGB").filter(ImageFilter.GaussianBlur(radius=inner_mist_blur))
        blur_w = max(fade_right_w, fade_left_w)
        b_ramp = Image.new("L", (w, 1), 0)
        bpx = b_ramp.load()
        if fade_right_w > 0:
            lim = min(fade_right_w, w)
            sx = w - lim
            for i in range(lim):
                t = i / max(1, lim - 1)
                # Smoothly ramp blur from 0% to 100% across inner fade zone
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

    # 1. Vertical fade multiplier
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

    # 2. 2D organic bowed inner-edge fade (computed at compact 1/8 res & bicubic-upscaled for zero banding!)
    if fade_right_w > 0 or fade_left_w > 0:
        mw, mh = max(64, w // 8), max(64, h // 8)
        h_mask = Image.new("L", (mw, mh), 255)
        mpx = h_mask.load()
        fr = fade_right_w / w
        fl = fade_left_w / w
        for my in range(mh):
            yn = (my / max(1, mh - 1)) * 2.0 - 1.0  # -1 at top, 0 at middle, +1 at bottom
            # Subtle organic bow: fade reaches ~16% further inward near top & bottom than mid-torso
            bow = 1.0 + 0.16 * (yn * yn)
            for mx in range(mw):
                xn = mx / max(1, mw - 1)
                val = 1.0
                if fr > 0:
                    eff_fr = min(0.72, fr * bow)
                    dist_from_edge = 1.0 - xn
                    if dist_from_edge < eff_fr:
                        # t: 0 right at tile seam -> 1 where fade begins
                        t = max(0.0, dist_from_edge / max(1e-6, eff_fr))
                        # Ultra-gentle cosine-power ramp: zero steep cliff, gossamer tail to 0 at seam
                        val *= (0.5 * (1.0 - math.cos(math.pi * t))) ** 1.35
                if fl > 0:
                    eff_fl = min(0.72, fl * bow)
                    dist_from_edge = xn
                    if dist_from_edge < eff_fl:
                        t = max(0.0, dist_from_edge / max(1e-6, eff_fl))
                        val *= (0.5 * (1.0 - math.cos(math.pi * t))) ** 1.35
                mpx[mx, my] = max(0, min(255, int(round(255 * val))))
        # Force exact outermost seam column strictly 0 so Tile 2 boundary has zero residue
        for my in range(mh):
            if fr > 0:
                mpx[mw - 1, my] = 0
            if fl > 0:
                mpx[0, my] = 0
        h_full = h_mask.resize((w, h), Image.Resampling.BICUBIC)
        new_alpha = ImageChops.multiply(new_alpha, h_full)

    out.putalpha(new_alpha)
    return out


def apply_edge_lightwrap(canvas: Image.Image, fg: Image.Image, xy: tuple[int, int], strength: float = 0.14, rim_px: int = 4) -> Image.Image:
    """
    Subtle Hollywood-style photographic edge light-wrap:
    Samples the blurred ambient background behind the cutout and wraps a whisper-thin (3-4px at 2x)
    ambient glow strictly around the outermost silhouette edge so hijab & shoulders integrate naturally
    into the scene without touching skin tones or interior garment details.
    """
    x, y = xy
    cw, ch = canvas.size
    # Crop background region overlapping fg (clamped to canvas)
    bx1, by1 = max(0, x), max(0, y)
    bx2, by2 = min(cw, x + fg.width), min(ch, y + fg.height)
    if bx2 <= bx1 or by2 <= by1:
        return fg

    bg_patch = Image.new("RGB", fg.size, (246, 245, 242))
    bg_crop = canvas.crop((bx1, by1, bx2, by2)).convert("RGB")
    bg_patch.paste(bg_crop, (bx1 - x, by1 - y))
    # Softly blur & slightly brighten ambient bounce light
    bg_bounce = bg_patch.filter(ImageFilter.GaussianBlur(radius=sc(12)))
    bg_bounce = ImageEnhance.Brightness(bg_bounce).enhance(1.06)

    alpha = fg.split()[3]
    # Compute smooth rim mask at half-res for 15x faster MinFilter with silky anti-aliased edge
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


def paste_cinematic_portrait(canvas: Image.Image, fg: Image.Image, xy: tuple[int, int], lightwrap_strength: float = 0.14):
    """Two-tier studio-to-location portrait shadow + subtle ambient edge light-wrap."""
    fg_wrapped = apply_edge_lightwrap(canvas, fg, xy, strength=lightwrap_strength, rim_px=max(3, sc(2))) if lightwrap_strength > 0 else fg
    a_base = fg_wrapped.split()[3]
    for alpha_scale, blur, offset in [
        (0.14, sc(32), (0, sc(14))),   # Wide atmospheric depth shadow
        (0.16, sc(10), (0, sc(5))),    # Tight grounding shadow
    ]:
        a = a_base.point(lambda p, sc_f=alpha_scale: int(p * sc_f))
        pad = blur * 2 + 12
        sh = Image.new("RGBA", (fg_wrapped.width + pad * 2, fg_wrapped.height + pad * 2), (0, 0, 0, 0))
        solid = Image.new("RGBA", fg_wrapped.size, (14, 38, 62, 255))
        solid.putalpha(a)
        sh.paste(solid, (pad, pad))
        sh = sh.filter(ImageFilter.GaussianBlur(blur))
        canvas.alpha_composite(sh, (xy[0] - pad + offset[0], xy[1] - pad + offset[1]))
    canvas.alpha_composite(fg_wrapped, xy)


def taper_horizontal_alpha(im: Image.Image, fade_right_ratio: float = 0.0, fade_left_ratio: float = 0.0) -> Image.Image:
    """Smoothly taper alpha along the left or right tail of an ornament so strokes dissolve gracefully into mist."""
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


def draw_official_logo_header_diplomatic(canvas: Image.Image, cx: int, top_y: int, scale: float = 1.0):
    """Official 3-logo lockup with optically balanced diplomatic vertical hairlines (per Brand Guideline p.3)."""
    l_kem = rd.resize_h(rd.load_img("shared/layers/logo_kemenpora_horizontal.png"), int(72 * scale))
    l_sse = rd.resize_h(rd.load_img("shared/layers/logo_sseayp_indonesia.png"), int(84 * scale))
    l_g50 = rd.resize_h(rd.load_img("shared/layers/logo_garuda50_vertical.png"), int(88 * scale))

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


def make_enamel_crimson_ribbon(pw: int, ph: int, radius: int, border_w: int) -> Image.Image:
    """Luxury embossed crimson gradient pill with Anniversary Gold outline & subtle inner specular highlight."""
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


def draw_signature_emblem_ring_luxury(canvas: Image.Image, cx: int, cy: int, radius: int = 226):
    """Enhanced Garuda 50 golden-hairline medallion ring with warm museum glow & delicate outer halo."""
    # Whisper-warm champagne museum aura behind medallion
    rd.soft_halo(canvas, cx, cy, int(radius * 1.38), int(radius * 1.38), color=(248, 232, 204, 52))
    rd.soft_halo(canvas, cx, cy, int(radius * 1.20), int(radius * 1.20), color=(255, 253, 249, 215))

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


def draw_royal_identity_grid_luxury(canvas: Image.Image, cx: int, name: str, province: str, species: str):
    """Upgraded Royal Nusantara Serif Lockup with embossed crimson-gold province ribbon."""
    d = ImageDraw.Draw(canvas)

    f_name = rd.font("Cinzel-700.ttf", sc(70))
    nw = rd.draw_tracked_text(d, cx, sc(880), name.upper(), f_name, NAVY, tracking=4.5 * S)
    rule_half = max(int(nw / 2) + sc(18), sc(230))
    d.line([(cx - rule_half, sc(954)), (cx + rule_half, sc(954))], fill=GOLD, width=sc(3))
    d.polygon([(cx, sc(948)), (cx + sc(6), sc(954)), (cx, sc(960)), (cx - sc(6), sc(954))], fill=RED_DEEP, outline=GOLD)

    f_prov = rd.font("Montserrat-700.ttf", sc(27))
    prov_txt = province.upper()
    advs = [d.textlength(ch, font=f_prov) + 7.0 * S for ch in prov_txt]
    ptw = sum(advs) - 7.0 * S
    pw = max(sc(310), int(ptw) + sc(84))
    ph = sc(54)
    rib = make_enamel_crimson_ribbon(pw, ph, radius=sc(12), border_w=sc(3))
    rd_d = ImageDraw.Draw(rib)
    _, pth = rd._cap_bbox_metrics(rd_d, prov_txt, f_prov)
    rd.draw_tracked_text(rd_d, pw // 2, round((ph - pth) / 2.0), prov_txt, f_prov, WHITE, tracking=7.0 * S)
    rd.paste_soft_shadow(canvas, rib, (cx - pw // 2, sc(976)), alpha_scale=0.22, blur=sc(10), offset=(0, sc(5)))

    d = ImageDraw.Draw(canvas)
    f_species = rd.font("PlayfairDisplay-Italic-700.ttf", sc(40))
    sb = d.textbbox((0, 0), species, font=f_species)
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]
    sx = cx - sw // 2
    sy = sc(1066)
    d.text((sx - sb[0], sy - sb[1]), species, font=f_species, fill=NAVY)
    line_y = sy + sh // 2 + sc(2)
    d.line([(sx - sc(92), line_y), (sx - sc(24), line_y)], fill=GOLD, width=sc(3))
    d.line([(sx + sw + sc(24), line_y), (sx + sw + sc(92), line_y)], fill=GOLD, width=sc(3))
    for dx in (sx - sc(15), sx + sw + sc(15)):
        d.polygon([(dx, line_y - sc(5)), (dx + sc(5), line_y), (dx, line_y + sc(5)), (dx - sc(5), line_y)], fill=RED_DEEP)


def draw_royal_identity_single_luxury(canvas: Image.Image, cx: int, name: str, province: str):
    """Upgraded Single Feed Crest Card + Embossed Enamel Crimson Province Ribbon with soft dark-navy contrast cushion."""
    # Soft ambient depth cushion strictly behind the plaque + crimson ribbon so they pop crisply over bright Batik/Adat
    cushion = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(cushion).ellipse(
        [cx - sc(310), sc(1062), cx + sc(310), sc(1262)],
        fill=(14, 38, 62, 68),
    )
    cushion = cushion.filter(ImageFilter.GaussianBlur(sc(42)))
    canvas.alpha_composite(cushion)

    f_name = rd.font("Cinzel-700.ttf", sc(52))
    tmp = ImageDraw.Draw(canvas)
    advs = [tmp.textlength(ch, font=f_name) + 3.5 * S for ch in name.upper()]
    ntw = sum(advs) - 3.5 * S
    nw = max(sc(460), int(ntw) + sc(84))
    nh = sc(80)
    plaque = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plaque)
    pd.rounded_rectangle([0, 0, nw - 1, nh - 1], radius=sc(16), fill=(255, 255, 255, 245), outline=GOLD, width=sc(3))
    pd.rounded_rectangle([sc(6), sc(6), nw - 1 - sc(6), nh - 1 - sc(6)], radius=sc(12), outline=(18, 59, 93, 55), width=max(1, S))
    _, nth = rd._cap_bbox_metrics(pd, name.upper(), f_name)
    rd.draw_tracked_text(pd, nw // 2, round((nh - nth) / 2.0), name.upper(), f_name, NAVY, tracking=3.5 * S)
    rd.paste_soft_shadow(canvas, plaque, (cx - nw // 2, sc(1094)), alpha_scale=0.24, blur=sc(14), offset=(0, sc(6)))

    f_prov = rd.font("Montserrat-700.ttf", sc(24))
    prov_txt = province.upper()
    advs_p = [tmp.textlength(ch, font=f_prov) + 6.0 * S for ch in prov_txt]
    ptw = sum(advs_p) - 6.0 * S
    pw = max(sc(270), int(ptw) + sc(74))
    ph = sc(48)
    rib = make_enamel_crimson_ribbon(pw, ph, radius=sc(11), border_w=sc(2))
    rd_d = ImageDraw.Draw(rib)
    _, pth = rd._cap_bbox_metrics(rd_d, prov_txt, f_prov)
    rd.draw_tracked_text(rd_d, pw // 2, round((ph - pth) / 2.0), prov_txt, f_prov, WHITE, tracking=6.0 * S)
    rd.paste_soft_shadow(canvas, rib, (cx - pw // 2, sc(1192)), alpha_scale=0.24, blur=sc(10), offset=(0, sc(4)))


def draw_social_pill_sleek(canvas: Image.Image, cx: int, center_y: int, pill_w: int = 920, pill_h: int = 64):
    """Sleek luxury social bar with Anniversary Gold border, soft shadow & vertical account dividers."""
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
    f_in = rd.font("Montserrat-800.ttf", int(ic * 0.62))
    f_fb = rd.font("Montserrat-800.ttf", int(ic * 0.78))

    items = [
        ("in", "SSEAYP International Indonesia"),
        ("ig", "@sseaypindonesia"),
        ("fb", "SSEAYP International Indonesia"),
    ]
    icon_gap = int(ic * 0.36)
    item_gap = int(pill_w * 0.036)

    max_allowed = int(pill_w * 0.87)
    while font_sz > 10:
        f_soc = rd.font("Montserrat-600.ttf", font_sz)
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

    rd.paste_soft_shadow(canvas, pill_box, (cx - pill_box.width // 2, center_y - pill_box.height // 2), alpha_scale=0.30, blur=sc(10), offset=(0, sc(4)))


def render_experiment_grid(
    cfg: dict,
    out_dir: Path,
    bg_opacity: float = 0.52,
    top_batik_style: str = "wastra_kawung",  # "wastra_only" | "wastra_kawung"
    suffix_tag: str = "",
    export_tiles: bool = True,
    include_photos: bool = True,
) -> Path:
    """Render 6480 x 2880 (2x Ultra-HD) Holistic Luxury Editorial Grid 3x1 (ZERO added text)."""
    W, H = sc(3240), sc(1440)
    TW = sc(1080)
    cx_mid = W // 2
    canvas = rd.make_mist_canvas(W, H, tone=cfg["mist_tone"])

    hero_art = rd.load_img(cfg["hero_asset"])

    # 1. UNIFIED EDITORIAL FULL-BLEED RECTANGULAR BACKGROUNDS WITH SELECTIVE DEPTH-OF-FIELD
    bg_left = prepare_editorial_tile_bg(
        REF_DIR / "fort_marlborough_aerial.jpg",
        crop_box_norm=(0.24, 0.05, 0.90, 0.97),
        target_w=TW,
        target_h=H,
        mid_blur=1.6 * S,
        edge_blur=3.4 * S,
        desat_color=0.84,
        contrast=1.05,
        brightness=1.06,
        warm_tint_strength=0.12,
    )
    bg_left = rd.set_opacity(bg_left, bg_opacity)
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

    bg_right = prepare_editorial_tile_bg(
        REF_DIR / "tabot_tebuang.jpg",
        crop_box_norm=(0.06, 0.00, 0.94, 0.765),
        target_w=TW,
        target_h=H,
        mid_blur=1.6 * S,
        edge_blur=3.2 * S,
        desat_color=0.80,
        contrast=1.04,
        brightness=1.06,
        warm_tint_strength=0.11,
    )
    bg_right = rd.set_opacity(bg_right, bg_opacity)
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

    # 1b. BOTTOM BATIK/WASTRA & NUSANTARA ORNAMENTS (grounded visual anchor above ocean wave)
    if cfg.get("wastra_watermark"):
        wm_raw = rd.load_img(cfg["wastra_watermark"])
        wm_bot = rd.set_opacity(rd.resize_w(wm_raw, sc(780)), 0.24)
        canvas.alpha_composite(wm_bot, (sc(-60), sc(680)))
        canvas.alpha_composite(ImageOps.mirror(wm_bot), (sc(2520), sc(680)))

        # 1c. UPPER-CORNER BATIK ECHO (clearly visible & rich, ~25% softer than bottom to preserve visual gravity)
        wm_top_op = 0.18 if top_batik_style == "wastra_only" else 0.165
        wm_top = rd.set_opacity(ImageOps.flip(rd.resize_w(wm_raw, sc(680))), wm_top_op)
        canvas.alpha_composite(wm_top, (sc(-115), sc(-150)))
        canvas.alpha_composite(ImageOps.mirror(wm_top), (W - wm_top.width + sc(115), sc(-150)))

    kc_raw = rd.load_img("shared/layers/nusantara_kawung_curve.png")
    kc_bot = rd.set_opacity(rd.resize_w(kc_raw, sc(420)), 0.19)
    canvas.alpha_composite(ImageOps.mirror(kc_bot), (sc(640), sc(1020)))
    canvas.alpha_composite(kc_bot, (sc(2180), sc(1020)))

    if top_batik_style == "wastra_kawung":
        kc_top_l = rd.set_opacity(ImageOps.flip(rd.resize_w(kc_raw, sc(315))), 0.16)
        kc_top_r = ImageOps.mirror(kc_top_l)
        canvas.alpha_composite(kc_top_l, (sc(26), sc(24)))
        canvas.alpha_composite(kc_top_r, (W - kc_top_r.width - sc(26), sc(24)))

    wline_base = rd.set_opacity(rd.resize_w(rd.load_img("shared/layers/garuda_wave_line.png"), sc(980)), 0.20)
    wline_l = taper_horizontal_alpha(wline_base, fade_right_ratio=0.30)
    wline_r = ImageOps.mirror(wline_l)
    canvas.alpha_composite(wline_l, (sc(40), sc(820)))
    canvas.alpha_composite(wline_r, (sc(2220), sc(820)))

    # Center Tile (Tile 2): Kawung motifs optically centered on the exact Rafflesia medallion vertical axis!
    medallion_cy = sc(cfg["hero_y_grid"])
    kaw = rd.set_opacity(rd.resize_w(rd.load_img("shared/layers/nusantara_kawung.png"), sc(320)), 0.095)
    rd.paste_centered(canvas, kaw, cx_mid - sc(355), medallion_cy - sc(10))
    rd.paste_centered(canvas, kaw, cx_mid + sc(355), medallion_cy - sc(10))

    # 3. Symmetrical Mirrored Garuda Feathers flanking center headline (NO top corner wings!)
    raw_wing = rd.load_img("shared/layers/garuda_feather_1.png")
    feather_r = rd.set_opacity(rd.resize_h(raw_wing, sc(142)), 0.86)
    wing_offset_x = sc(432)
    feather_y = sc(146)
    feather_l = ImageOps.mirror(feather_r)
    canvas.alpha_composite(feather_l, (cx_mid - wing_offset_x - feather_l.width // 2, feather_y))
    canvas.alpha_composite(feather_r, (cx_mid + wing_offset_x - feather_r.width // 2, feather_y))

    # 4. TILE 2 (CENTER) — Diplomatic 3-Logo Lockup + Header + Museum-Lit Rafflesia Medallion
    draw_official_logo_header_diplomatic(canvas, cx=cx_mid, top_y=sc(36), scale=1.10 * S)
    rd.draw_title_with_gold_accents(
        canvas, cx=cx_mid, y_title=sc(158),
        title="THE GUARDIANS OF NUSANTARA",
        subtitle="The 50th Ship for Southeast Asian and Japanese Youth Program 2027",
        title_size=sc(74), sub_size=sc(19)
    )

    draw_signature_emblem_ring_luxury(canvas, cx=cx_mid, cy=medallion_cy, radius=sc(226))

    hero_gx_off = sc(cfg.get("hero_grid_cx_offset", 10))
    hero_center = rd.fit_box(hero_art, sc(cfg["hero_scale_grid"] + 108), sc(cfg["hero_scale_grid"]))
    rd.paste_soft_shadow(
        canvas, hero_center,
        (cx_mid - hero_center.width // 2 + hero_gx_off, medallion_cy - hero_center.height // 2 - sc(4)),
        alpha_scale=0.19, blur=sc(16), offset=(0, sc(10))
    )

    # 5. Royal Nusantara Serif Lockup + Elevated Batik Besurek Divider Ribbon
    draw_royal_identity_grid_luxury(canvas, cx=cx_mid, name=cfg["name"], province=cfg["province"], species=cfg["guardian_subtitle"])

    batik_path = cfg.get("batik_divider", "shared/layers/nusantara_divider.png")
    div = rd.resize_w(rd.load_img(batik_path), sc(640))
    rd.paste_soft_shadow(
        canvas, div,
        (cx_mid - div.width // 2, sc(1192) - div.height // 2),
        alpha_scale=0.14, blur=sc(7), offset=(0, sc(3))
    )

    # 6. Bottom Ocean Wave + Wave-Clipped Portraits with 2-tier cinematic depth shadow
    wave_src = rd.load_img("shared/layers/garuda_bottom_wave_wide.png")
    wave_wide = wave_src if wave_src.size == (W, sc(250)) else rd._resize_crisp(wave_src, (W, sc(250)))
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

    if include_photos:
        p_left = clean_batik_arm_gap(rd.load_img(cfg["photo_left"]))
        p_right = rd.load_img(cfg["photo_right"])
        # Measured 1:1 head-scale (brow-to-chin ~300px at 2x) & harmonized eye-line parity across Tile 1 & Tile 3
        lh = sc(1145)
        rh = sc(1345)
        lb = sc(1495)
        rb = sc(1465)
        l_cx = sc(cfg.get("left_cx_grid", 532))
        r_cx = sc(cfg.get("right_cx_grid", 2648))

        rd.soft_halo(canvas, l_cx, sc(540), sc(245), sc(295), color=(255, 254, 250, 54))
        rd.soft_halo(canvas, r_cx, sc(520), sc(250), sc(310), color=(255, 254, 250, 50))

        fg_grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for cutout, pcx, pb, ph, mir in [
            (p_left, l_cx, lb, lh, False),
            (p_right, r_cx, rb, rh, cfg.get("mirror_right_photo", False)),
        ]:
            fg_p = ImageOps.mirror(cutout) if mir else cutout
            fg_p = rd.resize_h(fg_p, ph)
            px = pcx - fg_p.width // 2
            py = pb - fg_p.height
            # Apply edge light-wrap sampled from the live background canvas behind each portrait
            fg_p_wrapped = apply_edge_lightwrap(canvas, fg_p, (px, py), strength=0.14, rim_px=max(3, sc(2)))
            paste_cinematic_portrait(fg_grid, fg_p_wrapped, (px, py), lightwrap_strength=0.0)

        cm_g = fg_grid.split()[3]
        cm_gpx = cm_g.load()
        for x_i in range(W):
            cut_y = min(H, g_wave_top_y[x_i] + sc(2))
            for y_i in range(cut_y, H):
                cm_gpx[x_i, y_i] = 0
        fg_grid.putalpha(cm_g)
        canvas.alpha_composite(fg_grid)

    # 7. Bottom Ocean Wave + Sleek Gold-Trimmed Social Pill
    canvas.alpha_composite(wave_layer_g)
    draw_social_pill_sleek(canvas, cx=cx_mid, center_y=sc(1335), pill_w=sc(920), pill_h=sc(64))

    final_rgb = canvas.convert("RGB")
    no_photo_tag = "" if include_photos else "_No_Photo"
    out_path = out_dir / f"{cfg['slug']}_EXP_Grid_3x1{suffix_tag}{no_photo_tag}_{W}x{H}.png"
    final_rgb.save(out_path, "PNG")

    if include_photos and export_tiles:
        tiles_dir = out_dir / f"grid_3x1_tiles{suffix_tag}"
        tiles_dir.mkdir(parents=True, exist_ok=True)
        for idx, label in enumerate(["tile_1_left", "tile_2_center", "tile_3_right"]):
            tile = final_rgb.crop((idx * TW, 0, (idx + 1) * TW, H))
            tile.save(tiles_dir / f"{cfg['slug']}_EXP_{label}_{TW}x{H}.png", "PNG")

        guide = final_rgb.copy()
        gd = ImageDraw.Draw(guide)
        for gx in (TW, TW * 2):
            for gy in range(0, H, sc(28)):
                gd.line([(gx, gy), (gx, min(H, gy + sc(14)))], fill=(215, 25, 32), width=sc(3))
        guide.save(out_dir / f"{cfg['slug']}_EXP_Grid_3x1{suffix_tag}_Tile_Guides.png", "PNG")

    print("Saved Holistic Experimental Grid 3x1:", out_path)
    return out_path


def render_experiment_single(
    cfg: dict,
    out_dir: Path,
    bg_opacity: float = 0.37,
    include_photo: bool = True,
    photo_override: str | None = None,
    name_suffix: str = "",
) -> Path:
    """Render 2160 x 2880 (2x Ultra-HD) Holistic Luxury Editorial Single Feed (ZERO added text)."""
    W, H = sc(1080), sc(1440)
    cx = W // 2
    canvas = rd.make_mist_canvas(W, H, tone=cfg["mist_tone"])

    edition = cfg["edition"]
    hero_art = rd.load_img(cfg["hero_asset"])

    is_batik_variant = (name_suffix == "_Batik")
    if is_batik_variant:
        bg_img = prepare_editorial_tile_bg(
            REF_DIR / "fort_marlborough_aerial.jpg",
            crop_box_norm=(0.24, 0.05, 0.90, 0.97),
            target_w=W,
            target_h=H,
            mid_blur=2.2 * S,
            edge_blur=3.8 * S,
            desat_color=0.84,
            contrast=1.04,
            brightness=1.07,
            warm_tint_strength=0.14,
        )
    else:
        bg_img = prepare_editorial_tile_bg(
            REF_DIR / "tabot_tebuang.jpg",
            crop_box_norm=(0.06, 0.00, 0.94, 0.765),
            target_w=W,
            target_h=H,
            mid_blur=2.2 * S,
            edge_blur=3.6 * S,
            desat_color=0.80,
            contrast=1.03,
            brightness=1.07,
            warm_tint_strength=0.13,
        )

    bg_img = rd.set_opacity(bg_img, bg_opacity)
    bg_img = apply_atmospheric_fades(
        bg_img,
        top_fade_h=sc(430),
        top_min_ratio=0.14,
        bottom_fade_h=sc(380),
        bottom_min_ratio=0.10,
    )
    canvas.alpha_composite(bg_img, (0, 0))

    # Bottom & upper-corner Batik Besurek watermark echo (crisp & visible)
    if cfg.get("wastra_watermark"):
        wm_raw = rd.load_img(cfg["wastra_watermark"])
        wm_bot = rd.set_opacity(rd.resize_w(wm_raw, sc(560)), 0.18)
        canvas.alpha_composite(wm_bot, (sc(-180), sc(740)))
        canvas.alpha_composite(ImageOps.mirror(wm_bot), (sc(700), sc(740)))

        wm_top = rd.set_opacity(ImageOps.flip(rd.resize_w(wm_raw, sc(460))), 0.125)
        canvas.alpha_composite(wm_top, (sc(-185), sc(-150)))
        canvas.alpha_composite(ImageOps.mirror(wm_top), (W - wm_top.width + sc(185), sc(-150)))

    # Radial soft luminous veil behind the Rafflesia so botanical details stay razor-crisp
    is_flora = (edition == "flora")
    hy_c = cfg.get("hero_single_cy", 685)
    hx_off = cfg.get("hero_single_cx_offset", 26)
    rd.soft_halo(canvas, cx, sc(hy_c), sc(415), sc(365), color=(255, 254, 251, 142))

    box_w = cfg.get("hero_single_max_w", 1020)
    box_h = cfg.get("hero_single_max_h", 820)
    h_op = cfg.get("hero_single_opacity", 0.50)
    f_center = rd.set_opacity(rd.fit_box(hero_art, sc(box_w), sc(box_h)), h_op)
    canvas.alpha_composite(f_center, (cx - f_center.width // 2 + sc(hx_off), sc(hy_c) - f_center.height // 2))

    # Diplomatic 3-Logo Header (no top corner wings)
    draw_official_logo_header_diplomatic(canvas, cx=cx, top_y=sc(36), scale=0.86 * S)

    rd.draw_title_with_gold_accents(
        canvas, cx=cx, y_title=sc(140),
        title="THE GUARDIANS OF NUSANTARA",
        subtitle="The 50th Ship for Southeast Asian and Japanese Youth Program 2027",
        title_size=sc(76), sub_size=sc(19)
    )

    # Unified Royal Editorial Badge: Montserrat Bold + Playfair Display Bold Italic
    f_ed = rd.font("Montserrat-700.ttf", sc(16))
    f_sp = rd.font("PlayfairDisplay-Italic-700.ttf", sc(24))
    role_lbl = "BOTANICAL GUARDIAN" if is_flora else "WILDLIFE GUARDIAN"
    sp_lbl = cfg.get("guardian_subtitle", cfg["guardian_badge"].split("•")[-1].strip())
    d = ImageDraw.Draw(canvas)
    b1 = d.textbbox((0, 0), role_lbl, font=f_ed)
    b2 = d.textbbox((0, 0), sp_lbl, font=f_sp)
    w1, h1 = b1[2] - b1[0], b1[3] - b1[1]
    w2, h2 = b2[2] - b2[0], b2[3] - b2[1]
    gap = sc(30)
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
    rd.paste_soft_shadow(canvas, badge, (cx - pw // 2, cy_b - ph // 2), alpha_scale=0.12, blur=sc(8), offset=(0, sc(3)))

    wave_tall = rd.resize_w(rd.load_img("shared/layers/garuda_bottom_wave_tall.png"), W + sc(40))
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

    if include_photo:
        p_rel = photo_override if photo_override else cfg["photo_single"]
        sh = sc(cfg.get("single_alt_height", 1005) if photo_override else cfg.get("single_height", 1095))
        sb = sc(cfg.get("single_alt_bottom", 1415) if photo_override else cfg.get("single_bottom", 1425))
        cx_off = sc(cfg.get("single_alt_cx_offset", 0) if photo_override else cfg.get("single_cx_offset", 0))
        fg_src = rd.load_img(p_rel)
        if is_batik_variant:
            fg_src = clean_batik_arm_gap(fg_src)
        fg_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fg_p = rd.resize_h(fg_src, sh)
        px_sf = cx + cx_off - fg_p.width // 2
        py_sf = sb - fg_p.height
        fg_p_wrapped = apply_edge_lightwrap(canvas, fg_p, (px_sf, py_sf), strength=0.14, rim_px=max(3, sc(2)))
        paste_cinematic_portrait(fg_layer, fg_p_wrapped, (px_sf, py_sf), lightwrap_strength=0.0)
        clip_m = fg_layer.split()[3]
        cm_px = clip_m.load()
        for x_i in range(W):
            cut_y = min(H, wave_top_y[x_i] + sc(1))
            for y_i in range(cut_y, H):
                cm_px[x_i, y_i] = 0
        fg_layer.putalpha(clip_m)
        canvas.alpha_composite(fg_layer)

    canvas.alpha_composite(wave_layer)
    draw_royal_identity_single_luxury(canvas, cx=cx, name=cfg["name"], province=cfg["province"])
    draw_social_pill_sleek(canvas, cx=cx, center_y=sc(1364), pill_w=sc(870), pill_h=sc(58))

    suffix = name_suffix if name_suffix else ("" if include_photo else "_No_Photo")
    out_path = out_dir / f"{cfg['slug']}_EXP_Single_Feed{suffix}_{W}x{H}.png"
    canvas.convert("RGB").save(out_path, "PNG")
    print("Saved Holistic Experimental Single Feed:", out_path)
    return out_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["compare_top", "final"], default="final")
    parser.add_argument("--top-style", choices=["wastra_only", "wastra_kawung"], default="wastra_kawung")
    args = parser.parse_args()

    all_cfg = json.loads(rd.CONFIG_PATH.read_text(encoding="utf-8"))
    cfg = all_cfg["bengkulu"]
    out_dir = BASE_DIR / "outputs" / "05_Bengkulu_Suri_Aisyah_Experiment"
    out_dir.mkdir(parents=True, exist_ok=True)
    cmp_dir = out_dir / "opacity_comparisons"
    cmp_dir.mkdir(parents=True, exist_ok=True)

    if args.mode == "compare_top":
        render_experiment_grid(cfg, cmp_dir, bg_opacity=0.52, top_batik_style="wastra_only", suffix_tag="_TopA_WastraOnly", export_tiles=False)
        render_experiment_grid(cfg, cmp_dir, bg_opacity=0.52, top_batik_style="wastra_kawung", suffix_tag="_TopB_WastraKawung", export_tiles=False)
    else:
        render_experiment_grid(cfg, out_dir, bg_opacity=0.52, top_batik_style=args.top_style, suffix_tag="", export_tiles=True, include_photos=True)
        render_experiment_grid(cfg, out_dir, bg_opacity=0.52, top_batik_style=args.top_style, suffix_tag="", export_tiles=False, include_photos=False)
        render_experiment_single(cfg, out_dir, bg_opacity=0.37, include_photo=True)
        render_experiment_single(cfg, out_dir, bg_opacity=0.37, include_photo=True, photo_override=cfg["photo_single_alt"], name_suffix="_Batik")
        render_experiment_single(cfg, out_dir, bg_opacity=0.37, include_photo=False)
        # Keep alternate top-corner batik option + Op42/Op65 in comparisons
        alt_style = "wastra_only" if args.top_style == "wastra_kawung" else "wastra_kawung"
        alt_tag = "_Alt_TopWastraOnly" if alt_style == "wastra_only" else "_Alt_TopWastraKawung"
        render_experiment_grid(cfg, cmp_dir, bg_opacity=0.52, top_batik_style=alt_style, suffix_tag=alt_tag, export_tiles=False)
        render_experiment_grid(cfg, cmp_dir, bg_opacity=0.42, top_batik_style=args.top_style, suffix_tag="_Op42_Soft", export_tiles=False)
        render_experiment_grid(cfg, cmp_dir, bg_opacity=0.65, top_batik_style=args.top_style, suffix_tag="_Op65_Bold", export_tiles=False)


if __name__ == "__main__":
    main()
