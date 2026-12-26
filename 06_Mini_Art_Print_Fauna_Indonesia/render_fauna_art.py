"""
Mini Art Print Series — "Indonesian Fauna" (The Guardians of Nusantara)
Reuses the exact finalized visual system from 05_Mini_Art_Print_Indonesia/render_mini_art.py:
  - A6 Landscape 148 x 105 mm (+ 3 mm bleed = 154 x 111 mm) @ 600 DPI (3638 x 2622 px)
  - 11 Cards: 10 Delegate Wildlife Guardians + Bonus #11 Javan Hawk-Eagle (Garuda)
  - 100% Real, Non-AI Wikimedia Commons Photography (CC / Public Domain, logged in data/sources.md)
  - Front: Option 2 Minimal Text-Only (NO bottom navy footer, NO '50th SSEAYP 2027', NO logos),
           symmetric 4-sided mitered gold frame, delicate astrolabe ring & sparkles,
           seamless adaptive light/dark top sky treatment keeping every animal face/crest crisp.
  - Back: 'THE GUARDIANS OF NUSANTARA' header, minimal text-only Latin name flanked by gold hairlines,
          IUCN status & habitat metadata, italic quote, balanced 3-line story paragraph,
          open space for personal note/signature, solid Midnight Navy wave footer
          'INDONESIA · 50th SSEAYP 2027'.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
WS = ROOT.parent
sys.path.insert(0, str(WS / "05_Mini_Art_Print_Indonesia"))
import render_mini_art as base  # noqa: E402

SRC_DIR = ROOT / "01_Source_Photos"
DATA_PATH = ROOT / "data" / "fauna.json"
OUT_DIR = ROOT / "02_Print_Ready"
PREV_DIR = ROOT / "03_Previews"

DPI = base.DPI
TRIM_W, TRIM_H, BLEED = base.TRIM_W, base.TRIM_H, base.BLEED
px, font = base.px, base.font
NAVY, GOLD, GOLD_LIGHT, RED_DEEP = base.NAVY, base.GOLD, base.GOLD_LIGHT, base.RED_DEEP
WHITE, IVORY_TEXT, INK, SLATE = base.WHITE, base.IVORY_TEXT, base.INK, base.SLATE


def enhance_vibrance(im: Image.Image, strength: float = 0.22) -> Image.Image:
    """Lightroom-style natural vibrance: lifts muted colors smoothly without clipping bright hues."""
    if strength <= 0.0:
        return im
    hsv = im.convert("HSV")
    h, s, v = hsv.split()
    # Non-linear curve: boosts low/mid saturation gently while preserving already-saturated peaks
    lut = []
    for x in range(256):
        f = x / 255.0
        boosted = f + strength * f * (1.0 - f) * 1.65
        lut.append(min(255, max(0, int(round(boosted * 255.0)))))
    s = s.point(lut)
    return Image.merge("HSV", (h, s, v)).convert("RGB")


def apply_archival_sepia(im: Image.Image) -> Image.Image:
    """Subtle, museum-grade warm silver-sepia tone for genuine historical archival B&W photography."""
    g = ImageOps.grayscale(im)
    r = g.point(lambda v: min(255, int(v * 1.05 + 8)))
    gr = g.point(lambda v: min(255, int(v * 0.99 + 3)))
    b = g.point(lambda v: max(0, int(v * 0.89 - 2)))
    return Image.merge("RGB", (r, gr, b))


def extend_seamless(im: Image.Image, pad_l: float = 0.0, pad_t: float = 0.0,
                    pad_r: float = 0.0, pad_b: float = 0.0, blur_frac: float = 0.036,
                    sharp_edges: bool = False, safe_strip: float = 0.0) -> Image.Image:
    """
    Seamlessly extend tight photo margins so the entire animal sits dead-center with
    clean headroom and footroom. When safe_strip > 0, only samples the pure background
    margin within safe_strip fraction of image dimensions so subject edges never repeat.
    """
    w, h = im.size
    L = max(0, int(round(w * pad_l)))
    T = max(0, int(round(h * pad_t)))
    R = max(0, int(round(w * pad_r)))
    B = max(0, int(round(h * pad_b)))
    if L == 0 and T == 0 and R == 0 and B == 0:
        return im

    nw, nh = w + L + R, h + T + B
    base_ext = Image.new("RGB", (nw, nh))
    base_ext.paste(im, (L, T))

    max_sw = int(round(w * safe_strip)) if safe_strip > 0 else w
    max_sh = int(round(h * safe_strip)) if safe_strip > 0 else h

    if L > 0:
        sw = max(4, min(L, max_sw))
        strip = im.crop((0, 0, sw, h)).transpose(Image.FLIP_LEFT_RIGHT)
        if sw < L:
            strip = strip.resize((L, h), Image.BICUBIC)
        base_ext.paste(strip, (0, T))
    if R > 0:
        sw = max(4, min(R, max_sw))
        strip = im.crop((w - sw, 0, w, h)).transpose(Image.FLIP_LEFT_RIGHT)
        if sw < R:
            strip = strip.resize((R, h), Image.BICUBIC)
        base_ext.paste(strip, (L + w, T))
    if T > 0:
        sh = max(4, min(T, max_sh))
        strip = base_ext.crop((0, T, nw, T + sh)).transpose(Image.FLIP_TOP_BOTTOM)
        if sh < T:
            strip = strip.resize((nw, T), Image.BICUBIC)
        base_ext.paste(strip, (0, 0))
    if B > 0:
        sh = max(4, min(B, max_sh))
        strip = base_ext.crop((0, T + h - sh, nw, T + h)).transpose(Image.FLIP_TOP_BOTTOM)
        if sh < B:
            strip = strip.resize((nw, B), Image.BICUBIC)
        base_ext.paste(strip, (0, T + h))

    if sharp_edges:
        # Keep natural texture crisp; only soften the outer 45% gently so there is zero rectangular seam
        soft = base_ext.filter(ImageFilter.GaussianBlur(max(2, int(min(w, h) * 0.004))))
        out = base_ext.copy()
        # Gently soften right on the 6px seam lines so mirrored edge pixels transition invisibly
        seam_r = max(3, int(min(w, h) * 0.004))
        for sx in (L, L + w):
            if 0 < sx < nw:
                box = (max(0, sx - seam_r), 0, min(nw, sx + seam_r), nh)
                out.paste(soft.crop(box), box[:2])
        for sy in (T, T + h):
            if 0 < sy < nh:
                box = (0, max(0, sy - seam_r), nw, min(nh, sy + seam_r))
                out.paste(soft.crop(box), box[:2])
        return out

    rad = max(10, int(min(w, h) * blur_frac))
    bg_blur = base_ext.filter(ImageFilter.GaussianBlur(rad))

    m_inner = Image.new("L", (w, h), 255)
    f_x = max(8, int(w * 0.032))
    f_y = max(8, int(h * 0.032))

    if L > 0 or R > 0:
        row = Image.new("L", (w, 1), 255)
        rpx = row.load()
        if L > 0:
            fl = min(f_x, max(6, L))
            for x in range(fl):
                t = x / float(fl)
                rpx[x, 0] = int(round(255 * (t * t * (3.0 - 2.0 * t))))
        if R > 0:
            fr = min(f_x, max(6, R))
            for x in range(fr):
                t = x / float(fr)
                rpx[w - 1 - x, 0] = min(rpx[w - 1 - x, 0], int(round(255 * (t * t * (3.0 - 2.0 * t)))))
        m_inner = Image.composite(m_inner, Image.new("L", (w, h), 0), row.resize((w, h), Image.NEAREST))

    if T > 0 or B > 0:
        col = Image.new("L", (1, h), 255)
        cpx = col.load()
        if T > 0:
            ft = min(f_y, max(6, T))
            for y in range(ft):
                t = y / float(ft)
                cpx[0, y] = int(round(255 * (t * t * (3.0 - 2.0 * t))))
        if B > 0:
            fb = min(f_y, max(6, B))
            for y in range(fb):
                t = y / float(fb)
                cpx[0, h - 1 - y] = min(cpx[0, h - 1 - y], int(round(255 * (t * t * (3.0 - 2.0 * t)))))
        m_inner = Image.composite(m_inner, Image.new("L", (w, h), 0), col.resize((w, h), Image.NEAREST))

    out = bg_blur.copy()
    out.paste(im, (L, T), m_inner)
    return out


def apply_archival_vignette(canvas: Image.Image, strength: int = 135) -> None:
    """Museum-grade soft elliptical warm dark sepia edge vignette for archival plates."""
    W, H = canvas.size
    sw, sh = W // 8, H // 8
    mask = Image.new("L", (sw, sh), strength)
    ImageDraw.Draw(mask).ellipse([int(sw * 0.08), int(sh * 0.14), int(sw * 0.92), int(sh * 0.94)], fill=0)
    mask = mask.filter(ImageFilter.GaussianBlur(max(12, sw // 9))).resize((W, H), Image.BICUBIC)
    vig = Image.new("RGBA", (W, H), (22, 18, 14, 255))
    vig.putalpha(mask)
    canvas.alpha_composite(vig)


def render_front_fauna(item: dict, series_eyebrow: str = "FAUNA OF NUSANTARA") -> Image.Image:
    W, H = px(TRIM_W + 2 * BLEED), px(TRIM_H + 2 * BLEED)
    B = BLEED
    cx = W // 2
    def X(mm: float) -> int: return px(mm + B)
    def Y(mm: float) -> int: return px(mm + B)

    is_dark = item.get("header_mode", "dark") == "dark"
    top_rgb = tuple(item.get("top_bg_rgb", (20, 32, 26) if is_dark else (228, 240, 248)))
    hor_rgb = tuple(item.get("horizon_rgb", top_rgb))

    raw = Image.open(SRC_DIR / item["file"]).convert("RGB")
    if item.get("archival_sepia"):
        raw = apply_archival_sepia(raw)

    cx0, cy0, cx1, cy1 = item.get("crop_box", (0.0, 0.0, 1.0, 1.0))
    rw, rh = raw.size
    cropped = raw.crop((int(rw * cx0), int(rh * cy0), int(rw * cx1), int(rh * cy1)))

    ext = item.get("extend", [0.0, 0.0, 0.0, 0.0])
    if any(v > 0 for v in ext):
        cropped = extend_seamless(cropped, ext[0], ext[1], ext[2], ext[3],
                                  blur_frac=item.get("extend_blur", 0.036),
                                  sharp_edges=item.get("extend_sharp", False),
                                  safe_strip=item.get("extend_safe", 0.0))

    photo_h = px(item.get("photo_h_mm", 111.0))
    photo_y = H - photo_h
    photo = base.cover_crop(cropped, W, photo_h, ax=item.get("ax", 0.5), ay=item.get("ay", 0.5))
    photo = ImageEnhance.Brightness(photo).enhance(item.get("bright", 1.04))
    photo = ImageEnhance.Contrast(photo).enhance(item.get("con", 1.06))
    if "wb_rgb" in item:
        wr, wg, wb = item["wb_rgb"]
        r_c, g_c, b_c = photo.split()
        r_c = r_c.point(lambda v: min(255, int(round(v * wr))))
        g_c = g_c.point(lambda v: min(255, int(round(v * wg))))
        b_c = b_c.point(lambda v: min(255, int(round(v * wb))))
        photo = Image.merge("RGB", (r_c, g_c, b_c))
    if not item.get("archival_sepia"):
        if item.get("vibrance", 0.0) > 0:
            photo = enhance_vibrance(photo, item["vibrance"])
        photo = ImageEnhance.Color(photo).enhance(item.get("sat", 1.08))
    if "unsharp" in item:
        ur, up, ut = item["unsharp"]
        photo = photo.filter(ImageFilter.UnsharpMask(radius=ur, percent=up, threshold=ut))
    else:
        photo = ImageEnhance.Sharpness(photo).enhance(item.get("sharpness", 1.14))
    photo_rgba = photo.convert("RGBA")

    # Organic seamless top canopy / sky background extracted from the photo's own tones
    if photo_y > 0 or item.get("fade_h_mm", 0.0) > 0:
        ambient = base.cover_crop(cropped, W, H, ax=item.get("ax", 0.5), ay=0.12)
        ambient = ambient.filter(ImageFilter.GaussianBlur(px(4.5)))
        ambient = ImageEnhance.Brightness(ambient).enhance(0.55 if is_dark else 1.12)
        canvas = Image.blend(ambient, Image.new("RGB", (W, H), top_rgb), 0.55 if is_dark else 0.62).convert("RGBA")
    else:
        canvas = Image.new("RGBA", (W, H), top_rgb + (255,))

    fade_h = px(item.get("fade_h_mm", 11.0))
    if fade_h > 0:
        mask = Image.new("L", (1, photo_h), 255)
        mpx = mask.load()
        for y in range(fade_h):
            t = y / float(fade_h)
            s = t * t * (3.0 - 2.0 * t)
            mpx[0, y] = int(round(255 * s))
        photo_rgba.putalpha(mask.resize((W, photo_h), Image.NEAREST))
    canvas.alpha_composite(photo_rgba, (0, photo_y))
    if item.get("archival_vignette"):
        apply_archival_vignette(canvas, strength=item.get("archival_vignette_strength", 130))

    veil_h = px(item.get("veil_h_mm", 34.0))
    if is_dark:
        top_vig = Image.new("RGBA", (W, veil_h), (top_rgb[0] // 2, top_rgb[1] // 2, top_rgb[2] // 2, 255))
        tvm = Image.new("L", (1, veil_h), 0)
        tvpx = tvm.load()
        for y in range(veil_h):
            t = 1.0 - (y / float(veil_h))
            tvpx[0, y] = int(round(140 * (t ** 1.85)))
        top_vig.putalpha(tvm.resize((W, veil_h), Image.NEAREST))
        canvas.alpha_composite(top_vig, (0, 0))
        base.draw_subtle_astrolabe(canvas, cx, Y(13.8), radius_mm=20.0, color=GOLD_LIGHT, alpha=34)
        base.draw_golden_glints(canvas, seed=item["seed"], count=10, y_max=Y(22.0),
                                exclude_box=(cx - px(32), Y(4), cx + px(32), Y(22)), boost=1.12,
                                x_min_mm=item.get("glint_x_min_mm", 9.0))
        base.soft_halo(canvas, cx, Y(13.8), px(38), px(9.0), (10, 16, 14, 88))
        title_fill, loc_fill, dot_c = IVORY_TEXT, GOLD_LIGHT, GOLD_LIGHT
    else:
        sky_veil = Image.new("RGBA", (W, veil_h), hor_rgb + (255,))
        svm = Image.new("L", (1, veil_h), 0)
        svpx = svm.load()
        for y in range(veil_h):
            t = 1.0 - (y / float(veil_h))
            svpx[0, y] = int(round(148 * (t ** 1.75)))
        sky_veil.putalpha(svm.resize((W, veil_h), Image.NEAREST))
        canvas.alpha_composite(sky_veil, (0, 0))
        base.draw_subtle_astrolabe(canvas, cx, Y(13.8), radius_mm=20.0, color=NAVY, alpha=28)
        base.draw_golden_glints(canvas, seed=item["seed"], count=10, y_max=Y(22.0),
                                exclude_box=(cx - px(32), Y(4), cx + px(32), Y(22)), boost=1.0,
                                x_min_mm=item.get("glint_x_min_mm", 9.0))
        base.soft_halo(canvas, cx, Y(13.8), px(38), px(9.0), (249, 252, 255, 138))
        title_fill, loc_fill, dot_c = NAVY, RED_DEEP, RED_DEEP

    # Option 2 Minimal Text-Only Header with Eyebrow Series Title
    if series_eyebrow:
        ey_txt = series_eyebrow.upper()
        f_ey = font("Montserrat-700.ttf", 1.26)
        ey_tr = px(0.46)
        ey_y = Y(7.8)
        ey_fill = GOLD_LIGHT if is_dark else (148, 102, 24)
        if is_dark:
            tmp_ew = base.tracked_width(ImageDraw.Draw(canvas), ey_txt, f_ey, ey_tr)
            base.soft_halo(canvas, cx, int(ey_y + px(0.60)), int(tmp_ew / 2 + px(6.0)), px(2.2), (8, 14, 12, 130))
            sh_e = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            base.draw_tracked(ImageDraw.Draw(sh_e), cx, ey_y + px(0.18), ey_txt, f_ey, (6, 12, 10, 215), tr=ey_tr, anchor="m")
            canvas.alpha_composite(sh_e.filter(ImageFilter.GaussianBlur(px(0.32))))
        d_ey = ImageDraw.Draw(canvas)
        ew = base.draw_tracked(d_ey, cx, ey_y, ey_txt, f_ey, ey_fill, tr=ey_tr, anchor="m")
        ecy = ey_y + px(0.60)
        dr_e = px(0.36)
        for side in (-1, 1):
            ex_d = cx + side * (ew / 2 + px(2.2))
            d_ey.polygon([(ex_d, ecy - dr_e), (ex_d + dr_e, ecy), (ex_d, ecy + dr_e), (ex_d - dr_e, ecy)], fill=GOLD + (235,))

    title = item["title"].upper()
    f_title = font("BebasNeue-Regular.ttf", 7.2)
    tmp_d = ImageDraw.Draw(canvas)
    ty = Y(10.7)
    tr_t = px(0.46)
    tw = base.tracked_width(tmp_d, title, f_title, tr_t)
    tbb = tmp_d.textbbox((0, 0), title, font=f_title)
    th_px = tbb[3] - tbb[1]

    if is_dark:
        sh_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        base.draw_tracked(ImageDraw.Draw(sh_layer), cx, ty + px(0.28), title, f_title, (6, 12, 10, 185), tr=tr_t, anchor="m")
        canvas.alpha_composite(sh_layer.filter(ImageFilter.GaussianBlur(px(0.50))))

    d = ImageDraw.Draw(canvas)
    base.draw_tracked(d, cx, ty, title, f_title, title_fill, tr=tr_t, anchor="m")

    line_y = ty + th_px * 0.50
    for side in (-1, 1):
        lx0 = cx + side * (tw / 2 + px(3.2))
        lx1 = lx0 + side * px(9.5)
        d.line([(lx0, line_y), (lx1, line_y)], fill=GOLD + (225,), width=max(1, px(0.18)))
        dx_d = lx0 - side * px(1.3)
        dr = px(0.44)
        d.polygon([(dx_d, line_y - dr), (dx_d + dr, line_y), (dx_d, line_y + dr), (dx_d - dr, line_y)], fill=dot_c)

    loc_txt = item["location_front"].upper()
    f_loc_sz = 1.32
    f_loc = font("Montserrat-700.ttf", f_loc_sz)
    loc_tr = px(0.26)
    while base.tracked_width(d, loc_txt, f_loc, loc_tr) > px(106.0) and f_loc_sz > 1.00:
        f_loc_sz -= 0.05
        f_loc = font("Montserrat-700.ttf", f_loc_sz)
    ly = ty + th_px + px(1.8)
    if is_dark:
        sh_l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        base.draw_tracked(ImageDraw.Draw(sh_l), cx, ly + px(0.20), loc_txt, f_loc, (6, 12, 10, 210), tr=loc_tr, anchor="m")
        canvas.alpha_composite(sh_l.filter(ImageFilter.GaussianBlur(px(0.32))))
    d = ImageDraw.Draw(canvas)
    lw_ = base.draw_tracked(d, cx, ly, loc_txt, f_loc, loc_fill, tr=loc_tr, anchor="m")
    lcy = ly + px(0.65)
    for side in (-1, 1):
        lx0_ = cx + side * (lw_ / 2 + px(2.5))
        d.line([(lx0_, lcy), (lx0_ + side * px(5.0), lcy)], fill=GOLD + (205,), width=max(1, px(0.15)))

    base.draw_gold_corner_frame(canvas, X(5.4), Y(5.4), X(TRIM_W - 5.4), Y(TRIM_H - 5.4),
                                border_rgba=(217, 164, 65, 168), notch_mm=2.8, arm_mm=5.2, border_mm=0.17)
    return canvas


def render_back_fauna(item: dict) -> Image.Image:
    W, H = px(TRIM_W + 2 * BLEED), px(TRIM_H + 2 * BLEED)
    B = BLEED
    cx = W // 2
    def X(mm: float) -> int: return px(mm + B)
    def Y(mm: float) -> int: return px(mm + B)

    top_rgb = tuple(item.get("top_bg_rgb", (22, 34, 24)))
    if item.get("header_mode") == "dark":
        top_tint = tuple(int(top_rgb[i] * 0.08 + 250 * 0.92) for i in range(3))
    else:
        top_tint = tuple(int(top_rgb[i] * 0.16 + 250 * 0.84) for i in range(3))
    canvas = base.vertical_gradient(W, H, [(0.0, top_tint), (0.45, (250, 251, 253)), (1.0, (252, 250, 246))]).convert("RGBA")

    base.draw_subtle_astrolabe(canvas, cx, Y(43.5), radius_mm=28.0, color=NAVY, alpha=24)
    base.draw_gold_corner_frame(canvas, X(6.0), Y(6.0), X(TRIM_W - 6.0), Y(TRIM_H - 13.8),
                                border_rgba=(217, 164, 65, 148), notch_mm=2.6, arm_mm=5.0, border_mm=0.15)

    # Official Garuda 50 crest (no text) crowning the top center
    base.draw_garuda50_back_crest(canvas, cx, Y(13.8), height_mm=8.2)

    d = ImageDraw.Draw(canvas)
    base.draw_tracked(d, cx, Y(21.8), "THE GUARDIANS OF NUSANTARA", font("Montserrat-700.ttf", 1.56), SLATE, tr=px(0.58), anchor="m")

    f_t = font("BebasNeue-Regular.ttf", 10.2)
    ty = Y(27.6)
    base.draw_tracked(d, cx, ty, item["title"].upper(), f_t, NAVY, tr=px(0.54), anchor="m")
    tbb = d.textbbox((0, 0), item["title"].upper(), font=f_t)
    th_px = tbb[3] - tbb[1]

    # Minimal text-only scientific name flanked by gold hairlines
    loc_txt = item["location_back"].upper()
    f_loc_sz = 1.62
    f_loc = font("Montserrat-700.ttf", f_loc_sz)
    loc_tr = px(0.32)
    while base.tracked_width(d, loc_txt, f_loc, loc_tr) > px(96.0) and f_loc_sz > 1.18:
        f_loc_sz -= 0.06
        f_loc = font("Montserrat-700.ttf", f_loc_sz)
    ly = ty + th_px + px(3.2)
    lw_ = base.draw_tracked(d, cx, ly, loc_txt, f_loc, RED_DEEP, tr=loc_tr, anchor="m")
    lcy = ly + px(0.76)
    for side in (-1, 1):
        lx0_ = cx + side * (lw_ / 2 + px(3.0))
        d.line([(lx0_, lcy), (lx0_ + side * px(7.0), lcy)], fill=GOLD + (215,), width=max(1, px(0.16)))

    meta_y = ly + px(4.1)
    base.draw_tracked(d, cx, meta_y, item["meta_back"], font("Montserrat-600.ttf", 1.48), SLATE, tr=px(0.22), anchor="m")

    div_y = meta_y + px(6.4)
    d.line([(cx - px(20), div_y), (cx + px(20), div_y)], fill=GOLD + (215,), width=max(1, px(0.18)))
    dr = px(0.70)
    d.polygon([(cx, div_y - dr), (cx + dr, div_y), (cx, div_y + dr), (cx - dr, div_y)], fill=RED_DEEP)

    q_y = div_y + px(5.8)
    base.draw_tracked(d, cx, q_y, item["quote"], font("PlayfairDisplay-Italic-700.ttf", 2.46), NAVY, tr=0.0, anchor="m")

    f_s = font("Montserrat-500.ttf", 2.18)
    lines = base.wrap_text(d, item["story"], f_s, px(112.0))
    sy = q_y + px(7.0)
    for ln in lines:
        base.draw_tracked(d, cx, sy, ln, f_s, INK, tr=px(0.03), anchor="m")
        sy += px(4.10)

    base.draw_sculpted_navy_footer(canvas, W, H, footer_h_mm=10.6, text_mode="back")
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
    f_lbl = ImageFont.truetype(str(base.FONTS / "Montserrat-600.ttf"), 17)
    for lbl, x_c in (("FRONT  ·  148 × 105 MM (A6 LANDSCAPE)", pad + f2.width // 2),
                     ("BACK  ·  THE GUARDIANS OF NUSANTARA", pad + f2.width + gap + b2.width // 2)):
        tb = d.textbbox((0, 0), lbl, font=f_lbl)
        d.text((x_c - (tb[2] - tb[0]) // 2, pad + f2.height + 20), lbl, font=f_lbl, fill=(217, 198, 152))

    p = PREV_DIR / f"FaunaArt_{idx:02d}_{slug}_preview.jpg"
    bg.convert("RGB").save(p, quality=92)
    return p


def build_overview_sheet(images: list[Image.Image], side_name: str) -> Path:
    """Balanced centered gallery contact sheet: 6 cards top row + 5 cards bottom row (or 4x3)."""
    tw, th = 680, 490
    pad, hdr = 22, 88
    n = len(images)
    row_counts = [6, n - 6] if n == 11 else [5, n - 5]
    max_cols = max(row_counts)
    sheet_w = max_cols * tw + (max_cols + 1) * pad
    sheet_h = hdr + len(row_counts) * th + (len(row_counts) + 1) * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (12, 22, 36))
    d = ImageDraw.Draw(sheet)
    f_hdr = ImageFont.truetype(str(base.FONTS / "BebasNeue-Regular.ttf"), 48)
    title = f"MINI ART PRINT SERIES  ·  INDONESIAN FAUNA ({n} GUARDIANS)  ·  {side_name} OVERVIEW"
    tb = d.textbbox((0, 0), title, font=f_hdr)
    d.text(((sheet_w - (tb[2] - tb[0])) // 2, 22), title, font=f_hdr, fill=GOLD)

    idx = 0
    for r, rc in enumerate(row_counts):
        row_w = rc * tw + (rc - 1) * pad
        x_start = (sheet_w - row_w) // 2
        y = hdr + pad + r * (th + pad)
        for c in range(rc):
            sheet.paste(images[idx].resize((tw, th), Image.LANCZOS), (x_start + c * (tw + pad), y))
            idx += 1

    p = PREV_DIR / f"Overview_{side_name}_All_{n}_Fauna.jpg"
    sheet.save(p, quality=92)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="")
    args = ap.parse_args()

    items = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PREV_DIR.mkdir(parents=True, exist_ok=True)

    # Remove old single-sample preview file on full batch render
    if not args.slug:
        for old in OUT_DIR.glob("FaunaArt_01_Sumatran_Tiger_*.png"):
            old.unlink()
        for old_p in PREV_DIR.glob("*SAMPLE*"):
            old_p.unlink()

    pages, fronts, backs = [], [], []
    for idx, item in enumerate(items, 1):
        if args.slug and item["slug"].lower() != args.slug.lower():
            continue
        fr = render_front_fauna(item).convert("RGB")
        bk = render_back_fauna(item).convert("RGB")
        fr_p = OUT_DIR / f"FaunaArt_{idx:02d}_{item['slug']}_FRONT_154x111mm_600dpi.png"
        bk_p = OUT_DIR / f"FaunaArt_{idx:02d}_{item['slug']}_BACK_154x111mm_600dpi.png"
        fr.save(fr_p, dpi=(DPI, DPI))
        bk.save(bk_p, dpi=(DPI, DPI))
        save_studio_preview(fr, bk, item["slug"], idx)
        pages += [fr, bk]
        fronts.append(fr)
        backs.append(bk)
        print(f"[{idx:02d}/{len(items)}] rendered {item['slug']} ({item['header_mode']})")

    if pages and not args.slug:
        pdf_path = OUT_DIR / f"MiniArt_Set_Indonesia_Fauna_All_{len(items)}_Cards_600dpi.pdf"
        pages[0].save(pdf_path, save_all=True, append_images=pages[1:], resolution=DPI)
        ov_f = build_overview_sheet(fronts, "FRONT")
        ov_b = build_overview_sheet(backs, "BACK")
        print("Saved PDF:", pdf_path.name)
        print("Saved Overviews:", ov_f.name, "|", ov_b.name)


if __name__ == "__main__":
    main()
