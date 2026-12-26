"""
Mini Art Print Series — "Top 10 Wonders of Indonesia" (The Guardians of Nusantara)
Theme: Cohesive Garuda 50 Countdown Visual DNA — Adaptive Light/Dark Sky Treatment
Size: A6 Landscape 148 x 105 mm (+ 3 mm bleed = 154 x 111 mm) @ 600 DPI (3638 x 2622 px)

Confirmed Specs:
  - Style: Option A (Real HD Photography, zero chibi)
  - Front: Full-bleed landscape (NO bottom navy footer), symmetric 4-sided mitered gold frame,
           refined gallery-scale minimal Countdown header (BebasNeue + text-only location flanked
           by delicate gold hairlines + coords; NO ribbon box, NO '50th SSEAYP 2027', NO logos).
           Adaptive sky treatment:
             * "light" cards -> luminous sky mist + Deep Navy title + Crimson location + Slate coords
             * "dark"  cards -> subtle dark atmospheric top vignette + Ivory title + Gold-Light location + Porcelain coords
  - Back: 'THE GUARDIANS OF NUSANTARA' header, minimal text-only location matching Option 2 Front,
          re-balanced vertical museum card layout, NO edition number, NO stamp/address lines,
          solid Midnight Navy wave footer 'INDONESIA · 50th SSEAYP 2027'.
  - Outputs: 10x FRONT PNG + 10x BACK PNG (600 DPI) + 1x Duplex PDF (20 pages) + Overview Contact Sheets.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
WS = ROOT.parent
FONTS = WS / "02_Guardians_of_Nusantara" / "shared" / "fonts"
TOP10_DIR = WS / "02_Guardians_of_Nusantara" / "assets" / "countdown_top_indonesia"
LOCAL_ART_DIR = ROOT / "01_Source_Art"
DATA_PATH = ROOT / "data" / "destinations.json"
OUT_DIR = ROOT / "02_Print_Ready"
PREV_DIR = ROOT / "03_Previews"

DPI = 600
MM = DPI / 25.4
BLEED = 3.0
TRIM_W, TRIM_H = 148.0, 105.0

# Exact Brand Guideline Garuda 50 / Countdown Palette
NAVY = (18, 59, 93)            # #123B5D
NAVY_DARK = (10, 32, 54)       # #0A2036 Midnight Maritime Navy
NAVY_MID = (20, 66, 104)       # #144268 Ocean Swell Navy
CRIMSON = (196, 29, 37)        # #C41D25 Enamel Top
RED_DEEP = (155, 20, 28)       # #9B141C Enamel Bottom / Accent
GOLD = (217, 164, 65)          # #D9A441 Anniversary Gold
GOLD_LIGHT = (238, 208, 146)   # #EED092 Soft Highlight
WHITE = (255, 255, 255)
IVORY_TEXT = (250, 248, 243)
INK = (40, 50, 62)
SLATE = (84, 96, 110)


def px(mm: float) -> int:
    return round(mm * MM)


def font(name: str, size_mm: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), max(8, px(size_mm)))


def tracked_width(d: ImageDraw.ImageDraw, text: str, f, tr: float) -> float:
    return sum(d.textlength(ch, font=f) for ch in text) + tr * max(0, len(text) - 1)


def draw_tracked(d: ImageDraw.ImageDraw, x: float, y_top: float, text: str, f, fill, tr: float = 0.0, anchor: str = "l") -> float:
    w = tracked_width(d, text, f, tr)
    if anchor == "m":
        x -= w / 2
    elif anchor == "r":
        x -= w
    off = d.textbbox((0, 0), text, font=f)[1]
    y = y_top - off
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + tr
    return w


def draw_rich_centered(d: ImageDraw.ImageDraw, cx: float, y_top: float, segments: list[tuple], fill) -> float:
    widths = [tracked_width(d, txt, f, tr) + gap for txt, f, tr, _yo, gap in segments]
    total_w = sum(widths)
    x = cx - total_w / 2
    for (txt, f, tr, yo, gap), _seg_w in zip(segments, widths):
        off = d.textbbox((0, 0), txt, font=f)[1]
        for ch in txt:
            d.text((x, y_top + yo - off), ch, font=f, fill=fill)
            x += d.textlength(ch, font=f) + tr
        x += gap
    return total_w


def wrap_text(d: ImageDraw.ImageDraw, text: str, f, max_w: float) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        cand = (cur + " " + word).strip()
        if d.textlength(cand, font=f) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def vertical_gradient(w: int, h: int, stops: list[tuple[float, tuple]]) -> Image.Image:
    col = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                k = (t - t0) / max(1e-6, t1 - t0)
                col.putpixel((0, y), tuple(round(c0[j] + (c1[j] - c0[j]) * k) for j in range(3)))
                break
    return col.resize((w, h))


def cover_crop(im: Image.Image, tw: int, th: int, ax: float = 0.5, ay: float = 0.5) -> Image.Image:
    k = max(tw / im.width, th / im.height)
    r = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)), Image.LANCZOS)
    ox = int((r.width - tw) * ax)
    oy = int((r.height - th) * ay)
    return r.crop((ox, oy, ox + tw, oy + th))


def four_point_star(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill):
    ir = r * 0.28
    pts = [
        (cx, cy - r), (cx + ir, cy - ir),
        (cx + r, cy), (cx + ir, cy + ir),
        (cx, cy + r), (cx - ir, cy + ir),
        (cx - r, cy), (cx - ir, cy - ir),
    ]
    d.polygon(pts, fill=fill)


def soft_halo(canvas: Image.Image, cx: int, cy: int, rx: int, ry: int, rgba: tuple):
    r, g, b, a = rgba
    mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(mask).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=a)
    mask = mask.filter(ImageFilter.GaussianBlur(max(12, min(rx, ry) // 2)))
    layer = Image.new("RGBA", canvas.size, (r, g, b, 255))
    layer.putalpha(mask)
    canvas.alpha_composite(layer)


def soft_shadow_paste(canvas: Image.Image, im: Image.Image, xy: tuple[int, int], blur: int = 18, alpha: float = 0.28, offset=(0, 8)):
    sh = Image.new("RGBA", im.size, (10, 26, 44, 0))
    sh.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    pad = blur * 3
    big = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    big.paste(sh, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(big, (xy[0] - pad + offset[0], xy[1] - pad + offset[1]))
    canvas.alpha_composite(im, xy)


def make_enamel_ribbon(w: int, h: int) -> Image.Image:
    mid = tuple((CRIMSON[i] + RED_DEEP[i]) // 2 for i in range(3))
    rib = vertical_gradient(w, h, [(0, CRIMSON), (0.5, mid), (1, RED_DEEP)]).convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    rad = px(1.0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=rad, fill=255)
    rib.putalpha(mask)
    rd_ = ImageDraw.Draw(rib)
    bw = max(2, px(0.22))
    rd_.rounded_rectangle([bw, bw, w - 1 - bw, h - 1 - bw], radius=max(2, rad - bw), outline=GOLD, width=bw)
    rd_.line([(px(1.6), bw * 3), (w - px(1.6), bw * 3)], fill=(255, 255, 255, 78), width=max(1, bw // 2))
    return rib


def draw_gold_corner_frame(canvas: Image.Image, x0: int, y0: int, x1: int, y1: int,
                           border_rgba=(217, 164, 65, 168), notch_mm: float = 2.8, arm_mm: float = 5.2,
                           border_mm: float = 0.16):
    """Countdown signature delicate gold frame with crisp mitered corner notches."""
    d = ImageDraw.Draw(canvas)
    notch = px(notch_mm)
    arm = px(arm_mm)
    d.rectangle([x0, y0, x1, y1], outline=border_rgba, width=max(2, px(border_mm)))
    gw = max(2, px(0.28))
    for sx, sy, dx_s, dy_s in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(sx, sy + dy_s * notch), (sx + dx_s * notch, sy)], fill=GOLD + (245,), width=gw)
        d.line([(sx, sy + dy_s * notch), (sx, sy + dy_s * (notch + arm))], fill=GOLD + (245,), width=gw)
        d.line([(sx + dx_s * notch, sy), (sx + dx_s * (notch + arm), sy)], fill=GOLD + (245,), width=gw)


def draw_subtle_astrolabe(canvas: Image.Image, cx: int, cy: int, radius_mm: float, color: tuple = NAVY, alpha: int = 28):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    r = px(radius_mm)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color + (alpha,), width=max(1, px(0.16)))
    r2 = int(r * 1.12)
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], outline=GOLD + (int(alpha * 0.95),), width=max(1, px(0.14)))
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        p0 = (cx + math.cos(rad) * (r * 0.96), cy + math.sin(rad) * (r * 0.96))
        p1 = (cx + math.cos(rad) * (r * 1.04), cy + math.sin(rad) * (r * 1.04))
        d.line([p0, p1], fill=GOLD + (alpha,), width=max(1, px(0.14)))
    canvas.alpha_composite(layer)


def draw_golden_glints(canvas: Image.Image, seed: int, count: int, y_max: int,
                       exclude_box: tuple[int, int, int, int] = None, boost: float = 1.0,
                       x_min_mm: float = 9.0):
    W, H = canvas.size
    rng = random.Random(seed)
    glow_m = Image.new("L", (W, H), 0)
    gm_d = ImageDraw.Draw(glow_m)
    stars = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stars)

    placed, tries = 0, 0
    while placed < count and tries < count * 10:
        tries += 1
        x = rng.randint(px(x_min_mm), W - px(9))
        y = rng.randint(px(7), y_max)
        if exclude_box:
            bx0, by0, bx1, by1 = exclude_box
            if bx0 <= x <= bx1 and by0 <= y <= by1:
                continue
        placed += 1
        if rng.random() < 0.55:
            r = px(rng.uniform(0.48, 0.92))
            gm_d.ellipse([x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2],
                         fill=min(255, int(rng.randint(28, 52) * boost)))
            four_point_star(sd, x, y, r, GOLD_LIGHT + (min(255, int(145 * boost)),))
            four_point_star(sd, x, y, r * 0.46, WHITE + (min(255, int(185 * boost)),))
        else:
            r = px(rng.uniform(0.32, 0.65))
            gm_d.ellipse([x - r * 2.5, y - r * 2.5, x + r * 2.5, y + r * 2.5],
                         fill=min(255, int(rng.randint(22, 44) * boost)))
            sd.ellipse([x - r * 0.48, y - r * 0.48, x + r * 0.48, y + r * 0.48],
                       fill=(255, 248, 226, min(255, int(130 * boost))))

    glow_m = glow_m.filter(ImageFilter.GaussianBlur(px(1.1)))
    gl = Image.new("RGBA", (W, H), GOLD_LIGHT + (255,))
    gl.putalpha(glow_m)
    canvas.alpha_composite(gl)
    canvas.alpha_composite(stars)


def draw_sculpted_navy_footer(canvas: Image.Image, W: int, H: int, footer_h_mm: float = 10.6,
                              text_mode: str = "back") -> int:
    """Solid Midnight Maritime Navy wave footer with crimson & gold curves (separate alpha composite!)."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    base_y = H - px(footer_h_mm + BLEED)
    arch = px(2.4)

    def curve_y(x: int) -> float:
        t = (x / max(1, W - 1)) * 2.0 - 1.0
        return base_y - arch * (1.0 - t * t) * 0.55

    navy_pts = [(x, curve_y(x)) for x in range(0, W + 1, 8)] + [(W, H), (0, H)]
    ld = ImageDraw.Draw(layer)
    ld.polygon(navy_pts, fill=NAVY_DARK + (255,))

    swell_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    swell_pts = [(x, curve_y(x) + px(1.3) + math.sin(x / W * math.pi * 1.5) * px(0.5)) for x in range(0, W + 1, 8)] + [(W, H), (0, H)]
    ImageDraw.Draw(swell_layer).polygon(swell_pts, fill=NAVY_MID + (95,))
    layer.alpha_composite(swell_layer)

    ld = ImageDraw.Draw(layer)
    crest = [(x, curve_y(x)) for x in range(0, W + 1, 8)]
    crimson_crest = [(x, y - px(0.55)) for x, y in crest]
    ld.line(crimson_crest, fill=RED_DEEP + (245,), width=max(3, px(0.55)))
    ld.line(crest, fill=GOLD + (255,), width=max(2, px(0.30)))

    cx = W // 2
    apex_y = curve_y(cx)
    four_point_star(ld, cx, apex_y + px(0.05), px(1.2), GOLD_LIGHT + (255,))
    canvas.alpha_composite(layer)

    if text_mode == "back":
        d = ImageDraw.Draw(canvas)
        ff = font("Montserrat-600.ttf", 1.72)
        ff_sup = font("Montserrat-600.ttf", 1.04)
        vis_top = apex_y + px(1.5)
        vis_bot = H - px(BLEED)
        fy = vis_top + (vis_bot - vis_top - px(1.75)) / 2
        ftw = draw_rich_centered(d, cx, fy, [
            ("INDONESIA  ·  50", ff, px(0.38), 0, px(0.06)),
            ("th", ff_sup, px(0.06), -px(0.18), px(0.62)),
            ("SSEAYP 2027", ff, px(0.38), 0, 0),
        ], (244, 247, 252))
        fcy = fy + px(0.86)
        for sx in (cx - ftw / 2 - px(3.8), cx + ftw / 2 + px(3.8)):
            four_point_star(d, sx, fcy, px(0.86), GOLD + (255,))
    return int(base_y)


