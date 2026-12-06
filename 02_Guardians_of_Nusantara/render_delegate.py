"""
Scalable Data-Driven Design Engine — GARUDA 50 CIPY SSEAYP 2027
Concept: "THE GUARDIANS OF NUSANTARA" (NO Video Frame — Signature Flora/Fauna Hero Centerpiece!)

Usage:
    python 02_Guardians_of_Nusantara/render_delegate.py --id bengkulu
    python 02_Guardians_of_Nusantara/render_delegate.py --id sulbar

Generates for each delegate (in native 2x Ultra-HD for razor-sharp zoom clarity):
    1. Grid 3x1 Full Panorama (6480 x 2880px) — with delegate photos
    2. Grid 3x1 Clean Template (6480 x 2880px) — without photos (ready for Canva/Photoshop)
    3. Grid 3x1 Tile Guides Preview (6480 x 2880px) — dashed Instagram split lines
    4. 3 Ready-to-Post Instagram Tiles (2160 x 2880px each: tile_1_left, tile_2_center, tile_3_right)
    5. Single Feed (2160 x 2880px) — with delegate photo + clean template without photo
"""

import argparse
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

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
RED_DEEP = (176, 26, 34, 255)    # Rich crimson pill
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


def paste_soft_shadow(canvas: Image.Image, fg: Image.Image, xy: tuple[int, int], alpha_scale: float = 0.22, blur: int = 14, offset=(0, 8)):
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
    """Luminous multi-tone watercolor mist matching Logo.png (white center + warm/cool harmony)."""
    canvas = Image.new("RGBA", (w, h), (253, 253, 254, 255))
    mist = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(mist)

    if tone == "warm_flora":
        # Soft coral-terracotta blush + subtle sage green + cool maritime blue lower horizon (perfect for Rafflesia!)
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

    # Bright luminous center core for clean readability
    d.ellipse([int(w * 0.24), int(h * 0.12), int(w * 0.76), int(h * 0.84)], fill=(255, 255, 255, 175))
    mist = mist.filter(ImageFilter.GaussianBlur(max(55, int(min(w, h) * 0.075))))
    canvas.alpha_composite(mist)
    return canvas


