"""
GARUDA 50 CIPY — 50th SSEAYP 2027
Grand Contingent Ensemble Renderer — "The 21 Guardians of Nusantara" (v5 Wonderland Edition)
Master Standard v2 (Native 2x Ultra-HD):
  1. Grid 3x1 Panorama (6480 x 2880) + 3 Tiles (2160 x 2880 each, zero-seam face cuts) + Tile Guides
  2. Single Feed Portrait (2160 x 2880, 3:4 — 4-Tier Brickwork Pyramid)
  3. Bonus Reels Cover 9:16 (2160 x 3840 — verbatim Tile 2 Center in y=480..3360, zero text above logos)

Art Direction (Wonderland Indonesia Edition):
  - Dreamy watercolor-editorial Wonderland Indonesia panorama (Raja Ampat, Mount Bromo, Borobudur, Emerald Terraces)
  - Ethereal mystical flora & fauna guardian spirits from the 21 delegates scattered organically across sky & margins
  - Expressive, playful-editorial, ultra-readable "THE GUARDIANS of Nusantara" mixed serif + script typography (no side wings)
  - Tight shoulder-to-shoulder symmetrical color & crown choreography anchored by NL Ery Yudha.
"""

import json
import math
import random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

import render_delegate as rd

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config" / "delegates.json"
OUT_ROOT = ROOT / "outputs" / "00_Campaign_Posters" / "02_Grand_Contingent_21_Guardians"

S = rd.S          # 2 (Native 2x Ultra-HD)
sc = rd.sc
NAVY = rd.NAVY
GOLD = rd.GOLD
RED_DEEP = rd.RED_DEEP
WHITE = rd.WHITE

# ---------------------------------------------------------------------------
# Exact Measured Facial Metrics & Studio Color-Harmonization for All 21 Adat Cutouts
#   (eye_y_pct, chin_y_pct, head_cx_pct, bright, r_gain, b_gain, contrast, color_sat)
# ---------------------------------------------------------------------------
ADAT_METRICS = {
    # 10 Female Delegates (Adat)
    "papua":    (0.320, 0.415, 0.50, 1.05, 0.99, 1.02, 1.01, 1.02),
    "malut":    (0.140, 0.195, 0.48, 0.98, 1.02, 0.98, 1.02, 1.03),
    "ntt":      (0.135, 0.228, 0.49, 1.01, 1.01, 0.99, 1.01, 1.02),
    "sulsel":   (0.165, 0.245, 0.58, 1.03, 1.00, 1.01, 1.01, 1.02),
    "kaltim":   (0.150, 0.250, 0.50, 0.98, 1.02, 0.98, 1.02, 1.02),
    "kalteng":  (0.315, 0.388, 0.48, 1.04, 0.99, 1.02, 1.00, 1.01),
    "jabar":    (0.215, 0.292, 0.47, 1.02, 1.01, 0.99, 1.01, 1.00),
    "lampung":  (0.290, 0.370, 0.50, 1.00, 1.01, 0.99, 1.01, 1.01),
    "sumsel":   (0.242, 0.330, 0.51, 1.03, 0.99, 1.01, 1.01, 1.01),
    "bengkulu": (0.290, 0.375, 0.55, 0.98, 1.02, 0.98, 1.02, 1.02),

    # 10 Male Delegates (Adat)
    "sultra":   (0.165, 0.298, 0.65, 1.02, 1.00, 1.01, 1.01, 1.01),
    "sulbar":   (0.105, 0.185, 0.50, 1.02, 1.00, 1.01, 1.01, 1.01),
    "kalsel":   (0.110, 0.200, 0.50, 0.98, 1.02, 0.98, 1.02, 1.02),
    "jatim":    (0.145, 0.240, 0.49, 1.02, 1.00, 1.01, 1.01, 1.01),
    "banten":   (0.105, 0.185, 0.51, 1.01, 1.02, 0.98, 1.01, 1.02),
    "jakarta":  (0.138, 0.255, 0.48, 0.99, 1.01, 0.99, 1.01, 1.01),
    "jambi":    (0.217, 0.315, 0.51, 1.05, 0.99, 1.02, 1.00, 1.01),
    "kepri":    (0.195, 0.278, 0.51, 1.02, 1.00, 1.01, 1.01, 1.01),
    "sumut":    (0.172, 0.265, 0.48, 1.01, 1.01, 0.99, 1.01, 1.01),
    "aceh":     (0.200, 0.310, 0.49, 1.01, 1.00, 1.01, 1.01, 1.01),

    # 1 National Leader (Center Anchor)
    "nl":       (0.145, 0.282, 0.50, 1.06, 0.99, 1.02, 1.02, 1.02),
}