def load_source_photo(item: dict) -> Image.Image:
    base_dir = LOCAL_ART_DIR if item.get("source") == "local" else TOP10_DIR
    return Image.open(base_dir / item["file"]).convert("RGB")


# ================================================================
# FRONT (Adaptive Light/Dark Sky Treatment · Full-Bleed · NO Footer)
# ================================================================
def render_front(item: dict) -> Image.Image:
    W, H = px(TRIM_W + 2 * BLEED), px(TRIM_H + 2 * BLEED)
    B = BLEED
    cx = W // 2
    def X(mm: float) -> int: return px(mm + B)
    def Y(mm: float) -> int: return px(mm + B)

    is_dark = item.get("header_mode", "light") == "dark"
    sky_top = tuple(item["sky_top"])
    sky_hor = tuple(item["sky_horizon"])

    raw = load_source_photo(item)
    cx0, cy0, cx1, cy1 = item.get("crop_box", (0.0, 0.0, 1.0, 1.0))
    rw, rh = raw.size
    cropped = raw.crop((int(rw * cx0), int(rh * cy0), int(rw * cx1), int(rh * cy1)))

    photo_h = px(item.get("photo_h_mm", 97.0 if not is_dark else 111.0))
    photo_y = H - photo_h
    photo = cover_crop(cropped, W, photo_h, ax=item.get("ax", 0.5), ay=item.get("ay", 0.5))
    photo = ImageEnhance.Brightness(photo).enhance(item.get("bright", 1.04))
    photo = ImageEnhance.Contrast(photo).enhance(item.get("con", 1.06))
    photo = ImageEnhance.Color(photo).enhance(item.get("sat", 1.12))
    photo = ImageEnhance.Sharpness(photo).enhance(1.16)
    photo_rgba = photo.convert("RGBA")

    if not is_dark:
        # Bright / Daytime cards: luminous sky-horizon gradient + soft upper mist fade + Deep Navy title
        canvas = vertical_gradient(W, H, [(0.0, sky_top), (0.28, sky_hor), (1.0, sky_hor)]).convert("RGBA")
        fade_h = px(item.get("fade_h_mm", 18.0))
        if fade_h > 0:
            mask = Image.new("L", (1, photo_h), 255)
            mpx = mask.load()
            for y in range(fade_h):
                t = y / float(fade_h)
                s = t * t * (3.0 - 2.0 * t)
                mpx[0, y] = int(round(255 * s))
            photo_rgba.putalpha(mask.resize((W, photo_h), Image.NEAREST))
        canvas.alpha_composite(photo_rgba, (0, photo_y))

        veil_h = px(item.get("veil_h_mm", 27.0))
        sky_veil = Image.new("RGBA", (W, veil_h), sky_hor + (255,))
        svm = Image.new("L", (1, veil_h), 0)
        svpx = svm.load()
        for y in range(veil_h):
            t = 1.0 - (y / float(veil_h))
            svpx[0, y] = int(round(135 * (t ** 1.75)))
        sky_veil.putalpha(svm.resize((W, veil_h), Image.NEAREST))
        canvas.alpha_composite(sky_veil, (0, 0))

        draw_subtle_astrolabe(canvas, cx, Y(14.5), radius_mm=22.0, color=NAVY, alpha=28)
        draw_golden_glints(canvas, seed=item["seed"], count=10, y_max=Y(24.0),
                           exclude_box=(cx - px(30), Y(5), cx + px(30), Y(24)), boost=1.0)
        soft_halo(canvas, cx, Y(14.8), px(36), px(9.5), (249, 252, 255, 130))
        title_fill = NAVY
        loc_fill = RED_DEEP
        coord_fill = SLATE
        dot_c = RED_DEEP
    else:
        # Dramatic Sunset / Dawn / Deep-Sky cards: FULL unbleached sky + subtle upper vignette + Ivory title!
        canvas = Image.new("RGBA", (W, H), sky_top + (255,))
        canvas.alpha_composite(photo_rgba, (0, photo_y))

        veil_h = px(item.get("veil_h_mm", 30.0))
        top_vig = Image.new("RGBA", (W, veil_h), (12, 20, 34, 255))
        tvm = Image.new("L", (1, veil_h), 0)
        tvpx = tvm.load()
        for y in range(veil_h):
            t = 1.0 - (y / float(veil_h))
            tvpx[0, y] = int(round(118 * (t ** 1.55)))
        top_vig.putalpha(tvm.resize((W, veil_h), Image.NEAREST))
        canvas.alpha_composite(top_vig, (0, 0))

        draw_subtle_astrolabe(canvas, cx, Y(14.5), radius_mm=22.0, color=GOLD_LIGHT, alpha=38)
        draw_golden_glints(canvas, seed=item["seed"], count=10, y_max=Y(24.0),
                           exclude_box=(cx - px(30), Y(5), cx + px(30), Y(24)), boost=1.18,
                           x_min_mm=item.get("glint_x_min_mm", 9.0))
        soft_halo(canvas, cx, Y(14.8), px(38), px(10.0), (14, 22, 36, 95))
        title_fill = IVORY_TEXT
        loc_fill = GOLD_LIGHT
        coord_fill = (234, 238, 244)
        dot_c = GOLD_LIGHT

    # Refined Gallery-Scale Countdown Typography (Eyebrow Series Title + Main Title + Location + Coordinates)
    ey_txt = "WONDERS OF NUSANTARA"
    f_ey = font("Montserrat-700.ttf", 1.26)
    ey_tr = px(0.46)
    ey_y = Y(7.8)
    ey_fill = GOLD_LIGHT if is_dark else (148, 102, 24)
    if is_dark:
        tmp_ew = tracked_width(ImageDraw.Draw(canvas), ey_txt, f_ey, ey_tr)
        soft_halo(canvas, cx, int(ey_y + px(0.60)), int(tmp_ew / 2 + px(6.0)), px(2.2), (10, 18, 30, 125))
        sh_e = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_tracked(ImageDraw.Draw(sh_e), cx, ey_y + px(0.18), ey_txt, f_ey, (6, 12, 22, 210), tr=ey_tr, anchor="m")
        canvas.alpha_composite(sh_e.filter(ImageFilter.GaussianBlur(px(0.32))))
    d_ey = ImageDraw.Draw(canvas)
    ew = draw_tracked(d_ey, cx, ey_y, ey_txt, f_ey, ey_fill, tr=ey_tr, anchor="m")
    ecy = ey_y + px(0.60)
    dr_e = px(0.36)
    for side in (-1, 1):
        ex_d = cx + side * (ew / 2 + px(2.2))
        d_ey.polygon([(ex_d, ecy - dr_e), (ex_d + dr_e, ecy), (ex_d, ecy + dr_e), (ex_d - dr_e, ecy)], fill=GOLD + (235,))

    title = item["title"].upper()
    f_title = font("BebasNeue-Regular.ttf", 7.2)
    tmp_d = ImageDraw.Draw(canvas)
    ty = Y(10.7)
    tr_t = px(0.48)
    tw = tracked_width(tmp_d, title, f_title, tr_t)
    tbb = tmp_d.textbbox((0, 0), title, font=f_title)
    th_px = tbb[3] - tbb[1]

    # Subtle shadow behind dark-mode Ivory text for razor legibility over glowing clouds
    if is_dark:
        sh_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh_layer)
        draw_tracked(sd, cx, ty + px(0.28), title, f_title, (8, 14, 26, 175), tr=tr_t, anchor="m")
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(px(0.55)))
        canvas.alpha_composite(sh_layer)

    d = ImageDraw.Draw(canvas)
    draw_tracked(d, cx, ty, title, f_title, title_fill, tr=tr_t, anchor="m")

    line_y = ty + th_px * 0.50
    for side in (-1, 1):
        lx0 = cx + side * (tw / 2 + px(3.2))
        lx1 = lx0 + side * px(9.5)
        d.line([(lx0, line_y), (lx1, line_y)], fill=GOLD + (225,), width=max(1, px(0.18)))
        dx_d = lx0 - side * px(1.3)
        dr = px(0.44)
        d.polygon([(dx_d, line_y - dr), (dx_d + dr, line_y), (dx_d, line_y + dr), (dx_d - dr, line_y)], fill=dot_c)

    # Option 2: Minimal Text-Only Location (NO ribbon box — flanked by delicate gold hairlines!)
    loc_txt = item["location_front"].upper()
    f_loc_sz = 1.38
    f_loc = font("Montserrat-700.ttf", f_loc_sz)
    loc_tr = px(0.30)
    while tracked_width(d, loc_txt, f_loc, loc_tr) > px(96.0) and f_loc_sz > 1.08:
        f_loc_sz -= 0.06
        f_loc = font("Montserrat-700.ttf", f_loc_sz)
    ly = ty + th_px + px(1.8)
    if is_dark:
        tmp_lw = tracked_width(ImageDraw.Draw(canvas), loc_txt, f_loc, loc_tr)
        soft_halo(canvas, cx, int(ly + px(0.68)), int(tmp_lw / 2 + px(7.0)), px(2.5), (10, 18, 30, 145))
        sh_l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_tracked(ImageDraw.Draw(sh_l), cx, ly + px(0.20), loc_txt, f_loc, (6, 12, 22, 220), tr=loc_tr, anchor="m")
        canvas.alpha_composite(sh_l.filter(ImageFilter.GaussianBlur(px(0.36))))
    d = ImageDraw.Draw(canvas)
    lw_ = draw_tracked(d, cx, ly, loc_txt, f_loc, loc_fill, tr=loc_tr, anchor="m")
    lcy = ly + px(0.68)
    for side in (-1, 1):
        lx0_ = cx + side * (lw_ / 2 + px(2.5))
        d.line([(lx0_, lcy), (lx0_ + side * px(5.0), lcy)], fill=GOLD + (205,), width=max(1, px(0.15)))

    # Refined coordinates
    coord_y = ly + px(2.6)
    f_c = font("Montserrat-600.ttf", 1.26)
    c_tr = px(0.24)
    if is_dark:
        # Soft dark readability cushion strictly behind coordinates on glowing sunset clouds
        tmp_cw = tracked_width(ImageDraw.Draw(canvas), item["coords"], f_c, c_tr)
        soft_halo(canvas, cx, int(coord_y + px(0.60)), int(tmp_cw / 2 + px(6.5)), px(2.3), (10, 18, 30, 145))
        sh_c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_tracked(ImageDraw.Draw(sh_c), cx, coord_y + px(0.18), item["coords"], f_c, (6, 12, 22, 225), tr=c_tr, anchor="m")
        canvas.alpha_composite(sh_c.filter(ImageFilter.GaussianBlur(px(0.32))))
    d = ImageDraw.Draw(canvas)
    cw = draw_tracked(d, cx, coord_y, item["coords"], f_c, coord_fill, tr=c_tr, anchor="m")
    ccy = coord_y + px(0.60)
    for side in (-1, 1):
        cx0_l = cx + side * (cw / 2 + px(2.0))
        d.line([(cx0_l, ccy), (cx0_l + side * px(4.5), ccy)], fill=GOLD + (185,), width=max(1, px(0.14)))

    # Symmetric 4-sided delicate mitered Gold frame (slightly firmer alpha=168 for light & dark contrast!)
    draw_gold_corner_frame(canvas, X(5.4), Y(5.4), X(TRIM_W - 5.4), Y(TRIM_H - 5.4),
                           border_rgba=(217, 164, 65, 168), notch_mm=2.8, arm_mm=5.2, border_mm=0.17)
    return canvas