def soft_halo(canvas: Image.Image, cx: int, cy: int, rx: int, ry: int, color=(255, 255, 255, 175)):
    halo = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color)
    halo = halo.filter(ImageFilter.GaussianBlur(max(36, rx // 3)))
    canvas.alpha_composite(halo)


def draw_official_logo_header(canvas: Image.Image, cx: int, top_y: int, scale: float = 1.0):
    l_kem = resize_h(load_img("shared/layers/logo_kemenpora_horizontal.png"), int(74 * scale))
    l_sse = resize_h(load_img("shared/layers/logo_sseayp_indonesia.png"), int(86 * scale))
    l_g50 = resize_h(load_img("shared/layers/logo_garuda50_vertical.png"), int(90 * scale))

    gap = int(28 * scale)
    total_w = l_kem.width + l_sse.width + l_g50.width + gap * 2
    max_h = max(l_kem.height, l_sse.height, l_g50.height)

    x = cx - total_w // 2
    canvas.alpha_composite(l_kem, (x, top_y + (max_h - l_kem.height) // 2))
    x += l_kem.width + gap
    canvas.alpha_composite(l_sse, (x, top_y + (max_h - l_sse.height) // 2))
    x += l_sse.width + gap
    canvas.alpha_composite(l_g50, (x, top_y + (max_h - l_g50.height) // 2))


def draw_title_with_gold_accents(canvas: Image.Image, cx: int, y_title: int, title: str, subtitle: str, title_size: int = 92, sub_size: int = 22):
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


def draw_tracked_text(draw: ImageDraw.ImageDraw, cx: int, y: int, text: str, fnt: ImageFont.FreeTypeFont, fill, tracking: float = 4.0) -> float:
    """Draw optically & ink-centered uppercase/display text with smooth tracking; returns visual ink width."""
    if not text:
        return 0.0
    advs = [draw.textlength(ch, font=fnt) + tracking for ch in text]
    first_x0 = draw.textbbox((0, 0), text[0], font=fnt)[0]
    last_x2 = draw.textbbox((0, 0), text[-1], font=fnt)[2]
    ink_span = (sum(advs[:-1]) + last_x2) - first_x0
    # Anchor left ink edge so visual horizontal midpoint matches cx to the exact pixel
    x = cx - ink_span / 2.0 - first_x0
    # Align vertically using overall bbox top offset so baseline stays exact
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


def draw_royal_identity_grid(canvas: Image.Image, cx: int, name: str, province: str, species: str):
    """Opsi A Royal Nusantara Serif Lockup: Cinzel Bold Name + Slim Crimson-Gold Province Ribbon + Playfair Italic Species."""
    d = ImageDraw.Draw(canvas)

    # 1. Delegate Name in Cinzel Bold (Deep Navy, tracked, open editorial with subtle gold hairline rule)
    f_name = font("Cinzel-700.ttf", sc(70))
    nw = draw_tracked_text(d, cx, sc(880), name.upper(), f_name, NAVY, tracking=4.5 * S)
    rule_half = max(int(nw / 2) + sc(18), sc(230))
    d.line([(cx - rule_half, sc(954)), (cx + rule_half, sc(954))], fill=GOLD, width=sc(3))
    # Center diamond accent sitting cleanly on the gold rule
    d.polygon([(cx, sc(948)), (cx + sc(6), sc(954)), (cx, sc(960)), (cx - sc(6), sc(954))], fill=RED_DEEP, outline=GOLD)

    # 2. Slim Crimson-Gold Ribbon for Province (wide-tracked uppercase Montserrat Bold)
    f_prov = font("Montserrat-700.ttf", sc(27))
    prov_txt = province.upper()
    advs = [d.textlength(ch, font=f_prov) + 7.0 * S for ch in prov_txt]
    ptw = sum(advs) - 7.0 * S
    pw = max(sc(310), int(ptw) + sc(84))
    ph = sc(54)
    rib = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rib)
    rd.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=sc(12), fill=RED_DEEP, outline=GOLD, width=sc(3))
    p_top, pth = _cap_bbox_metrics(rd, prov_txt, f_prov)
    draw_tracked_text(rd, pw // 2, round((ph - pth) / 2.0), prov_txt, f_prov, WHITE, tracking=7.0 * S)
    paste_soft_shadow(canvas, rib, (cx - pw // 2, sc(976)), alpha_scale=0.18, blur=sc(8), offset=(0, sc(4)))

    # 3. Species Subtitle in Playfair Display Bold Italic + gold flanking dashes & crimson diamonds
    d = ImageDraw.Draw(canvas)
    f_species = font("PlayfairDisplay-Italic-700.ttf", sc(40))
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


def draw_royal_identity_single(canvas: Image.Image, cx: int, name: str, province: str):
    """Opsi A Royal Serif Lockup tailored for Single Feed (frosted white gold-trimmed crest card so Cinzel reads crisply over outfits)."""
    f_name = font("Cinzel-700.ttf", sc(52))
    tmp = ImageDraw.Draw(canvas)
    advs = [tmp.textlength(ch, font=f_name) + 3.5 * S for ch in name.upper()]
    ntw = sum(advs) - 3.5 * S
    nw = max(sc(460), int(ntw) + sc(84))
    nh = sc(80)
    plaque = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plaque)
    pd.rounded_rectangle([0, 0, nw - 1, nh - 1], radius=sc(16), fill=(255, 255, 255, 240), outline=GOLD, width=sc(3))
    pd.rounded_rectangle([sc(6), sc(6), nw - 1 - sc(6), nh - 1 - sc(6)], radius=sc(12), outline=(18, 59, 93, 60), width=max(1, S))
    n_top, nth = _cap_bbox_metrics(pd, name.upper(), f_name)
    draw_tracked_text(pd, nw // 2, round((nh - nth) / 2.0), name.upper(), f_name, NAVY, tracking=3.5 * S)
    paste_soft_shadow(canvas, plaque, (cx - nw // 2, sc(1094)), alpha_scale=0.22, blur=sc(12), offset=(0, sc(5)))

    # Slim Crimson-Gold Province Ribbon below
    f_prov = font("Montserrat-700.ttf", sc(24))
    prov_txt = province.upper()
    advs_p = [tmp.textlength(ch, font=f_prov) + 6.0 * S for ch in prov_txt]
    ptw = sum(advs_p) - 6.0 * S
    pw = max(sc(270), int(ptw) + sc(74))
    ph = sc(48)
    rib = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rib)
    rd.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=sc(11), fill=RED_DEEP, outline=GOLD, width=sc(2))
    p_top, pth = _cap_bbox_metrics(rd, prov_txt, f_prov)
    draw_tracked_text(rd, pw // 2, round((ph - pth) / 2.0), prov_txt, f_prov, WHITE, tracking=6.0 * S)
    paste_soft_shadow(canvas, rib, (cx - pw // 2, sc(1192)), alpha_scale=0.22, blur=sc(10), offset=(0, sc(4)))


def draw_pill_text(canvas: Image.Image, cx: int, cy: int, text: str, bg_color, fnt, pad_x: int = 34, pad_y: int = 12, radius: int = 18):
    tmp = ImageDraw.Draw(canvas)
    bb = tmp.textbbox((0, 0), text, font=fnt)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = tw + pad_x * 2, th + pad_y * 2

    layer = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=radius, fill=bg_color)
    ld.text((pad_x - bb[0], pad_y - bb[1]), text, font=fnt, fill=WHITE)

    paste_soft_shadow(canvas, layer, (cx - pw // 2, cy - ph // 2), alpha_scale=0.20, blur=8, offset=(0, 4))
    return pw, ph


def draw_social_pill(canvas: Image.Image, cx: int, center_y: int, pill_w: int = 900, pill_h: int = 64):
    """Crisp vector-rendered social bar (replaces tiny 37px raster social_bar_light.png so zoomed text is razor sharp)."""
    pill = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(pill)
    x1, y1 = cx - pill_w // 2, center_y - pill_h // 2
    x2, y2 = cx + pill_w // 2, center_y + pill_h // 2
    d.rounded_rectangle([x1, y1, x2, y2], radius=pill_h // 2, fill=WHITE, outline=NAVY, width=sc(3))

    ic = int(pill_h * 0.42)
    font_sz = int(pill_h * 0.25)
    f_soc = font("Montserrat-600.ttf", font_sz)
    f_in = font("Montserrat-800.ttf", int(ic * 0.62))
    f_fb = font("Montserrat-800.ttf", int(ic * 0.78))

    items = [
        ("in", "SSEAYP International Indonesia"),
        ("ig", "@sseaypindonesia"),
        ("fb", "SSEAYP International Indonesia"),
    ]
    icon_gap = int(ic * 0.36)
    item_gap = int(pill_w * 0.025)

    # Auto-fit font size so all 3 items stay strictly inside 88% of pill_w with generous padding
    max_allowed = int(pill_w * 0.88)
    while font_sz > 10:
        f_soc = font("Montserrat-600.ttf", font_sz)
        widths = [ic + icon_gap + (d.textbbox((0, 0), txt, font=f_soc)[2] - d.textbbox((0, 0), txt, font=f_soc)[0]) for _, txt in items]
        total_w = sum(widths) + item_gap * (len(items) - 1)
        if total_w <= max_allowed:
            break
        font_sz -= max(1, S)
    x = cx - total_w // 2

    for (kind, txt), iw in zip(items, widths):
        iy1 = center_y - ic // 2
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
            lcx, lcy = x + ic // 2, center_y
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
        d.text((x + ic + icon_gap - tbb[0], center_y - tth // 2 - tbb[1]), txt, font=f_soc, fill=NAVY_DARK)
        x += iw + item_gap

    canvas.alpha_composite(pill)


def draw_signature_emblem_ring(canvas: Image.Image, cx: int, cy: int, radius: int = 280):
    """Draw an understated luxury Garuda 50 golden-hairline medallion ring behind the hero Flora/Fauna."""
    # Soft warm-white luminous aura inside medallion
    soft_halo(canvas, cx, cy, int(radius * 1.18), int(radius * 1.18), color=(255, 252, 246, 210))

    ring = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)

    d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(255, 255, 255, 165))
    d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=GOLD, width=sc(3))
    r_in = radius - sc(14)
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=(18, 59, 93, 65), width=sc(2))

    for ang_deg in (0, 90, 180, 270):
        rad = math.radians(ang_deg)
        tx = cx + math.cos(rad) * radius
        ty = cy + math.sin(rad) * radius
        s = sc(7)
        pts = [(tx, ty - s), (tx + s, ty), (tx, ty + s), (tx - s, ty)]
        d.polygon(pts, fill=GOLD if ang_deg in (90, 270) else RED)

    canvas.alpha_composite(ring)


def draw_editorial_portrait(canvas: Image.Image, cutout: Image.Image, cx: int, bottom_y: int, target_h: int, subtle_rim: bool = True, mirror: bool = False):
    fg = ImageOps.mirror(cutout) if mirror else cutout
    fg = resize_h(fg, target_h)
    if subtle_rim:
        pad = 12
        padded = Image.new("RGBA", (fg.width + pad * 2, fg.height + pad * 2), (0, 0, 0, 0))
        padded.paste(fg, (pad, pad))
        a = padded.split()[3]
        dil = a.point(lambda p: 255 if p > 90 else 0).filter(ImageFilter.GaussianBlur(3.0)).point(lambda p: 255 if p > 35 else 0)
        dil = dil.filter(ImageFilter.GaussianBlur(0.8))
        ImageDraw.Draw(dil).rectangle([0, fg.height + pad, padded.width, padded.height], fill=0)
        rim = Image.new("RGBA", padded.size, (255, 255, 255, 235))
        rim.putalpha(dil)
        combined = Image.new("RGBA", padded.size, (0, 0, 0, 0))
        combined.alpha_composite(rim)
        combined.alpha_composite(padded)
        fg = combined

    x = cx - fg.width // 2
    y = bottom_y - fg.height
    paste_soft_shadow(canvas, fg, (x, y), alpha_scale=0.18, blur=sc(16), offset=(0, sc(8)))


def render_grid_3x1(cfg: dict, out_dir: Path, include_photos: bool = True) -> Path:
    """Render 6480 x 2880 (2x Ultra-HD) Grid 3x1 + three 2160 x 2880 ready-to-upload Instagram tiles."""
    W, H = sc(3240), sc(1440)
    cx_mid = W // 2
    canvas = make_mist_canvas(W, H, tone=cfg["mist_tone"])

    edition = cfg["edition"]
    hero_art = load_img(cfg["hero_asset"])

    # 1. Tile 1 = Real Provincial Landmark/Landscape (Batik outfit), Tile 3 = Real Provincial Culture/Tradition (Baju Adat outfit)
    ls_op = cfg.get("landscape_opacity", 0.35)
    if cfg.get("landscape_left"):
        ls_left = set_opacity(resize_w(load_img(cfg["landscape_left"]), sc(1180)), ls_op)
        canvas.alpha_composite(ls_left, (sc(-30), sc(140)))
    if cfg.get("landscape_right"):
        ls_right = set_opacity(resize_w(load_img(cfg["landscape_right"]), sc(1140)), ls_op)
        canvas.alpha_composite(ls_right, (sc(2130), sc(175)))

    # 1b. Soft-Blended Regional Wastra Watermark + Nusantara Curve + Sweeping Garuda Wave Line in Tile 1 & Tile 3 lower side spaces
    if cfg.get("wastra_watermark"):
        wm_op_g = cfg.get("wastra_watermark_opacity", 0.11)
        wm = set_opacity(resize_w(load_img(cfg["wastra_watermark"]), sc(780)), wm_op_g)
        canvas.alpha_composite(wm, (sc(-60), sc(680)))
        canvas.alpha_composite(ImageOps.mirror(wm), (sc(2520), sc(680)))

    # Unified Series Pattern (standardized from Suri Aisyah master): Kawung Curve in Tile 1 & Tile 3
    kc = set_opacity(resize_w(load_img("shared/layers/nusantara_kawung_curve.png"), sc(420)), 0.13)
    canvas.alpha_composite(ImageOps.mirror(kc), (sc(640), sc(1020)))
    canvas.alpha_composite(kc, (sc(2180), sc(1020)))

    wline = set_opacity(resize_w(load_img("shared/layers/garuda_wave_line.png"), sc(980)), 0.28)
    canvas.alpha_composite(wline, (sc(40), sc(820)))
    canvas.alpha_composite(ImageOps.mirror(wline), (sc(2220), sc(820)))

    # Unified Series Center Pattern: Subtle Kawung flanking center emblem cleanly across all delegates
    kaw = set_opacity(resize_w(load_img("shared/layers/nusantara_kawung.png"), sc(320)), 0.07)
    paste_centered(canvas, kaw, cx_mid - sc(355), sc(505))
    paste_centered(canvas, kaw, cx_mid + sc(355), sc(505))

    # Lighter, tighter face halos centered dynamically on actual Tile 1 & Tile 3 portrait x-axes
    l_cx = sc(cfg.get("left_cx_grid", 540))
    r_cx = sc(cfg.get("right_cx_grid", 2700))
    soft_halo(canvas, l_cx, sc(480), sc(185), sc(200), color=(255, 255, 255, 115))
    soft_halo(canvas, r_cx, sc(520), sc(195), sc(215), color=(255, 255, 255, 115))

    # 2. Optional Cultural Heritage Cutouts
    if cfg.get("culture_left"):
        c_left = fit_box(load_img(cfg["culture_left"]), sc(275), sc(275))
        canvas.alpha_composite(c_left, (sc(782), sc(892)))
    if cfg.get("culture_right"):
        c_right = fit_box(load_img(cfg["culture_right"]), sc(250), sc(370))
        canvas.alpha_composite(c_right, (sc(2200), sc(798)))

    # 3. Symmetrical Mirrored Garuda Feathers — Female uses single feather_1, Male uses wing_cluster!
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

    wing_c = resize_h(load_img("shared/layers/garuda_wing_corner.png"), sc(360))
    canvas.alpha_composite(wing_c, (W - wing_c.width + sc(15), sc(-10)))
    canvas.alpha_composite(ImageOps.mirror(wing_c), (sc(-15), sc(-10)))

    # 4. TILE 2 (CENTER) — Official Logos (Ultra-HD from 1. Assets) + Header + HERO SIGNATURE FLORA/FAUNA!
    draw_official_logo_header(canvas, cx=cx_mid, top_y=sc(36), scale=1.10 * S)
    draw_title_with_gold_accents(
        canvas, cx=cx_mid, y_title=sc(158),
        title="THE GUARDIANS OF NUSANTARA",
        subtitle="The 50th Ship for Southeast Asian and Japanese Youth Program 2027",
        title_size=sc(74), sub_size=sc(19)
    )

    medallion_cy = sc(cfg["hero_y_grid"])
    draw_signature_emblem_ring(canvas, cx=cx_mid, cy=medallion_cy, radius=sc(226))

    hero_gx_off = sc(cfg.get("hero_grid_cx_offset", 10))
    hero_center = fit_box(hero_art, sc(cfg["hero_scale_grid"] + 108), sc(cfg["hero_scale_grid"]))
    paste_soft_shadow(
        canvas, hero_center,
        (cx_mid - hero_center.width // 2 + hero_gx_off, medallion_cy - hero_center.height // 2 - sc(4)),
        alpha_scale=0.18, blur=sc(16), offset=(0, sc(10))
    )

    # 5. Opsi A: Royal Nusantara Serif Typography + Straightened 2x Batik Besurek Wastra Ribbon
    draw_royal_identity_grid(canvas, cx=cx_mid, name=cfg["name"], province=cfg["province"], species=cfg["guardian_subtitle"])

    batik_path = cfg.get("batik_divider", "shared/layers/nusantara_divider.png")
    div = resize_w(load_img(batik_path), sc(640))
    paste_centered(canvas, div, cx_mid, sc(1192))

    # 6. Prepare Bottom Ocean Wave FIRST so Grid portraits clip cleanly along the EXACT top crest curve!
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

    # Balanced Face Scale & Visual Weight for Tile 1 & Tile 3 Portraits (clipped cleanly along wave_top_y)
    if include_photos:
        p_left = load_img(cfg["photo_left"])
        p_right = load_img(cfg["photo_right"])
        lh = sc(cfg.get("left_height_grid", 1175))
        rh = sc(cfg.get("right_height_grid", 1235))
        lb = sc(cfg.get("left_bottom_grid", 1485))
        rb = sc(cfg.get("right_bottom_grid", 1415))
        fg_grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_editorial_portrait(fg_grid, p_left, cx=l_cx, bottom_y=lb, target_h=lh, subtle_rim=False, mirror=False)
        draw_editorial_portrait(fg_grid, p_right, cx=r_cx, bottom_y=rb, target_h=rh, subtle_rim=False, mirror=cfg.get("mirror_right_photo", False))
        cm_g = fg_grid.split()[3]
        cm_gpx = cm_g.load()
        for x_i in range(W):
            cut_y = min(H, g_wave_top_y[x_i] + sc(2))
            for y_i in range(cut_y, H):
                cm_gpx[x_i, y_i] = 0
        fg_grid.putalpha(cm_g)
        canvas.alpha_composite(fg_grid)

    # 7. Clean Harmonized Garuda 50 Bottom Ocean Wave + Vector-Sharp Social Pill
    canvas.alpha_composite(wave_layer_g)
    draw_social_pill(canvas, cx=cx_mid, center_y=sc(1335), pill_w=sc(920), pill_h=sc(66))

    final_rgb = canvas.convert("RGB")
    suffix = "" if include_photos else "_No_Photo"
    out_path = out_dir / f"{cfg['slug']}_Grid_3x1{suffix}_{W}x{H}.png"
    final_rgb.save(out_path, "PNG")

    if include_photos:
        tiles_dir = out_dir / "grid_3x1_tiles"
        tiles_dir.mkdir(parents=True, exist_ok=True)
        tw, th = sc(1080), sc(1440)
        for idx, label in enumerate(["tile_1_left", "tile_2_center", "tile_3_right"]):
            tile = final_rgb.crop((idx * tw, 0, (idx + 1) * tw, th))
            tile.save(tiles_dir / f"{cfg['slug']}_{label}_{tw}x{th}.png", "PNG")

        guide = final_rgb.copy()
        gd = ImageDraw.Draw(guide)
        for gx in (tw, tw * 2):
            for gy in range(0, H, sc(28)):
                gd.line([(gx, gy), (gx, min(H, gy + sc(14)))], fill=(215, 25, 32), width=sc(3))
        guide.save(out_dir / f"{cfg['slug']}_Grid_3x1_Tile_Guides.png", "PNG")

    print("Saved Grid 3x1:", out_path)
    return out_path


def render_single_feed(cfg: dict, out_dir: Path, include_photo: bool = True, photo_override: str | None = None, name_suffix: str = "") -> Path:
    """Render 2160 x 2880 (2x Ultra-HD) Single Feed matching the delegate's Signature Flora/Fauna."""
    W, H = sc(1080), sc(1440)
    cx = W // 2
    canvas = make_mist_canvas(W, H, tone=cfg["mist_tone"])

    edition = cfg["edition"]
    hero_art = load_img(cfg["hero_asset"])

    # 1. Outfit-Matched Real Full-Color Backdrop (Batik -> Landmark, Baju Adat -> Culture!)
    is_batik_variant = (name_suffix == "_Batik")
    bg_key = "landscape_left" if is_batik_variant else "landscape_right"
    bg_path = cfg.get(bg_key) or cfg.get("landscape_left") or cfg.get("landscape_right")
    if bg_path:
        ls = set_opacity(resize_w(load_img(bg_path), sc(1180)), 0.34)
        canvas.alpha_composite(ls, (sc(-50), sc(205)))

    if cfg.get("wastra_watermark"):
        wm_op_sf = cfg.get("wastra_watermark_opacity_single", 0.08)
        wm_sf = set_opacity(resize_w(load_img(cfg["wastra_watermark"]), sc(560)), wm_op_sf)
        canvas.alpha_composite(wm_sf, (sc(-180), sc(740)))
        canvas.alpha_composite(ImageOps.mirror(wm_sf), (sc(700), sc(740)))

    # 2. Unified Centered Signature Flora/Fauna Hero Backdrop across ALL delegates (Male & Female)
    is_flora = (edition == "flora")
    hy_c = cfg.get("hero_single_cy", 685 if is_flora else 635)
    hx_off = cfg.get("hero_single_cx_offset", 26 if is_flora else 0)
    box_w = cfg.get("hero_single_max_w", 1020 if is_flora else 1030)
    box_h = cfg.get("hero_single_max_h", 820 if is_flora else 670)
    h_op = cfg.get("hero_single_opacity", 0.46 if is_flora else 0.41)
    f_center = set_opacity(fit_box(hero_art, sc(box_w), sc(box_h)), h_op)
    canvas.alpha_composite(f_center, (cx - f_center.width // 2 + sc(hx_off), sc(hy_c) - f_center.height // 2))
    if cfg.get("culture_left"):
        c_acc = fit_box(load_img(cfg["culture_left"]), sc(215), sc(215))
        canvas.alpha_composite(c_acc, (sc(18), sc(880)))

    soft_halo(canvas, cx, sc(590), sc(225), sc(245), color=(255, 255, 255, 165))

    # 3. Official Top Corners + Ultra-HD 3-Logo Lockup
    wing_c = resize_h(load_img("shared/layers/garuda_wing_corner.png"), sc(255))
    canvas.alpha_composite(wing_c, (W - wing_c.width + sc(10), sc(-8)))
    canvas.alpha_composite(ImageOps.mirror(wing_c), (sc(-10), sc(-8)))
    draw_official_logo_header(canvas, cx=cx, top_y=sc(36), scale=0.86 * S)

    # 4. Title + Gold Hairlines + Playful Split Badge
    draw_title_with_gold_accents(
        canvas, cx=cx, y_title=sc(140),
        title="THE GUARDIANS OF NUSANTARA",
        subtitle="The 50th Ship for Southeast Asian and Japanese Youth Program 2027",
        title_size=sc(76), sub_size=sc(19)
    )
    f_ed = font("Montserrat-700.ttf", sc(17))
    f_sp = font("LobsterTwo-700Italic.ttf", sc(25))
    role_lbl = "BOTANICAL GUARDIAN" if edition == "flora" else "WILDLIFE GUARDIAN"
    sp_lbl = cfg.get("guardian_subtitle", cfg["guardian_badge"].split("•")[-1].strip())
    d = ImageDraw.Draw(canvas)
    b1 = d.textbbox((0, 0), role_lbl, font=f_ed)
    b2 = d.textbbox((0, 0), sp_lbl, font=f_sp)
    w1, h1 = b1[2] - b1[0], b1[3] - b1[1]
    w2, h2 = b2[2] - b2[0], b2[3] - b2[1]
    gap = sc(30)
    total_w = w1 + gap + w2
    pw, ph = total_w + sc(58), sc(44)
    cy_b = sc(304)
    d.rounded_rectangle([cx - pw // 2, cy_b - ph // 2, cx + pw // 2, cy_b + ph // 2], radius=ph // 2, fill=(255, 255, 255, 236), outline=GOLD, width=sc(2))
    x0 = cx - total_w // 2
    d.text((x0 - b1[0], cy_b - h1 // 2 - b1[1]), role_lbl, font=f_ed, fill=NAVY)
    dx = x0 + w1 + gap // 2
    d.polygon([(dx, cy_b - sc(5)), (dx + sc(5), cy_b), (dx, cy_b + sc(5)), (dx - sc(5), cy_b)], fill=RED_DEEP)
    d.text((x0 + w1 + gap - b2[0], cy_b - h2 // 2 - b2[1] - sc(1)), sp_lbl, font=f_sp, fill=RED_DEEP)

    # 5 & 6. Prepare Bottom Official Tall Ocean Wave FIRST so foreground dress masks cleanly along its EXACT wave curve!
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

    # Center Foreground Delegate Cutout (face-centered + scale-matched + tucked cleanly behind wave curve!)
    if include_photo:
        p_rel = photo_override if photo_override else cfg["photo_single"]
        sh = sc(cfg.get("single_alt_height", 1005) if photo_override else cfg.get("single_height", 1095))
        sb = sc(cfg.get("single_alt_bottom", 1415) if photo_override else cfg.get("single_bottom", 1425))
        cx_off = sc(cfg.get("single_alt_cx_offset", 0) if photo_override else cfg.get("single_cx_offset", 0))
        fg_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_editorial_portrait(fg_layer, load_img(p_rel), cx=cx + cx_off, bottom_y=sb, target_h=sh, subtle_rim=False)
        clip_m = fg_layer.split()[3]
        cm_px = clip_m.load()
        for x_i in range(W):
            cut_y = min(H, wave_top_y[x_i] + sc(1))
            for y_i in range(cut_y, H):
                cm_px[x_i, y_i] = 0
        fg_layer.putalpha(clip_m)
        canvas.alpha_composite(fg_layer)

    canvas.alpha_composite(wave_layer)
    draw_royal_identity_single(canvas, cx=cx, name=cfg["name"], province=cfg["province"])
    draw_social_pill(canvas, cx=cx, center_y=sc(1364), pill_w=sc(870), pill_h=sc(60))

    suffix = name_suffix if name_suffix else ("" if include_photo else "_No_Photo")
    out_path = out_dir / f"{cfg['slug']}_Single_Feed{suffix}_{W}x{H}.png"
    canvas.convert("RGB").save(out_path, "PNG")
    print("Saved Single Feed:", out_path)
    return out_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", required=True, help="Delegate key in config/delegates.json (e.g. bengkulu)")
    args = parser.parse_args()

    all_cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    if args.id not in all_cfg:
        raise SystemExit(f"Unknown delegate id '{args.id}'. Available: {list(all_cfg.keys())}")

    cfg = all_cfg[args.id]
    out_dir = BASE_DIR / "outputs" / cfg["slug"]
    out_dir.mkdir(parents=True, exist_ok=True)

    render_grid_3x1(cfg, out_dir, include_photos=True)
    render_grid_3x1(cfg, out_dir, include_photos=False)
    render_single_feed(cfg, out_dir, include_photo=True)
    if cfg.get("photo_single_alt"):
        render_single_feed(cfg, out_dir, include_photo=True, photo_override=cfg["photo_single_alt"], name_suffix="_Batik")
    render_single_feed(cfg, out_dir, include_photo=False)
    print(f"Done rendering all formats for {cfg['name']} ({cfg['province']}) in {out_dir}")


if __name__ == "__main__":
    main()
