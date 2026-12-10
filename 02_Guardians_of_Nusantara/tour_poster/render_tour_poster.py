"""
GARUDA 50 CIPY SSEAYP 2027 — "THE GUARDIANS OF NUSANTARA" Virtual Tour Poster Engine
Bespoke Editorial Print & Fine-Art Cartography Edition
100% aligned with Brand Guideline Garuda 50 CIPY SSEAYP 2027 & Master Standard v2.

Outputs (native 2x Ultra-HD):
  1. outputs/00_Campaign_Posters/The_Guardians_of_Nusantara_Tour_Feed_2160x2880.png   (3:4 IG Feed)
  2. outputs/00_Campaign_Posters/The_Guardians_of_Nusantara_Tour_Story_2160x3840.png  (9:16 IG Story)
"""

import math
import random
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from render_delegate import (  # noqa: E402
    GOLD,
    NAVY,
    NAVY_DARK,
    RED,
    RED_DEEP,
    SLATE,
    WHITE,
    draw_official_logo_header,
    draw_social_pill,
    draw_tracked_text,
    font,
    load_img,
    make_enamel_crimson_ribbon,
    make_mist_canvas,
    paste_soft_shadow,
    resize_h,
    resize_w,
    set_opacity,
    soft_halo,
    _cap_bbox_metrics,
)

TOUR_DIR = Path(__file__).resolve().parent
MAP_SRC = TOUR_DIR / "assets" / "indonesia_location_map.png"
OUT_DIR = BASE_DIR / "outputs" / "00_Campaign_Posters"
OUT_DIR.mkdir(parents=True, exist_ok=True)

S = 2  # Native 2x Ultra-HD

# Refined editorial ink palette (warm archival paper & diplomatic inks)
BRONZE_SLATE = (118, 102, 78, 255)
INK_MUTED = (62, 78, 96, 255)
GOLD_WARM = (196, 146, 52, 255)
ALABASTER = (253, 251, 247, 246)
HAIRLINE_WARM = (224, 214, 196, 148)


def sc(v: float) -> int:
    return int(round(v * S))


# Exact Wikimedia Indonesia_location_map.svg equirectangular geographic bounds
MAP_LON_MIN, MAP_LON_MAX = 94.5, 141.5
MAP_LAT_MAX, MAP_LAT_MIN = 6.5, -11.5

# Official 20-Province Publication Schedule (10–15 December 2026, East-to-West)
# Tuple: (stop_no, province_en, date_key, day_label, slot_en, tz_label, lat, lon, pin_dx_1x, pin_dy_1x)
TOUR_STOPS = [
    # DEC 10 (THU) — Eastern Archipelago
    (1,  "PAPUA",              "DEC 10", "THU", "Midday",    "WIT",  -3.60, 138.60,  0,   0),
    (2,  "NORTH MALUKU",       "DEC 10", "THU", "Evening",   "WIT",   1.10, 127.85,  0,   0),
    (3,  "EAST NUSA TENGGARA", "DEC 10", "THU", "Evening",   "WITA", -9.60, 122.20,  0,   0),
    # DEC 11 (FRI) — Sulawesi
    (4,  "SOUTH SULAWESI",     "DEC 11", "FRI", "Morning",   "WITA", -4.60, 119.85, -4,   4),
    (5,  "SOUTHEAST SULAWESI", "DEC 11", "FRI", "Midday",    "WITA", -4.15, 122.15,  5,   2),
    (6,  "WEST SULAWESI",      "DEC 11", "FRI", "Evening",   "WITA", -2.60, 119.15, -3,  -4),
    # DEC 12 (SAT) — Kalimantan
    (7,  "SOUTH KALIMANTAN",   "DEC 12", "SAT", "Morning",   "WITA", -3.10, 115.35,  4,   4),
    (8,  "EAST KALIMANTAN",    "DEC 12", "SAT", "Midday",    "WITA",  0.30, 116.55,  4,  -3),
    (9,  "CENTRAL KALIMANTAN", "DEC 12", "SAT", "Evening",   "WIB",  -1.65, 113.45, -3,  -2),
    # DEC 13 (SUN) — Java
    (10, "EAST JAVA",          "DEC 13", "SUN", "Morning",   "WIB",  -7.65, 112.60,  0,   2),
    (11, "WEST JAVA",          "DEC 13", "SUN", "Midday",    "WIB",  -7.00, 107.65,  8,   8),
    (12, "BANTEN",             "DEC 13", "SUN", "Afternoon", "WIB",  -6.45, 106.05, -9,   8),
    (13, "JAKARTA",            "DEC 13", "SUN", "Evening",   "WIB",  -6.18, 106.85,  4, -10),
    # DEC 14 (MON) — Southern Sumatra
    (14, "LAMPUNG",            "DEC 14", "MON", "Morning",   "WIB",  -4.95, 105.10,  2,  -1),
    (15, "SOUTH SUMATRA",      "DEC 14", "MON", "Midday",    "WIB",  -3.15, 104.10,  4,  -2),
    (16, "BENGKULU",           "DEC 14", "MON", "Evening",   "WIB",  -3.75, 102.30, -8,   4),
    # DEC 15 (TUE) — Northern Sumatra (Grand Finale)
    (17, "JAMBI",              "DEC 15", "TUE", "Morning",   "WIB",  -1.60, 102.70, -2,   2),
    (18, "RIAU ISLANDS",       "DEC 15", "TUE", "Midday",    "WIB",   0.85, 104.45,  5,  -4),
    (19, "NORTH SUMATRA",      "DEC 15", "TUE", "Afternoon", "WIB",   2.25,  99.00,  0,   0),
    (20, "ACEH",               "DEC 15", "TUE", "Evening",   "WIB",   4.65,  96.65,  0,   0),
]

DAYS_META = [
    ("DEC 10", "THU", "EASTERN ARCHIPELAGO"),
    ("DEC 11", "FRI", "SULAWESI"),
    ("DEC 12", "SAT", "KALIMANTAN"),
    ("DEC 13", "SUN", "JAVA"),
    ("DEC 14", "MON", "SOUTHERN SUMATRA"),
    ("DEC 15", "TUE", "NORTHERN SUMATRA"),
]


def apply_tactile_cotton_paper(canvas: Image.Image, strength: float = 0.028) -> Image.Image:
    """Apply subtle warm archival cotton paper warmth & ultra-fine 300gsm print grain."""
    W, H = canvas.size
    # Gentle warm alabaster atmospheric wash (removes sterile cold digital grey feel)
    warm_wash = Image.new("RGBA", (W, H), (252, 248, 240, 34))
    canvas.alpha_composite(warm_wash)

    # Fast deterministic fine-fiber paper grain (256x256 seamless tile)
    rng = random.Random(202750)
    ts = 256
    tile = Image.new("RGBA", (ts, ts), (128, 128, 128, 0))
    tpx = tile.load()
    alpha_val = max(4, int(255 * strength))
    for y in range(ts):
        for x in range(ts):
            v = rng.randint(108, 148)
            # Subtle warm cotton fiber tint
            tpx[x, y] = (v, max(0, v - 2), max(0, v - 6), alpha_val)

    grain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for ty in range(0, H, ts):
        for tx in range(0, W, ts):
            grain.paste(tile, (tx, ty))
    canvas.alpha_composite(grain)
    return canvas


