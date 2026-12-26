"""
Collector Bookmark Series — "Textiles of Nusantara" (20 Provincial Patterns + National Edition #21)
Reuses the exact 21 authentic regional textile ribbons & motif filigrees from:
  02_Guardians_of_Nusantara/assets/05_Batik_and_Wastra_Patterns/
and harmonizes with the Garuda 50 / 50th SSEAYP 2027 visual DNA (05–07 Mini Art Prints).

Print Specifications (Research-Backed Collector Standard):
  - Trim Size  : 52 x 152 mm (~2.05 x 6.0 in)
  - Bleed      : +3.0 mm all 4 sides -> 58 x 158 mm (1370 x 3732 px @ 600 DPI)
  - Tassel Hole: Center X, 11.5 mm from top trim (Ø 4.0 mm punch target inside single Ø 7.2 mm gold halo)
  - Front      : Rich region-matched jewel silk + Metallic Gold regional filigree watermark +
                 Top Gold Eyelet Halo + 'TEXTILES OF NUSANTARA' + Hero Full-Color Vertical Tapestry Sash +
                 Bottom Title & Province Plinth (NO 'Guardians of Nusantara' on front).
  - Back       : Warm museum ivory linen + delicate Maritime Navy regional filigree watermark +
                 'THE GUARDIANS OF NUSANTARA' + Miniature Real-Color Ribbon Divider + Textile Name, Province,
                 Craft Tag, Poetic Quote, Heritage Story, Collector Edition Number (01/20..20/20 + National),
                 and Sculpted Midnight Navy Wave Footer ('INDONESIA · 50th SSEAYP 2027').
  - Outputs    : 21x FRONT PNG + 21x BACK PNG (600 DPI) + 42-page Single Duplex PDF (600 DPI) +
                 6-page Ready-to-Print A3+ (320 x 480 mm) 10-Up Duplex Imposition PDF with Crop Marks (300 DPI) +
                 21x Studio Previews + Front/Back Gallery Overview Sheets + Imposition Sheet Preview.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
WS = ROOT.parent
sys.path.insert(0, str(WS / "05_Mini_Art_Print_Indonesia"))
import render_mini_art as base  # noqa: E402

PATTERNS_ROOT = WS / "02_Guardians_of_Nusantara" / "assets" / "05_Batik_and_Wastra_Patterns"
RIBBON_DIR = PATTERNS_ROOT / "01_Ribbon_Dividers"
WM_DIR = PATTERNS_ROOT / "02_Watermark_Filigrees"
GARUDA_LOGO_PATH = WS / "01_Brand_Assets" / "Official_Assets" / "1. Assets" / "Logo Garuda 50 (Only).png"

DATA_PATH = ROOT / "data" / "bookmarks.json"
OUT_DIR = ROOT / "02_Print_Ready"
PREV_DIR = ROOT / "03_Previews"

DPI = 600
MM = DPI / 25.4
TRIM_W, TRIM_H, BLEED = 52.0, 152.0, 3.0

NAVY = base.NAVY
NAVY_DARK = base.NAVY_DARK
GOLD = base.GOLD
GOLD_LIGHT = base.GOLD_LIGHT
RED_DEEP = base.RED_DEEP
WHITE = base.WHITE
IVORY_TEXT = base.IVORY_TEXT
INK = base.INK
SLATE = base.SLATE


def px(mm: float) -> int:
    return round(mm * MM)


def font(name: str, size_mm: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(base.FONTS / name), max(8, px(size_mm)))


def flatten_fabric_lighting(im: Image.Image, strength: float = 0.65) -> Image.Image:
    """
    Remove 3D garment fold shadows and uneven lighting gradients via flat-field YCbCr
    luminance normalization while keeping fine batik/woven motif details 100% crisp.
    """
    if strength <= 0.0:
        return im
    ycbcr = im.convert("YCbCr")
    y_ch, cb, cr = ycbcr.split()
    w, h = im.size
    rad = max(12, int(min(w, h) * 0.28))
    y_bg = y_ch.filter(ImageFilter.GaussianBlur(rad))

    y_px = y_ch.load()
    bg_px = y_bg.load()
    # Compute mean luminance for neutral target exposure
    small_y = list(y_ch.resize((64, 16)).get_flattened_data())
    y_mean = sum(small_y) / max(1, len(small_y))

    y_out = Image.new("L", (w, h))
    o_px = y_out.load()
    for yy in range(h):
        for xx in range(w):
            orig = y_px[xx, yy]
            bg = max(24.0, float(bg_px[xx, yy]))
            corr = orig * (y_mean / bg)
            # Clamp gain smoothly so deep blacks stay rich and highlights never blow out
            corr = max(0.0, min(255.0, orig * (1.0 - strength) + corr * strength))
            o_px[xx, yy] = int(round(corr))

    return Image.merge("YCbCr", (y_out, cb, cr)).convert("RGB")


def extract_pure_textile_strip(ribbon_path: Path, flatten: float = 0.55) -> Image.Image:
    """
    Extract the pure, straight, border-free full-color textile band from a 1360x164
    01_Ribbon_Dividers PNG, apply flat-field fold lighting removal, and enhance clarity.
    """
    im = Image.open(ribbon_path).convert("RGB")
    w, h = im.size
    x0, x1 = int(w * 0.125), int(w * 0.875)
    y0, y1 = int(h * 0.195), int(h * 0.805)
    strip = im.crop((x0, y0, x1, y1))
    strip = flatten_fabric_lighting(strip, strength=flatten)
    strip = ImageEnhance.Color(strip).enhance(1.12)
    strip = ImageEnhance.Contrast(strip).enhance(1.06)
    return strip


def _tile_vertical_column(col_rgb: Image.Image, th: int) -> Image.Image:
    """Seamlessly extend a vertical column to height th with cubic feather overlap."""
    cw, ch = col_rgb.size
    if ch >= th:
        dy = (ch - th) // 2
        return col_rgb.crop((0, dy, cw, dy + th))
    out_rgba = Image.new("RGBA", (cw, th), (0, 0, 0, 255))
    v_ov = min(64, ch // 5)
    y_pos = 0
    first = True
    while y_pos < th:
        seg = col_rgb.convert("RGBA")
        if not first:
            vm = Image.new("L", (1, ch), 255)
            vpx = vm.load()
            for y in range(v_ov):
                t = y / float(v_ov)
                vpx[0, y] = int(round(255 * (t * t * (3.0 - 2.0 * t))))
            seg.putalpha(vm.resize((cw, ch), Image.NEAREST))
        out_rgba.alpha_composite(seg, (0, y_pos))
        y_pos += ch - v_ov
        first = False
    return out_rgba.convert("RGB")


def _roll_vertical(im: Image.Image, shift_y: int) -> Image.Image:
    """Circular vertical shift for natural half-drop offset tiling (no mirror V-seam)."""
    w, h = im.size
    s = shift_y % h
    if s == 0:
        return im
    out = Image.new(im.mode, (w, h))
    out.paste(im.crop((0, h - s, w, h)), (0, 0))
    out.paste(im.crop((0, 0, w, h - s)), (0, s))
    return out


def build_vertical_tapestry(strip_rgb: Image.Image, tw: int, th: int,
                            tile_mode: str = "bookmatch", cols: int = 2) -> Image.Image:
    """
    Rotate the pure seamless textile strip 90° vertically so it flows like a woven sash.
      - tile_mode='bookmatch': symmetrical mirrored columns (ideal for woven stripes & geometric ikat).
      - tile_mode='offset'   : non-mirrored half-drop vertical offset columns (eliminates V-seams on
                               diagonal & organic floral batiks such as Batik Sunda, Betawi, Banten, Bugis).
      - cols=2 or 3          : controls pattern density so large motifs (Sasirangan, Dayak Kutai) stay micro-crisp.
    """
    vert = strip_rgb.transpose(Image.ROTATE_90)
    # Wide silky cosine cross-fade overlap (34% of column width on offset mode -> invisible seam!)
    ov_frac = 0.34 if tile_mode == "offset" else 0.14
    col_w = math.ceil(tw / (cols - ov_frac * (cols - 1))) + 4
    ov = max(20, int(round(col_w * ov_frac)))
    scale = col_w / vert.width
    tile_h = max(1, int(round(vert.height * scale)))
    base_col = vert.resize((col_w, tile_h), Image.LANCZOS)
    full_col = _tile_vertical_column(base_col, th)

    total_w = col_w * cols - ov * (cols - 1)
    comp = Image.new("RGBA", (total_w, th), (0, 0, 0, 255))

    mask_ov = Image.new("L", (col_w, 1), 255)
    mpx = mask_ov.load()
    for x in range(ov):
        t = x / float(ov)
        # Ultra-smooth raised-cosine feather ramp
        s = 0.5 - 0.5 * math.cos(t * math.pi)
        mpx[x, 0] = int(round(255 * s))
    mask_2d = mask_ov.resize((col_w, th), Image.NEAREST)

    for c in range(cols):
        if tile_mode == "bookmatch":
            seg = full_col.transpose(Image.FLIP_LEFT_RIGHT) if (c % 2 == 1) else full_col
        else:
            # Non-mirrored half-drop offset so diagonal motifs flow naturally without any V-seam
            seg = _roll_vertical(full_col, int(c * (tile_h * 0.42)))
        seg_rgba = seg.convert("RGBA")
        if c > 0:
            seg_rgba.putalpha(mask_2d)
        comp.alpha_composite(seg_rgba, (c * (col_w - ov), 0))

    out = comp.convert("RGB")
    if out.width > tw:
        dx = (out.width - tw) // 2
        out = out.crop((dx, 0, dx + tw, th))
    elif out.width < tw:
        out = out.resize((tw, th), Image.LANCZOS)

    out = out.filter(ImageFilter.UnsharpMask(radius=1.6, percent=95, threshold=3))
    return out


def build_direct_garment_tapestry(cfg: dict, tw: int, th: int) -> Image.Image:
    """
    Extract a single continuous, fold-free, seam-free vertical cloth swatch directly
    from the delegate's high-resolution raw garment photograph, optionally deskew
    (rotate), bookmatch symmetrically, and seamlessly tile vertically so woven stripes
    are razor-straight and pleat-free. Zero tiling seams.
    """
    im = Image.open(cfg["path"]).convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = cfg["box"]
    patch = im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))

    if cfg.get("rotate"):
        patch = patch.rotate(float(cfg["rotate"]), resample=Image.BICUBIC, expand=False)
    if cfg.get("inner_box"):
        pw0, ph0 = patch.size
        ix0, iy0, ix1, iy1 = cfg["inner_box"]
        patch = patch.crop((int(pw0 * ix0), int(ph0 * iy0), int(pw0 * ix1), int(ph0 * iy1)))

    patch = flatten_fabric_lighting(patch, strength=cfg.get("flatten", 0.50))
    if cfg.get("multiscale"):
        # Second finer-scale pass removes medium-width 3D shirt-fold shadows while preserving crisp motifs
        ycbcr = patch.convert("YCbCr")
        Y, Cb, Cr = ycbcr.split()
        pw0, ph0 = Y.size
        rad2 = max(12, min(pw0, ph0) // 14)
        st2 = min(0.75, float(cfg.get("flatten", 0.85)) * 0.72)
        blur_Y = Y.filter(ImageFilter.GaussianBlur(radius=rad2))
        y_vals = list(Y.get_flattened_data())
        b_vals = list(blur_Y.get_flattened_data())
        mean_y = sum(y_vals) / max(1, len(y_vals))
        out_y = []
        for yv, bv in zip(y_vals, b_vals):
            ratio = max(0.72, min(1.38, mean_y / max(32.0, float(bv))))
            nv = yv * (1.0 - st2) + (yv * ratio) * st2
            out_y.append(int(max(0, min(255, round(nv)))))
        Y2 = Image.new("L", (pw0, ph0))
        Y2.putdata(out_y)
        patch = Image.merge("YCbCr", (Y2, Cb, Cr)).convert("RGB")
    patch = ImageEnhance.Color(patch).enhance(1.16)
    patch = ImageEnhance.Contrast(patch).enhance(1.08)

    if cfg.get("bookmatch"):
        pw0, ph0 = patch.size
        sym = Image.new("RGB", (pw0 * 2, ph0))
        sym.paste(patch, (0, 0))
        sym.paste(patch.transpose(Image.FLIP_LEFT_RIGHT), (pw0, 0))
        patch = sym

    if cfg.get("tile_y"):
        # Resize width to tw first, then seamlessly tile vertically to th
        scale = tw / float(patch.width)
        tile_h = max(1, int(round(patch.height * scale)))
        base_col = patch.resize((tw, tile_h), Image.LANCZOS)
        out = _tile_vertical_column(base_col, th)
        out = out.filter(ImageFilter.UnsharpMask(radius=1.5, percent=92, threshold=3))
        return out

    # Cover-fit to exact (tw, th) aspect ratio without distortion
    pw, ph = patch.size
    target_ar = tw / float(th)
    src_ar = pw / float(ph)
    if src_ar > target_ar:
        new_w = int(round(ph * target_ar))
        dx = (pw - new_w) // 2
        patch = patch.crop((dx, 0, dx + new_w, ph))
    else:
        new_h = int(round(pw / target_ar))
        dy = (ph - new_h) // 2
        patch = patch.crop((0, dy, pw, dy + new_h))

    out = patch.resize((tw, th), Image.LANCZOS)
    out = out.filter(ImageFilter.UnsharpMask(radius=1.5, percent=92, threshold=3))
    return out


def build_filigree_layer(wm_path: Path, W: int, H: int, tint_rgb: tuple[int, int, int], alpha_scale: float) -> Image.Image:
    wm = Image.open(wm_path).convert("RGBA")
    tw = W
    th = max(1, int(round(wm.height * (tw / wm.width))))
    tile = wm.resize((tw, th), Image.LANCZOS)
    a_tile = tile.split()[3]

    full_a = Image.new("L", (W, H), 0)
    y = 0
    flip = False
    while y < H:
        src_a = a_tile.transpose(Image.FLIP_TOP_BOTTOM) if flip else a_tile
        full_a.paste(src_a, (0, y))
        y += th
        flip = not flip

    scaled_a = full_a.point(lambda v: min(255, int(round(v * alpha_scale))))
    layer = Image.new("RGBA", (W, H), tint_rgb + (255,))
    layer.putalpha(scaled_a)
    return layer


_GARUDA_CACHE: dict[bool, Image.Image] = {}


def load_garuda50_crest(gold_foil: bool = False) -> Image.Image:
    """
    Extract crisp transparent RGBA Garuda 50 emblem (no text) from official asset.
      - gold_foil=False: official full-color Crimson, Gold & Navy emblem (for warm ivory BACK).
      - gold_foil=True : luminous Metallic Champagne-Gold foil finish (for dark jewel silk FRONT).
    """
    if gold_foil in _GARUDA_CACHE:
        return _GARUDA_CACHE[gold_foil]

    im = Image.open(GARUDA_LOGO_PATH).convert("RGB")
    w, h = im.size
    pix = im.load()
    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()

    # Smooth anti-aliased white-background removal (all emblem strokes are rich red/gold/navy)
    for y in range(h):
        for x in range(w):
            r, g, b = pix[x, y]
            lum = (r + g + b) / 3.0
            sat = max(r, g, b) - min(r, g, b)
            if lum >= 246 and sat <= 12:
                apx[x, y] = 0
            elif lum >= 218 and sat <= 24:
                # Feather anti-aliased white edge smoothly
                a_val = int(round(255 * (246.0 - lum) / 28.0))
                apx[x, y] = max(0, min(255, a_val))

    if gold_foil:
        # Preserve original subtle 3D tonal depth mapped onto luminous Anniversary Gold -> Champagne Ivory
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        opx = out.load()
        for y in range(h):
            for x in range(w):
                a = apx[x, y]
                if a == 0:
                    continue
                r, g, b = pix[x, y]
                # Normalized luminance of original emblem (0.15..0.75) -> warm gold sheen
                t = max(0.0, min(1.0, ((r * 0.35 + g * 0.45 + b * 0.20) - 25.0) / 165.0))
                gr = int(round(217 + (252 - 217) * t))
                gg = int(round(168 + (234 - 168) * t))
                gb = int(round(78 + (178 - 78) * t))
                opx[x, y] = (gr, gg, gb, a)
    else:
        out = im.convert("RGBA")
        out.putalpha(alpha)

    bb = out.getbbox()
    if bb:
        out = out.crop(bb)
    _GARUDA_CACHE[gold_foil] = out
    return out


def draw_garuda50_crest(canvas: Image.Image, cx: int, cy: int, is_dark: bool) -> None:
    """
    Place the official Garuda 50 emblem (no text) centered at top crown (y_trim = 11.4 mm),
    flanked by delicate 4-point Garuda stars & gold hairlines.
    """
    crest = load_garuda50_crest(gold_foil=is_dark)
    target_h = px(7.8)
    target_w = max(1, int(round(crest.width * (target_h / crest.height))))
    crest_s = crest.resize((target_w, target_h), Image.LANCZOS)

    x0 = cx - target_w // 2
    y0 = cy - target_h // 2
    if is_dark:
        # Subtle dark drop shadow so gold foil emblem pops crisply over silk & filigree
        sh = Image.new("RGBA", (target_w + 16, target_h + 16), (0, 0, 0, 0))
        sa = crest_s.split()[3].point(lambda v: int(v * 0.55))
        s_bl = Image.new("RGBA", crest_s.size, (6, 10, 16, 255))
        s_bl.putalpha(sa)
        sh.paste(s_bl, (8, 8))
        sh = sh.filter(ImageFilter.GaussianBlur(4))
        canvas.alpha_composite(sh, (x0 - 8, y0 - 6))

    canvas.alpha_composite(crest_s, (x0, y0))

    d = ImageDraw.Draw(canvas)
    star_c = GOLD_LIGHT + (215,) if is_dark else GOLD + (220,)
    half_w = target_w / 2.0
    for side in (-1, 1):
        sx = cx + side * (half_w + px(3.0))
        base.four_point_star(d, sx, cy, px(0.82), star_c)
        lx0 = cx + side * (half_w + px(4.9))
        lx1 = cx + side * px(16.2)
        if (side == 1 and lx1 > lx0) or (side == -1 and lx1 < lx0):
            d.line([(lx0, cy), (lx1, cy)], fill=GOLD + (180,), width=max(1, px(0.15)))


def draw_bookmark_wave_footer(canvas: Image.Image, W: int, H: int, footer_h_mm: float = 12.0) -> None:
    fh = px(footer_h_mm + BLEED)
    y_top = H - fh
    cx = W // 2

    wave_pts = []
    for i in range(61):
        t = i / 60.0
        x = t * W
        dy = math.sin(t * math.pi) * px(1.5)
        wave_pts.append((x, y_top + px(1.6) - dy))

    navy_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    nd = ImageDraw.Draw(navy_layer)
    nd.polygon(wave_pts + [(W, H), (0, H)], fill=NAVY_DARK + (255,))
    nd.line([(x, y - px(0.45)) for x, y in wave_pts], fill=RED_DEEP + (235,), width=max(2, px(0.38)))
    nd.line([(x, y + px(0.05)) for x, y in wave_pts], fill=GOLD + (235,), width=max(2, px(0.26)))
    canvas.alpha_composite(navy_layer)

    d = ImageDraw.Draw(canvas)
    f_ft = font("Montserrat-700.ttf", 1.38)
    txt = "INDONESIA  ·  50th SSEAYP 2027"
    ty = y_top + px(4.6)
    tw = base.draw_tracked(d, cx, ty, txt, f_ft, GOLD_LIGHT, tr=px(0.16), anchor="m")
    for side in (-1, 1):
        base.four_point_star(d, cx + side * (tw / 2 + px(2.3)), ty + px(0.68), px(0.68), GOLD)


def render_front_bookmark(item: dict) -> Image.Image:
    W, H = px(TRIM_W + 2 * BLEED), px(TRIM_H + 2 * BLEED)
    B = BLEED
    cx = W // 2
    def X(mm: float) -> int: return px(mm + B)
    def Y(mm: float) -> int: return px(mm + B)

    silk = tuple(item["silk_rgb"])
    dark_edge = tuple(max(6, int(c * 0.45)) for c in silk)
    mid_silk = tuple(min(255, int(c * 1.18)) for c in silk)

    canvas = base.vertical_gradient(W, H, [
        (0.00, dark_edge),
        (0.18, silk),
        (0.50, mid_silk),
        (0.82, silk),
        (1.00, dark_edge),
    ]).convert("RGBA")

    wm_layer = build_filigree_layer(WM_DIR / item["watermark_file"], W, H, GOLD_LIGHT, alpha_scale=0.34)
    canvas.alpha_composite(wm_layer)

    base.soft_halo(canvas, cx, Y(69.0), px(22.0), px(54.0), tuple(item["accent_rgb"]) + (52,))

    base.draw_gold_corner_frame(canvas, X(4.4), Y(4.4), X(TRIM_W - 4.4), Y(TRIM_H - 4.4),
                                border_rgba=(217, 164, 65, 195), notch_mm=2.4, arm_mm=4.6, border_mm=0.18)

    # Pure minimal top header (no logo on front) + delicate diamond & star flourish
    d = ImageDraw.Draw(canvas)
    f_ey_sz = 1.24
    f_ey = font("Montserrat-700.ttf", f_ey_sz)
    ey_txt = "TEXTILES OF NUSANTARA"
    ey_tr = px(0.32)
    while base.tracked_width(d, ey_txt, f_ey, ey_tr) > px(38.0) and f_ey_sz > 0.92:
        f_ey_sz -= 0.04
        f_ey = font("Montserrat-700.ttf", f_ey_sz)
    base.draw_tracked(d, cx, Y(10.6), ey_txt, f_ey, GOLD_LIGHT, tr=ey_tr, anchor="m")

    ly0 = Y(14.3)
    d.line([(cx - px(13.5), ly0), (cx + px(13.5), ly0)], fill=GOLD + (185,), width=max(1, px(0.15)))
    dr0 = px(0.55)
    d.polygon([(cx, ly0 - dr0), (cx + dr0, ly0), (cx, ly0 + dr0), (cx - dr0, ly0)], fill=GOLD_LIGHT)
    for side in (-1, 1):
        base.four_point_star(d, cx + side * px(15.6), ly0, px(0.75), GOLD_LIGHT + (210,))

    # Taller Hero vertical full-color textile tapestry sash (y = 18.2 .. 116.8 mm -> 98.6 mm tall)
    tx0, ty0, tx1, ty1 = X(10.0), Y(18.2), X(TRIM_W - 10.0), Y(116.8)
    tw, th = tx1 - tx0, ty1 - ty0

    if item.get("direct_crop"):
        tapestry = build_direct_garment_tapestry(item["direct_crop"], tw, th)
    else:
        strip = extract_pure_textile_strip(RIBBON_DIR / item["ribbon_file"], flatten=item.get("flatten", 0.55))
        tapestry = build_vertical_tapestry(
            strip, tw, th,
            tile_mode=item.get("tile_mode", "bookmatch"),
            cols=item.get("cols", 2),
        )

    sh = Image.new("RGBA", (tw + px(4.0), th + px(4.0)), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [px(2.0), px(2.0), px(2.0) + tw - 1, px(2.0) + th - 1],
        radius=px(2.4), fill=(4, 8, 14, 150)
    )
    sh = sh.filter(ImageFilter.GaussianBlur(px(1.2)))
    canvas.alpha_composite(sh, (tx0 - px(2.0), ty0 - px(1.4)))

    t_mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(t_mask).rounded_rectangle([0, 0, tw - 1, th - 1], radius=px(2.2), fill=255)
    tap_rgba = tapestry.convert("RGBA")
    tap_rgba.putalpha(t_mask)
    canvas.alpha_composite(tap_rgba, (tx0, ty0))

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([tx0 - px(0.9), ty0 - px(0.9), tx1 + px(0.9), ty1 + px(0.9)],
                        radius=px(3.0), outline=GOLD + (220,), width=max(2, px(0.24)))
    d.rounded_rectangle([tx0, ty0, tx1, ty1],
                        radius=px(2.2), outline=GOLD_LIGHT + (240,), width=max(2, px(0.18)))

    dr = px(1.05)
    for cy_d in (ty0 - px(0.9), ty1 + px(0.9)):
        d.polygon([(cx, cy_d - dr), (cx + dr, cy_d), (cx, cy_d + dr), (cx - dr, cy_d)],
                  fill=RED_DEEP, outline=GOLD_LIGHT)

    # Bottom title plinth (clean minimal — no logo, no 'Guardians of Nusantara' on front)
    base.soft_halo(canvas, cx, Y(132.0), px(20.0), px(10.0), (8, 12, 18, 145))

    d = ImageDraw.Draw(canvas)
    title = item["wastra_name"].upper()
    f_sz = 5.6
    f_title = font("BebasNeue-Regular.ttf", f_sz)
    tr_t = px(0.32)
    while base.tracked_width(d, title, f_title, tr_t) > px(39.0) and f_sz > 3.6:
        f_sz -= 0.2
        f_title = font("BebasNeue-Regular.ttf", f_sz)

    ty = Y(126.4)
    tbb = d.textbbox((0, 0), title, font=f_title)
    th_px = tbb[3] - tbb[1]
    base.draw_tracked(d, cx, ty, title, f_title, IVORY_TEXT, tr=tr_t, anchor="m")

    prov = item.get("subtitle_front", f"{item['province'].upper()}  ·  INDONESIA")
    f_psz = 1.28
    f_prov = font("Montserrat-700.ttf", f_psz)
    tr_p = px(0.22)
    while base.tracked_width(d, prov, f_prov, tr_p) > px(39.5) and f_psz > 0.95:
        f_psz -= 0.05
        f_prov = font("Montserrat-700.ttf", f_psz)

    py = ty + th_px + px(2.4)
    base.draw_tracked(d, cx, py, prov, f_prov, GOLD_LIGHT, tr=tr_p, anchor="m")

    ly = py + px(4.2)
    d.line([(cx - px(14.0), ly), (cx + px(14.0), ly)], fill=GOLD + (205,), width=max(1, px(0.16)))
    dr_s = px(0.58)
    d.polygon([(cx, ly - dr_s), (cx + dr_s, ly), (cx, ly + dr_s), (cx - dr_s, ly)], fill=GOLD_LIGHT)

    return canvas


def render_back_bookmark(item: dict) -> Image.Image:
    W, H = px(TRIM_W + 2 * BLEED), px(TRIM_H + 2 * BLEED)
    B = BLEED
    cx = W // 2
    def X(mm: float) -> int: return px(mm + B)
    def Y(mm: float) -> int: return px(mm + B)

    silk = tuple(item["silk_rgb"])
    top_tint = tuple(int(silk[i] * 0.08 + 250 * 0.92) for i in range(3))
    canvas = base.vertical_gradient(W, H, [
        (0.0, top_tint),
        (0.42, (250, 251, 253)),
        (1.0, (252, 249, 244)),
    ]).convert("RGBA")

    wm_layer = build_filigree_layer(WM_DIR / item["watermark_file"], W, H, NAVY, alpha_scale=0.11)
    canvas.alpha_composite(wm_layer)

    base.draw_subtle_astrolabe(canvas, cx, Y(64.0), radius_mm=16.5, color=NAVY, alpha=22)

    base.draw_gold_corner_frame(canvas, X(4.6), Y(4.6), X(TRIM_W - 4.6), Y(TRIM_H - 14.5),
                                border_rgba=(217, 164, 65, 168), notch_mm=2.2, arm_mm=4.4, border_mm=0.15)

    draw_garuda50_crest(canvas, cx, Y(11.4), is_dark=False)

    d = ImageDraw.Draw(canvas)
    base.draw_tracked(d, cx, Y(19.2), "THE GUARDIANS OF NUSANTARA",
                      font("Montserrat-700.ttf", 1.18), SLATE, tr=px(0.32), anchor="m")

    # Miniature authentic 3x1-Feed Batik Ribbon emblem
    rib = Image.open(RIBBON_DIR / item["ribbon_file"]).convert("RGBA")
    rw = px(37.5)
    rh = max(1, int(round(rib.height * (rw / rib.width))))
    rib_y = Y(24.0)
    if item.get("sync_back_ribbon") and item.get("direct_crop"):
        # Sync miniature back ribbon pill directly with the front direct_crop textile
        pill_w = int(round(rw * 0.86))
        pill_h = int(round(rh * 0.68))
        px0 = cx - pill_w // 2
        py0 = rib_y + (rh - pill_h) // 2
        tap_horiz = build_direct_garment_tapestry(item["direct_crop"], pill_h, pill_w).transpose(Image.ROTATE_270)
        pmask = Image.new("L", (pill_w, pill_h), 0)
        ImageDraw.Draw(pmask).rounded_rectangle([0, 0, pill_w - 1, pill_h - 1], radius=pill_h // 2, fill=255)
        pill_rgba = tap_horiz.convert("RGBA")
        pill_rgba.putalpha(pmask)
        canvas.alpha_composite(pill_rgba, (px0, py0))
        rd = ImageDraw.Draw(canvas)
        rd.rounded_rectangle([px0, py0, px0 + pill_w - 1, py0 + pill_h - 1],
                             radius=pill_h // 2, outline=GOLD + (235,), width=max(2, px(0.22)))
        cy_r = py0 + pill_h // 2
        dr_r = px(0.62)
        for side in (-1, 1):
            dx_r = cx + side * (pill_w // 2 + px(1.8))
            rd.polygon([(dx_r, cy_r - dr_r), (dx_r + dr_r, cy_r), (dx_r, cy_r + dr_r), (dx_r - dr_r, cy_r)], fill=NAVY)
    else:
        rib_s = rib.resize((rw, rh), Image.LANCZOS)
        canvas.alpha_composite(rib_s, (cx - rw // 2, rib_y))

    d = ImageDraw.Draw(canvas)
    title = item["wastra_name"].upper()
    f_sz = 5.6
    f_t = font("BebasNeue-Regular.ttf", f_sz)
    tr_t = px(0.32)
    while base.tracked_width(d, title, f_t, tr_t) > px(38.5) and f_sz > 3.8:
        f_sz -= 0.2
        f_t = font("BebasNeue-Regular.ttf", f_sz)

    ty = rib_y + rh + px(4.2)
    base.draw_tracked(d, cx, ty, title, f_t, NAVY, tr=tr_t, anchor="m")
    tbb = d.textbbox((0, 0), title, font=f_t)
    th_px = tbb[3] - tbb[1]

    prov_txt = item["province"].upper()
    f_p = font("Montserrat-700.ttf", 1.44)
    ly = ty + th_px + px(2.6)
    pw = base.draw_tracked(d, cx, ly, prov_txt, f_p, RED_DEEP, tr=px(0.28), anchor="m")
    lcy = ly + px(0.70)
    for side in (-1, 1):
        lx0 = cx + side * (pw / 2 + px(2.0))
        d.line([(lx0, lcy), (lx0 + side * px(5.2), lcy)], fill=GOLD + (215,), width=max(1, px(0.15)))

    f_m_sz = 1.16
    f_m = font("Montserrat-600.ttf", f_m_sz)
    meta_txt = item["craft_tag"]
    while base.tracked_width(d, meta_txt, f_m, px(0.14)) > px(39.0) and f_m_sz > 0.88:
        f_m_sz -= 0.04
        f_m = font("Montserrat-600.ttf", f_m_sz)
    meta_y = ly + px(3.8)
    base.draw_tracked(d, cx, meta_y, meta_txt, f_m, SLATE, tr=px(0.14), anchor="m")

    div_y = meta_y + px(5.2)
    d.line([(cx - px(14.5), div_y), (cx + px(14.5), div_y)], fill=GOLD + (215,), width=max(1, px(0.16)))
    dr = px(0.62)
    d.polygon([(cx, div_y - dr), (cx + dr, div_y), (cx, div_y + dr), (cx - dr, div_y)], fill=RED_DEEP)

    f_q = font("PlayfairDisplay-Italic-700.ttf", 2.02)
    q_lines = base.wrap_text(d, item["quote"], f_q, px(37.5))
    qy = div_y + px(4.8)
    for ql in q_lines:
        base.draw_tracked(d, cx, qy, ql, f_q, NAVY, tr=0.0, anchor="m")
        qy += px(3.55)

    f_s = font("Montserrat-500.ttf", 1.72)
    s_lines = base.wrap_text(d, item["story"], f_s, px(37.5))
    sy = qy + px(3.2)
    for sl in s_lines:
        base.draw_tracked(d, cx, sy, sl, f_s, INK, tr=px(0.02), anchor="m")
        sy += px(3.25)

    # Clean keepsake line above footer (no edition numbering)
    note_y = Y(130.5)
    d.line([(cx - px(12.5), note_y), (cx + px(12.5), note_y)], fill=GOLD + (165,), width=max(1, px(0.13)))
    base.draw_tracked(d, cx, note_y + px(1.8), "CULTURAL EXCHANGE KEEPSAKE",
                      font("Montserrat-600.ttf", 0.92), SLATE, tr=px(0.26), anchor="m")

    draw_bookmark_wave_footer(canvas, W, H, footer_h_mm=12.0)
    return canvas


def trim_and_round_mockup(im: Image.Image, scale: float = 0.34, punch_hole: bool = False) -> Image.Image:
    b_px = px(BLEED)
    trimmed = im.crop((b_px, b_px, im.width - b_px, im.height - b_px))
    rw, rh = int(trimmed.width * scale), int(trimmed.height * scale)
    s_im = trimmed.resize((rw, rh), Image.LANCZOS).convert("RGBA")

    mask = Image.new("L", (rw, rh), 0)
    md = ImageDraw.Draw(mask)
    rad = max(4, int(px(3.0) * scale))
    md.rounded_rectangle([0, 0, rw - 1, rh - 1], radius=rad, fill=255)
    if punch_hole:
        hx = rw // 2
        hy = int(px(11.5) * scale)
        hr = max(4, int(px(2.0) * scale))
        md.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=0)
    s_im.putalpha(mask)
    return s_im


def save_studio_preview(fr: Image.Image, bk: Image.Image, slug: str, idx: int) -> Path:
    f2 = trim_and_round_mockup(fr, scale=0.34, punch_hole=False)
    b2 = trim_and_round_mockup(bk, scale=0.34, punch_hole=False)
    pad, gap = 54, 48
    bg = Image.new("RGBA", (pad * 2 + f2.width + gap + b2.width, pad * 2 + f2.height + 54), (16, 26, 40, 255))

    def paste_sh(im: Image.Image, x: int, y: int):
        sh = Image.new("RGBA", (im.width + 48, im.height + 48), (0, 0, 0, 0))
        a = im.split()[3].point(lambda v: int(v * 0.55))
        black = Image.new("RGBA", im.size, (0, 0, 0, 255))
        black.putalpha(a)
        sh.paste(black, (24, 24))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        bg.alpha_composite(sh, (x - 24, y - 16))
        bg.alpha_composite(im, (x, y))

    paste_sh(f2, pad, pad)
    paste_sh(b2, pad + f2.width + gap, pad)

    d = ImageDraw.Draw(bg)
    f_lbl = ImageFont.truetype(str(base.FONTS / "Montserrat-600.ttf"), 15)
    for lbl, x_c in (("FRONT  ·  52 × 152 MM", pad + f2.width // 2),
                     ("BACK  ·  TEXTILE HERITAGE", pad + f2.width + gap + b2.width // 2)):
        tb = d.textbbox((0, 0), lbl, font=f_lbl)
        d.text((x_c - (tb[2] - tb[0]) // 2, pad + f2.height + 20), lbl, font=f_lbl, fill=(217, 198, 152))

    p = PREV_DIR / f"Bookmark_{idx:02d}_{slug}_preview.jpg"
    bg.convert("RGB").save(p, quality=92)
    return p


def build_overview_sheet(images: list[Image.Image], side_name: str) -> Path:
    """Balanced centered gallery contact sheet: 11 top + 10 bottom for 21 cards (or 10+10 for 20)."""
    n = len(images)
    row_counts = [11, 10] if n == 21 else ([10, n - 10] if n > 10 else [n])
    max_cols = max(row_counts)
    sample = trim_and_round_mockup(images[0], scale=0.20, punch_hole=False)
    tw, th = sample.size
    pad_x, pad_y, hdr = 20, 26, 92
    sheet_w = max_cols * tw + (max_cols + 1) * pad_x
    sheet_h = hdr + len(row_counts) * th + (len(row_counts) + 1) * pad_y
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (12, 22, 36, 255))
    d = ImageDraw.Draw(sheet)
    f_hdr = ImageFont.truetype(str(base.FONTS / "BebasNeue-Regular.ttf"), 52)
    title = f"COLLECTOR BOOKMARK SERIES  ·  TEXTILES OF NUSANTARA ({n} EDITIONS)  ·  {side_name} OVERVIEW"
    tb = d.textbbox((0, 0), title, font=f_hdr)
    d.text(((sheet_w - (tb[2] - tb[0])) // 2, 22), title, font=f_hdr, fill=GOLD)

    idx = 0
    for r, rc in enumerate(row_counts):
        row_w = rc * tw + (rc - 1) * pad_x
        x_start = (sheet_w - row_w) // 2
        y = hdr + pad_y + r * (th + pad_y)
        for c in range(rc):
            mk = trim_and_round_mockup(images[idx], scale=0.20, punch_hole=False)
            sh = Image.new("RGBA", (tw + 24, th + 24), (0, 0, 0, 0))
            a = mk.split()[3].point(lambda v: int(v * 0.50))
            bl = Image.new("RGBA", mk.size, (0, 0, 0, 255))
            bl.putalpha(a)
            sh.paste(bl, (12, 12))
            sh = sh.filter(ImageFilter.GaussianBlur(7))
            sheet.alpha_composite(sh, (x_start + c * (tw + pad_x) - 12, y - 8))
            sheet.alpha_composite(mk, (x_start + c * (tw + pad_x), y))
            idx += 1

    p = PREV_DIR / f"Overview_{side_name}_All_{n}_Bookmarks.jpg"
    sheet.convert("RGB").save(p, quality=92)
    return p


def build_a3plus_duplex_imposition(fronts: list[Image.Image], backs: list[Image.Image]) -> tuple[Path, Path]:
    """
    Build print-shop-ready A3+ (320 x 480 mm) 10-Up Duplex Imposition PDF @ 300 DPI:
      - 5 columns x 2 rows per sheet (each card 58 x 158 mm with 3mm bleed -> 52 x 152 mm trim)
      - Exact outer trim crop marks outside the bleed zone
      - Column-mirrored BACK sheets (col 4..0) for standard Long-Edge Flip duplex printing
      - Sheet 1: #01–#10 | Sheet 2: #11–#20 | Sheet 3: #21 National Edition x 10 copies (zero wasted paper!)
    """
    IMP_DPI = 300
    M = IMP_DPI / 25.4
    def ipx(mm: float) -> int: return round(mm * M)

    SW, SH = ipx(320.0), ipx(480.0)
    CW, CH = ipx(TRIM_W + 2 * BLEED), ipx(TRIM_H + 2 * BLEED)  # 58 x 158 mm
    B = ipx(BLEED)
    COLS, ROWS = 5, 2
    grid_w, grid_h = COLS * CW, ROWS * CH
    ox = (SW - grid_w) // 2
    oy = (SH - grid_h) // 2

    # Group into 3 sheets of 10 cards (Sheet 3 fills 10 copies of #21 National Edition if len==21)
    batches: list[tuple[str, list[Image.Image], list[Image.Image]]] = []
    if len(fronts) >= 10:
        batches.append(("SHEET 1 (EDITIONS 01–10)", fronts[0:10], backs[0:10]))
    if len(fronts) >= 20:
        batches.append(("SHEET 2 (EDITIONS 11–20)", fronts[10:20], backs[10:20]))
    if len(fronts) == 21:
        batches.append(("SHEET 3 (NATIONAL EDITION × 10)", [fronts[20]] * 10, [backs[20]] * 10))

    f_hdr = ImageFont.truetype(str(base.FONTS / "Montserrat-600.ttf"), 24)

    def render_sheet(cards: list[Image.Image], label: str, mirror_cols: bool) -> Image.Image:
        sheet = Image.new("RGB", (SW, SH), WHITE)
        for i, card in enumerate(cards):
            r, c = divmod(i, COLS)
            col_draw = (COLS - 1 - c) if mirror_cols else c
            x = ox + col_draw * CW
            y = oy + r * CH
            sheet.paste(card.resize((CW, CH), Image.LANCZOS), (x, y))

        d = ImageDraw.Draw(sheet)
        # Draw crisp black trim crop marks strictly OUTSIDE the bleed perimeter
        mark_len = ipx(6.0)
        gap = ipx(2.0)
        # Vertical cut lines (each card's left & right trim lines = x + B and x + CW - B)
        vx_positions = []
        for c in range(COLS):
            vx_positions.append(ox + c * CW + B)
            vx_positions.append(ox + (c + 1) * CW - B)
        for vx in vx_positions:
            d.line([(vx, oy - gap - mark_len), (vx, oy - gap)], fill=(0, 0, 0), width=2)
            d.line([(vx, oy + grid_h + gap), (vx, oy + grid_h + gap + mark_len)], fill=(0, 0, 0), width=2)

        # Horizontal cut lines (each row's top & bottom trim lines)
        hy_positions = []
        for r in range(ROWS):
            hy_positions.append(oy + r * CH + B)
            hy_positions.append(oy + (r + 1) * CH - B)
        for hy in hy_positions:
            d.line([(ox - gap - mark_len, hy), (ox - gap, hy)], fill=(0, 0, 0), width=2)
            d.line([(ox + grid_w + gap, hy), (ox + grid_w + gap + mark_len, hy)], fill=(0, 0, 0), width=2)

        # Sheet identification slug in safe outer margin
        slug = f"TEXTILES OF NUSANTARA  ·  A3+ 320×480mm (10-UP · TRIM 52×152mm · +3mm BLEED · LONG-EDGE FLIP)  ·  {label}"
        tb = d.textbbox((0, 0), slug, font=f_hdr)
        d.text(((SW - (tb[2] - tb[0])) // 2, ipx(14.0)), slug, font=f_hdr, fill=(70, 80, 95))
        return sheet

    pdf_pages: list[Image.Image] = []
    sheet1_pair = None
    for title, f_list, b_list in batches:
        sf = render_sheet(f_list, f"{title} — FRONT", mirror_cols=False)
        sb = render_sheet(b_list, f"{title} — BACK (MIRRORED FOR DUPLEX)", mirror_cols=True)
        pdf_pages += [sf, sb]
        if sheet1_pair is None:
            sheet1_pair = (sf, sb)

    pdf_p = OUT_DIR / "Bookmark_Imposition_A3Plus_Duplex_300dpi.pdf"
    pdf_pages[0].save(pdf_p, save_all=True, append_images=pdf_pages[1:], resolution=IMP_DPI)

    # Save side-by-side preview of Sheet 1 Front & Back
    s = 0.28
    sf_s = sheet1_pair[0].resize((int(SW * s), int(SH * s)), Image.LANCZOS)
    sb_s = sheet1_pair[1].resize((int(SW * s), int(SH * s)), Image.LANCZOS)
    pad, gap = 36, 36
    prev = Image.new("RGB", (pad * 2 + sf_s.width * 2 + gap, pad * 2 + sf_s.height + 40), (16, 26, 40))
    prev.paste(sf_s, (pad, pad))
    prev.paste(sb_s, (pad + sf_s.width + gap, pad))
    pd = ImageDraw.Draw(prev)
    fl = ImageFont.truetype(str(base.FONTS / "Montserrat-600.ttf"), 18)
    for lbl, xc in (("A3+ SHEET 1 · FRONT (EDITIONS 01–10)", pad + sf_s.width // 2),
                    ("A3+ SHEET 1 · BACK (COLUMN-MIRRORED FOR LONG-EDGE DUPLEX)", pad + sf_s.width + gap + sb_s.width // 2)):
        tb = pd.textbbox((0, 0), lbl, font=fl)
        pd.text((xc - (tb[2] - tb[0]) // 2, pad + sf_s.height + 12), lbl, font=fl, fill=(217, 198, 152))
    prev_p = PREV_DIR / "Imposition_A3Plus_Sheet1_Preview.jpg"
    prev.save(prev_p, quality=90)
    return pdf_p, prev_p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slugs", default="", help="Comma-separated partial slug filter")
    args = ap.parse_args()

    items = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PREV_DIR.mkdir(parents=True, exist_ok=True)

    filt = [s.strip().lower() for s in args.slugs.split(",") if s.strip()]

    # Clean stale print/preview files on full batch render
    if not filt:
        for old in OUT_DIR.glob("Bookmark_*.png"):
            old.unlink()
        for old in OUT_DIR.glob("Bookmark_Set_*.pdf"):
            old.unlink()
        for old in PREV_DIR.glob("Bookmark_*.jpg"):
            old.unlink()
        for old in PREV_DIR.glob("Overview_*_Bookmarks.jpg"):
            old.unlink()

    pages, fronts, backs = [], [], []
    for idx, item in enumerate(items, 1):
        if filt and not any(f in item["slug"].lower() for f in filt):
            continue
        fr = render_front_bookmark(item).convert("RGB")
        bk = render_back_bookmark(item).convert("RGB")
        fr_p = OUT_DIR / f"Bookmark_{idx:02d}_{item['slug']}_FRONT_58x158mm_600dpi.png"
        bk_p = OUT_DIR / f"Bookmark_{idx:02d}_{item['slug']}_BACK_58x158mm_600dpi.png"
        fr.save(fr_p, dpi=(DPI, DPI))
        bk.save(bk_p, dpi=(DPI, DPI))
        save_studio_preview(fr, bk, item["slug"], idx)
        pages += [fr, bk]
        fronts.append(fr)
        backs.append(bk)
        print(f"[{idx:02d}/{len(items)}] rendered {item['slug']} ({item.get('tile_mode','bookmatch')}, cols={item.get('cols',2)})")

    if pages and not filt:
        pdf_path = OUT_DIR / f"Bookmark_Set_Textiles_of_Nusantara_All_{len(items)}_600dpi.pdf"
        pages[0].save(pdf_path, save_all=True, append_images=pages[1:], resolution=DPI)
        ov_f = build_overview_sheet(fronts, "FRONT")
        ov_b = build_overview_sheet(backs, "BACK")
        imp_pdf, imp_prev = build_a3plus_duplex_imposition(fronts, backs)
        print("Saved Single Duplex PDF:", pdf_path.name)
        print("Saved A3+ Imposition PDF:", imp_pdf.name, "| Preview:", imp_prev.name)
        print("Saved Overviews:", ov_f.name, "|", ov_b.name)


if __name__ == "__main__":
    main()