_GARUDA50_BACK_CACHE: Image.Image | None = None


def load_garuda50_crest_rgba() -> Image.Image:
    """Load official Garuda 50 emblem (no text) with crisp anti-aliased transparent background."""
    global _GARUDA50_BACK_CACHE
    if _GARUDA50_BACK_CACHE is not None:
        return _GARUDA50_BACK_CACHE
    logo_p = WS / "01_Brand_Assets" / "Official_Assets" / "1. Assets" / "Logo Garuda 50 (Only).png"
    im = Image.open(logo_p).convert("RGB")
    w, h = im.size
    pix = im.load()
    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        for x in range(w):
            r, g, b = pix[x, y]
            lum = (r + g + b) / 3.0
            sat = max(r, g, b) - min(r, g, b)
            if lum >= 246 and sat <= 12:
                apx[x, y] = 0
            elif lum >= 218 and sat <= 24:
                apx[x, y] = max(0, min(255, int(round(255 * (246.0 - lum) / 28.0))))
    out = im.convert("RGBA")
    out.putalpha(alpha)
    bb = out.getbbox()
    if bb:
        out = out.crop(bb)
    _GARUDA50_BACK_CACHE = out
    return out


def draw_garuda50_back_crest(canvas: Image.Image, cx: int, cy: int, height_mm: float = 8.2) -> None:
    """Place official full-color Garuda 50 emblem (no text) flanked by gold stars & hairlines on back cards."""
    crest = load_garuda50_crest_rgba()
    th = px(height_mm)
    tw = max(1, int(round(crest.width * (th / crest.height))))
    crest_s = crest.resize((tw, th), Image.LANCZOS)
    canvas.alpha_composite(crest_s, (cx - tw // 2, cy - th // 2))

    d = ImageDraw.Draw(canvas)
    half_w = tw / 2.0
    for side in (-1, 1):
        sx = cx + side * (half_w + px(3.6))
        four_point_star(d, sx, cy, px(0.85), GOLD + (220,))
        lx0 = cx + side * (half_w + px(5.8))
        lx1 = cx + side * (half_w + px(16.5))
        d.line([(lx0, cy), (lx1, cy)], fill=GOLD + (185,), width=max(1, px(0.15)))


# ================================================================
# BACK (The Guardians of Nusantara Exhibition Card · NO Number)
# ================================================================
def render_back(item: dict) -> Image.Image:
    W, H = px(TRIM_W + 2 * BLEED), px(TRIM_H + 2 * BLEED)
    B = BLEED
    cx = W // 2
    def X(mm: float) -> int: return px(mm + B)
    def Y(mm: float) -> int: return px(mm + B)

    # Whisper-soft tint reflecting each destination's sky/sunset personality while staying cohesive porcelain
    sky_top = tuple(item["sky_top"])
    if item.get("header_mode") == "dark":
        top_tint = tuple(int(sky_top[i] * 0.08 + 250 * 0.92) for i in range(3))
    else:
        top_tint = tuple(int(sky_top[i] * 0.20 + 250 * 0.80) for i in range(3))
    canvas = vertical_gradient(W, H, [(0.0, top_tint), (0.45, (250, 251, 253)), (1.0, (252, 250, 246))]).convert("RGBA")

    draw_subtle_astrolabe(canvas, cx, Y(43.5), radius_mm=28.0, color=NAVY, alpha=24)
    draw_gold_corner_frame(canvas, X(6.0), Y(6.0), X(TRIM_W - 6.0), Y(TRIM_H - 13.8),
                           border_rgba=(217, 164, 65, 148), notch_mm=2.6, arm_mm=5.0, border_mm=0.15)

    # Official Garuda 50 crest (no text) crowning the top center
    draw_garuda50_back_crest(canvas, cx, Y(13.8), height_mm=8.2)

    d = ImageDraw.Draw(canvas)
    # 1. Eyebrow series label (airy, balanced vertical weight)
    draw_tracked(d, cx, Y(21.8), "THE GUARDIANS OF NUSANTARA", font("Montserrat-700.ttf", 1.56), SLATE, tr=px(0.58), anchor="m")

    # 2. Monumental Destination Title (BebasNeue matching Countdown!)
    f_t = font("BebasNeue-Regular.ttf", 10.2)
    ty = Y(27.6)
    draw_tracked(d, cx, ty, item["title"].upper(), f_t, NAVY, tr=px(0.54), anchor="m")
    tbb = d.textbbox((0, 0), item["title"].upper(), font=f_t)
    th_px = tbb[3] - tbb[1]

    # 3. Minimal Text-Only Location flanked by delicate gold hairlines (100% matching Option 2 Front!)
    loc_txt = item["location_back"].upper()
    f_loc_sz = 1.62
    f_loc = font("Montserrat-700.ttf", f_loc_sz)
    loc_tr = px(0.32)
    while tracked_width(d, loc_txt, f_loc, loc_tr) > px(96.0) and f_loc_sz > 1.20:
        f_loc_sz -= 0.06
        f_loc = font("Montserrat-700.ttf", f_loc_sz)
    ly = ty + th_px + px(3.2)
    lw_ = draw_tracked(d, cx, ly, loc_txt, f_loc, RED_DEEP, tr=loc_tr, anchor="m")
    lcy = ly + px(0.76)
    for side in (-1, 1):
        lx0_ = cx + side * (lw_ / 2 + px(3.0))
        d.line([(lx0_, lcy), (lx0_ + side * px(7.0), lcy)], fill=GOLD + (215,), width=max(1, px(0.16)))

    # 4. Coordinates & Highlight (clean slate metadata hierarchy)
    meta_y = ly + px(4.1)
    f_m = font("Montserrat-600.ttf", 1.50)
    m_tr = px(0.22)
    draw_tracked(d, cx, meta_y, f"{item['coords']}   ·   {item['highlight'].upper()}", f_m, SLATE, tr=m_tr, anchor="m")

    # 5. Crisp Anniversary-Gold diamond divider between metadata & quote/story
    div_y = meta_y + px(6.4)
    d.line([(cx - px(20), div_y), (cx + px(20), div_y)], fill=GOLD + (215,), width=max(1, px(0.18)))
    dr = px(0.70)
    d.polygon([(cx, div_y - dr), (cx + dr, div_y), (cx, div_y + dr), (cx - dr, div_y)], fill=RED_DEEP)

    # 6. Signature Countdown Italic Quote
    q_y = div_y + px(5.8)
    draw_tracked(d, cx, q_y, item["quote"], font("PlayfairDisplay-Italic-700.ttf", 2.55), NAVY, tr=0.0, anchor="m")

    # 7. Balanced 3-line editorial story paragraph (no short orphan lines!)
    f_s = font("Montserrat-500.ttf", 2.18)
    lines = wrap_text(d, item["story"], f_s, px(112.0))
    sy = q_y + px(7.0)
    for ln in lines:
        draw_tracked(d, cx, sy, ln, f_s, INK, tr=px(0.03), anchor="m")
        sy += px(4.10)

    draw_sculpted_navy_footer(canvas, W, H, footer_h_mm=10.6, text_mode="back")
    return canvas


def save_studio_preview(fr: Image.Image, bk: Image.Image, slug: str, idx: int) -> Path:
    s = 0.30
    f2 = fr.resize((int(fr.width * s), int(fr.height * s)), Image.LANCZOS)
    b2 = bk.resize((int(bk.width * s), int(bk.height * s)), Image.LANCZOS)
    pad, gap = 42, 36
    bg = Image.new("RGBA", (pad * 2 + f2.width + gap + b2.width, pad * 2 + f2.height + 48), (18, 28, 42, 255))

    def paste_sh(im: Image.Image, x: int, y: int):
        sh = Image.new("RGBA", (im.width + 44, im.height + 44), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([22, 22, 22 + im.width - 1, 22 + im.height - 1], fill=(0, 0, 0, 125))
        sh = sh.filter(ImageFilter.GaussianBlur(13))
        bg.alpha_composite(sh, (x - 22, y - 15))
        bg.alpha_composite(im.convert("RGBA"), (x, y))

    paste_sh(f2, pad, pad)
    paste_sh(b2, pad + f2.width + gap, pad)
    d = ImageDraw.Draw(bg)
    f_lbl = ImageFont.truetype(str(FONTS / "Montserrat-600.ttf"), 17)
    for lbl, x_c in (("FRONT  ·  148 × 105 MM (A6 LANDSCAPE)", pad + f2.width // 2),
                     ("BACK  ·  THE GUARDIANS OF NUSANTARA", pad + f2.width + gap + b2.width // 2)):
        tb = d.textbbox((0, 0), lbl, font=f_lbl)
        d.text((x_c - (tb[2] - tb[0]) // 2, pad + f2.height + 20), lbl, font=f_lbl, fill=(217, 198, 152))

    p = PREV_DIR / f"MiniArt_{idx:02d}_{slug}_preview.jpg"
    bg.convert("RGB").save(p, quality=92)
    return p


def build_overview_sheet(images: list[Image.Image], side_name: str) -> Path:
    tw, th = 720, 519
    cols, rows, pad, hdr = 5, 2, 24, 88
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, hdr + rows * th + (rows + 1) * pad), (12, 22, 36))
    d = ImageDraw.Draw(sheet)
    f_hdr = ImageFont.truetype(str(FONTS / "BebasNeue-Regular.ttf"), 46)
    title = f"MINI ART PRINT SERIES  ·  TOP 10 WONDERS OF INDONESIA  ·  {side_name} OVERVIEW"
    tb = d.textbbox((0, 0), title, font=f_hdr)
    d.text(((sheet.width - (tb[2] - tb[0])) // 2, 22), title, font=f_hdr, fill=GOLD)
    for j, im in enumerate(images):
        r, c = divmod(j, cols)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (pad + c * (tw + pad), hdr + pad + r * (th + pad)))
    p = PREV_DIR / f"Overview_{side_name}_All_10_MiniArt.jpg"
    sheet.save(p, quality=92)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="")
    args = ap.parse_args()

    items = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PREV_DIR.mkdir(parents=True, exist_ok=True)

    # Remove stale draft sample files on full batch run
    if not args.slug:
        for old in ("MiniArt_Padar_Island_FRONT_154x111mm_600dpi.png",
                    "MiniArt_Padar_Island_BACK_154x111mm_600dpi.png"):
            op = OUT_DIR / old
            if op.exists():
                op.unlink()
        for old_p in ("MiniArt_Padar_Island_SAMPLE_preview.jpg",
                      "MiniArt_Padar_Island_FRONT_Compare_Options.jpg"):
            op = PREV_DIR / old_p
            if op.exists():
                op.unlink()

    pages, fronts, backs = [], [], []
    for idx, item in enumerate(items, 1):
        if args.slug and item["slug"].lower() != args.slug.lower():
            continue
        fr = render_front(item).convert("RGB")
        bk = render_back(item).convert("RGB")
        fr_p = OUT_DIR / f"MiniArt_{idx:02d}_{item['slug']}_FRONT_154x111mm_600dpi.png"
        bk_p = OUT_DIR / f"MiniArt_{idx:02d}_{item['slug']}_BACK_154x111mm_600dpi.png"
        fr.save(fr_p, dpi=(DPI, DPI))
        bk.save(bk_p, dpi=(DPI, DPI))
        save_studio_preview(fr, bk, item["slug"], idx)
        pages += [fr, bk]
        fronts.append(fr)
        backs.append(bk)
        print(f"[{idx:02d}/10] rendered {item['slug']} ({item['header_mode']})")

    if pages and not args.slug:
        pdf_path = OUT_DIR / "MiniArt_Set_Indonesia_Top10_All_Cards_600dpi.pdf"
        pages[0].save(pdf_path, save_all=True, append_images=pages[1:], resolution=DPI)
        ov_f = build_overview_sheet(fronts, "FRONT")
        ov_b = build_overview_sheet(backs, "BACK")
        print("Saved PDF:", pdf_path.name)
        print("Saved Overviews:", ov_f.name, "|", ov_b.name)


if __name__ == "__main__":
    main()