def build_nautical_bathymetry(indo_full: Image.Image, target_w: int) -> tuple[Image.Image, int, int]:
    """
    Generate authentic cartographic coastal bathymetry contours (200m / 1000m / 3000m isobaths +
    subtle Sunda/Sahul continental shelf wash) directly from the real Indonesian coastline mask.
    """
    w0, h0 = indo_full.size
    pad0 = 140
    pw, ph = w0 + pad0 * 2, h0 + pad0 * 2
    padded = Image.new("L", (pw, ph), 0)
    padded.paste(indo_full, (pad0, pad0))

    bathy = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))

    # 1. Whisper-soft continental shelf glow (Sunda & Sahul shallow seas)
    shelf_blur = padded.filter(ImageFilter.GaussianBlur(radius=20))
    shelf_mask = shelf_blur.point(lambda p: 255 if p >= 72 else 0).filter(ImageFilter.GaussianBlur(radius=9))
    shelf_alpha = shelf_mask.point(lambda p: int(p * 0.105))
    shelf_layer = Image.new("RGBA", (pw, ph), (112, 162, 198, 255))
    shelf_layer.putalpha(shelf_alpha)
    bathy.alpha_composite(shelf_layer)

    # 2. Three progressive organic nautical bathymetry contour rings (isobaths)
    rings = [
        (11, 92, (42, 92, 134), 86),   # Inner continental shelf contour
        (26, 60, (62, 110, 146), 60),  # Mid-depth maritime contour
        (46, 40, (86, 128, 160), 40),  # Outer deep-ocean bathymetry ripple
    ]
    for blur_r, thresh, rgb, alpha_peak in rings:
        sm = padded.filter(ImageFilter.GaussianBlur(radius=blur_r))
        bin_m = sm.point(lambda p, th=thresh: 255 if p >= th else 0)
        edge = ImageChops.subtract(bin_m.filter(ImageFilter.MaxFilter(3)), bin_m)
        edge = edge.filter(ImageFilter.GaussianBlur(radius=0.6))
        ea = edge.point(lambda p, ap=alpha_peak: int(p * ap / 255))
        ring_img = Image.new("RGBA", (pw, ph), (*rgb, 255))
        ring_img.putalpha(ea)
        bathy.alpha_composite(ring_img)

    # Softly fade outer top/bottom margins of bathymetry so contours never intrude on header or schedule card
    v_fade = Image.new("L", (1, ph), 255)
    vpx = v_fade.load()
    fade_band = int(pad0 * 0.92)
    for y in range(ph):
        if y < fade_band:
            t = y / max(1, fade_band)
            vpx[0, y] = int(255 * (t * t * (3.0 - 2.0 * t)))
        elif y > ph - fade_band:
            t = (ph - 1 - y) / max(1, fade_band)
            vpx[0, y] = int(255 * (t * t * (3.0 - 2.0 * t)))
    b_a = ImageChops.multiply(bathy.split()[3], v_fade.resize((pw, ph), Image.Resampling.NEAREST))
    bathy.putalpha(b_a)

    scale_f = target_w / w0
    out_w = int(round(pw * scale_f))
    out_h = int(round(ph * scale_f))
    pad_x = int(round(pad0 * scale_f))
    pad_y = int(round(pad0 * scale_f))
    return bathy.resize((out_w, out_h), Image.Resampling.LANCZOS), pad_x, pad_y


def build_clean_indonesia_silhouette(target_w: int) -> tuple[Image.Image, Image.Image, int, int]:
    """
    Extract 100% pure Indonesian archipelago ONLY from Wikimedia Indonesia_location_map.png
    (excluding ocean, Malaysia, Brunei, PNG, Timor-Leste, Australia), rendered in luxury Deep Navy
    with delicate Anniversary-Gold internal provincial borders, subtle coastline rim, and authentic
    nautical bathymetry contours.
    """
    im = Image.open(MAP_SRC).convert("RGB")
    w0, h0 = im.size
    px = im.load()

    land_mask = Image.new("L", (w0, h0), 0)
    lpx = land_mask.load()
    border_mask = Image.new("L", (w0, h0), 0)
    bpx = border_mask.load()

    for y in range(h0):
        for x in range(w0):
            r, g, b = px[x, y]
            if r >= 235 and g >= 232 and b <= 232 and (r - b) >= 14:
                lpx[x, y] = 255
            elif r < 155 and g < 155 and b < 155 and abs(r - b) <= 22:
                bpx[x, y] = 255

    land_dil = land_mask.filter(ImageFilter.MaxFilter(7))
    ldpx = land_dil.load()
    indo_full = Image.new("L", (w0, h0), 0)
    ifpx = indo_full.load()
    indo_inner_borders = Image.new("L", (w0, h0), 0)
    ibpx = indo_inner_borders.load()

    for y in range(h0):
        for x in range(w0):
            if lpx[x, y] > 0:
                ifpx[x, y] = 255
            elif bpx[x, y] > 0 and ldpx[x, y] > 0:
                hits = 0
                for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w0 and 0 <= ny < h0 and lpx[nx, ny] > 0:
                        hits += 1
                if hits >= 2:
                    ifpx[x, y] = 255
                    ibpx[x, y] = 255

    indo_full = indo_full.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    bathy_img, b_padx, b_pady = build_nautical_bathymetry(indo_full, target_w=target_w)

    # Rich oceanic Deep-Navy vertical gradient (#194C77 -> #0D2D49)
    grad = Image.new("RGBA", (1, h0), (0, 0, 0, 0))
    gpx = grad.load()
    for y in range(h0):
        t = y / max(1, h0 - 1)
        r = int(round(25 + (13 - 25) * t))
        g = int(round(76 + (45 - 76) * t))
        b = int(round(119 + (73 - 119) * t))
        gpx[0, y] = (r, g, b, 255)
    map_rgba = grad.resize((w0, h0), Image.Resampling.NEAREST)

    # Delicate Anniversary-Gold internal provincial borders inside the islands
    gold_lines = Image.new("RGBA", (w0, h0), (235, 198, 118, 120))
    gold_lines.putalpha(indo_inner_borders.point(lambda p: int(p * 0.40)))
    map_rgba.alpha_composite(gold_lines)

    # Fine gold coastline halo
    coast_outer = indo_full.filter(ImageFilter.MaxFilter(5))
    c_px = coast_outer.load()
    f_px = indo_full.load()
    rim = Image.new("L", (w0, h0), 0)
    rpx = rim.load()
    for y in range(h0):
        for x in range(w0):
            if c_px[x, y] > 0 and f_px[x, y] == 0:
                rpx[x, y] = 175
    map_rgba.putalpha(indo_full)

    out = Image.new("RGBA", (w0, h0), (0, 0, 0, 0))
    gold_rim = Image.new("RGBA", (w0, h0), (217, 164, 65, 255))
    gold_rim.putalpha(rim)
    out.alpha_composite(gold_rim)
    out.alpha_composite(map_rgba)

    target_h = int(round(h0 * target_w / w0))
    return out.resize((target_w, target_h), Image.Resampling.LANCZOS), bathy_img, b_padx, b_pady


