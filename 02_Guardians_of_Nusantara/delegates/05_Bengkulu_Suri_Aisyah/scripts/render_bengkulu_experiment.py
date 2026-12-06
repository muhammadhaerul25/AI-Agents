"""
Premium Editorial Experiment — 05 Bengkulu (Suri Aisyah)
100% isolated duplicate: leaves original master files & outputs/05_Bengkulu_Suri_Aisyah/ untouched.

Strictly aligned with Brand Guideline Garuda 50 CIPY SSEAYP 2027:
  - Indonesia Red (#D71920 / deep crimson), Deep Navy (#123B5D), Anniversary Gold (#D9A441 accent only), White (#FFFFFF)
  - Montserrat geometric sans + unified Royal Editorial Serif (Cinzel + Playfair Display Bold Italic)

Premium Upgrades Applied:
  1. Remove top-left & top-right corner wing accents (garuda_wing_corner.png); keep bottom batik/wastra & wave ornaments.
  2. Full-bleed rectangular grid-aligned backgrounds with Unified Editorial Color Grading & subtle vignette.
  3. Smooth lower luminous mist gradient rising above the ocean wave (keeps bottom batik/wastra crisp & hides crowd remnants)
     + gentle upper atmospheric mist for serene top breathing space.
  4. Minimalist diplomatic micro-labels on Tile 1 & Tile 3 (FORT MARLBOROUGH · BENGKULU / TABOT FESTIVAL · BENGKULU) + balanced Batik framing.
  5. Clean in-memory removal of the tiny white studio gap between elbow & waist in suri_aisyah_batik.png.
  6. Tile 2 & Single Feed diplomatic luxury polish:
     - Vertical partner hairlines between KEMENPORA | SSEAYP | GARUDA 50 (per Brand Guideline p.3)
     - Embossed vertical-gradient crimson province ribbon with subtle top specular hairline
     - Sleeker social media pill with refined Gold-trimmed border & vertical account dividers
     - Subtle vertical Gold-ivory triptych hairline separating Tile 1 | Tile 2 | Tile 3
     - Unified Playfair Display Bold Italic on Single Feed badge + radial luminous veil behind Rafflesia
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
        # Cool bright studio background (clearly brighter & cooler than warm golden-olive batik)
        return b >= 200 and g >= 195 and r >= 182 and (b - r) >= -4

    visited = set()
    q = deque([seed])
    visited.add(seed)
    removed = []

    while q:
        cx, cy = q.popleft()
        removed.append((cx, cy))
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if x0 <= nx <= x1 and y0 <= ny <= y1 and (nx, ny) not in visited:
                if is_studio_white(nx, ny):
                    visited.add((nx, ny))
                    q.append((nx, ny))

    # Build smooth anti-aliased removal mask
    hole_mask = Image.new("L", (w, h), 0)
    hm_px = hole_mask.load()
    for rx, ry in removed:
        hm_px[rx, ry] = 255
    # Slight 1px expand + feather strictly on the hole so zero white fringe remains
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
    blur_radius: float = 2.0,
    desat_color: float = 0.84,
    contrast: float = 1.04,
    brightness: float = 1.06,
    warm_tint_strength: float = 0.11,
) -> Image.Image:
    """
    Create a unified luxury-editorial full-bleed photographic backdrop:
    - Exact 3:4 aspect cover crop (zero stretching)
    - Harmonized saturation & gentle warm-ivory atmospheric tone matching Garuda 50 mist
    - Subtle radial portrait-focus brightness + soft corner vignette
    - Photographic depth-of-field bokeh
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

    # Gentle warm-pearl atmospheric unification tint so Tile 1 & Tile 3 live in the same lighting world
    ivory_veil = Image.new("RGB", (target_w, target_h), (247, 245, 240))
    im = Image.blend(im, ivory_veil, warm_tint_strength)

    if blur_radius > 0:
        im = im.filter(ImageFilter.GaussianBlur(radius=blur_radius))

    rgba = im.convert("RGBA")

    # Subtle outer vignette (calm navy-slate edge depth) for photographic framing
    vig = Image.new("RGBA", (target_w, target_h), (18, 45, 72, 26))
    vmask = Image.new("L", (target_w, target_h), 255)
    vd = ImageDraw.Draw(vmask)
    vd.ellipse(
        [int(target_w * 0.06), int(target_h * 0.08), int(target_w * 0.94), int(target_h * 0.90)],
        fill=0,
    )
    vmask = vmask.filter(ImageFilter.GaussianBlur(max(80, target_w // 7)))
    vig.putalpha(vmask.point(lambda p: int(p * 0.14)))
    rgba.alpha_composite(vig)

    return rgba


def apply_atmospheric_fades(
    bg_rgba: Image.Image,
    top_fade_h: int = 0,
    top_min_ratio: float = 0.65,
    bottom_fade_h: int = 0,
    bottom_min_ratio: float = 0.08,
    fade_right_w: int = 0,
    fade_left_w: int = 0,
) -> Image.Image:
    """
    Smooth ease-in-out atmospheric alpha fades:
    - Top fade calms busy rooftops / guarantees crisp legibility for subtle micro-labels or Single Feed headers.
    - Bottom fade creates a luminous mist cushion right above the ocean wave so Batik/Wastra patterns & Nippon Maru shine cleanly.
    - Inner horizontal fade (fade_right_w for Tile 1, fade_left_w for Tile 3) melts the rectangular photo
      like silk into Tile 2's luminous mist — eliminating any harsh vertical cut while keeping outer corners full-bleed rectangular!
    """
    w, h = bg_rgba.size
    out = bg_rgba.copy()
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

    # 2. Horizontal inner-edge silky dissolve multiplier (quintic smootherstep so zero visible edge starts or ends)
    if fade_right_w > 0 or fade_left_w > 0:
        col_mult = [1.0] * w
        if fade_right_w > 0:
            lim = min(fade_right_w, w)
            start_x = w - lim
            for i in range(lim):
                t = i / max(1, lim - 1)  # 0 at inner fade start -> 1 at right tile seam
                # Quintic smootherstep (zero 1st & 2nd derivative at both ends = completely invisible transition)
                s = t * t * t * (t * (t * 6.0 - 15.0) + 10.0)
                col_mult[start_x + i] *= (1.0 - s)
        if fade_left_w > 0:
            lim = min(fade_left_w, w)
            for i in range(lim):
                t = i / max(1, lim - 1)  # 0 at left tile seam -> 1 at fade end
                s = t * t * t * (t * (t * 6.0 - 15.0) + 10.0)
                col_mult[i] *= s

        h_ramp = Image.new("L", (w, 1), 255)
        hpx = h_ramp.load()
        for x in range(w):
            hpx[x, 0] = max(0, min(255, int(round(255 * col_mult[x]))))
        h_full = h_ramp.resize((w, h), Image.Resampling.NEAREST)
        new_alpha = ImageChops.multiply(new_alpha, h_full)

    out.putalpha(new_alpha)
    return out


def draw_official_logo_header_diplomatic(canvas: Image.Image, cx: int, top_y: int, scale: float = 1.0):
    """Official 3-logo lockup with subtle diplomatic vertical hairlines (per Garuda 50 Brand Guideline p.3)."""
    l_kem = rd.resize_h(rd.load_img("shared/layers/logo_kemenpora_horizontal.png"), int(72 * scale))
    l_sse = rd.resize_h(rd.load_img("shared/layers/logo_sseayp_indonesia.png"), int(84 * scale))
    l_g50 = rd.resize_h(rd.load_img("shared/layers/logo_garuda50_vertical.png"), int(88 * scale))

    gap = int(40 * scale)
    total_w = l_kem.width + l_sse.width + l_g50.width + gap * 2
    max_h = max(l_kem.height, l_sse.height, l_g50.height)

    x = cx - total_w // 2
    canvas.alpha_composite(l_kem, (x, top_y + (max_h - l_kem.height) // 2))
    # Slight optical nudge left (-3px) to balance SSEAYP's left watercolor splash
    div1_x = x + l_kem.width + gap // 2 - int(3 * scale)
    x += l_kem.width + gap
    canvas.alpha_composite(l_sse, (x, top_y + (max_h - l_sse.height) // 2))
    div2_x = x + l_sse.width + gap // 2
    x += l_sse.width + gap
    canvas.alpha_composite(l_g50, (x, top_y + (max_h - l_g50.height) // 2))

    # Crisp thin diplomatic vertical dividers (24% Deep Navy)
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
    # Smooth vertical crimson gradient (#C41D25 -> #9B141C)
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
    # Subtle top specular inner highlight
    inset = border_w + max(1, S)
    rd_d.rounded_rectangle(
        [inset, inset, pw - 1 - inset, ph - 1 - inset],
        radius=max(2, radius - inset),
        outline=(255, 238, 205, 58),
        width=max(1, S // 2),
    )
    # Crisp Anniversary Gold border
    rd_d.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=radius, outline=GOLD, width=border_w)
    return rib


def draw_signature_emblem_ring_luxury(canvas: Image.Image, cx: int, cy: int, radius: int = 226):
    """Enhanced Garuda 50 golden-hairline medallion ring with whisper-soft concentric outer halo."""
    rd.soft_halo(canvas, cx, cy, int(radius * 1.24), int(radius * 1.24), color=(255, 253, 248, 215))

    ring = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)

    # Outer delicate hairline aura ring
    r_out = radius + sc(16)
    d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], outline=(217, 164, 65, 82), width=max(1, sc(1)))

    # Main frosted ivory medallion + gold ring + inner navy hairline
    d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(255, 255, 255, 175))
    d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=GOLD, width=sc(3))
    r_in = radius - sc(14)
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=(18, 59, 93, 62), width=sc(2))

    # Cardinal diamonds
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

    # Embossed Crimson-Gold Ribbon for Province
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

    # Species Subtitle in Playfair Display Bold Italic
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
    """Upgraded Single Feed Crest Card + Embossed Enamel Crimson Province Ribbon."""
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
    """Sleek luxury social bar: thinner Gold-trimmed crisp border, soft elevation shadow, subtle account dividers."""
    pill_box = Image.new("RGBA", (pill_w + sc(40), pill_h + sc(40)), (0, 0, 0, 0))
    px0, py0 = sc(20), sc(20)
    d = ImageDraw.Draw(pill_box)
    x1, y1 = px0, py0
    x2, y2 = px0 + pill_w, py0 + pill_h

    # Clean white pill with sleek Anniversary Gold border (replaces heavy 6px navy border)
    d.rounded_rectangle([x1, y1, x2, y2], radius=pill_h // 2, fill=(255, 255, 255, 250), outline=GOLD, width=max(2, sc(1.5)))
    # Ultra-fine subtle inner navy hairline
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

        # Subtle vertical divider between social items
        if idx < len(items) - 1:
            sep_x = x + iw + item_gap // 2
            d.line([(sep_x, local_cy - int(ic * 0.42)), (sep_x, local_cy + int(ic * 0.42))], fill=(18, 59, 93, 62), width=max(1, S // 2))
        x += iw + item_gap

    rd.paste_soft_shadow(canvas, pill_box, (cx - pill_box.width // 2, center_y - pill_box.height // 2), alpha_scale=0.30, blur=sc(10), offset=(0, sc(4)))


def draw_editorial_location_tag(canvas: Image.Image, cx: int, cy: int, text: str):
    """Minimalist luxury diplomatic location micro-label in Montserrat-600 + subtle frosted ivory-gold capsule."""
    f_lbl = rd.font("Montserrat-600.ttf", sc(14))
    tmp = ImageDraw.Draw(canvas)
    tr = 3.4 * S
    tw = sum(tmp.textlength(ch, font=f_lbl) + tr for ch in text) - tr

    pw = int(tw) + sc(60)
    ph = sc(34)
    tag = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    td = ImageDraw.Draw(tag)
    td.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=ph // 2, fill=(255, 255, 255, 200), outline=(217, 164, 65, 195), width=max(1, sc(1)))

    _, cap_h = rd._cap_bbox_metrics(td, "H", f_lbl)
    ty = round((ph - cap_h) / 2.0)
    rd.draw_tracked_text(td, pw // 2, ty, text, f_lbl, NAVY, tracking=tr)

    rd.paste_soft_shadow(canvas, tag, (cx - pw // 2, cy - ph // 2), alpha_scale=0.10, blur=sc(6), offset=(0, sc(2)))
    ld = ImageDraw.Draw(canvas)
    hl_len = sc(56)
    hl_gap = sc(14)
    ld.line([(cx - pw // 2 - hl_gap - hl_len, cy), (cx - pw // 2 - hl_gap, cy)], fill=(217, 164, 65, 155), width=max(1, sc(1)))
    ld.line([(cx + pw // 2 + hl_gap, cy), (cx + pw // 2 + hl_gap + hl_len, cy)], fill=(217, 164, 65, 155), width=max(1, sc(1)))


def render_experiment_grid(
    cfg: dict,
    out_dir: Path,
    bg_opacity: float = 0.52,
    bg_blur: float = 2.0,
    show_location_tags: bool = True,
    suffix_tag: str = "",
    export_tiles: bool = True,
    include_photos: bool = True,
) -> Path:
    """Render 6480 x 2880 (2x Ultra-HD) Upgraded Luxury Editorial Grid 3x1."""
    W, H = sc(3240), sc(1440)
    TW = sc(1080)
    cx_mid = W // 2
    canvas = rd.make_mist_canvas(W, H, tone=cfg["mist_tone"])

    hero_art = rd.load_img(cfg["hero_asset"])

    # 1. UNIFIED EDITORIAL FULL-BLEED RECTANGULAR BACKGROUNDS (Tile 1 & Tile 3)
    # Full rectangular outer corners + silky quintic inner-edge dissolve into Tile 2 mist (zero harsh vertical wall!)
    bg_left = prepare_editorial_tile_bg(
        REF_DIR / "fort_marlborough_aerial.jpg",
        crop_box_norm=(0.24, 0.05, 0.90, 0.97),
        target_w=TW,
        target_h=H,
        blur_radius=bg_blur * S,
        desat_color=0.84,
        contrast=1.05,
        brightness=1.06,
        warm_tint_strength=0.12,
    )
    bg_left = rd.set_opacity(bg_left, bg_opacity)
    bg_left = apply_atmospheric_fades(
        bg_left,
        top_fade_h=sc(230),
        top_min_ratio=0.52,
        bottom_fade_h=sc(460),
        bottom_min_ratio=0.06,
        fade_right_w=sc(340),
    )
    canvas.alpha_composite(bg_left, (0, 0))

    bg_right = prepare_editorial_tile_bg(
        REF_DIR / "tabot_tebuang.jpg",
        crop_box_norm=(0.06, 0.00, 0.94, 0.765),
        target_w=TW,
        target_h=H,
        blur_radius=bg_blur * S,
        desat_color=0.80,
        contrast=1.04,
        brightness=1.06,
        warm_tint_strength=0.11,
    )
    bg_right = rd.set_opacity(bg_right, bg_opacity)
    bg_right = apply_atmospheric_fades(
        bg_right,
        top_fade_h=sc(210),
        top_min_ratio=0.58,
        bottom_fade_h=sc(480),
        bottom_min_ratio=0.05,
        fade_left_w=sc(340),
    )
    canvas.alpha_composite(bg_right, (TW * 2, 0))

    # 1b. Crisp Bottom Batik/Wastra & Nusantara Ornaments sitting cleanly over the luminous lower mist cushion!
    if cfg.get("wastra_watermark"):
        wm_op_g = cfg.get("wastra_watermark_opacity", 0.11) + 0.055  # 0.165: crisp heritage filigree over lower mist
        wm = rd.set_opacity(rd.resize_w(rd.load_img(cfg["wastra_watermark"]), sc(780)), wm_op_g)
        canvas.alpha_composite(wm, (sc(-60), sc(680)))
        canvas.alpha_composite(ImageOps.mirror(wm), (sc(2520), sc(680)))

    kc = rd.set_opacity(rd.resize_w(rd.load_img("shared/layers/nusantara_kawung_curve.png"), sc(420)), 0.14)
    canvas.alpha_composite(ImageOps.mirror(kc), (sc(640), sc(1020)))
    canvas.alpha_composite(kc, (sc(2180), sc(1020)))

    wline = rd.set_opacity(rd.resize_w(rd.load_img("shared/layers/garuda_wave_line.png"), sc(980)), 0.28)
    canvas.alpha_composite(wline, (sc(40), sc(820)))
    canvas.alpha_composite(ImageOps.mirror(wline), (sc(2220), sc(820)))

    # Center Tile (Tile 2): Subtle Kawung flanking center emblem (no harsh vertical seam line!)
    kaw = rd.set_opacity(rd.resize_w(rd.load_img("shared/layers/nusantara_kawung.png"), sc(320)), 0.07)
    rd.paste_centered(canvas, kaw, cx_mid - sc(355), sc(505))
    rd.paste_centered(canvas, kaw, cx_mid + sc(355), sc(505))

    # Subtle minimalist editorial location tags at top of Tile 1 & Tile 3 (clean landmark/culture name only, no redundant province)
    if show_location_tags:
        draw_editorial_location_tag(canvas, cx=TW // 2, cy=sc(62), text="FORT MARLBOROUGH")
        draw_editorial_location_tag(canvas, cx=TW * 2 + TW // 2, cy=sc(62), text="TABOT FESTIVAL")

    # 3. Symmetrical Mirrored Garuda Feathers flanking center headline (KEPT; top corner wings REMOVED)
    raw_wing = rd.load_img("shared/layers/garuda_feather_1.png")
    feather_r = rd.set_opacity(rd.resize_h(raw_wing, sc(142)), 0.86)
    wing_offset_x = sc(432)
    feather_y = sc(146)
    feather_l = ImageOps.mirror(feather_r)
    canvas.alpha_composite(feather_l, (cx_mid - wing_offset_x - feather_l.width // 2, feather_y))
    canvas.alpha_composite(feather_r, (cx_mid + wing_offset_x - feather_r.width // 2, feather_y))

    # 4. TILE 2 (CENTER) — Diplomatic 3-Logo Lockup + Header + Luxury Rafflesia Medallion
    draw_official_logo_header_diplomatic(canvas, cx=cx_mid, top_y=sc(36), scale=1.10 * S)
    rd.draw_title_with_gold_accents(
        canvas, cx=cx_mid, y_title=sc(158),
        title="THE GUARDIANS OF NUSANTARA",
        subtitle="The 50th Ship for Southeast Asian and Japanese Youth Program 2027",
        title_size=sc(74), sub_size=sc(19)
    )

    medallion_cy = sc(cfg["hero_y_grid"])
    draw_signature_emblem_ring_luxury(canvas, cx=cx_mid, cy=medallion_cy, radius=sc(226))

    hero_gx_off = sc(cfg.get("hero_grid_cx_offset", 10))
    hero_center = rd.fit_box(hero_art, sc(cfg["hero_scale_grid"] + 108), sc(cfg["hero_scale_grid"]))
    rd.paste_soft_shadow(
        canvas, hero_center,
        (cx_mid - hero_center.width // 2 + hero_gx_off, medallion_cy - hero_center.height // 2 - sc(4)),
        alpha_scale=0.18, blur=sc(16), offset=(0, sc(10))
    )

    # 5. Upgraded Royal Nusantara Serif Typography + Batik Besurek Divider
    draw_royal_identity_grid_luxury(canvas, cx=cx_mid, name=cfg["name"], province=cfg["province"], species=cfg["guardian_subtitle"])

    batik_path = cfg.get("batik_divider", "shared/layers/nusantara_divider.png")
    div = rd.resize_w(rd.load_img(batik_path), sc(640))
    rd.paste_centered(canvas, div, cx_mid, sc(1192))

    # 6. Bottom Ocean Wave + Wave-Clipped Portraits (with cleaned Batik cutout & balanced stature)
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
        # Slightly lift Batik portrait (+3.5% stature) so headroom balances beautifully with Tile 3's crown
        lh = sc(cfg.get("left_height_grid", 1175) + 42)
        rh = sc(cfg.get("right_height_grid", 1235))
        lb = sc(cfg.get("left_bottom_grid", 1485) + 10)
        rb = sc(cfg.get("right_bottom_grid", 1415))
        l_cx = sc(cfg.get("left_cx_grid", 532))
        r_cx = sc(cfg.get("right_cx_grid", 2648))

        # Very delicate soft ambient glow right behind portraits so silhouettes separate luxuriously
        rd.soft_halo(canvas, l_cx, sc(520), sc(240), sc(290), color=(255, 254, 250, 52))
        rd.soft_halo(canvas, r_cx, sc(520), sc(250), sc(310), color=(255, 254, 250, 48))

        fg_grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for cutout, pcx, pb, ph, mir in [
            (p_left, l_cx, lb, lh, False),
            (p_right, r_cx, rb, rh, cfg.get("mirror_right_photo", False)),
        ]:
            fg_p = ImageOps.mirror(cutout) if mir else cutout
            fg_p = rd.resize_h(fg_p, ph)
            px = pcx - fg_p.width // 2
            py = pb - fg_p.height
            rd.paste_soft_shadow(fg_grid, fg_p, (px, py), alpha_scale=0.25, blur=sc(20), offset=(0, sc(10)))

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

    print("Saved Upgraded Experimental Grid 3x1:", out_path)
    return out_path


def render_experiment_single(
    cfg: dict,
    out_dir: Path,
    bg_opacity: float = 0.37,
    bg_blur: float = 2.6,
    include_photo: bool = True,
    photo_override: str | None = None,
    name_suffix: str = "",
) -> Path:
    """Render 2160 x 2880 (2x Ultra-HD) Upgraded Luxury Editorial Single Feed."""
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
            blur_radius=bg_blur * S,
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
            blur_radius=bg_blur * S,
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

    # Bottom Batik Besurek watermark over luminous mist
    if cfg.get("wastra_watermark"):
        wm_op_sf = cfg.get("wastra_watermark_opacity_single", 0.08) + 0.045  # 0.125: clear refined motif
        wm_sf = rd.set_opacity(rd.resize_w(rd.load_img(cfg["wastra_watermark"]), sc(560)), wm_op_sf)
        canvas.alpha_composite(wm_sf, (sc(-180), sc(740)))
        canvas.alpha_composite(ImageOps.mirror(wm_sf), (sc(700), sc(740)))

    # Radial soft luminous veil behind the Rafflesia so botanical details stay razor-crisp against full-bleed photo!
    is_flora = (edition == "flora")
    hy_c = cfg.get("hero_single_cy", 685)
    hx_off = cfg.get("hero_single_cx_offset", 26)
    rd.soft_halo(canvas, cx, sc(hy_c), sc(410), sc(360), color=(255, 254, 251, 138))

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

    # Unified Royal Editorial Badge: Montserrat Bold + Playfair Display Bold Italic (replaces Lobster Two!)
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

    # Wave & wave-clipped portrait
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
        rd.paste_soft_shadow(fg_layer, fg_p, (cx + cx_off - fg_p.width // 2, sb - fg_p.height), alpha_scale=0.25, blur=sc(20), offset=(0, sc(10)))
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
    print("Saved Upgraded Experimental Single Feed:", out_path)
    return out_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["final"], default="final")
    args = parser.parse_args()

    all_cfg = json.loads(rd.CONFIG_PATH.read_text(encoding="utf-8"))
    cfg = all_cfg["bengkulu"]
    out_dir = BASE_DIR / "outputs" / "05_Bengkulu_Suri_Aisyah_Experiment"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Primary Luxury Editorial Set (with minimalist location micro-tags)
    render_experiment_grid(cfg, out_dir, bg_opacity=0.52, bg_blur=2.0, show_location_tags=True, suffix_tag="", export_tiles=True, include_photos=True)
    render_experiment_grid(cfg, out_dir, bg_opacity=0.52, bg_blur=2.0, show_location_tags=True, suffix_tag="", export_tiles=False, include_photos=False)
    render_experiment_single(cfg, out_dir, bg_opacity=0.37, bg_blur=2.6, include_photo=True)
    render_experiment_single(cfg, out_dir, bg_opacity=0.37, bg_blur=2.6, include_photo=True, photo_override=cfg["photo_single_alt"], name_suffix="_Batik")
    render_experiment_single(cfg, out_dir, bg_opacity=0.37, bg_blur=2.6, include_photo=False)

    # Comparison subfolder: Clean version WITHOUT location micro-tags + Op42 / Op65 comparisons
    cmp_dir = out_dir / "opacity_comparisons"
    cmp_dir.mkdir(parents=True, exist_ok=True)
    render_experiment_grid(cfg, cmp_dir, bg_opacity=0.52, bg_blur=2.0, show_location_tags=False, suffix_tag="_No_Location_Tags", export_tiles=False)
    render_experiment_grid(cfg, cmp_dir, bg_opacity=0.42, bg_blur=2.0, show_location_tags=True, suffix_tag="_Op42_Soft", export_tiles=False)
    render_experiment_grid(cfg, cmp_dir, bg_opacity=0.65, bg_blur=1.6, show_location_tags=True, suffix_tag="_Op65_Bold", export_tiles=False)


if __name__ == "__main__":
    main()