def load_all_delegates() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def clean_soft_halo(
    canvas: Image.Image, cx: int, cy: int, rx: int, ry: int, color=(255, 252, 245, 190)
) -> None:
    """Premultiplication-safe soft glow (blurs alpha mask only — zero black/gray RGB bleed!)."""
    r, g, b, a = color
    mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(mask).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=a)
    mask = mask.filter(ImageFilter.GaussianBlur(max(32, rx // 3)))
    layer = Image.new("RGBA", canvas.size, (r, g, b, 255))
    layer.putalpha(mask)
    canvas.alpha_composite(layer)


def apply_bottom_fade(im: Image.Image, fade_start_y: int, fade_end_y: int) -> Image.Image:
    """Softly fade alpha from 100% at fade_start_y to 0% at fade_end_y (in cutout-local pixels)."""
    if fade_start_y >= im.height:
        return im
    out = im.copy()
    w, h = out.size
    a = out.split()[3]
    ramp = Image.new("L", (1, h), 255)
    rpx = ramp.load()
    fs = max(0, fade_start_y)
    fe = min(h, max(fs + 1, fade_end_y))
    for y in range(fs, h):
        if y >= fe:
            rpx[0, y] = 0
        else:
            t = (y - fs) / float(fe - fs)
            s = t * t * (3.0 - 2.0 * t)
            rpx[0, y] = int(round(255 * (1.0 - s)))
    new_a = ImageChops.multiply(a, ramp.resize((w, h), Image.Resampling.NEAREST))
    out.putalpha(new_a)
    return out


def harmonize_portrait_grade(
    im: Image.Image,
    bright: float,
    r_gain: float,
    b_gain: float,
    contrast: float,
    sat: float,
    aerial_lift: float = 0.0,
) -> Image.Image:
    """Apply subtle unified studio white-balance, luminance, and optional back-tier aerial depth lift."""
    alpha = im.split()[3]
    rgb = im.convert("RGB")
    if abs(bright - 1.0) > 0.003:
        rgb = ImageEnhance.Brightness(rgb).enhance(bright)
    if abs(contrast - 1.0) > 0.003:
        rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
    if abs(sat - 1.0) > 0.003:
        rgb = ImageEnhance.Color(rgb).enhance(sat)
    if abs(r_gain - 1.0) > 0.003 or abs(b_gain - 1.0) > 0.003:
        r, g, b = rgb.split()
        if abs(r_gain - 1.0) > 0.003:
            r = r.point(lambda v: min(255, int(round(v * r_gain))))
        if abs(b_gain - 1.0) > 0.003:
            b = b.point(lambda v: min(255, int(round(v * b_gain))))
        rgb = Image.merge("RGB", (r, g, b))
    if aerial_lift > 0.002:
        veil = Image.new("RGB", rgb.size, (252, 249, 243))
        rgb = Image.blend(rgb, veil, aerial_lift)
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    return out


def smooth_papua_hair_notch(im: Image.Image) -> Image.Image:
    """Feather away the artificial 90-degree vertical/horizontal crop notch on Jesica's left hair cutout."""
    w, h = im.size
    out = im.copy()
    alpha = out.split()[3]
    px = alpha.load()
    # Sculpt a natural wavy curl contour over the straight L-notch (y ~ 35%..50.6%) while keeping lower shoulder curls & tassels intact.
    pts = [
        (0.350, 0.280),
        (0.390, 0.294),
        (0.435, 0.286),
        (0.458, 0.252),
        (0.476, 0.180),
        (0.492, 0.080),
        (0.506, 0.000),
    ]
    y_start = int(h * pts[0][0])
    y_end = min(h, int(h * pts[-1][0]) + 1)
    feather = max(3.5, w * 0.016)
    for y in range(y_start, y_end):
        yf = y / float(h)
        cx = 0.0
        for i in range(len(pts) - 1):
            y0, x0 = pts[i]
            y1, x1 = pts[i + 1]
            if y0 <= yf <= y1:
                t = (yf - y0) / (y1 - y0)
                t = t * t * (3.0 - 2.0 * t)
                cx = x0 + (x1 - x0) * t
                break
        wave = 0.011 * math.sin(yf * 195.0) + 0.006 * math.sin(yf * 110.0 + 1.4)
        cut_x = (cx + wave) * w
        for x in range(min(w, int(cut_x + feather) + 2)):
            if x < cut_x - feather:
                px[x, y] = 0
            elif x < cut_x + feather:
                frac = max(0.0, min(1.0, (x - (cut_x - feather)) / (2.0 * feather)))
                frac = frac * frac * (3.0 - 2.0 * frac)
                px[x, y] = int(round(px[x, y] * frac))
    out.putalpha(alpha)
    return out


def prepare_cutout(
    cfg_all: dict,
    key: str,
    target_face_h: float,
    target_cx: int,
    target_eye_y: int,
    fade_below_y_canvas: int = None,
    fade_span: int = 240,
    aerial_lift: float = 0.0,
    mirror: bool = False,
) -> tuple[Image.Image, tuple[int, int]]:
    """Scale a delegate's Adat cutout to exact target_face_h and place exact eyes at (target_cx, target_eye_y)."""
    eye_pct, chin_pct, head_cx_pct, bright, r_gain, b_gain, contrast, sat = ADAT_METRICS[key]
    face_pct = chin_pct - eye_pct
    raw = rd.load_img(cfg_all[key]["photo_single"])
    if mirror:
        raw = ImageOps.mirror(raw)
        head_cx_pct = 1.0 - head_cx_pct

    total_h = max(100, int(round(target_face_h / face_pct)))
    im = rd.resize_h(raw, total_h)
    im = harmonize_portrait_grade(im, bright, r_gain, b_gain, contrast, sat, aerial_lift=aerial_lift)

    px = int(round(target_cx - head_cx_pct * im.width))
    py = int(round(target_eye_y - eye_pct * im.height))

    if fade_below_y_canvas is not None:
        local_start = fade_below_y_canvas - py
        im = apply_bottom_fade(im, local_start, local_start + fade_span)

    return im, (px, py)


def composite_member(
    layer: Image.Image,
    backdrop_ref: Image.Image,
    im: Image.Image,
    xy: tuple[int, int],
    shadow_alpha: float = 0.24,
    shadow_blur: int = 22,
    shadow_offset: tuple[int, int] = (0, 10),
    lightwrap: float = 0.11,
    is_hero: bool = False,
) -> None:
    """Composite a portrait with realistic 3D contact shadow and subtle ambient light-wrap."""
    if is_hero:
        cx_h = xy[0] + im.width // 2
        cy_h = xy[1] + int(im.height * 0.34)
        clean_soft_halo(layer, cx_h, cy_h, int(im.width * 0.44), int(im.height * 0.32), color=(255, 250, 234, 155))
        rd.paste_soft_shadow(layer, im, xy, alpha_scale=0.36, blur=sc(20), offset=(0, sc(8)))
    else:
        rd.paste_soft_shadow(layer, im, xy, alpha_scale=shadow_alpha, blur=shadow_blur, offset=shadow_offset)

    wrapped = rd.apply_edge_lightwrap(backdrop_ref, im, xy, strength=lightwrap, rim_px=max(3, sc(2)))
    layer.alpha_composite(wrapped, xy)


def draw_four_point_star(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int, fill) -> None:
    """Delicate 4-point Wonderland sparkle star."""
    ir = max(2, int(r * 0.28))
    pts = [
        (cx, cy - r), (cx + ir, cy - ir),
        (cx + r, cy), (cx + ir, cy + ir),
        (cx, cy + r), (cx - ir, cy + ir),
        (cx - r, cy), (cx - ir, cy - ir),
    ]
    draw.polygon(pts, fill=fill)


def draw_wonderland_sparkles(
    canvas: Image.Image,
    seed: int,
    count: int,
    regions: list[tuple[int, int, int, int]],
    avoid_boxes: list[tuple[int, int, int, int]] = None,
) -> None:
    """Scatter cool luminous ice-blue & soft pearl-gold Wonderland sparkles (avoiding birds/subjects)."""
    rng = random.Random(seed)
    glow_mask_b = Image.new("L", canvas.size, 0)
    glow_mask_g = Image.new("L", canvas.size, 0)
    sharp_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    gmb = ImageDraw.Draw(glow_mask_b)
    gmg = ImageDraw.Draw(glow_mask_g)
    sd = ImageDraw.Draw(sharp_layer)
    pad = sc(16)

    def _in_avoid(px: int, py: int) -> bool:
        if not avoid_boxes:
            return False
        return any((bx0 - pad) <= px <= (bx1 + pad) and (by0 - pad) <= py <= (by1 + pad) for bx0, by0, bx1, by1 in avoid_boxes)

    placed = 0
    attempts = 0
    while placed < count and attempts < count * 8:
        attempts += 1
        x0, y0, x1, y1 = rng.choice(regions)
        px = rng.randint(x0, x1)
        py = rng.randint(y0, y1)
        if _in_avoid(px, py):
            continue
        placed += 1
        is_gold = rng.random() < 0.38
        if rng.random() < 0.35:
            r = rng.randint(sc(5), sc(11))
            if is_gold:
                gmg.ellipse([px - r * 2, py - r * 2, px + r * 2, py + r * 2], fill=115)
                draw_four_point_star(sd, px, py, r, fill=(242, 212, 132, 230))
            else:
                gmb.ellipse([px - r * 2, py - r * 2, px + r * 2, py + r * 2], fill=125)
                draw_four_point_star(sd, px, py, r, fill=(205, 232, 255, 235))
            draw_four_point_star(sd, px, py, max(2, r // 2), fill=(255, 255, 255, 250))
        else:
            r = rng.randint(sc(3), sc(9))
            if is_gold:
                gmg.ellipse([px - r * 2, py - r * 2, px + r * 2, py + r * 2], fill=rng.randint(65, 115))
                sd.ellipse([px - max(2, r // 2), py - max(2, r // 2), px + max(2, r // 2), py + max(2, r // 2)], fill=(255, 246, 214, 210))
            else:
                gmb.ellipse([px - r * 2, py - r * 2, px + r * 2, py + r * 2], fill=rng.randint(75, 130))
                sd.ellipse([px - max(2, r // 2), py - max(2, r // 2), px + max(2, r // 2), py + max(2, r // 2)], fill=(235, 248, 255, 215))

    glow_mask_b = glow_mask_b.filter(ImageFilter.GaussianBlur(sc(8)))
    glow_layer_b = Image.new("RGBA", canvas.size, (165, 214, 250, 255))
    glow_layer_b.putalpha(glow_mask_b)
    canvas.alpha_composite(glow_layer_b)

    glow_mask_g = glow_mask_g.filter(ImageFilter.GaussianBlur(sc(8)))
    glow_layer_g = Image.new("RGBA", canvas.size, (245, 215, 140, 255))
    glow_layer_g.putalpha(glow_mask_g)
    canvas.alpha_composite(glow_layer_g)

    canvas.alpha_composite(sharp_layer)


def draw_wonderland_title(
    canvas: Image.Image,
    cx: int,
    y_top: int,
    scale_mult: float = 1.0,
    subtitle: str = "The 50th Ship for Southeast Asian and Japanese Youth Program 2027",
    sub_size_px: int = None,
    sub_above: bool = False,
) -> int:
    """
    Signature 'THE GUARDIANS OF NUSANTARA' BebasNeue lockup elevated for Wonderland Grand Contingent:
      - Two-tone editorial hierarchy: warm Bronze-Gold connectors ('THE', 'OF') + monumental Deep Navy nouns
      - Crisp cool-porcelain stroke buffer so overlapping crowns stay clean & 100% legible
      - Stepped Anniversary-Gold bars + 4-point Wonderland stars + crisp Montserrat-700 subtitle.
    Returns bottom Y coordinate of the lockup.
    """
    def sm(v):
        return max(1, int(round(sc(v) * scale_mult)))

    clean_soft_halo(canvas, cx, y_top + sm(46), sm(540), sm(95), color=(244, 250, 255, 215))

    d = ImageDraw.Draw(canvas)
    title = "THE GUARDIANS OF NUSANTARA"
    f_title = rd.font("BebasNeue-Regular.ttf", sm(84))
    f_sub = rd.font("Montserrat-700.ttf", sub_size_px if sub_size_px is not None else sm(19.5))

    sb = d.textbbox((0, 0), subtitle, font=f_sub)
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]

    y_title_top = y_top
    if sub_above:
        sub_y = y_top
        sub_x = cx - sw // 2 - sb[0]
        d.text((sub_x, sub_y - sb[1] + sm(1)), subtitle, font=f_sub, fill=(255, 255, 255, 220))
        d.text((sub_x, sub_y - sb[1]), subtitle, font=f_sub, fill=rd.NAVY_DARK)
        y_title_top = sub_y + sh + sm(22)

    tb = d.textbbox((0, 0), title, font=f_title)
    tw = tb[2] - tb[0]
    tx = cx - tw // 2
    top_ink = y_title_top + tb[1]
    bot_ink = y_title_top + tb[3]

    # Top-right asymmetric stepped Gold bar + delicate hairline + 4-point Wonderland star tip
    bar_top_y = top_ink - sm(11)
    top_bar_x0 = tx + int(tw * 0.63)
    d.line([(tx + int(tw * 0.42), bar_top_y), (top_bar_x0 - sm(10), bar_top_y)], fill=(212, 168, 83, 125), width=max(1, sm(1.5)))
    d.line([(top_bar_x0, bar_top_y), (tx + tw, bar_top_y)], fill=GOLD, width=max(3, sm(4)))
    draw_four_point_star(d, top_bar_x0 - sm(10), bar_top_y, sm(7.5), fill=GOLD)
    draw_four_point_star(d, tx + tw + sm(12), bar_top_y, sm(5.0), fill=(195, 42, 48, 220))

    # Main Title: porcelain halo outline + warm-gold depth + uniform Deep Ocean Navy typography
    title_x = float(tx - tb[0])
    # Layer 1: subtle porcelain stroke buffer for ultra-clean crown/bg separation
    d.text((title_x, y_title_top), title, font=f_title, fill=(244, 250, 255, 235), stroke_width=max(2, sm(2)), stroke_fill=(244, 250, 255, 235))
    # Layer 2: warm-gold soft drop shadow
    d.text((title_x + sm(2), y_title_top + sm(2.5)), title, font=f_title, fill=(212, 168, 83, 120))
    # Layer 3: authoritative solid Deep Navy foreground
    d.text((title_x, y_title_top), title, font=f_title, fill=NAVY)

    # Bottom-left asymmetric stepped Gold bar + delicate hairline + 4-point Wonderland star tip
    bar_bot_y = bot_ink + sm(12)
    bot_bar_x1 = tx + int(tw * 0.36)
    d.line([(tx, bar_bot_y), (bot_bar_x1, bar_bot_y)], fill=GOLD, width=max(3, sm(4)))
    d.line([(bot_bar_x1 + sm(10), bar_bot_y), (tx + int(tw * 0.58), bar_bot_y)], fill=(212, 168, 83, 125), width=max(1, sm(1.5)))
    draw_four_point_star(d, bot_bar_x1 + sm(10), bar_bot_y, sm(7.5), fill=GOLD)
    draw_four_point_star(d, tx - sm(12), bar_bot_y, sm(5.0), fill=(195, 42, 48, 220))

    if sub_above:
        return bar_bot_y + sm(6)

    # Crisp Montserrat-700 subtitle centered cleanly below
    sub_y = bot_ink + sm(22)
    sub_x = cx - sw // 2 - sb[0]
    d.text((sub_x, sub_y - sb[1] + sm(1)), subtitle, font=f_sub, fill=(255, 255, 255, 215))
    d.text((sub_x, sub_y - sb[1]), subtitle, font=f_sub, fill=rd.NAVY_DARK)

    return sub_y + sh


def apply_turf_blend_mask(im: Image.Image) -> Image.Image:
    """Elliptically feather outer/bottom sprite grass patches so creatures blend natively into painted terrain."""
    w, h = im.size
    out = im.copy()
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, 0, w, int(h * 0.72)], fill=255)
    md.ellipse([int(w * 0.08), int(h * 0.56), int(w * 0.92), int(h * 0.97)], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(max(6, min(w, h) // 14)))
    out.putalpha(ImageChops.multiply(out.split()[3], mask))
    return out


def place_mystical_spirit(
    canvas: Image.Image,
    rel_path: str,
    cx: int,
    cy: int,
    max_w: int,
    max_h: int,
    opacity: float = 0.55,
    mirror: bool = False,
    rotate_deg: float = 0.0,
    halo_color=(212, 236, 252, 110),
    soft_bottom: bool = False,
    blend_ground: bool = False,
) -> None:
    """
    Composite a real delegate flora/fauna cutout as an ethereal mystical Wonderland guardian spirit:
      - Subtle cool sky-blue/pearl mist glow behind the specimen
      - Dreamy painterly translucency harmonized with the cool cerulean Wonderland Indonesia palette!
    """
    p = ROOT / rel_path
    if not p.exists():
        return
    im = rd.load_img(rel_path)
    if mirror:
        im = ImageOps.mirror(im)
    im = rd.fit_box(im, max_w, max_h)
    if abs(rotate_deg) > 0.2:
        im = im.rotate(rotate_deg, resample=Image.Resampling.BICUBIC, expand=True)

    # Gentle cool-cerulean Wonderland atmospheric blend so fauna/flora sit naturally in the misty blue air
    alpha = im.split()[3]
    rgb = ImageEnhance.Color(im.convert("RGB")).enhance(1.04)
    cool_mist = Image.new("RGB", rgb.size, (232, 243, 252))
    rgb = Image.blend(rgb, cool_mist, 0.16)
    im_eth = rgb.convert("RGBA")
    im_eth.putalpha(alpha)

    if blend_ground:
        im_eth = apply_turf_blend_mask(im_eth)
    elif soft_bottom:
        im_eth = apply_bottom_fade(im_eth, int(im_eth.height * 0.68), im_eth.height)

    im_eth = rd.set_opacity(im_eth, opacity)

    if halo_color is not None:
        clean_soft_halo(canvas, cx, cy, int(im_eth.width * 0.50), int(im_eth.height * 0.46), color=halo_color)

    rd.paste_centered(canvas, im_eth, cx, cy)


def place_ethereal_rgba(
    canvas: Image.Image,
    im: Image.Image,
    cx: int,
    cy: int,
    opacity: float = 0.84,
    blend_ground: bool = False,
) -> None:
    """Harmonize an already-composed RGBA habitat sprite (tree + perched primate) into Wonderland cerulean mist."""
    alpha = im.split()[3]
    rgb = ImageEnhance.Color(im.convert("RGB")).enhance(1.04)
    cool_mist = Image.new("RGB", rgb.size, (232, 243, 252))
    rgb = Image.blend(rgb, cool_mist, 0.16)
    im_eth = rgb.convert("RGBA")
    im_eth.putalpha(alpha)
    if blend_ground:
        im_eth = apply_turf_blend_mask(im_eth)
    im_eth = rd.set_opacity(im_eth, opacity)
    rd.paste_centered(canvas, im_eth, cx, cy)


def build_seamless_primate_tree(side: str, cfg_all: dict, tree_w: int = 860, tree_h: int = 1020) -> Image.Image:
    """
    Load the seamlessly repainted unified watercolor tree-primate artwork (one continuous hand-painted branch,
    matching pastel botanical wash, zero cut-out branch stubs or double-stick collage seams).
    """
    spr = "shared/layers/wonderland_sprites"
    rel = f"{spr}/tree_left_kekah_seamless.png" if side == "left" else f"{spr}/tree_right_orangutan_seamless.png"
    return rd.fit_box(rd.load_img(rel), tree_w, tree_h)


def paint_grounded_watercolor_hills(canvas: Image.Image, side: str, x0: int, y0: int, x1: int, y1: int, alpha_boost: float = 1.0) -> None:
    """
    Paint gentle, dappled watercolor emerald-sage grassy banks & sunlit clearings matching Wonderland palette,
    providing rich organic ground beneath hillside trees and terrestrial wildlife (no flat block / no sea floating!).
    """
    W, H = canvas.size
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    w = x1 - x0
    h = y1 - y0
    rng = random.Random(901 if side == "left" else 902)
    def ab(v):
        return min(255, int(round(v * alpha_boost)))

    if side == "left":
        ridge1 = [
            (x0 - sc(20), y0 + int(h * 0.12)),
            (x0 + int(w * 0.35), y0 + int(h * 0.05)),
            (x0 + int(w * 0.68), y0 + int(h * 0.11)),
            (x1, y0 + int(h * 0.22)),
            (x1, y1 + sc(40)),
            (x0 - sc(20), y1 + sc(40)),
        ]
        d.polygon(ridge1, fill=(146, 178, 158, ab(195)))
        ridge2 = [
            (x0 - sc(20), y0 + int(h * 0.32)),
            (x0 + int(w * 0.32), y0 + int(h * 0.28)),
            (x0 + int(w * 0.65), y0 + int(h * 0.33)),
            (x1, y0 + int(h * 0.42)),
            (x1, y1 + sc(40)),
            (x0 - sc(20), y1 + sc(40)),
        ]
        d.polygon(ridge2, fill=(134, 168, 146, ab(212)))
        ridge3 = [
            (x0 - sc(20), y0 + int(h * 0.62)),
            (x0 + int(w * 0.50), y0 + int(h * 0.60)),
            (x0 + int(w * 0.80), y0 + int(h * 0.65)),
            (x1, y0 + int(h * 0.72)),
            (x1, y1 + sc(40)),
            (x0 - sc(20), y1 + sc(40)),
        ]
        d.polygon(ridge3, fill=(158, 184, 156, ab(216)))
        # Extra rich solid grass wash to cleanly cover steep white waterfall drop on narrow Single Feed margins
        d.ellipse([x0 - sc(25), y0 + int(h * 0.28), x0 + int(w * 0.85), y1 + sc(10)], fill=(138, 174, 152, ab(252)))
    else:
        ridge1 = [
            (x0, y0 + int(h * 0.20)),
            (x0 + int(w * 0.32), y0 + int(h * 0.10)),
            (x0 + int(w * 0.70), y0 + int(h * 0.04)),
            (x1 + sc(20), y0 + int(h * 0.07)),
            (x1 + sc(20), y1 + sc(40)),
            (x0, y1 + sc(40)),
        ]
        d.polygon(ridge1, fill=(144, 178, 158, ab(215)))
        ridge2 = [
            (x0, y0 + int(h * 0.41)),
            (x0 + int(w * 0.38), y0 + int(h * 0.33)),
            (x0 + int(w * 0.72), y0 + int(h * 0.30)),
            (x1 + sc(20), y0 + int(h * 0.33)),
            (x1 + sc(20), y1 + sc(40)),
            (x0, y1 + sc(40)),
        ]
        d.polygon(ridge2, fill=(134, 170, 148, ab(212)))
        ridge3 = [
            (x0, y0 + int(h * 0.66)),
            (x0 + int(w * 0.42), y0 + int(h * 0.62)),
            (x1 + sc(20), y0 + int(h * 0.64)),
            (x1 + sc(20), y1 + sc(40)),
            (x0, y1 + sc(40)),
        ]
        d.polygon(ridge3, fill=(154, 184, 156, ab(202)))

    # Add soft watercolor dappled foliage & sunlit grass washes via alpha_composite (so base ridge alpha stays solid!)
    wash_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash_layer)
    wash_palette = [
        (166, 194, 166, 105),
        (118, 154, 134, 95),
        (178, 204, 176, 85),
        (132, 166, 148, 100),
    ]
    for _ in range(36):
        wx = rng.randint(x0, x1)
        wy = rng.randint(y0 + int(h * 0.18), y1 - sc(40))
        wrx = rng.randint(sc(38), sc(95))
        wry = rng.randint(sc(16), sc(42))
        wd.ellipse([wx - wrx, wy - wry, wx + wrx, wy + wry], fill=rng.choice(wash_palette))
    layer.alpha_composite(wash_layer)

    layer = layer.filter(ImageFilter.GaussianBlur(sc(11)))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    inner_pad = sc(44)
    bx0 = 0 if side == "left" else x0 + inner_pad
    bx1 = x1 - inner_pad if side == "left" else W
    md.rectangle([bx0, y0 + sc(22), bx1, H], fill=ab(238))
    mask = mask.filter(ImageFilter.GaussianBlur(sc(22)))
    layer.putalpha(ImageChops.multiply(layer.split()[3], mask))
    canvas.alpha_composite(layer)


def add_ground_shadow(canvas: Image.Image, cx: int, fy: int, rx: int, ry: int) -> None:
    """Subtle cool-emerald ground contact shadow anchoring terrestrial feet naturally into painted meadow."""
    clean_soft_halo(canvas, cx, fy, rx, ry, color=(64, 98, 82, 85))


def place_foreground_flora(
    canvas: Image.Image,
    rel_path: str,
    cx: int,
    cy: int,
    max_w: int,
    max_h: int,
    opacity: float = 0.96,
    mirror: bool = False,
    rotate_deg: float = 0.0,
    soft_bottom: bool = True,
    top_crop_frac: float = 1.0,
) -> None:
    """
    Composite a vibrant, crisp delegate botanical cutout into the low foreground garden:
      - Optional top_crop_frac focuses closely on colorful flower heads over bare lower stems
      - Boosts petal color vibrancy + adds grounded contact shadow for lush layered botanical depth.
    """
    p = ROOT / rel_path
    if not p.exists():
        return
    im = rd.load_img(rel_path)
    if mirror:
        im = ImageOps.mirror(im)
    if 0.45 <= top_crop_frac < 0.99:
        im = im.crop((0, 0, im.width, int(round(im.height * top_crop_frac))))
    im = rd.fit_box(im, max_w, max_h)
    if abs(rotate_deg) > 0.2:
        im = im.rotate(rotate_deg, resample=Image.Resampling.BICUBIC, expand=True)

    alpha = im.split()[3]
    rgb = ImageEnhance.Color(im.convert("RGB")).enhance(1.22)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.04)
    warm_mist = Image.new("RGB", rgb.size, (240, 248, 254))
    rgb = Image.blend(rgb, warm_mist, 0.03)
    out = rgb.convert("RGBA")
    out.putalpha(alpha)

    if soft_bottom:
        out = apply_bottom_fade(out, int(out.height * 0.80), out.height)

    out = rd.set_opacity(out, opacity)

    # Soft grounded shadow + subtle dark cushion behind delicate petals so every flower pops vividly
    clean_soft_halo(canvas, cx, cy + sc(8), int(out.width * 0.48), int(out.height * 0.36), color=(12, 34, 48, 95))
    sh_a = out.split()[3].point(lambda a: int(a * 0.34))
    sh = Image.new("RGBA", out.size, (8, 22, 38, 255))
    sh.putalpha(sh_a)
    sh = sh.filter(ImageFilter.GaussianBlur(sc(8)))
    rd.paste_centered(canvas, sh, cx, cy + sc(5))
    rd.paste_centered(canvas, out, cx, cy)


def build_natural_foliage_footer(W: int, H: int, target_h: int) -> Image.Image:
    """
    Tile nusantara_foliage_footer_wide.png across W WITHOUT horizontal stretching (preserves exact 1:1 aspect ratio
    via alternating mirrored overlapping tiles with smooth gradient cross-fades — zero 'gepeng' squished leaves!).
    """
    raw = rd.load_img("shared/layers/nusantara_foliage_footer_wide.png")
    nat_w = max(1, int(round(target_h * (raw.width / float(raw.height)))))
    tile_a = raw.resize((nat_w, target_h), Image.Resampling.LANCZOS)
    tile_b = ImageOps.mirror(tile_a)

    fade_w = min(sc(110), nat_w // 5)
    step = nat_w - fade_w
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    y0 = H - target_h

    idx = 0
    x = 0
    while x < W:
        src = (tile_a if idx % 2 == 0 else tile_b).copy()
        if idx > 0 and fade_w > 0:
            a = src.split()[3]
            ramp = Image.new("L", (nat_w, 1), 255)
            rpx = ramp.load()
            for rx in range(fade_w):
                t = rx / float(fade_w)
                rpx[rx, 0] = int(round(255 * (t * t * (3.0 - 2.0 * t))))
            src.putalpha(ImageChops.multiply(a, ramp.resize((nat_w, target_h), Image.Resampling.NEAREST)))
        layer.alpha_composite(src, (x, y0))
        x += step
        idx += 1
    return layer


def draw_contingent_plaque(
    canvas: Image.Image,
    cx: int,
    y_plaque: int,
    title_text: str = "INDONESIA CONTINGENT",
    ribbon_text: str = "GARUDA 50  •  50TH SSEAYP 2027",
    plaque_w: int = None,
    plaque_h: int = None,
    title_size: int = None,
    ribbon_w: int = None,
    ribbon_h: int = None,
    ribbon_size: int = None,
) -> None:
    """Royal ivory-gold ceremonial plaque in Cinzel-700 matching Master Standard v2."""
    pw = plaque_w or sc(680)
    ph = plaque_h or sc(76)
    ts = title_size or sc(44)
    rw = ribbon_w or sc(440)
    rh = ribbon_h or sc(40)
    rs = ribbon_size or sc(17)

    f_title = rd.font("Cinzel-700.ttf", ts)
    tmp_d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while ts > sc(24):
        f_title = rd.font("Cinzel-700.ttf", ts)
        tb = tmp_d.textbbox((0, 0), title_text, font=f_title)
        if (tb[2] - tb[0]) <= pw - sc(56):
            break
        ts -= sc(2)

    plaque = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plaque)
    pd.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=sc(18), fill=(255, 255, 255, 248), outline=GOLD, width=sc(3))
    pd.rounded_rectangle([sc(6), sc(6), pw - sc(7), ph - sc(7)], radius=sc(13), outline=(212, 168, 83, 125), width=max(1, sc(1)))
    tb = pd.textbbox((0, 0), title_text, font=f_title)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    pd.text(((pw - tw) // 2 - tb[0], (ph - th) // 2 - tb[1] - sc(1)), title_text, font=f_title, fill=NAVY)
    rd.paste_soft_shadow(canvas, plaque, (cx - pw // 2, y_plaque), alpha_scale=0.30, blur=sc(14), offset=(0, sc(5)))

    if ribbon_text:
        rib = rd.make_enamel_crimson_ribbon(rw, rh, radius=sc(11), border_w=sc(2))
        rdraw = ImageDraw.Draw(rib)
        f_rib = rd.font("Montserrat-700.ttf", rs)
        rd.draw_tracked_text(rdraw, rw // 2, rh // 2, ribbon_text, f_rib, WHITE, tracking=sc(2.6))
        rd.paste_soft_shadow(canvas, rib, (cx - rw // 2, y_plaque + ph + sc(11)), alpha_scale=0.32, blur=sc(12), offset=(0, sc(4)))


def draw_guardians_front_plaque(
    canvas: Image.Image,
    cx: int,
    y_plaque: int,
    sub_text: str = "INDONESIA CONTINGENT  •  50TH SSEAYP 2027",
) -> None:
    """Signature 'THE GUARDIANS OF NUSANTARA' BebasNeue front plaque + tracked contingent sub-caption."""
    pw, ph = sc(760), sc(76)
    title_text = "THE GUARDIANS OF NUSANTARA"

    tmp_d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    ts = sc(54)
    while ts > sc(30):
        f_title = rd.font("BebasNeue-Regular.ttf", ts)
        tb = tmp_d.textbbox((0, 0), title_text, font=f_title)
        if (tb[2] - tb[0]) <= pw - sc(74):
            break
        ts -= sc(2)

    plaque = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plaque)
    pd.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=sc(18), fill=(255, 255, 255, 248), outline=GOLD, width=sc(3))
    pd.rounded_rectangle([sc(6), sc(6), pw - sc(7), ph - sc(7)], radius=sc(13), outline=(212, 168, 83, 130), width=max(1, sc(1)))

    tb = pd.textbbox((0, 0), title_text, font=f_title)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    tx = (pw - tw) // 2 - tb[0]
    ty = (ph - th) // 2 - tb[1] - sc(1)
    pd.text((tx + sc(1.5), ty + sc(1.5)), title_text, font=f_title, fill=(212, 168, 83, 110))
    pd.text((tx, ty), title_text, font=f_title, fill=NAVY)

    # Signature stepped gold hairlines + 4-point Wonderland stars inside plaque margin
    ink_x0, ink_x1 = (pw - tw) // 2, (pw + tw) // 2
    ink_y0, ink_y1 = (ph - th) // 2, (ph + th) // 2
    pd.line([(ink_x0 + int(tw * 0.68), ink_y0 - sc(5)), (ink_x1, ink_y0 - sc(5))], fill=GOLD, width=max(2, sc(2.2)))
    draw_four_point_star(pd, ink_x0 + int(tw * 0.68) - sc(6), ink_y0 - sc(5), sc(4.2), fill=(195, 42, 48, 220))
    pd.line([(ink_x0, ink_y1 + sc(5)), (ink_x0 + int(tw * 0.32), ink_y1 + sc(5))], fill=GOLD, width=max(2, sc(2.2)))
    draw_four_point_star(pd, ink_x0 + int(tw * 0.32) + sc(6), ink_y1 + sc(5), sc(4.2), fill=(195, 42, 48, 220))

    rd.paste_soft_shadow(canvas, plaque, (cx - pw // 2, y_plaque), alpha_scale=0.30, blur=sc(14), offset=(0, sc(5)))

    # Tracked Indonesian Contingent sub-caption cleanly anchored between plaque and Social Pill
    sub_cy = y_plaque + ph + sc(28)
    f_sub = rd.font("Montserrat-700.ttf", sc(16))
    # Measure exact tracked ink width first so pill & flanking flourishes fit cleanly around it
    tmp_d2 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    sw = rd.draw_tracked_text(tmp_d2, 0, 0, sub_text, f_sub, rd.NAVY_DARK, tracking=sc(2.2))
    pill_w = int(round(sw + sc(56)))
    pill_h = sc(32)
    cap_pill = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    cpd = ImageDraw.Draw(cap_pill)
    cpd.rounded_rectangle(
        [0, 0, pill_w - 1, pill_h - 1],
        radius=pill_h // 2,
        fill=(248, 252, 255, 240),
        outline=(212, 168, 83, 195),
        width=max(1, sc(1.5)),
    )
    rd.paste_soft_shadow(canvas, cap_pill, (cx - pill_w // 2, sub_cy - pill_h // 2), alpha_scale=0.14, blur=sc(8), offset=(0, sc(2)))
    d = ImageDraw.Draw(canvas)
    rd.draw_tracked_text(d, cx, sub_cy - sc(7.5), sub_text, f_sub, rd.NAVY_DARK, tracking=sc(2.2))
    fl_len = sc(40)
    fl_gap = sc(16)
    lx1, rx0 = cx - pill_w // 2 - fl_gap, cx + pill_w // 2 + fl_gap
    d.line([(lx1 - fl_len, sub_cy), (lx1, sub_cy)], fill=GOLD, width=max(2, sc(2)))
    draw_four_point_star(d, lx1, sub_cy, sc(5), fill=GOLD)
    d.line([(rx0, sub_cy), (rx0 + fl_len, sub_cy)], fill=GOLD, width=max(2, sc(2)))
    draw_four_point_star(d, rx0, sub_cy, sc(5), fill=GOLD)


def draw_contingent_top_pill(canvas: Image.Image, cx: int, cy: int, left_text: str, right_text: str) -> None:
    """Crisp white-gold pill badge matching Single Feed's Guardian pill."""
    f_l = rd.font("Montserrat-800.ttf", sc(16))
    f_r = rd.font("PlayfairDisplay-Italic-700.ttf", sc(24))
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    b1 = tmp.textbbox((0, 0), left_text, font=f_l)
    b2 = tmp.textbbox((0, 0), right_text, font=f_r)
    w1, h1 = b1[2] - b1[0], b1[3] - b1[1]
    w2, h2 = b2[2] - b2[0], b2[3] - b2[1]
    gap = sc(24)
    total_w = w1 + gap + w2
    pw, ph = total_w + sc(64), sc(44)

    badge = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    bd = ImageDraw.Draw(badge)
    bd.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=ph // 2, fill=(255, 255, 255, 246), outline=GOLD, width=sc(2))
    x0 = (pw - total_w) // 2
    b_cy = ph // 2
    bd.text((x0 - b1[0], b_cy - h1 // 2 - b1[1]), left_text, font=f_l, fill=NAVY)
    dx = x0 + w1 + gap // 2
    bd.polygon([(dx, b_cy - sc(4.5)), (dx + sc(4.5), b_cy), (dx, b_cy + sc(4.5)), (dx - sc(4.5), b_cy)], fill=RED_DEEP)
    bd.text((x0 + w1 + gap - b2[0], b_cy - h2 // 2 - b2[1] - sc(1)), right_text, font=f_r, fill=RED_DEEP)
    rd.paste_soft_shadow(canvas, badge, (cx - pw // 2, cy - ph // 2), alpha_scale=0.14, blur=sc(8), offset=(0, sc(3)))


# ===========================================================================
# WONDERLAND INDONESIA BACKDROPS + MYSTICAL FLORA & FAUNA CONSTELLATION
# ===========================================================================
def tint_wonderland_cerulean(im_rgb: Image.Image) -> Image.Image:
    """Shift Wonderland Indonesia panorama gently toward fresh Garuda 50 sky-cerulean & aqua-mist blue."""
    r, g, b = im_rgb.split()
    r = r.point(lambda v: int(round(v * 0.93)))
    g = g.point(lambda v: min(255, int(round(v * 0.99))))
    b = b.point(lambda v: min(255, int(round(v * 1.06 + 6))))
    cooled = Image.merge("RGB", (r, g, b))
    cerulean_veil = Image.new("RGB", cooled.size, (236, 246, 254))
    return Image.blend(cooled, cerulean_veil, 0.22)


def build_wonderland_backdrop_grid(W: int, H: int, cfg_all: dict, bg_rel: str = "shared/layers/wonderland_indonesia_panorama.jpg") -> Image.Image:
    """
    Open Cool Cerulean-Blue Wonderland Indonesia Panoramic Backdrop (6480x2880) with ALL 21 Flora & Fauna:
      - Open airy landscape (Raja Ampat lagoon & waterfall, Bromo, Borobudur, Emerald Terraces — NOT a dark jungle!)
      - 4 Sky Birds TRULY FLYING with outstretched wings in open cerulean sky (Enggang, Jalak Lawu, Elang Jawa, Elang Bondol)
      - 2 Delicate Small Hillside Trees supporting arboreal climbers (Kekah Natuna, Orangutan) & epiphytic orchids/vines
      - All terrestrial wildlife (Harimau, Badak, Maleo, Gajah, Anoa) & floor/water flora (Rafflesia, Padma, Edelweiss, Ashar)
        standing/blooming clearly on solid ground & lagoon right above the low tropical foliage footer!
    """
    canvas = Image.new("RGBA", (W, H), (236, 246, 254, 255))

    wl_path = ROOT / bg_rel
    if wl_path.exists():
        wl = Image.open(wl_path).convert("RGB")
        ww, wh = wl.size
        wl_crop = wl.crop((0, int(wh * 0.08), ww, int(wh * 0.88))).resize((W, H), Image.Resampling.LANCZOS)
        wl_blue = tint_wonderland_cerulean(wl_crop).convert("RGBA")
        canvas.alpha_composite(wl_blue, (0, 0))

    # Crisp cool cerulean-porcelain mist across top sky
    top_veil = Image.new("RGBA", (W, H), (238, 247, 255, 255))
    tv_mask = Image.new("L", (1, H), 0)
    tvpx = tv_mask.load()
    for y in range(sc(380)):
        t = 1.0 - (y / float(sc(380)))
        tvpx[0, y] = int(round(195 * (t ** 1.45)))
    top_veil.putalpha(tv_mask.resize((W, H), Image.Resampling.NEAREST))
    canvas.alpha_composite(top_veil)

    clean_soft_halo(canvas, sc(520), sc(260), sc(620), sc(320), color=(196, 224, 248, 88))
    clean_soft_halo(canvas, W - sc(520), sc(260), sc(620), sc(320), color=(196, 224, 248, 88))
    clean_soft_halo(canvas, W // 2, sc(420), sc(760), sc(420), color=(244, 250, 255, 130))

    wm_p = ROOT / "delegates/21_National_Leader_Ery_Yudha/assets/nl_wastra_watermark.png"
    if wm_p.exists():
        wm_raw = rd.load_img("delegates/21_National_Leader_Ery_Yudha/assets/nl_wastra_watermark.png")
        wm_top = rd.set_opacity(ImageOps.flip(rd.resize_w(wm_raw, sc(480))), 0.08)
        canvas.alpha_composite(wm_top, (sc(-110), sc(-110)))
        canvas.alpha_composite(ImageOps.mirror(wm_top), (W - wm_top.width + sc(110), sc(-110)))

    SPR = "shared/layers/wonderland_sprites"

    # === 1. 4 SKY BIRDS FLYING FREELY IN OPEN CERULEAN SKY (CLEAR OF CROWNS & SPARKLES!) ===
    place_mystical_spirit(canvas, f"{SPR}/bird_hornbill_flying.png",     cx=490,  cy=385, max_w=490, max_h=350, opacity=0.82, halo_color=(220, 240, 255, 110)) # Enggang Badak
    place_mystical_spirit(canvas, f"{SPR}/bird_jalak_lawu_flying.png",   cx=1695, cy=335, max_w=310, max_h=230, opacity=0.76, halo_color=(220, 240, 255, 95))  # Jalak Lawu
    place_mystical_spirit(canvas, f"{SPR}/bird_elang_jawa_flying.png",   cx=4665, cy=285, max_w=365, max_h=240, opacity=0.78, halo_color=(220, 240, 255, 95))  # Elang Jawa (NL) — clear above Afifah!
    place_mystical_spirit(canvas, f"{SPR}/bird_elang_bondol_flying.png", cx=6065, cy=295, max_w=465, max_h=315, opacity=0.82, halo_color=(220, 240, 255, 110)) # Elang Bondol — clear above Avillia!

    # === 2. CONTINUOUS GROUNDED WATERCOLOR EMERALD HILLSIDE MEADOWS (NO WATERFALL CLIFF / NO OCEAN HORIZON FEET!) ===
    paint_grounded_watercolor_hills(canvas, "left",  0,    1850, 810, 2600)
    paint_grounded_watercolor_hills(canvas, "right", 5670, 1815, W,   2600)

    # === 3. SEAMLESS TREE-PRIMATE HABITATS ROOTED FIRMLY ON SOLID HILLSIDE GROUND ===
    left_tree_spr = build_seamless_primate_tree("left", cfg_all, tree_w=860, tree_h=1020)
    right_tree_spr = build_seamless_primate_tree("right", cfg_all, tree_w=860, tree_h=1020)
    add_ground_shadow(canvas, 290, 1945, 190, 24)
    add_ground_shadow(canvas, 6190, 1955, 190, 24)
    place_ethereal_rgba(canvas, left_tree_spr,  cx=290,  cy=1470, opacity=0.86)   # Left Hillside Tree + Kekah Natuna seamlessly perched on bough!
    place_ethereal_rgba(canvas, right_tree_spr, cx=6190, cy=1480, opacity=0.86)   # Right Hillside Tree + Orangutan joined into trunk & leaves!

    # === 4. ALL 5 TERRESTRIAL ANIMALS STANDING FIRMLY ON LEVEL MEADOW & TERRACES (BEHIND FOREGROUND FLORA!) ===
    # Left Flat Forest Meadow (above low foreground Rafflesia/Lontar floras!)
    add_ground_shadow(canvas, 425, 2005, 125, 20)
    place_mystical_spirit(canvas, cfg_all["banten"]["hero_asset"],       cx=425,  cy=1915, max_w=315, max_h=230, opacity=0.80, mirror=False, halo_color=None, soft_bottom=True) # Badak Jawa (#12) on upper ridge
    add_ground_shadow(canvas, 240, 2245, 170, 24)
    place_mystical_spirit(canvas, cfg_all["jambi"]["hero_asset"],        cx=240,  cy=2120, max_w=435, max_h=315, opacity=0.86, mirror=False, halo_color=None, soft_bottom=True) # Harimau Sumatera (#17) on flat clearing
    add_ground_shadow(canvas, 485, 2330, 88, 16)
    place_mystical_spirit(canvas, cfg_all["sulbar"]["hero_asset"],       cx=485,  cy=2265, max_w=225, max_h=165, opacity=0.85, mirror=True,  halo_color=None, soft_bottom=True) # Maleo Senkawor (#06) on level sandy-grass bank!

    # Right Emerald Highland Terraces (above sea horizon & behind foreground Edelweiss/Ashar!)
    add_ground_shadow(canvas, 5990, 2080, 115, 18)
    place_mystical_spirit(canvas, cfg_all["sultra"]["hero_asset"],       cx=5990, cy=1990, max_w=300, max_h=225, opacity=0.82, mirror=True,  halo_color=None, soft_bottom=True) # Anoa (#05) on solid green hill!
    add_ground_shadow(canvas, 6205, 2375, 185, 26)
    place_mystical_spirit(canvas, cfg_all["aceh"]["hero_asset"],         cx=6205, cy=2225, max_w=465, max_h=355, opacity=0.86, mirror=True,  halo_color=None, soft_bottom=True) # Gajah Sumatera (#20) on flat terrace!

    # Cool ice-blue & pale-gold Wonderland sparkles drifting softly across open sky (avoiding all 4 sky birds!)
    draw_wonderland_sparkles(
        canvas, seed=502027, count=50,
        regions=[
            (120, 120, 2100, 660),
            (2250, 140, 4230, 540),
            (4380, 120, 6360, 660),
        ],
        avoid_boxes=[
            (220, 190, 760, 580),    # Enggang Badak
            (1520, 200, 1870, 470),  # Jalak Lawu
            (4460, 145, 4870, 425),  # Elang Jawa
            (5810, 120, 6320, 475),  # Elang Bondol
        ],
    )
    return canvas


def build_foreground_flora_layer_grid(W: int, H: int, cfg_all: dict) -> Image.Image:
    """
    Abundant, Bloom-Focused Foreground Botanical Garden for Grid 3x1:
      - Enlarged, flower-focused cutouts of ALL 10 unique delegate floras (440..540 px) + richly interwoven
        colorful floral clusters framing Tile 1, Tile 2 edges, and Tile 3 without covering faces or Tile 2 text!
    """
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Back lush floral layer (interwoven secondary accents making the front garden full & colorful!)
    place_foreground_flora(layer, cfg_all["lampung"]["hero_asset"],  cx=385,  cy=2560, max_w=360, max_h=340, opacity=0.92, mirror=True,  rotate_deg=-7, top_crop_frac=0.68)
    place_foreground_flora(layer, cfg_all["kalteng"]["hero_asset"],  cx=795,  cy=2590, max_w=365, max_h=355, opacity=0.92, mirror=True,  rotate_deg=6)
    place_foreground_flora(layer, cfg_all["ntt"]["hero_asset"],      cx=1230, cy=2545, max_w=380, max_h=360, opacity=0.93, mirror=True,  rotate_deg=-5, top_crop_frac=0.64)
    place_foreground_flora(layer, cfg_all["jabar"]["hero_asset"],    cx=1655, cy=2570, max_w=360, max_h=355, opacity=0.92, mirror=True,  rotate_deg=5,  top_crop_frac=0.72)
    place_foreground_flora(layer, cfg_all["bengkulu"]["hero_asset"], cx=2055, cy=2620, max_w=355, max_h=285, opacity=0.94, mirror=True,  rotate_deg=4)
    place_foreground_flora(layer, cfg_all["sumsel"]["hero_asset"],   cx=2380, cy=2610, max_w=330, max_h=320, opacity=0.94, mirror=True,  rotate_deg=-6, top_crop_frac=0.68) # Left of Plaque!

    place_foreground_flora(layer, cfg_all["lampung"]["hero_asset"],  cx=4100, cy=2605, max_w=335, max_h=325, opacity=0.94, rotate_deg=6,  top_crop_frac=0.68) # Right of Plaque!
    place_foreground_flora(layer, cfg_all["bengkulu"]["hero_asset"], cx=4425, cy=2620, max_w=355, max_h=285, opacity=0.94, rotate_deg=-4)
    place_foreground_flora(layer, cfg_all["papua"]["hero_asset"],    cx=4825, cy=2550, max_w=365, max_h=375, opacity=0.92, mirror=True,  rotate_deg=-6, top_crop_frac=0.78)
    place_foreground_flora(layer, cfg_all["malut"]["hero_asset"],    cx=5245, cy=2585, max_w=360, max_h=360, opacity=0.92, mirror=True,  rotate_deg=4)
    place_foreground_flora(layer, cfg_all["sumsel"]["hero_asset"],   cx=5665, cy=2560, max_w=365, max_h=345, opacity=0.93, mirror=True,  rotate_deg=5,  top_crop_frac=0.68)
    place_foreground_flora(layer, cfg_all["sulsel"]["hero_asset"],   cx=6075, cy=2540, max_w=345, max_h=395, opacity=0.91, mirror=True,  rotate_deg=4)

    # Front Hero Row — ALL 10 Unique Delegate Floras BOLD & BLOOM-FOCUSED (460..540 px)!
    place_foreground_flora(layer, cfg_all["bengkulu"]["hero_asset"], cx=215,  cy=2585, max_w=510, max_h=410, opacity=0.99, rotate_deg=-4)                      # Rafflesia Arnoldii (#16)
    place_foreground_flora(layer, cfg_all["sulsel"]["hero_asset"],   cx=605,  cy=2520, max_w=415, max_h=495, opacity=0.98, rotate_deg=-3)                      # Pohon Lontar (#04)
    place_foreground_flora(layer, cfg_all["papua"]["hero_asset"],    cx=1025, cy=2515, max_w=420, max_h=455, opacity=0.99, rotate_deg=-5, top_crop_frac=0.78)  # Anggrek Keriting (#01)
    place_foreground_flora(layer, cfg_all["malut"]["hero_asset"],    cx=1450, cy=2570, max_w=435, max_h=440, opacity=0.99, rotate_deg=3)                       # Cengkeh & Pala (#02)
    place_foreground_flora(layer, cfg_all["sumsel"]["hero_asset"],   cx=1875, cy=2540, max_w=445, max_h=430, opacity=0.99, rotate_deg=5,  top_crop_frac=0.68)  # Padma / Seroja (#15)

    place_foreground_flora(layer, cfg_all["kalteng"]["hero_asset"],  cx=4605, cy=2560, max_w=440, max_h=460, opacity=0.99, rotate_deg=-5)                      # Bunga Hoya (#09)
    place_foreground_flora(layer, cfg_all["ntt"]["hero_asset"],      cx=5035, cy=2525, max_w=450, max_h=450, opacity=0.99, rotate_deg=-4, top_crop_frac=0.64)  # Pohon Flamboyan (#03)
    place_foreground_flora(layer, cfg_all["kaltim"]["hero_asset"],   cx=5465, cy=2545, max_w=435, max_h=465, opacity=0.99, rotate_deg=4)                       # Anggrek Hitam (#08)
    place_foreground_flora(layer, cfg_all["lampung"]["hero_asset"],  cx=5885, cy=2545, max_w=450, max_h=425, opacity=0.99, rotate_deg=-3, top_crop_frac=0.68)  # Bunga Ashar (#14)
    place_foreground_flora(layer, cfg_all["jabar"]["hero_asset"],    cx=6265, cy=2530, max_w=450, max_h=465, opacity=0.99, rotate_deg=4,  top_crop_frac=0.72)  # Edelweiss Jawa (#11)

    return layer


def build_wonderland_backdrop_single(W: int, H: int, cfg_all: dict, anoa_xy: tuple[int, int] = (2074, 2118), bg_rel: str = "shared/layers/wonderland_indonesia_panorama.jpg") -> Image.Image:
    """
    Open Cool Cerulean-Blue Wonderland Indonesia Backdrop for Single Feed (2160x2880):
      - Open Raja Ampat–Bromo–Borobudur–Terraces landscape tinted cool sky-blue
      - Flying Enggang Badak & Flying Elang Bondol in open upper sky (ZERO sticks!)
      - Airy small side trees + grounded Tiger, Elephant, Rafflesia, & Padma/Edelweiss cleanly framing edges!
    """
    canvas = Image.new("RGBA", (W, H), (236, 246, 254, 255))

    wl_path = ROOT / bg_rel
    if wl_path.exists():
        wl = Image.open(wl_path).convert("RGB")
        ww, wh = wl.size
        wl_crop = wl.crop((int(ww * 0.14), 0, int(ww * 0.86), wh)).resize((W, H), Image.Resampling.LANCZOS)
        wl_blue = tint_wonderland_cerulean(wl_crop).convert("RGBA")
        canvas.alpha_composite(wl_blue, (0, 0))

    top_veil = Image.new("RGBA", (W, H), (238, 247, 255, 255))
    tv_mask = Image.new("L", (1, H), 0)
    tvpx = tv_mask.load()
    for y in range(sc(420)):
        t = 1.0 - (y / float(sc(420)))
        tvpx[0, y] = int(round(205 * (t ** 1.45)))
    top_veil.putalpha(tv_mask.resize((W, H), Image.Resampling.NEAREST))
    canvas.alpha_composite(top_veil)

    clean_soft_halo(canvas, sc(260), sc(260), sc(360), sc(260), color=(196, 224, 248, 88))
    clean_soft_halo(canvas, W - sc(260), sc(260), sc(360), sc(260), color=(196, 224, 248, 88))

    wm_p = ROOT / "delegates/21_National_Leader_Ery_Yudha/assets/nl_wastra_watermark.png"
    if wm_p.exists():
        wm_raw = rd.load_img("delegates/21_National_Leader_Ery_Yudha/assets/nl_wastra_watermark.png")
        wm_top = rd.set_opacity(ImageOps.flip(rd.resize_w(wm_raw, sc(380))), 0.08)
        canvas.alpha_composite(wm_top, (sc(-100), sc(-95)))
        canvas.alpha_composite(ImageOps.mirror(wm_top), (W - wm_top.width + sc(100), sc(-95)))

    SPR = "shared/layers/wonderland_sprites"

    # 1. Truly Flying Sky Birds in open cerulean sky & crown windows (ZERO crown touches, ZERO sparkles!)
    place_mystical_spirit(canvas, f"{SPR}/bird_hornbill_flying.png",     cx=210,  cy=505,  max_w=325, max_h=230, opacity=0.82, halo_color=(220, 240, 255, 100))
    place_mystical_spirit(canvas, f"{SPR}/bird_jalak_lawu_flying.png",   cx=650,  cy=535,  max_w=190, max_h=140, opacity=0.76, halo_color=(220, 240, 255, 90))
    place_mystical_spirit(canvas, f"{SPR}/bird_elang_jawa_flying.png",   cx=1520, cy=535,  max_w=220, max_h=150, opacity=0.76, halo_color=(220, 240, 255, 90))
    place_mystical_spirit(canvas, f"{SPR}/bird_elang_bondol_flying.png", cx=1965, cy=485,  max_w=325, max_h=220, opacity=0.82, halo_color=(220, 240, 255, 100))

    # 2. Continuous Grounded Watercolor Emerald Meadows (high enough behind tree roots @ y~1530, clean level ground!)
    paint_grounded_watercolor_hills(canvas, "left",  0,    1340, 560, 2540, alpha_boost=1.35)
    paint_grounded_watercolor_hills(canvas, "right", 1600, 1340, W,   2540, alpha_boost=1.35)

    # 3. Seamless Tree-Primate Habitats rooted firmly onto upper emerald meadow banks!
    left_tree_sf = build_seamless_primate_tree("left", cfg_all, tree_w=490, tree_h=580)
    right_tree_sf = build_seamless_primate_tree("right", cfg_all, tree_w=490, tree_h=580)
    add_ground_shadow(canvas, 110, 1550, 115, 16)
    add_ground_shadow(canvas, 2050, 1550, 115, 16)
    place_ethereal_rgba(canvas, left_tree_sf,  cx=110,  cy=1275, opacity=0.86)   # Left tree + Kekah Natuna cleanly visible!
    place_ethereal_rgba(canvas, right_tree_sf, cx=2050, cy=1275, opacity=0.86)   # Right tree + Orangutan cleanly visible!

    # 4. ALL 5 Grounded Terrestrial Wildlife sitting cleanly across BOTH left & right emerald meadows!
    # Left Meadow (below Ridho's raised forearm, beside Ricky): Badak Jawa, Harimau Sumatera & Maleo Senkawor!
    add_ground_shadow(canvas, 106, 1972, 68, 12)
    place_mystical_spirit(canvas, cfg_all["banten"]["hero_asset"],       cx=106,  cy=1922, max_w=162, max_h=120, opacity=0.84, mirror=False, halo_color=None, soft_bottom=True)
    add_ground_shadow(canvas, 115, 2145, 84, 14)
    place_mystical_spirit(canvas, cfg_all["jambi"]["hero_asset"],        cx=115,  cy=2088, max_w=198, max_h=145, opacity=0.86, mirror=False, halo_color=None, soft_bottom=True)
    add_ground_shadow(canvas, 78, 2282, 54, 11)
    place_mystical_spirit(canvas, cfg_all["sulbar"]["hero_asset"],       cx=78,   cy=2245, max_w=125, max_h=95,  opacity=0.86, mirror=False, halo_color=None, soft_bottom=True)

    # Right Emerald Meadow beside Abdullah & Naufal: Anoa & Gajah Sumatera!
    anoa_cx, anoa_cy = anoa_xy
    add_ground_shadow(canvas, anoa_cx, anoa_cy + 48, 62, 12)
    place_mystical_spirit(canvas, cfg_all["sultra"]["hero_asset"],       cx=anoa_cx, cy=anoa_cy, max_w=154, max_h=118, opacity=0.86, mirror=True,  halo_color=None, soft_bottom=True)
    add_ground_shadow(canvas, 2062, 2338, 74, 13)
    place_mystical_spirit(canvas, cfg_all["aceh"]["hero_asset"],         cx=2062, cy=2265, max_w=172, max_h=134, opacity=0.86, mirror=True,  halo_color=None, soft_bottom=True)

    draw_wonderland_sparkles(
        canvas, seed=202750, count=28,
        regions=[
            (100, 140, 2060, 680),
        ],
        avoid_boxes=[
            (30, 360, 390, 635),     # Enggang Badak
            (535, 440, 775, 630),    # Jalak Lawu
            (1385, 440, 1655, 630),  # Elang Jawa
            (1775, 350, 2145, 620),  # Elang Bondol
        ],
    )
    return canvas


def build_wonderland_blended_grid(W: int, H: int, cfg_all: dict, bg_rel: str = "shared/layers/wonderland_indonesia_nature_only.jpg") -> Image.Image:
    """
    Truly blended standalone 3x1 Wonderland Panorama (6480x2880, ZERO abrupt green side blocks, pure nature) for reuse:
      - Unblemished ocean horizon & Raja Ampat cliffs with gentle feathered emerald shore contours
      - All 11 faunas organically embedded on real hillside & rice-terrace landforms via feathered turf edges.
    """
    canvas = Image.new("RGBA", (W, H), (236, 246, 254, 255))
    wl_path = ROOT / bg_rel
    if wl_path.exists():
        wl = Image.open(wl_path).convert("RGB")
        ww, wh = wl.size
        wl_crop = wl.crop((0, int(wh * 0.08), ww, int(wh * 0.90))).resize((W, H), Image.Resampling.LANCZOS)
        canvas.alpha_composite(tint_wonderland_cerulean(wl_crop).convert("RGBA"), (0, 0))

    # Gentle natural grass headland shelves only at outer terrace edges (zero vertical wall!)
    paint_grounded_watercolor_hills(canvas, "left",  0,    1940, 640,  2600, alpha_boost=0.58)
    paint_grounded_watercolor_hills(canvas, "right", 5780, 1980, W,    2600, alpha_boost=0.62)

    SPR = "shared/layers/wonderland_sprites"
    place_mystical_spirit(canvas, f"{SPR}/bird_hornbill_flying.png",     cx=490,  cy=385, max_w=490, max_h=350, opacity=0.84, halo_color=(220, 240, 255, 95))
    place_mystical_spirit(canvas, f"{SPR}/bird_jalak_lawu_flying.png",   cx=1695, cy=335, max_w=310, max_h=230, opacity=0.78, halo_color=(220, 240, 255, 85))
    place_mystical_spirit(canvas, f"{SPR}/bird_elang_jawa_flying.png",   cx=4665, cy=285, max_w=365, max_h=240, opacity=0.80, halo_color=(220, 240, 255, 85))
    place_mystical_spirit(canvas, f"{SPR}/bird_elang_bondol_flying.png", cx=6065, cy=295, max_w=465, max_h=315, opacity=0.84, halo_color=(220, 240, 255, 95))

    left_tree = build_seamless_primate_tree("left", cfg_all, tree_w=820, tree_h=970)
    right_tree = build_seamless_primate_tree("right", cfg_all, tree_w=820, tree_h=970)
    add_ground_shadow(canvas, 285, 2005, 165, 20)
    add_ground_shadow(canvas, 6195, 2095, 165, 20)
    place_ethereal_rgba(canvas, left_tree,  cx=285,  cy=1550, opacity=0.88, blend_ground=True)
    place_ethereal_rgba(canvas, right_tree, cx=6195, cy=1640, opacity=0.88, blend_ground=True)

    add_ground_shadow(canvas, 445, 2045, 105, 16)
    place_mystical_spirit(canvas, cfg_all["banten"]["hero_asset"], cx=445,  cy=1975, max_w=295, max_h=215, opacity=0.84, mirror=False, halo_color=None, blend_ground=True)
    add_ground_shadow(canvas, 235, 2245, 150, 20)
    place_mystical_spirit(canvas, cfg_all["jambi"]["hero_asset"],  cx=235,  cy=2135, max_w=420, max_h=305, opacity=0.88, mirror=False, halo_color=None, blend_ground=True)
    add_ground_shadow(canvas, 390, 2340, 72, 12)
    place_mystical_spirit(canvas, cfg_all["sulbar"]["hero_asset"], cx=390,  cy=2285, max_w=215, max_h=158, opacity=0.88, mirror=True,  halo_color=None, blend_ground=True)

    add_ground_shadow(canvas, 5915, 2255, 92, 14)
    place_mystical_spirit(canvas, cfg_all["sultra"]["hero_asset"], cx=5915, cy=2185, max_w=270, max_h=205, opacity=0.86, mirror=True,  halo_color=None, blend_ground=True)
    add_ground_shadow(canvas, 6235, 2405, 160, 21)
    place_mystical_spirit(canvas, cfg_all["aceh"]["hero_asset"],   cx=6235, cy=2280, max_w=440, max_h=335, opacity=0.88, mirror=True,  halo_color=None, blend_ground=True)

    draw_wonderland_sparkles(
        canvas, seed=502027, count=50,
        regions=[(120, 120, 2100, 660), (2250, 140, 4230, 540), (4380, 120, 6360, 660)],
        avoid_boxes=[(220, 190, 760, 580), (1520, 200, 1870, 470), (4460, 145, 4870, 425), (5810, 120, 6320, 475)],
    )
    return canvas


def build_wonderland_blended_single(W: int, H: int, cfg_all: dict, bg_rel: str = "shared/layers/wonderland_indonesia_nature_only.jpg") -> Image.Image:
    """
    Truly blended standalone 3:4 Single Feed Wonderland background (2160x2880, ZERO artificial side blocks, pure nature):
      - Natural seamless sky gradient flowing down into full-width Raja Ampat / Bromo / Rainforest Valley / Rice Terraces
      - All 11 faunas seated directly on real painted slopes & emerald terraces with softly feathered grass bases.
    """
    wl_path = ROOT / bg_rel
    wl = Image.open(wl_path).convert("RGB")
    ww, wh = wl.size
    wl_sub = wl.crop((int(ww * 0.02), int(wh * 0.04), int(ww * 0.98), wh))
    wl_blue = tint_wonderland_cerulean(wl_sub)

    # Extend serene cerulean top sky smoothly into upper canvas while placing tall rich landscape across bottom 62%
    sky_strip = wl_blue.crop((0, 0, wl_blue.width, 40)).resize((W, 1460), Image.Resampling.BILINEAR)
    land_h = 1780
    land_rgb = wl_blue.resize((W, land_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (W, H), (234, 245, 253, 255))
    canvas.paste(sky_strip, (0, 0))
    land_rgba = land_rgb.convert("RGBA")
    lm = Image.new("L", (1, land_h), 255)
    lpx = lm.load()
    for y in range(340):
        t = y / 340.0
        lpx[0, y] = int(round(255 * (t * t * (3.0 - 2.0 * t))))
    land_rgba.putalpha(lm.resize((W, land_h), Image.Resampling.NEAREST))
    canvas.alpha_composite(land_rgba, (0, H - land_h))

    SPR = "shared/layers/wonderland_sprites"
    place_mystical_spirit(canvas, f"{SPR}/bird_hornbill_flying.png",     cx=240,  cy=495, max_w=320, max_h=225, opacity=0.84, halo_color=(220, 240, 255, 95))
    place_mystical_spirit(canvas, f"{SPR}/bird_jalak_lawu_flying.png",   cx=680,  cy=525, max_w=190, max_h=140, opacity=0.78, halo_color=(220, 240, 255, 85))
    place_mystical_spirit(canvas, f"{SPR}/bird_elang_jawa_flying.png",   cx=1490, cy=525, max_w=220, max_h=150, opacity=0.78, halo_color=(220, 240, 255, 85))
    place_mystical_spirit(canvas, f"{SPR}/bird_elang_bondol_flying.png", cx=1930, cy=480, max_w=315, max_h=215, opacity=0.84, halo_color=(220, 240, 255, 95))

    # Roots anchored directly into green forest ridge (left) and emerald palm-terrace bench (right)
    left_tree = build_seamless_primate_tree("left", cfg_all, tree_w=360, tree_h=430)
    right_tree = build_seamless_primate_tree("right", cfg_all, tree_w=345, tree_h=415)
    add_ground_shadow(canvas, 145, 2125, 76, 10)
    add_ground_shadow(canvas, 2000, 2330, 74, 10)
    place_ethereal_rgba(canvas, left_tree,  cx=145,  cy=1915, opacity=0.88, blend_ground=True)
    place_ethereal_rgba(canvas, right_tree, cx=2000, cy=2125, opacity=0.88, blend_ground=True)

    # Left solid green hillside (left of waterfall at x~310) & sunlit grassy headland (right of waterfall at x~585)
    add_ground_shadow(canvas, 125, 2265, 52, 9)
    place_mystical_spirit(canvas, cfg_all["banten"]["hero_asset"], cx=125,  cy=2225, max_w=132, max_h=98,  opacity=0.86, mirror=False, halo_color=None, blend_ground=True)
    add_ground_shadow(canvas, 165, 2410, 68, 11)
    place_mystical_spirit(canvas, cfg_all["jambi"]["hero_asset"],  cx=165,  cy=2365, max_w=165, max_h=122, opacity=0.88, mirror=False, halo_color=None, blend_ground=True)
    add_ground_shadow(canvas, 585, 2405, 44, 8)
    place_mystical_spirit(canvas, cfg_all["sulbar"]["hero_asset"], cx=585,  cy=2375, max_w=105, max_h=80,  opacity=0.88, mirror=True,  halo_color=None, blend_ground=True)

    # Right rolling emerald rice terraces: Anoa & Gajah Sumatera firmly on solid green terraces!
    add_ground_shadow(canvas, 1755, 2435, 48, 8)
    place_mystical_spirit(canvas, cfg_all["sultra"]["hero_asset"], cx=1755, cy=2395, max_w=126, max_h=96,  opacity=0.88, mirror=True,  halo_color=None, blend_ground=True)
    add_ground_shadow(canvas, 1995, 2480, 66, 10)
    place_mystical_spirit(canvas, cfg_all["aceh"]["hero_asset"],   cx=1995, cy=2425, max_w=160, max_h=122, opacity=0.88, mirror=True,  halo_color=None, blend_ground=True)

    draw_wonderland_sparkles(
        canvas, seed=202750, count=28,
        regions=[(100, 140, 2060, 720)],
        avoid_boxes=[(55, 355, 425, 625), (565, 430, 800, 620), (1355, 430, 1625, 620), (1745, 345, 2110, 610)],
    )
    return canvas


def build_foreground_flora_layer_single(W: int, H: int, cfg_all: dict) -> Image.Image:
    """
    Abundant, Bloom-Focused 10-Flora Botanical Footer Garden for Single Feed (matching Grid 3x1!):
      - Full-width layered Nusantara botanical border over the natural foliage footer (y = 2500..2710),
        cleanly framing lower portrait hems (which are raised -140 px above!) and hugging both flanks of
        the INDONESIA CONTINGENT plaque without hiding faces or Social Pill text.
    """
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Back lush floral layer spanning Left -> Center-Edges -> Right across the foliage border
    place_foreground_flora(layer, cfg_all["lampung"]["hero_asset"],  cx=240,  cy=2560, max_w=265, max_h=255, opacity=0.92, mirror=True,  rotate_deg=-7, top_crop_frac=0.68)
    place_foreground_flora(layer, cfg_all["jabar"]["hero_asset"],    cx=495,  cy=2565, max_w=260, max_h=260, opacity=0.92, mirror=True,  rotate_deg=5,  top_crop_frac=0.72)
    place_foreground_flora(layer, cfg_all["bengkulu"]["hero_asset"], cx=735,  cy=2615, max_w=255, max_h=210, opacity=0.93, mirror=True,  rotate_deg=-4)
    place_foreground_flora(layer, cfg_all["bengkulu"]["hero_asset"], cx=1425, cy=2615, max_w=255, max_h=210, opacity=0.93, rotate_deg=4)
    place_foreground_flora(layer, cfg_all["sumsel"]["hero_asset"],   cx=1665, cy=2565, max_w=265, max_h=255, opacity=0.92, mirror=True,  rotate_deg=-5, top_crop_frac=0.68)
    place_foreground_flora(layer, cfg_all["papua"]["hero_asset"],    cx=1920, cy=2555, max_w=265, max_h=265, opacity=0.92, mirror=True,  rotate_deg=6,  top_crop_frac=0.78)

    # Front Hero Showcase — ALL 10 Unique Delegate Floras vibrant across the Single Feed footer!
    # Left 5 Floras (x = 135 .. 660)
    place_foreground_flora(layer, cfg_all["bengkulu"]["hero_asset"], cx=140,  cy=2585, max_w=330, max_h=265, opacity=0.99, rotate_deg=-4)                      # Rafflesia (#16)
    place_foreground_flora(layer, cfg_all["sulsel"]["hero_asset"],   cx=345,  cy=2535, max_w=265, max_h=320, opacity=0.97, rotate_deg=-4)                      # Pohon Lontar (#04)
    place_foreground_flora(layer, cfg_all["papua"]["hero_asset"],    cx=215,  cy=2640, max_w=265, max_h=280, opacity=0.98, rotate_deg=-6, top_crop_frac=0.78)  # Anggrek Keriting (#01)
    place_foreground_flora(layer, cfg_all["malut"]["hero_asset"],    cx=490,  cy=2595, max_w=260, max_h=265, opacity=0.97, rotate_deg=4)                       # Cengkeh & Pala (#02)
    place_foreground_flora(layer, cfg_all["sumsel"]["hero_asset"],   cx=625,  cy=2600, max_w=270, max_h=260, opacity=0.98, rotate_deg=5,  top_crop_frac=0.68)  # Padma / Seroja (#15)

    # Right 5 Floras (x = 1535 .. 2025)
    place_foreground_flora(layer, cfg_all["kalteng"]["hero_asset"],  cx=1535, cy=2595, max_w=265, max_h=275, opacity=0.98, rotate_deg=-5)                      # Bunga Hoya (#09)
    place_foreground_flora(layer, cfg_all["ntt"]["hero_asset"],      cx=1680, cy=2580, max_w=275, max_h=270, opacity=0.98, rotate_deg=-4, top_crop_frac=0.64)  # Pohon Flamboyan (#03)
    place_foreground_flora(layer, cfg_all["kaltim"]["hero_asset"],   cx=1820, cy=2540, max_w=270, max_h=285, opacity=0.97, rotate_deg=4)                       # Anggrek Hitam (#08)
    place_foreground_flora(layer, cfg_all["lampung"]["hero_asset"],  cx=1945, cy=2635, max_w=275, max_h=265, opacity=0.98, rotate_deg=-5, top_crop_frac=0.68)  # Bunga Ashar (#14)
    place_foreground_flora(layer, cfg_all["jabar"]["hero_asset"],    cx=2025, cy=2570, max_w=295, max_h=305, opacity=0.99, rotate_deg=4,  top_crop_frac=0.72)  # Edelweiss Jawa (#11)
    return layer


def get_wave_top_curve(wave_layer: Image.Image, min_scan_y: int) -> list[int]:
    """Scan exact upper opaque curve of the ocean wave so foreground portraits clip cleanly behind it."""
    W, H = wave_layer.size
    wa = wave_layer.split()[3].load()
    curve = []
    for x in range(W):
        fy = H - sc(90)
        for y in range(max(0, min_scan_y), H):
            if wa[x, y] > 25:
                fy = y
                break
        curve.append(fy)
    return curve


def clip_layer_to_wave(fg_layer: Image.Image, wave_curve: list[int]) -> None:
    """Zero out portrait alpha cleanly below the ocean wave's exact top silhouette."""
    W, H = fg_layer.size
    a = fg_layer.split()[3]
    apx = a.load()
    for x in range(W):
        cy = min(H, wave_curve[x] + sc(1))
        for y in range(cy, H):
            apx[x, y] = 0
    fg_layer.putalpha(a)


def apply_cohesive_glaze(layer: Image.Image, strength: float = 0.025) -> None:
    """Whisper-soft unifying warm-ivory glaze across all 21 portraits so they share one Wonderland light."""
    alpha = layer.split()[3]
    warm = Image.new("RGB", layer.size, (255, 250, 240))
    blended = Image.blend(layer.convert("RGB"), warm, strength)
    out = blended.convert("RGBA")
    out.putalpha(alpha)
    layer.paste(out)


# ===========================================================================
# 1. RENDER GRID 3x1 PANORAMA (6480 x 2880) + 3 TILES + REELS COVER 9:16
# ===========================================================================
def render_grand_grid_3x1(cfg_all: dict) -> Path:
    W, H = sc(3240), sc(1440)  # 6480 x 2880 native 2x
    cx = W // 2                # 3240

    canvas = build_wonderland_backdrop_grid(W, H, cfg_all)

    # --- Prepare Sleek Low Natural-Aspect Nusantara Tropical Foliage Footer (ZERO stretching / zero 'gepeng'!) ---
    foliage_layer = build_natural_foliage_footer(W, H, target_h=sc(220))

    # --- Header in Tile 2 Center (Title halo painted first so all 3 official logos stay 100% crisp & solid!) ---
    draw_wonderland_title(canvas, cx=cx, y_top=sc(152), scale_mult=1.29, sub_size_px=sc(15.6), sub_above=False)
    rd.draw_official_logo_header(canvas, cx=cx, top_y=sc(38), scale=0.86 * S)

    backdrop_ref = canvas.copy()

    # --- UNIFIED TIGHT SHOULDER-TO-SHOULDER FORMATION WITH EXTRA ROOM FOR FIKI & BINTANG BESIDE NL! ---
    FACE_F = 158
    FACE_M = 170
    FACE_NL = 192  # Slightly refined NL scale so Fiki & Bintang shine clearly beside his shoulders!

    # UPPER TIER — 10 FEMALE DELEGATES (Concave Royal Crown Cradle — Giant Crowns at Corners, Sleek Center!)
    upper_females = [
        ("bengkulu",  965, 865, 0.94),  # Suri (Giant Suntiang — pojok kiri!)
        ("sumsel",   1475, 855, 0.97),  # Andini (Aesan Gede Red-Gold — setelah Suri!)
        ("papua",    1985, 855, 0.98),  # Jesica (Cenderawasih — face right ~2085 < 2160!)
        ("sulsel",   2485, 865, 0.94),  # Khodijah (Compact gold — pengapit dalam kiri Tile 2!)
        ("kaltim",   2980, 875, 0.96),  # Hafizha (Sleek Black-Gold — tengah kiri, clean above Fiki!)
        ("ntt",      3500, 875, 0.97),  # Putu Elsy (Sleek Black-White — tengah kanan, clean above Bintang!)
        ("malut",    3995, 865, 0.93),  # Nadia (Compact Ivory-Gold — pengapit dalam kanan Tile 2!)
        ("jabar",    4495, 855, 0.92),  # Giany (Emerald Sunda Spire — face left ~4395 > 4320!)
        ("lampung",  5005, 855, 0.96),  # Afifah (Siger Red-Gold — sebelum Avillia!)
        ("kalteng",  5515, 865, 0.95),  # Avillia (Giant Dayak — pojok kanan!)
    ]

    upper_sorted = sorted(upper_females, key=lambda t: abs(t[1] - cx), reverse=True)
    upper_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for key, tx, ty, mult in upper_sorted:
        im, xy = prepare_cutout(
            cfg_all, key,
            target_face_h=FACE_F * mult,
            target_cx=tx,
            target_eye_y=ty,
            fade_below_y_canvas=1740,
            fade_span=340,
            aerial_lift=0.035,
        )
        composite_member(
            upper_layer, backdrop_ref, im, xy,
            shadow_alpha=0.20, shadow_blur=sc(11), shadow_offset=(0, sc(5)), lightwrap=0.12,
        )
    apply_cohesive_glaze(upper_layer, strength=0.025)
    canvas.alpha_composite(upper_layer)

    # Subtle warm porcelain depth bridge along transition between Upper Row & Lower Row
    depth_band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    clean_soft_halo(depth_band, W // 2, 1660, W // 2 + 200, 280, color=(254, 252, 246, 65))
    canvas.alpha_composite(depth_band)

    # LOWER TIER — 10 MALE DELEGATES + 1 NL (Fiki & Bintang shifted outward +55px for full clear chest visibility!)
    lower_males = [
        ("jambi",     850, 1650, 0.95),  # Ridho (Black-Gold Silat, raised hand 100% unclipped!)
        ("banten",   1325, 1635, 0.99),  # Ricky (Crisp Black-White Takwa)
        ("kalsel",   1795, 1625, 0.99),  # Gastin (Royal Crimson-Gold — face right ~1900 < 2160!)
        ("sulbar",   2265, 1615, 0.99),  # Haerul (Emerald Mandar — face left ~2165 > 2160!)
        ("jatim",    2690, 1605, 1.00),  # Fiki (Jet-Black Beskap — wide open visibility beside NL!)
        ("jakarta",  3790, 1605, 1.00),  # Bintang (Jet-Black Demang — wide open visibility beside NL!)
        ("kepri",    4215, 1615, 0.99),  # Awrel (Emerald Melayu — face right ~4315 < 4320!)
        ("sumut",    4685, 1625, 0.99),  # Ainal (Royal Crimson-Gold — face left ~4580 > 4320!)
        ("aceh",     5155, 1635, 0.99),  # Abdullah (Crisp Black-White Aceh)
        ("sultra",   5630, 1650, 0.98),  # Naufal (Warm Gold-Earth Tenun angled inward!)
    ]

    lower_sorted = sorted(lower_males, key=lambda t: abs(t[1] - cx), reverse=True)
    lower_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for key, tx, ty, mult in lower_sorted:
        im, xy = prepare_cutout(
            cfg_all, key,
            target_face_h=FACE_M * mult,
            target_cx=tx,
            target_eye_y=ty,
            fade_below_y_canvas=2540,
            fade_span=220,
        )
        composite_member(
            lower_layer, canvas, im, xy,
            shadow_alpha=0.28, shadow_blur=sc(14), shadow_offset=(0, sc(7)), lightwrap=0.09,
        )

    # CENTER HERO — NATIONAL LEADER ERY YUDHA
    nl_im, nl_xy = prepare_cutout(
        cfg_all, "nl",
        target_face_h=FACE_NL,
        target_cx=cx,
        target_eye_y=1510,
        fade_below_y_canvas=2560,
        fade_span=210,
    )
    composite_member(
        lower_layer, canvas, nl_im, nl_xy,
        lightwrap=0.09, is_hero=True,
    )

    apply_cohesive_glaze(lower_layer, strength=0.02)
    canvas.alpha_composite(lower_layer)

    # Composite Low Foliage Footer + Foreground Delegate Flora Garden (flora IN FRONT, fauna BEHIND!)
    canvas.alpha_composite(foliage_layer)
    canvas.alpha_composite(build_foreground_flora_layer_grid(W, H, cfg_all))

    # Royal Contingent Plaque (classic premium Cinzel-700, tightened cleanly above Social Pill!)
    draw_contingent_plaque(
        canvas, cx=cx, y_plaque=sc(1214),
        title_text="INDONESIA CONTINGENT",
        ribbon_text="",
        plaque_w=sc(640), plaque_h=sc(68), title_size=sc(39),
    )

    # Trimmer, bolder Montserrat-700 Social Media Pill resting cleanly inside Tile 2
    rd.draw_social_pill(canvas, cx=cx, center_y=sc(1352), pill_w=sc(850), pill_h=sc(62), font_name="Montserrat-700.ttf", max_allowed_ratio=0.90)

    # --- Save Outputs ---
    previews_dir = OUT_ROOT / "03_Previews"
    tiles_dir = OUT_ROOT / "01_Grid_3x1_Tiles"
    previews_dir.mkdir(parents=True, exist_ok=True)
    tiles_dir.mkdir(parents=True, exist_ok=True)

    pano_rgb = canvas.convert("RGB")
    pano_path = previews_dir / f"Grand_Contingent_21_Grid_3x1_Panorama_{W}x{H}.png"
    pano_rgb.save(pano_path, "PNG")
    print("Saved Grid 3x1 Panorama:", pano_path)

    tw = W // 3  # 2160
    t_names = [
        f"Grand_Contingent_21_Tile_1_Left_{tw}x{H}.png",
        f"Grand_Contingent_21_Tile_2_Center_{tw}x{H}.png",
        f"Grand_Contingent_21_Tile_3_Right_{tw}x{H}.png",
    ]
    tile_2_rgb = None
    for idx, tname in enumerate(t_names):
        tile = pano_rgb.crop((idx * tw, 0, (idx + 1) * tw, H))
        tpath = tiles_dir / tname
        tile.save(tpath, "PNG")
        if idx == 1:
            tile_2_rgb = tile

    guides = pano_rgb.copy()
    gd = ImageDraw.Draw(guides)
    for gx in (tw, tw * 2):
        for gy in range(0, H, sc(24)):
            gd.line([(gx, gy), (gx, min(H, gy + sc(12)))], fill=(200, 35, 35), width=sc(3))
    guides_path = previews_dir / "Grand_Contingent_21_Grid_3x1_Tile_Guides.png"
    guides.save(guides_path, "PNG")
    print("Saved Grid 3x1 Tile Guides:", guides_path)

    # Bonus Reels Cover 9:16 wrapping Tile 2 Center verbatim (cool cerulean sky tone, zero text above logos!)
    reels_cfg = {
        "slug": "Grand_Contingent_21",
        "mist_tone": "warm_fauna",
        "wastra_watermark": "delegates/21_National_Leader_Ery_Yudha/assets/nl_wastra_watermark.png",
    }
    rd.render_reels_cover_9x16(tile_2_rgb, reels_cfg, OUT_ROOT)

    return pano_path


# ===========================================================================
# 2. RENDER SINGLE FEED PORTRAIT (2160 x 2880, 3:4 — Wonderland 4-Tier Pyramid!)
# ===========================================================================
def _render_single_feed_impl(cfg_all: dict, out_filename: str, elevated_mid: bool = False) -> Path:
    W, H = sc(1080), sc(1440)  # 2160 x 2880 native 2x
    cx = W // 2                # 1080

    anoa_xy = (2064, 1758) if elevated_mid else (2074, 2118)
    canvas = build_wonderland_backdrop_single(W, H, cfg_all, anoa_xy=anoa_xy)

    # Top Header — Title halo drawn first, then 100% crisp opaque 3-Logo Lockup above!
    draw_wonderland_title(canvas, cx=cx, y_top=sc(136), scale_mult=0.98)
    rd.draw_official_logo_header(canvas, cx=cx, top_y=sc(32), scale=0.82 * S)

    backdrop_ref = canvas.copy()

    # --- UNIFORM, OPTICALLY CALIBRATED 4-TIER PYRAMID SHIFTED UP (-140 px) CLEAR ABOVE FLORA FOOTER! ---
    if elevated_mid:
        tier1_females = [
            ("bengkulu", 460,  922,  97),   # Suri — tightly grouped Row 4 unity matching v1
            ("sumsel",   875,  924, 100),   # Andini — compact 415/410px cadence eliminating center split
            ("lampung", 1285,  924, 100),   # Afifah — compact 410/415px cadence mirroring Andini
            ("kalteng", 1700,  936,  98),   # Avillia — crisp crown below subtitle, tight unity
        ]
        tier2_females = [
            ("papua",    307, 1212, 101),   # Jesica — Row 3 gently lifted closer to Row 4 & clear above Row 2 hats
            ("sulsel",   615, 1228, 100),   # Khodijah
            ("kaltim",   925, 1228, 100),   # Hafizha
            ("ntt",     1235, 1228, 100),   # Putu Elsy
            ("malut",   1545, 1228, 100),   # Nadia
            ("jabar",   1853, 1212, 100),   # Giany
        ]
        tier3_males = [
            ("jambi",    342, 1622, 105),   # Ridho — raised & crisper so middle row stands out clearly
            ("sulbar",   630, 1605, 105),   # Haerul
            ("kalsel",   925, 1595, 106),   # Ainal (Red Mandailing)
            ("sumut",   1235, 1598, 106),   # Gastin (Banjar Gold-Black)
            ("kepri",   1535, 1608, 106),   # Awrel
            ("aceh",    1832, 1618, 104),   # Abdullah
        ]
        tier4_males = [
            ("banten",   327, 2005, 107),   # Ricky
            ("jatim",    660, 1982, 109),   # Fiki
            ("jakarta", 1500, 1982, 114),   # Bintang
            ("sultra",  1832, 2005, 108),   # Naufal
        ]
        nl_eye_y = 1942
        t1_fade_y, t1_fade_span, t1_aerial = 1350, 210, 0.018
        t2_fade_y, t2_fade_span, t2_aerial = 1565, 155, 0.010
        veil_y, veil_ry, veil_alpha = 1525, 110, 22
        t3_fade_y, t3_fade_span, t3_aerial, t3_shadow, t3_lw = 2055, 170, 0.0, 0.28, 0.07
        nl_is_hero = False
    else:
        tier1_females = [
            ("bengkulu", 440,  945,  96),   # Suri (Giant Suntiang — comfortably below subtitle!)
            ("sumsel",   860,  950,  99),   # Andini (Aesan Gede Red-Gold)
            ("lampung", 1300,  950,  99),   # Afifah (Siger Red-Gold)
            ("kalteng", 1720,  960,  97),   # Avillia (Giant Dayak — crown top ~541, ~73px below subtitle!)
        ]
        tier2_females = [
            ("papua",    307, 1220, 101),   # Jesica (Cenderawasih — mirrored inward to open left meadow!)
            ("sulsel",   615, 1240,  99),   # Khodijah (Maroon Baju Bodo)
            ("kaltim",   925, 1240, 100),   # Hafizha (Black-Gold)
            ("ntt",     1235, 1240,  99),   # Putu Elsy (Black-White — optically matched)
            ("malut",   1545, 1240,  99),   # Nadia (Ivory-Gold)
            ("jabar",   1853, 1220, 100),   # Giany (Emerald Sunda — slightly tucked so right meadow opens cleanly!)
        ]
        tier3_males = [
            ("jambi",    342, 1680, 103),   # Ridho (Black-Gold Silat — symmetric inward margin)
            ("sulbar",   630, 1660, 102),   # Haerul (Emerald Mandar)
            ("kalsel",   925, 1650, 104),   # Gastin (Crimson-Gold Banjar)
            ("sumut",   1235, 1655, 104),   # Ainal (Crimson-Gold Mandailing)
            ("kepri",   1535, 1665, 104),   # Awrel (Emerald Melayu)
            ("aceh",    1832, 1675, 102),   # Abdullah (Tall Kupiah cleanly below Giany)
        ]
        tier4_males = [
            ("banten",   327, 1995, 107),   # Ricky (Low Udheng — symmetric inward margin opening wide left meadow!)
            ("jatim",    660, 1970, 109),   # Fiki (Jet-Black Beskap)
            ("jakarta", 1500, 1970, 114),   # Bintang (Jet-Black Demang — optically lifted to match Fiki!)
            ("sultra",  1832, 1995, 108),   # Naufal (Low Kampuru — slightly inward opening wide right meadow!)
        ]
        nl_eye_y = 1925
        t1_fade_y, t1_fade_span, t1_aerial = 1340, 220, 0.04
        t2_fade_y, t2_fade_span, t2_aerial = 1620, 180, 0.025
        veil_y, veil_ry, veil_alpha = 1595, 180, 60
        t3_fade_y, t3_fade_span, t3_aerial, t3_shadow, t3_lw = 1925, 165, 0.01, 0.24, 0.10
        nl_is_hero = True

    # Draw Tier 1
    t1_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for key, tx, ty, fh in sorted(tier1_females, key=lambda t: abs(t[1] - cx), reverse=True):
        im, xy = prepare_cutout(cfg_all, key, fh, tx, ty, fade_below_y_canvas=t1_fade_y, fade_span=t1_fade_span, aerial_lift=t1_aerial)
        composite_member(t1_layer, backdrop_ref, im, xy, shadow_alpha=0.18, shadow_blur=sc(9), shadow_offset=(0, sc(4)), lightwrap=0.12)
    canvas.alpha_composite(t1_layer)

    # Draw Tier 2 (fade Giany's lower robe cleanly behind Abdullah so right meadow opens)
    t2_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for key, tx, ty, fh in sorted(tier2_females, key=lambda t: abs(t[1] - cx), reverse=True):
        im, xy = prepare_cutout(cfg_all, key, fh, tx, ty, fade_below_y_canvas=t2_fade_y, fade_span=t2_fade_span, aerial_lift=t2_aerial)
        if key == "papua":
            im = smooth_papua_hair_notch(im)
        composite_member(t2_layer, canvas, im, xy, shadow_alpha=0.20, shadow_blur=sc(10), shadow_offset=(0, sc(5)), lightwrap=0.11)
    canvas.alpha_composite(t2_layer)

    # Subtle luminous mist cushion between Upper (Female) and Lower (Male)
    mid_veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    clean_soft_halo(mid_veil, cx, veil_y, W // 2 + 120, veil_ry, color=(254, 252, 246, veil_alpha))
    canvas.alpha_composite(mid_veil)

    # Draw Tier 3 (fade coat hems cleanly behind Naufal's shoulders so right emerald terrace shines!)
    t3_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for key, tx, ty, fh in sorted(tier3_males, key=lambda t: abs(t[1] - cx), reverse=True):
        im, xy = prepare_cutout(cfg_all, key, fh, tx, ty, fade_below_y_canvas=t3_fade_y, fade_span=t3_fade_span, aerial_lift=t3_aerial)
        composite_member(t3_layer, canvas, im, xy, shadow_alpha=t3_shadow, shadow_blur=sc(12), shadow_offset=(0, sc(5)), lightwrap=t3_lw)
    canvas.alpha_composite(t3_layer)

    # Draw Tier 4 + NL Ery Yudha (raised cleanly above the Nusantara foliage + 10-flora footer!)
    t4_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for key, tx, ty, fh in sorted(tier4_males, key=lambda t: abs(t[1] - cx), reverse=True):
        im, xy = prepare_cutout(cfg_all, key, fh, tx, ty, fade_below_y_canvas=2510, fade_span=230)
        composite_member(t4_layer, canvas, im, xy, shadow_alpha=0.28, shadow_blur=sc(13), shadow_offset=(0, sc(6)), lightwrap=0.09)

    nl_im, nl_xy = prepare_cutout(cfg_all, "nl", 118, cx, nl_eye_y, fade_below_y_canvas=2540, fade_span=220)
    composite_member(t4_layer, canvas, nl_im, nl_xy, shadow_alpha=0.32, shadow_blur=sc(13), shadow_offset=(0, sc(5)), lightwrap=0.08, is_hero=nl_is_hero)

    apply_cohesive_glaze(t4_layer, strength=0.02)
    canvas.alpha_composite(t4_layer)

    # Sleek Low Natural-Aspect Nusantara Tropical Foliage Footer + Vibrant 10-Flora Garden (matching Grid 3x1!)
    foliage_layer = build_natural_foliage_footer(W, H, target_h=sc(220))
    canvas.alpha_composite(foliage_layer)
    canvas.alpha_composite(build_foreground_flora_layer_single(W, H, cfg_all))

    # Royal Contingent Plaque (classic premium Cinzel-700, tightened cleanly above Social Pill!)
    draw_contingent_plaque(
        canvas, cx=cx, y_plaque=sc(1246),
        title_text="INDONESIA CONTINGENT",
        ribbon_text="",
        plaque_w=sc(660), plaque_h=sc(68), title_size=sc(40),
    )
    rd.draw_social_pill(canvas, cx=cx, center_y=sc(1364), pill_w=sc(810), pill_h=sc(58), font_name="Montserrat-700.ttf", max_allowed_ratio=0.90)

    out_dir = OUT_ROOT / "02_Single_Feed"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / out_filename
    canvas.convert("RGB").save(out_path, "PNG")
    print("Saved Single Feed:", out_path)
    return out_path


def render_grand_single_feed(cfg_all: dict) -> Path:
    return _render_single_feed_impl(cfg_all, "Grand_Contingent_21_Single_Feed_2160x2880.png", elevated_mid=False)


def render_grand_single_feed_v2(cfg_all: dict) -> Path:
    """Variant with elevated, high-clarity middle male tier (no milky foreground fog)."""
    return _render_single_feed_impl(cfg_all, "Grand_Contingent_21_Single_Feed_v2_2160x2880.png", elevated_mid=True)


def render_grand_clean_backgrounds(cfg_all: dict) -> list[Path]:
    """Export pure Wonderland backgrounds (zero people, zero text, zero logos) into 04_Assets."""
    out_dir = OUT_ROOT / "04_Assets"
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    nature_bg = "shared/layers/wonderland_indonesia_nature_only.jpg"
    specs = [
        (
            "Grand_Contingent_21_Grid_3x1_Backdrop_Clean_6480x2880.png",
            "Grand_Contingent_21_Grid_3x1_Backdrop_With_Flora_6480x2880.png",
            sc(3240), sc(1440),
            lambda w, h: build_wonderland_backdrop_grid(w, h, cfg_all, bg_rel=nature_bg),
            lambda w, h: build_foreground_flora_layer_grid(w, h, cfg_all),
        ),
        (
            "Grand_Contingent_21_Single_Feed_Backdrop_Clean_2160x2880.png",
            "Grand_Contingent_21_Single_Feed_Backdrop_With_Flora_2160x2880.png",
            sc(1080), sc(1440),
            lambda w, h: build_wonderland_backdrop_single(w, h, cfg_all, anoa_xy=(2064, 1758), bg_rel=nature_bg),
            lambda w, h: build_foreground_flora_layer_single(w, h, cfg_all),
        ),
        (
            "Grand_Contingent_21_Grid_3x1_Backdrop_Blended_Clean_6480x2880.png",
            "Grand_Contingent_21_Grid_3x1_Backdrop_Blended_With_Flora_6480x2880.png",
            sc(3240), sc(1440),
            lambda w, h: build_wonderland_blended_grid(w, h, cfg_all, bg_rel=nature_bg),
            lambda w, h: build_foreground_flora_layer_grid(w, h, cfg_all),
        ),
        (
            "Grand_Contingent_21_Single_Feed_Backdrop_Blended_Clean_2160x2880.png",
            "Grand_Contingent_21_Single_Feed_Backdrop_Blended_With_Flora_2160x2880.png",
            sc(1080), sc(1440),
            lambda w, h: build_wonderland_blended_single(w, h, cfg_all, bg_rel=nature_bg),
            lambda w, h: build_foreground_flora_layer_single(w, h, cfg_all),
        ),
    ]

    for clean_name, flora_name, w, h, build_bg, build_flora in specs:
        bg = build_bg(w, h)
        p_clean = out_dir / clean_name
        bg.convert("RGB").save(p_clean, "PNG")
        print("Saved Clean Backdrop:", p_clean)
        saved.append(p_clean)

        with_flora = bg.copy()
        with_flora.alpha_composite(build_natural_foliage_footer(w, h, target_h=sc(220)))
        with_flora.alpha_composite(build_flora(w, h))
        p_flora = out_dir / flora_name
        with_flora.convert("RGB").save(p_flora, "PNG")
        print("Saved Backdrop With Flora:", p_flora)
        saved.append(p_flora)

    return saved


def main():
    cfg_all = load_all_delegates()
    render_grand_grid_3x1(cfg_all)
    render_grand_single_feed(cfg_all)
    render_grand_single_feed_v2(cfg_all)
    render_grand_clean_backgrounds(cfg_all)
    print("\nDone! All Grand Contingent 21 Guardians v5 (Wonderland Edition) assets saved in:", OUT_ROOT)


if __name__ == "__main__":
    main()