def draw_compass_rose(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float):
    """Draw a delicate museum-atlas minimalist nautical compass rose in the open Indian Ocean."""
    c_ring = (176, 154, 112, 95)
    c_navy = (22, 58, 92, 110)
    c_gold = (198, 152, 62, 130)

    # Outer concentric fine compass rings + subtle cardinal ticks
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c_ring, width=max(1, sc(0.8)))
    r_in = r * 0.80
    draw.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=(176, 154, 112, 60), width=max(1, sc(0.6)))

    # 4 minor intercardinal points (NE, SE, SW, NW)
    r_min = r * 0.44
    r_base = r * 0.14
    for deg in (45, 135, 225, 315):
        rad = math.radians(deg)
        tip = (cx + math.cos(rad) * r_min, cy + math.sin(rad) * r_min)
        p_l = (cx + math.cos(rad - 0.55) * r_base, cy + math.sin(rad - 0.55) * r_base)
        p_r = (cx + math.cos(rad + 0.55) * r_base, cy + math.sin(rad + 0.55) * r_base)
        draw.polygon([tip, p_l, (cx, cy), p_r], fill=(196, 152, 64, 75))

    # 4 major cardinal points (N, E, S, W) split into traditional shaded/lit cartographic halves
    r_maj = r * 0.78
    r_waist = r * 0.16
    for deg in (-90, 0, 90, 180):
        rad = math.radians(deg)
        tip = (cx + math.cos(rad) * r_maj, cy + math.sin(rad) * r_maj)
        left = (cx + math.cos(rad - math.pi / 4) * r_waist, cy + math.sin(rad - math.pi / 4) * r_waist)
        right = (cx + math.cos(rad + math.pi / 4) * r_waist, cy + math.sin(rad + math.pi / 4) * r_waist)
        draw.polygon([(cx, cy), tip, right], fill=c_navy)
        draw.polygon([(cx, cy), tip, left], fill=c_gold)

    # Tiny center jewel
    rc = max(2, sc(2.2))
    draw.ellipse([cx - rc, cy - rc, cx + rc, cy + rc], fill=ALABASTER, outline=c_navy, width=max(1, sc(0.8)))

    # Crisp micro cardinal letters (N, E, S, W)
    f_c = font("Cinzel-700.ttf", sc(8.2))
    for lbl, dx, dy in (("N", 0, -r - sc(9)), ("S", 0, r + sc(9)), ("E", r + sc(9), 0), ("W", -r - sc(9.5), 0)):
        bb = draw.textbbox((0, 0), lbl, font=f_c)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.text((cx + dx - tw / 2 - bb[0], cy + dy - th / 2 - bb[1]), lbl, font=f_c, fill=c_navy)


def draw_balanced_logo_header(canvas: Image.Image, cx: int, top_y: int, scale: float = 1.0):
    """Optically centered 3-logo diplomatic lockup (Kemenpora B&W | SSEAYP | Garuda 50)."""
    l_kem = resize_h(load_img("shared/layers/logo_kemenpora_horizontal.png"), int(66 * scale))
    l_sse = resize_h(load_img("shared/layers/logo_sseayp_indonesia.png"), int(82 * scale))
    l_g50 = resize_h(load_img("shared/layers/logo_garuda50_vertical.png"), int(88 * scale))

    gap = int(38 * scale)
    total_w = l_kem.width + l_sse.width + l_g50.width + gap * 2
    max_h = max(l_kem.height, l_sse.height, l_g50.height)

    # Gentle optical counterweight so middle logo sits visually centered above headline
    optical_shift = (l_kem.width - l_g50.width) // 4
    x = cx - total_w // 2 - optical_shift

    canvas.alpha_composite(l_kem, (x, top_y + (max_h - l_kem.height) // 2))
    div1_x = x + l_kem.width + gap // 2 - int(2 * scale)
    x += l_kem.width + gap
    canvas.alpha_composite(l_sse, (x, top_y + (max_h - l_sse.height) // 2))
    div2_x = x + l_sse.width + gap // 2
    x += l_sse.width + gap
    canvas.alpha_composite(l_g50, (x, top_y + (max_h - l_g50.height) // 2))

    div_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(div_layer)
    dy0 = top_y + int(max_h * 0.16)
    dy1 = top_y + int(max_h * 0.84)
    dw = max(2, int(round(1.2 * scale)))
    dd.line([(div1_x, dy0), (div1_x, dy1)], fill=(176, 184, 194, 160), width=dw)
    dd.line([(div2_x, dy0), (div2_x, dy1)], fill=(176, 184, 194, 160), width=dw)
    canvas.alpha_composite(div_layer)
    return top_y + max_h


def draw_cartographic_graticule(canvas: Image.Image, mx0: int, my0: int, mw: int, mh: int, frame_x0: int, frame_x1: int):
    """Draw ultra-delicate atlas graticule (soft-feathered ends) + authentic 0° EQUATOR & Indian Ocean compass rose."""
    grat = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(grat)

    # Subtle vertical meridians (100°E..140°E) strictly inside map frame with soft feathered top/bottom ends
    fade_h = int(mh * 0.16)
    for lon in (100, 110, 120, 130, 140):
        fx = (lon - MAP_LON_MIN) / (MAP_LON_MAX - MAP_LON_MIN)
        x = int(round(mx0 + fx * mw))
        gd.line([(x, my0 + fade_h), (x, my0 + mh - fade_h)], fill=(140, 152, 166, 32), width=max(1, S // 2))
        for step in range(8):
            t0 = step / 8.0
            t1 = (step + 1) / 8.0
            a = int(32 * ((t0 + t1) / 2.0))
            gd.line([(x, my0 + int(fade_h * t0)), (x, my0 + int(fade_h * t1))], fill=(140, 152, 166, a), width=max(1, S // 2))
            gd.line([(x, my0 + mh - int(fade_h * t0)), (x, my0 + mh - int(fade_h * t1))], fill=(140, 152, 166, a), width=max(1, S // 2))

    # Subtle parallel at 6°S aligned to Swiss card grid edges
    fy_6s = (MAP_LAT_MAX - (-6.0)) / (MAP_LAT_MAX - MAP_LAT_MIN)
    y_6s = my0 + fy_6s * mh
    gd.line([(frame_x0, y_6s), (frame_x1, y_6s)], fill=(140, 152, 166, 28), width=max(1, S // 2))

    # Authentic 0° EQUATOR fine golden dashed hairline spanning exact card grid width
    fy_eq = (MAP_LAT_MAX - 0.0) / (MAP_LAT_MAX - MAP_LAT_MIN)
    y_eq = my0 + fy_eq * mh
    x_l = frame_x0
    x_r = frame_x1
    dash_l, gap_l = sc(7), sc(5)
    xc = x_l
    while xc < x_r:
        gd.line([(xc, y_eq), (min(x_r, xc + dash_l), y_eq)], fill=(196, 150, 60, 86), width=max(1, sc(0.85)))
        xc += dash_l + gap_l

    # Crisp micro "0° EQUATOR" cartographic tag aligned flush to right grid margin
    f_eq = font("Montserrat-600.ttf", sc(7.5))
    eq_txt = "0° EQUATOR"
    bb_eq = gd.textbbox((0, 0), eq_txt, font=f_eq)
    ew, eh = bb_eq[2] - bb_eq[0], bb_eq[3] - bb_eq[1]
    gd.text((x_r - ew - bb_eq[0], y_eq - eh - sc(5) - bb_eq[1]), eq_txt, font=f_eq, fill=(166, 126, 52, 160))

    # Delicate minimalist Nautical Compass Rose tucked cleanly into open SW Indian Ocean void
    comp_fx = (98.2 - MAP_LON_MIN) / (MAP_LON_MAX - MAP_LON_MIN)
    comp_fy = (MAP_LAT_MAX - (-8.0)) / (MAP_LAT_MAX - MAP_LAT_MIN)
    draw_compass_rose(gd, mx0 + comp_fx * mw, my0 + comp_fy * mh, r=sc(28))

    canvas.alpha_composite(grat)


def draw_dashed_curve(
    draw: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: tuple[int, int, int, int],
    width: int,
    dash_px: float,
    gap_px: float,
    curve_lift: float = 0.08,
    arrow_t: float = 0.50,
) -> tuple[float, float, float, float, float]:
    """Draw a graceful gently-arced dashed route segment between two tour stops.
    Returns (ax, ay, ux, uy, dist) at parameter arrow_t for placing a directional arrowhead."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    if dist < 2:
        return (x0, y0, 1.0, 0.0, 0.0)
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0 - min(sc(18), dist * curve_lift)
    steps = max(20, int(dist / 3))
    pts = []
    for i in range(steps + 1):
        t = i / steps
        bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t ** 2 * x1
        by = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t ** 2 * y1
        pts.append((bx, by))

    acc = 0.0
    drawing = True
    seg = [pts[0]]
    for i in range(1, len(pts)):
        d = math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        acc += d
        seg.append(pts[i])
        limit = dash_px if drawing else gap_px
        if acc >= limit:
            if drawing and len(seg) >= 2:
                draw.line(seg, fill=color, width=width, joint="curve")
            seg = [pts[i]]
            acc = 0.0
            drawing = not drawing
    if drawing and len(seg) >= 2:
        draw.line(seg, fill=color, width=width, joint="curve")

    t = arrow_t
    ax = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t ** 2 * x1
    ay = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t ** 2 * y1
    tx = 2 * (1 - t) * (mx - x0) + 2 * t * (x1 - mx)
    ty = 2 * (1 - t) * (my - y0) + 2 * t * (y1 - my)
    t_len = math.hypot(tx, ty) or 1.0
    return (ax, ay, tx / t_len, ty / t_len, dist)


def draw_route_arrowhead(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    ux: float,
    uy: float,
    length: float,
    half_w: float,
):
    """Draw a sleek cartographic notched directional arrowhead pointing along (ux, uy)."""
    nx, ny = -uy, ux

    def arrow_poly(L: float, W: float) -> list[tuple[float, float]]:
        tip = (cx + ux * (L * 0.62), cy + uy * (L * 0.62))
        wing_l = (cx - ux * (L * 0.44) + nx * W, cy - uy * (L * 0.44) + ny * W)
        notch = (cx - ux * (L * 0.16), cy - uy * (L * 0.16))
        wing_r = (cx - ux * (L * 0.44) - nx * W, cy - uy * (L * 0.44) - ny * W)
        return [tip, wing_l, notch, wing_r]

    pad = sc(1.6)
    draw.polygon(arrow_poly(length + pad * 2.2, half_w + pad * 1.35), fill=(16, 46, 76, 232))
    draw.polygon(arrow_poly(length, half_w), fill=(232, 178, 66, 255))


def draw_tour_map_section(
    canvas: Image.Image,
    map_img: Image.Image,
    cx: int,
    top_y: int,
    pin_r: float = 13,
    frame_x0: int = 0,
    frame_x1: int = 0,
    bathy_pack: tuple[Image.Image, int, int] | None = None,
):
    """Composite fine-art cartographic map + nautical bathymetry + graticule/equator/compass + route arrows + pins."""
    mw, mh = map_img.size
    mx0 = cx - mw // 2
    my0 = top_y
    if frame_x1 <= frame_x0:
        frame_x0, frame_x1 = mx0, mx0 + mw

    # Luminous sea aura + authentic coastal bathymetry ripples + delicate atlas graticule
    soft_halo(canvas, cx, my0 + mh // 2, int(mw * 0.52), int(mh * 0.62), color=(224, 236, 245, 110))
    if bathy_pack is not None:
        bathy_img, b_padx, b_pady = bathy_pack
        canvas.alpha_composite(bathy_img, (mx0 - b_padx, my0 - b_pady))
    draw_cartographic_graticule(canvas, mx0, my0, mw, mh, frame_x0=frame_x0, frame_x1=frame_x1)
    paste_soft_shadow(canvas, map_img, (mx0, my0), alpha_scale=0.17, blur=sc(10), offset=(0, sc(5)))

    # Compute exact pixel positions of all 20 provincial stops
    pin_pts = []
    for stop in TOUR_STOPS:
        no, prov, dkey, dayl, slot, tz, lat, lon, dx1, dy1 = stop
        fx = (lon - MAP_LON_MIN) / (MAP_LON_MAX - MAP_LON_MIN)
        fy = (MAP_LAT_MAX - lat) / (MAP_LAT_MAX - MAP_LAT_MIN)
        px = mx0 + fx * mw + sc(dx1)
        py = my0 + fy * mh + sc(dy1)
        pin_pts.append((no, px, py))

    # Draw golden dashed voyage route (01 Papua -> 20 Aceh) + directional arrowheads
    r_px = sc(pin_r)
    route_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(route_layer)
    arrow_specs = []
    for i in range(len(pin_pts) - 1):
        p0 = (pin_pts[i][1], pin_pts[i][2])
        p1 = (pin_pts[i + 1][1], pin_pts[i + 1][2])
        # Place 01->02 arrowhead over open Halmahera Sea (t=0.68) for maximum contrast off Bird's Head land!
        t_pos = 0.68 if i == 0 else 0.50
        mid_x, mid_y, ux, uy, dist = draw_dashed_curve(
            rd, p0, p1,
            color=(214, 160, 56, 235),
            width=max(2, sc(1.85)),
            dash_px=sc(6.5),
            gap_px=sc(4.5),
            curve_lift=0.10,
            arrow_t=t_pos,
        )
        clear_span = dist - 2.0 * (r_px + sc(3))
        if clear_span >= sc(11):
            scale_a = min(1.0, max(0.72, clear_span / sc(34)))
            arrow_specs.append((mid_x, mid_y, ux, uy, sc(9.6) * scale_a, sc(5.6) * scale_a))

    for ax, ay, ux, uy, al, aw in arrow_specs:
        draw_route_arrowhead(rd, ax, ay, ux, uy, al, aw)
    canvas.alpha_composite(route_layer)

    # Draw 20 crisp numbered cartographic enamel pins
    pin_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    pd = ImageDraw.Draw(pin_layer)
    f_num = font("Montserrat-800.ttf", int(r_px * 0.94))

    for no, px, py in pin_pts:
        pd.ellipse([px - r_px - sc(2), py - r_px - sc(1), px + r_px + sc(2), py + r_px + sc(3)], fill=(12, 34, 56, 85))
        pd.ellipse([px - r_px - sc(1.5), py - r_px - sc(1.5), px + r_px + sc(1.5), py + r_px + sc(1.5)], fill=ALABASTER)
        is_endpoint = no in (1, 20)
        fill_c = NAVY if is_endpoint else RED_DEEP
        pd.ellipse([px - r_px, py - r_px, px + r_px, py + r_px], fill=fill_c, outline=GOLD, width=max(2, sc(1.4)))
        txt = f"{no:02d}"
        bb = pd.textbbox((0, 0), txt, font=f_num)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pd.text((px - tw / 2 - bb[0], py - th / 2 - bb[1] - sc(0.5)), txt, font=f_num, fill=WHITE)

    # Architectural sharp-cornered cartographic callout flags ("STARTS HERE" / "ENDS HERE")
    f_sign = font("Montserrat-800.ttf", sc(9.2 if pin_r <= 12 else 10.6))

    def draw_map_flag(px: float, py: float, text: str, side: str):
        bb = pd.textbbox((0, 0), text, font=f_sign)
        tw_s, th_s = bb[2] - bb[0], bb[3] - bb[1]
        bw = tw_s + sc(18)
        bh = th_s + sc(10)
        rad = sc(3.5)
        if side == "start":
            bx = px - bw * 0.62
            by = py - r_px - bh - sc(17)
            pd.line([(px, by + bh), (px, py - r_px - sc(3))], fill=GOLD, width=max(2, sc(1.4)))
            # Crisp tiny gold anchor diamond at stem base
            ay = py - r_px - sc(3)
            dr = sc(2.6)
            pd.polygon([(px, ay - dr), (px + dr, ay), (px, ay + dr), (px - dr, ay)], fill=GOLD)
        else:
            bx = px + r_px + sc(16)
            by = py - bh / 2 - sc(2)
            pd.line([(px + r_px + sc(3), py), (bx, by + bh / 2)], fill=GOLD, width=max(2, sc(1.4)))
            ax = px + r_px + sc(3)
            dr = sc(2.6)
            pd.polygon([(ax, py - dr), (ax + dr, py), (ax, py + dr), (ax - dr, py)], fill=GOLD)

        # Crisp shadow + Deep Navy architectural flag with fine gold border
        pd.rounded_rectangle([bx + sc(1), by + sc(2.5), bx + bw + sc(1), by + bh + sc(2.5)], radius=rad, fill=(12, 34, 56, 72))
        pd.rounded_rectangle([bx, by, bx + bw, by + bh], radius=rad, fill=NAVY, outline=GOLD, width=max(2, sc(1.3)))
        pd.text((bx + (bw - tw_s) / 2 - bb[0], by + (bh - th_s) / 2 - bb[1] - sc(0.5)), text, font=f_sign, fill=WHITE)

    p_start = pin_pts[0]
    p_end = pin_pts[-1]
    draw_map_flag(p_start[1], p_start[2], "STARTS HERE", "start")
    draw_map_flag(p_end[1], p_end[2], "ENDS HERE", "end")

    canvas.alpha_composite(pin_layer)
    return my0 + mh


def draw_schedule_lineup(
    canvas: Image.Image,
    cx: int,
    top_y: int,
    card_w: int,
    row_h: int,
    day_gap: int,
    is_story: bool = False,
):
    """
    Draw a bespoke Editorial Programme Sheet (Swiss-grid tabular alignment, dotted gold leaders,
    architectural crimson-navy date tabs, zero SaaS pill clutter).
    """
    by_day = {d[0]: [] for d in DAYS_META}
    for st in TOUR_STOPS:
        by_day[st[2]].append(st)

    hdr_h = sc(28 if not is_story else 38)
    pad_y = sc(20 if not is_story else 32)
    pad_x = sc(30 if not is_story else 36)
    col_gap = sc(36 if not is_story else 40)

    def col_height(day_indices: list[int]) -> int:
        total = 0
        for idx_i, di in enumerate(day_indices):
            dkey = DAYS_META[di][0]
            n_items = len(by_day[dkey])
            total += hdr_h + sc(8) + n_items * row_h
            if idx_i < len(day_indices) - 1:
                total += day_gap
        return total

    h_left = col_height([0, 1, 2])
    h_right = col_height([3, 4, 5])
    card_h = pad_y * 2 + max(h_left, h_right)

    # Warm archival alabaster programme sheet with crisp architectural corners & fine double gold frame
    card = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    rad_out = sc(8)
    cd.rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=rad_out, fill=ALABASTER, outline=GOLD, width=sc(2.2))
    ins = sc(7)
    cd.rounded_rectangle([ins, ins, card_w - 1 - ins, card_h - 1 - ins], radius=sc(4), outline=(224, 206, 168, 240), width=max(1, S // 2))

    # 4 subtle fine gold diamond ornaments at the inner corners of the programme sheet
    d_r = sc(3.5)
    for ox, oy in (
        (ins + sc(8), ins + sc(8)),
        (card_w - 1 - ins - sc(8), ins + sc(8)),
        (ins + sc(8), card_h - 1 - ins - sc(8)),
        (card_w - 1 - ins - sc(8), card_h - 1 - ins - sc(8)),
    ):
        cd.polygon([(ox, oy - d_r), (ox + d_r, oy), (ox, oy + d_r), (ox - d_r, oy)], fill=GOLD)

    # Crisp central vertical gold hairline separating Column 1 (Dec 10–12) & Column 2 (Dec 13–15)
    cd.line(
        [(card_w // 2, pad_y + sc(4)), (card_w // 2, card_h - pad_y - sc(4))],
        fill=(224, 200, 148, 235),
        width=max(1, sc(0.9)),
    )

    col_w = (card_w - pad_x * 2 - col_gap) // 2
    f_date = font("Montserrat-800.ttf", sc(13.2 if not is_story else 16.0))
    f_day = font("Montserrat-700.ttf", sc(11.8 if not is_story else 14.2))
    f_reg = font("Montserrat-700.ttf", sc(10.5 if not is_story else 12.6))
    f_no = font("Montserrat-800.ttf", sc(11.5 if not is_story else 14.0))
    f_prov = font("Montserrat-700.ttf", sc(14.0 if not is_story else 17.0))
    f_slot = font("Montserrat-600.ttf", sc(11.6 if not is_story else 14.0))
    f_tz = font("Montserrat-800.ttf", sc(11.0 if not is_story else 13.4))

    # Pre-measure fixed right timezone column width so WIT/WITA/WIB form a razor-straight vertical editorial edge
    tz_col_w = cd.textbbox((0, 0), "WITA", font=f_tz)[2]

    for col_idx, day_indices in enumerate(([0, 1, 2], [3, 4, 5])):
        x_col = pad_x + col_idx * (col_w + col_gap)
        y_cur = pad_y
        # Exact pixel-locked bottom baseline alignment between 9-stop left col and 11-stop right col
        eff_gap = day_gap + ((h_right - h_left) // 2 if col_idx == 0 else 0)

        for di in day_indices:
            dkey, dayl, region = DAYS_META[di]

            # Split Architectural Date Header: Deep Crimson "DEC 10" + Deep Navy "THU" fused tab (sharp editorial radius)
            w_date = sc(76 if not is_story else 94)
            w_day = sc(48 if not is_story else 58)
            tab_rad = sc(3.5)

            # Crimson date block
            rib = make_enamel_crimson_ribbon(w_date, hdr_h, radius=tab_rad, border_w=max(1, sc(1.0)))
            rd_d = ImageDraw.Draw(rib)
            bb_d = rd_d.textbbox((0, 0), dkey, font=f_date)
            rd_d.text(
                ((w_date - (bb_d[2] - bb_d[0])) / 2 - bb_d[0], (hdr_h - (bb_d[3] - bb_d[1])) / 2 - bb_d[1]),
                dkey, font=f_date, fill=WHITE,
            )
            card.alpha_composite(rib, (x_col, y_cur))

            # Paired crisp gold-trimmed Navy weekday block right beside it
            x_day = x_col + w_date + sc(4)
            cd.rounded_rectangle(
                [x_day, y_cur, x_day + w_day, y_cur + hdr_h],
                radius=tab_rad, fill=NAVY, outline=GOLD, width=max(1, sc(1.0)),
            )
            bb_dy = cd.textbbox((0, 0), dayl, font=f_day)
            cd.text(
                (x_day + (w_day - (bb_dy[2] - bb_dy[0])) / 2 - bb_dy[0], y_cur + (hdr_h - (bb_dy[3] - bb_dy[1])) / 2 - bb_dy[1]),
                dayl, font=f_day, fill=WHITE,
            )

            # Wide-tracked editorial region kicker in warm bronze-slate
            reg_x = x_day + w_day + sc(12)
            bb_r = cd.textbbox((0, 0), region, font=f_reg)
            # Subtle letter-spacing for uppercase region kicker
            rx_c = reg_x
            ry_c = y_cur + (hdr_h - (bb_r[3] - bb_r[1])) / 2 - bb_r[1]
            reg_trk = sc(0.9 if not is_story else 1.1)
            for ch in region:
                cd.text((rx_c, ry_c), ch, font=f_reg, fill=BRONZE_SLATE)
                rx_c += cd.textlength(ch, font=f_reg) + reg_trk

            # Refined gold rule underneath day header
            cd.line(
                [(x_col, y_cur + hdr_h + sc(4)), (x_col + col_w, y_cur + hdr_h + sc(4))],
                fill=(217, 174, 88, 225),
                width=max(2, sc(0.9)),
            )
            y_cur += hdr_h + sc(8)

            stops = by_day[dkey]
            for s_idx, st in enumerate(stops):
                no, prov, _, _, slot, tz, *_ = st
                ry_mid = y_cur + row_h // 2

                # Fine editorial warm-sand row divider between consecutive stops (zero bulky zebra blocks!)
                if s_idx > 0:
                    cd.line(
                        [(x_col + sc(26), y_cur), (x_col + col_w, y_cur)],
                        fill=HAIRLINE_WARM,
                        width=max(1, S // 2),
                    )

                # Matching numbered cartographic pin badge (01..20)
                br = sc(10.2 if not is_story else 13.2)
                bcx = x_col + br + sc(2)
                b_fill = NAVY if no in (1, 20) else RED_DEEP
                cd.ellipse([bcx - br, ry_mid - br, bcx + br, ry_mid + br], fill=b_fill, outline=GOLD, width=max(1, sc(1)))
                nt = f"{no:02d}"
                bb_n = cd.textbbox((0, 0), nt, font=f_no)
                cd.text((bcx - (bb_n[2] - bb_n[0]) / 2 - bb_n[0], ry_mid - (bb_n[3] - bb_n[1]) / 2 - bb_n[1]), nt, font=f_no, fill=WHITE)

                # Province Name (Bold Deep Navy)
                bb_p = cd.textbbox((0, 0), prov, font=f_prov)
                pw_txt = bb_p[2] - bb_p[0]
                px_start = bcx + br + sc(10)
                cd.text(
                    (px_start - bb_p[0], ry_mid - (bb_p[3] - bb_p[1]) / 2 - bb_p[1]),
                    prov, font=f_prov, fill=NAVY_DARK,
                )
                left_end_x = px_start + pw_txt

                # Crisp sharp-cornered "STARTS HERE" / "ENDS HERE" micro-flag beside Papua (01) & Aceh (20)
                if no in (1, 20):
                    tag_txt = "STARTS HERE" if no == 1 else "ENDS HERE"
                    f_tag = font("Montserrat-800.ttf", sc(8.8 if not is_story else 10.6))
                    bb_tg = cd.textbbox((0, 0), tag_txt, font=f_tag)
                    tg_w = (bb_tg[2] - bb_tg[0]) + sc(12)
                    tg_h = sc(16.5 if not is_story else 21.0)
                    tg_x = left_end_x + sc(9)
                    cd.rounded_rectangle(
                        [tg_x, ry_mid - tg_h // 2, tg_x + tg_w, ry_mid + tg_h // 2],
                        radius=sc(3), fill=NAVY, outline=GOLD, width=max(1, sc(1)),
                    )
                    cd.text(
                        (tg_x + (tg_w - (bb_tg[2] - bb_tg[0])) / 2 - bb_tg[0], ry_mid - (bb_tg[3] - bb_tg[1]) / 2 - bb_tg[1]),
                        tag_txt, font=f_tag, fill=WHITE,
                    )
                    left_end_x = tg_x + tg_w

                # Swiss-grid tabular right-aligned release slot: "Midday · WIT" (ZERO UI pill boxes!)
                right_edge = x_col + col_w - sc(2)
                bb_tz = cd.textbbox((0, 0), tz, font=f_tz)
                tzw, tzh = bb_tz[2] - bb_tz[0], bb_tz[3] - bb_tz[1]
                # Left-align TZ inside fixed right column so dot -> TZ spacing is 100% uniform across WIT/WITA/WIB
                tz_x = right_edge - tz_col_w
                cd.text((tz_x - bb_tz[0], ry_mid - tzh / 2 - bb_tz[1]), tz, font=f_tz, fill=RED_DEEP)

                # Gold separator dot aligned consistently at fixed X left of the TZ column
                dot_x = tz_x - sc(8)
                dr_s = sc(1.8 if not is_story else 2.2)
                cd.ellipse([dot_x - dr_s, ry_mid - dr_s, dot_x + dr_s, ry_mid + dr_s], fill=GOLD_WARM)

                # Time-of-day label right-aligned cleanly before the gold dot
                bb_sl = cd.textbbox((0, 0), slot, font=f_slot)
                slw, slh = bb_sl[2] - bb_sl[0], bb_sl[3] - bb_sl[1]
                sl_x = dot_x - sc(8) - slw
                cd.text((sl_x - bb_sl[0], ry_mid - slh / 2 - bb_sl[1]), slot, font=f_slot, fill=INK_MUTED)

                # Whisper-light editorial gold dotted leader connecting province name to time slot
                ldr_start = left_end_x + sc(10)
                ldr_end = sl_x - sc(10)
                if ldr_end - ldr_start >= sc(14):
                    step_d = sc(5.5 if not is_story else 6.5)
                    dx_c = ldr_end
                    dot_r = max(1, sc(0.85))
                    # Align dots from the right so columns of dots look rhythmically crisp!
                    while dx_c >= ldr_start:
                        cd.ellipse(
                            [dx_c - dot_r, ry_mid + sc(2) - dot_r, dx_c + dot_r, ry_mid + sc(2) + dot_r],
                            fill=(196, 174, 132, 165),
                        )
                        dx_c -= step_d

                y_cur += row_h
            y_cur += eff_gap

    paste_soft_shadow(canvas, card, (cx - card_w // 2, top_y), alpha_scale=0.14, blur=sc(16), offset=(0, sc(7)))
    return top_y + card_h


def draw_editorial_pillars_line(draw: ImageDraw.ImageDraw, cx: int, y_top: int, f_pil, is_story: bool):
    """Draw the 5 pillars with crisp Deep Navy words separated by warm Anniversary Gold diamonds/dots."""
    items = ["ATTIRE", "CULTURE", "BIODIVERSITY", "DANCE", "MUSIC"]
    gap = sc(14 if is_story else 12)
    dot_r = sc(2.2 if is_story else 1.9)
    trk = sc(1.2 if is_story else 1.0)

    def word_w(w: str) -> float:
        return sum(draw.textlength(ch, font=f_pil) + trk for ch in w) - trk

    widths = [word_w(w) for w in items]
    total_w = sum(widths) + (len(items) - 1) * (gap * 2 + dot_r * 2)
    bb_ref = draw.textbbox((0, 0), "ATTIRE", font=f_pil)
    th = bb_ref[3] - bb_ref[1]
    y_mid = y_top + th / 2.0

    xc = cx - total_w / 2.0
    for idx, (word, ww) in enumerate(zip(items, widths)):
        wx = xc
        for ch in word:
            draw.text((wx, y_top - bb_ref[1]), ch, font=f_pil, fill=NAVY_DARK)
            wx += draw.textlength(ch, font=f_pil) + trk
        xc += ww
        if idx < len(items) - 1:
            xc += gap + dot_r
            draw.polygon(
                [(xc, y_mid - dot_r), (xc + dot_r, y_mid), (xc, y_mid + dot_r), (xc - dot_r, y_mid)],
                fill=GOLD_WARM,
            )
            xc += dot_r + gap
    return th


def render_tour_poster(format_name: str = "feed"):
    is_story = (format_name == "story")
    W = sc(1080)
    H = sc(1920 if is_story else 1440)
    cx = W // 2

    # Unified Swiss outer grid margin shared by Wings, Equator/Graticule, Map, and Programme Card!
    card_w = sc(1000 if is_story else 996)
    grid_x0 = cx - card_w // 2
    grid_x1 = cx + card_w // 2

    canvas = make_mist_canvas(W, H, tone="warm_flora")
    apply_tactile_cotton_paper(canvas, strength=0.028)

    # 1. Subtle 4-corner Nusantara Kawung filigree (strictly in outer margins, zero clash with card corners)
    kaw = set_opacity(resize_w(load_img("shared/layers/nusantara_kawung.png"), sc(360)), 0.072)
    canvas.alpha_composite(kaw, (sc(-148), sc(-98)))
    canvas.alpha_composite(ImageOps.mirror(kaw), (W - kaw.width + sc(148), sc(-98)))
    kc = set_opacity(resize_w(load_img("shared/layers/nusantara_kawung_curve.png"), sc(340)), 0.085)
    kaw_bot_y = H - sc(320 if is_story else 260)
    canvas.alpha_composite(ImageOps.mirror(kc), (sc(-105), kaw_bot_y))
    canvas.alpha_composite(kc, (W - kc.width + sc(105), kaw_bot_y))

    # 2. Optically Centered Diplomatic 3-Logo Lockup + Symmetrical Garuda Wings + Editorial Title Block
    top_logo_y = sc(62 if is_story else 36)
    logo_bot_y = draw_balanced_logo_header(canvas, cx=cx, top_y=top_logo_y, scale=(0.90 if is_story else 0.80) * S)

    # Main Headline: "THE GUARDIANS OF NUSANTARA"
    d = ImageDraw.Draw(canvas)
    y_title = logo_bot_y + sc(42 if is_story else 26)
    f_title = font("BebasNeue-Regular.ttf", sc(79 if is_story else 68))
    title_txt = "THE GUARDIANS OF NUSANTARA"
    tbb = d.textbbox((0, 0), title_txt, font=f_title)
    tw_m, th_m = tbb[2] - tbb[0], tbb[3] - tbb[1]
    tx = cx - tw_m // 2
    d.text((tx - tbb[0], y_title - tbb[1]), title_txt, font=f_title, fill=NAVY)
    d.line([(tx + int(tw_m * 0.56), y_title - sc(10)), (tx + tw_m, y_title - sc(10))], fill=GOLD, width=sc(2.8))
    d.line([(tx, y_title + th_m + sc(9)), (tx + int(tw_m * 0.36), y_title + th_m + sc(9))], fill=GOLD, width=sc(2.8))

    # Symmetrical Garuda Wings locked to the exact outer Swiss grid margin & vertically centered on title-ribbon block
    raw_wing = load_img("shared/layers/garuda_wing_cluster.png")
    wa = raw_wing.split()[3].point(lambda p: 255 if p > 25 else 0)
    if wa.getbbox():
        raw_wing = raw_wing.crop(wa.getbbox())
    wing_r = set_opacity(resize_h(raw_wing, sc(90 if is_story else 76)), 0.85)
    wing_l = ImageOps.mirror(wing_r)
    wing_y = y_title + th_m // 2 - wing_r.height // 2 + sc(12 if is_story else 10)
    canvas.alpha_composite(wing_l, (grid_x0, wing_y))
    canvas.alpha_composite(wing_r, (grid_x1 - wing_r.width, wing_y))

    # Architectural Editorial Banner (crisp low-radius gala ribbon + subtle gold finials)
    tour_y = y_title + th_m + sc(22 if is_story else 16)
    f_tour = font("Cinzel-700.ttf", sc(23.5 if is_story else 20.0))
    tour_txt = "VIRTUAL TOUR  •  DEC 10–15, 2026"
    t_adv = sum(d.textlength(ch, font=f_tour) + 3.0 * S for ch in tour_txt) - 3.0 * S
    tpw = int(t_adv) + sc(68)
    tph = sc(44 if is_story else 37)
    t_rib = make_enamel_crimson_ribbon(tpw, tph, radius=sc(5), border_w=sc(2.2))
    td = ImageDraw.Draw(t_rib)
    _, tth = _cap_bbox_metrics(td, tour_txt, f_tour)
    draw_tracked_text(td, tpw // 2, round((tph - tth) / 2.0), tour_txt, f_tour, WHITE, tracking=3.0 * S)
    paste_soft_shadow(canvas, t_rib, (cx - tpw // 2, tour_y), alpha_scale=0.20, blur=sc(10), offset=(0, sc(4)))

    # Delicate flanking gold hairline accents outside the editorial ribbon
    d = ImageDraw.Draw(canvas)
    rib_mid_y = tour_y + tph // 2
    for side in (-1, 1):
        x_f0 = cx + side * (tpw // 2 + sc(12))
        x_f1 = cx + side * (tpw // 2 + sc(54))
        d.line([(x_f0, rib_mid_y), (x_f1, rib_mid_y)], fill=GOLD, width=max(2, sc(1.3)))
        dd = sc(3.2)
        d.polygon([(x_f0, rib_mid_y - dd), (x_f0 + dd, rib_mid_y), (x_f0, rib_mid_y + dd), (x_f0 - dd, rib_mid_y)], fill=GOLD)

    # 3. Concert Hook Copy + Refined 5-Pillar Line + Unified Editorial IG Venue Lockup
    hook_y = tour_y + tph + sc(26 if is_story else 17)
    f_hook = font("PlayfairDisplay-Italic-700.ttf", sc(35 if is_story else 28.5))
    hook_txt = "Are you ready to explore Indonesia?"
    hb = d.textbbox((0, 0), hook_txt, font=f_hook)
    hw, hh = hb[2] - hb[0], hb[3] - hb[1]
    d.text((cx - hw // 2 - hb[0], hook_y - hb[1]), hook_txt, font=f_hook, fill=RED_DEEP)

    pillars_y = hook_y + hh + sc(16 if is_story else 11)
    f_pil = font("Montserrat-700.ttf", sc(14.0 if is_story else 12.2))
    ph_p = draw_editorial_pillars_line(d, cx, pillars_y, f_pil, is_story)

    garuda_y = pillars_y + ph_p + sc(18 if is_story else 13)
    f_g50 = font("Cinzel-700.ttf", sc(21.5 if is_story else 17.8))
    g_w = draw_tracked_text(d, cx, garuda_y, "WITH GARUDA 50", f_g50, NAVY, tracking=4.5 * S)
    g_bb = d.textbbox((0, 0), "WITH GARUDA 50", font=f_g50)
    g_mid_y = garuda_y + (g_bb[3] - g_bb[1]) // 2
    for side in (-1, 1):
        x_in = cx + side * (int(g_w / 2) + sc(20))
        x_out = cx + side * (int(g_w / 2) + sc(126))
        d.line([(x_in, g_mid_y), (x_out, g_mid_y)], fill=GOLD, width=sc(2.0))
        dx_d = cx + side * (int(g_w / 2) + sc(12))
        d.polygon([(dx_d, g_mid_y - sc(3.5)), (dx_d + sc(3.5), g_mid_y), (dx_d, g_mid_y + sc(3.5)), (dx_d - sc(3.5), g_mid_y)], fill=RED_DEEP)

    # Open Typographic Editorial Venue Cue (punchy mobile-legible CTA with gold end-brackets)
    ven_y = garuda_y + (g_bb[3] - g_bb[1]) + sc(15 if is_story else 10)
    f_ven = font("Montserrat-600.ttf", sc(14.2 if is_story else 12.8))
    f_ven_h = font("Montserrat-800.ttf", sc(14.6 if is_story else 13.2))
    t_pre = "EXCLUSIVELY ON INSTAGRAM"
    t_hdl = "@CIPYSSEAYP2027"
    ic_s = sc(16.0 if is_story else 14.5)
    bb_pre = d.textbbox((0, 0), t_pre, font=f_ven)
    bb_hdl = d.textbbox((0, 0), t_hdl, font=f_ven_h)
    w_pre, h_pre = bb_pre[2] - bb_pre[0], bb_pre[3] - bb_pre[1]
    w_hdl, h_hdl = bb_hdl[2] - bb_hdl[0], bb_hdl[3] - bb_hdl[1]
    v_gap1, v_gap2 = sc(11), sc(6.5)
    tot_vw = w_pre + v_gap1 + ic_s + v_gap2 + w_hdl
    vp_h = sc(27 if is_story else 24)
    v_mid_y = ven_y + vp_h // 2

    bk_pad = sc(18)
    bx_l = cx - tot_vw / 2 - bk_pad
    bx_r = cx + tot_vw / 2 + bk_pad
    d.line([(bx_l, ven_y + sc(3)), (bx_l, ven_y + vp_h - sc(3))], fill=GOLD, width=max(2, sc(1.4)))
    d.line([(bx_r, ven_y + sc(3)), (bx_r, ven_y + vp_h - sc(3))], fill=GOLD, width=max(2, sc(1.4)))
    d.line([(bx_l, ven_y + vp_h), (bx_r, ven_y + vp_h)], fill=(217, 174, 88, 120), width=max(1, S // 2))

    xc = cx - tot_vw / 2
    d.text((xc - bb_pre[0], v_mid_y - h_pre / 2 - bb_pre[1]), t_pre, font=f_ven, fill=INK_MUTED)
    ix = xc + w_pre + v_gap1
    iy = v_mid_y - ic_s / 2
    st_ig = max(2, int(ic_s // 8))
    d.rounded_rectangle([ix, iy, ix + ic_s, iy + ic_s], radius=int(ic_s * 0.28), outline=RED_DEEP, width=st_ig)
    lr = int(ic_s * 0.23)
    d.ellipse([ix + ic_s / 2 - lr, v_mid_y - lr, ix + ic_s / 2 + lr, v_mid_y + lr], outline=RED_DEEP, width=st_ig)
    dr = max(1, int(ic_s // 12))
    d.ellipse([ix + ic_s * 0.74 - dr, iy + ic_s * 0.26 - dr, ix + ic_s * 0.74 + dr, iy + ic_s * 0.26 + dr], fill=RED_DEEP)
    d.text((ix + ic_s + v_gap2 - bb_hdl[0], v_mid_y - h_hdl / 2 - bb_hdl[1]), t_hdl, font=f_ven_h, fill=RED_DEEP)

    # 4. Hero Fine-Art Cartographic Map of Indonesia (strictly inside outer Swiss grid margin!)
    map_top_y = ven_y + vp_h + sc(30 if is_story else 16)
    map_w = sc(1008 if is_story else 994)
    map_img, bathy_img, b_padx, b_pady = build_clean_indonesia_silhouette(target_w=map_w)
    map_bot_y = draw_tour_map_section(
        canvas,
        map_img,
        cx=cx,
        top_y=map_top_y,
        pin_r=(12.8 if is_story else 11.4),
        frame_x0=grid_x0,
        frame_x1=grid_x1,
        bathy_pack=(bathy_img, b_padx, b_pady),
    )

    # 5. Bespoke Editorial Programme Sheet (balanced vertically between Map & Bottom Wave!)
    sched_top_y = map_bot_y + sc(34 if is_story else 16)
    draw_schedule_lineup(
        canvas,
        cx=cx,
        top_y=sched_top_y,
        card_w=card_w,
        row_h=sc(44.5 if is_story else 27.5),
        day_gap=sc(25 if is_story else 11.0),
        is_story=is_story,
    )

    # 6. Bottom Official Garuda 50 Wave + Social Media Pill
    wave_tall = resize_w(load_img("shared/layers/garuda_bottom_wave_tall.png"), W + sc(40))
    wave_oy = H - int(wave_tall.height * (0.68 if is_story else 0.56))
    canvas.alpha_composite(wave_tall, (sc(-20), wave_oy))

    draw_social_pill(
        canvas,
        cx=cx,
        center_y=H - sc(84 if is_story else 56),
        pill_w=sc(870),
        pill_h=sc(58 if is_story else 52),
        ig_handle="@sseaypindonesia",
    )

    label = "Story" if is_story else "Feed"
    out_p = OUT_DIR / f"The_Guardians_of_Nusantara_Tour_{label}_{W}x{H}.png"
    canvas.convert("RGB").save(out_p, "PNG")
    print(f"Saved Tour Poster ({label}): {out_p} ({W}x{H})")
    return out_p


if __name__ == "__main__":
    render_tour_poster("feed")
    render_tour_poster("story")
    print("ALL TOUR POSTERS COMPLETE!")
