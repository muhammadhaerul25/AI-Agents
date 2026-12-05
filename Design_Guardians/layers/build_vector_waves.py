"""
Generate native 2x Ultra-HD, 2x-supersampled vector-grade Garuda 50 Bottom Ocean Waves:
  - garuda_bottom_wave_wide.png : 6480 x 500 RGBA (native Grid 3x1 width, zero upscaling!)
  - garuda_bottom_wave_tall.png : 2240 x 650 RGBA (native Single Feed width, zero upscaling!)
Features crisp cubic-Bezier multi-layer ocean swells, tapered metallic gold ribbons,
translucent white sea-foam separation curves, and a sharp silhouetted Garuda cruise vessel
converted at high resolution from nippon_maru_hero.png (1374x802).
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

LAYERS_DIR = Path(r"d:\Haerul\AI-Agents-Pressmed\Design_Guardians\layers")

NAVY_DARK = (15, 46, 76, 255)
NAVY_MID = (22, 68, 108, 255)
NAVY_TOP = (33, 93, 140, 255)
NAVY_DEEP = (11, 35, 58, 255)
CRIMSON_RICH = (176, 26, 34, 248)
CRIMSON_BRIGHT = (206, 38, 46, 248)
GOLD_DEEP = (198, 146, 52, 248)
GOLD_BRIGHT = (242, 212, 128, 248)


def eval_spline(knots: list[tuple[float, float]], xs: list[float]) -> list[float]:
    """Smooth natural Catmull-Rom interpolation over sorted x knots."""
    n = len(knots)
    ys = []
    idx = 0
    for x in xs:
        while idx < n - 2 and x > knots[idx + 1][0]:
            idx += 1
        p0 = knots[max(0, idx - 1)]
        p1 = knots[idx]
        p2 = knots[min(n - 1, idx + 1)]
        p3 = knots[min(n - 1, idx + 2)]
        dx = p2[0] - p1[0]
        t = 0.0 if dx == 0 else max(0.0, min(1.0, (x - p1[0]) / dx))
        t2, t3 = t * t, t * t * t
        y = 0.5 * (
            (2.0 * p1[1])
            + (-p0[1] + p2[1]) * t
            + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
            + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
        )
        ys.append(y)
    return ys


def fill_wave_band(canvas: Image.Image, xs, top_ys, bot_ys, color):
    pts = [(x, y) for x, y in zip(xs, top_ys)] + [(x, y) for x, y in zip(reversed(xs), reversed(bot_ys))]
    ImageDraw.Draw(canvas).polygon(pts, fill=color)


def draw_tapered_ribbon(
    canvas: Image.Image,
    xs,
    center_ys,
    max_half_w: float,
    x_start: float = 0.0,
    x_end: float = 1.0,
    W_total: int = 1,
    color_a: tuple = GOLD_DEEP,
    color_b: tuple = GOLD_BRIGHT,
    shimmer_freq: float = 3.4,
    p_in: float = 0.72,
    p_out: float = 0.72,
):
    """Draw a vector-crisp tapered gradient spline (crimson accent or metallic gold) with smooth sheen."""
    sub_pts_t, sub_pts_b, sub_xs = [], [], []
    for x, cy in zip(xs, center_ys):
        u = x / W_total
        if u < x_start or u > x_end:
            continue
        loc = (u - x_start) / max(1e-6, (x_end - x_start))
        if loc <= 0.0 or loc >= 1.0:
            taper = 0.0
        else:
            mode = p_in / (p_in + p_out)
            peak = (mode ** p_in) * ((1.0 - mode) ** p_out)
            taper = min(1.0, ((loc ** p_in) * ((1.0 - loc) ** p_out)) / max(1e-8, peak))
        hw = max(0.6, max_half_w * taper)
        sub_xs.append(x)
        sub_pts_t.append((x, cy - hw))
        sub_pts_b.append((x, cy + hw))

    if len(sub_xs) < 2:
        return

    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    seg_n = 40
    step = max(1, len(sub_xs) // seg_n)
    for i in range(0, len(sub_xs) - 1, step):
        j = min(len(sub_xs) - 1, i + step)
        u_mid = 0.5 * (sub_xs[i] + sub_xs[j]) / W_total
        s = 0.5 + 0.5 * math.sin(u_mid * math.pi * shimmer_freq - 0.5)
        r = int(color_a[0] + (color_b[0] - color_a[0]) * s)
        g = int(color_a[1] + (color_b[1] - color_a[1]) * s)
        b = int(color_a[2] + (color_b[2] - color_a[2]) * s)
        a = int(color_a[3] + (color_b[3] - color_a[3]) * s)
        poly = sub_pts_t[i : j + 1] + list(reversed(sub_pts_b[i : j + 1]))
        d.polygon(poly, fill=(r, g, b, a))
    canvas.alpha_composite(layer)


def draw_tapered_gold_ribbon(canvas: Image.Image, xs, center_ys, max_half_w: float, x_start: float = 0.0, x_end: float = 1.0, W_total: int = 1):
    draw_tapered_ribbon(canvas, xs, center_ys, max_half_w, x_start, x_end, W_total, GOLD_DEEP, GOLD_BRIGHT, shimmer_freq=3.4)


def make_clean_ship_silhouette(target_h: int) -> Image.Image:
    """Create a crisp silhouette of Garuda's Nippon Maru facing slightly left/right from 1374x802 asset."""
    src = Image.open(LAYERS_DIR / "nippon_maru_hero.png").convert("RGBA")
    # Crop just the vessel hull & superstructure (excluding separate water splashes below hull)
    w, h = src.size
    crop = src.crop((int(w * 0.04), int(h * 0.14), int(w * 0.96), int(h * 0.74)))
    ratio = target_h / crop.height
    vessel = crop.resize((int(crop.width * ratio), target_h), Image.Resampling.LANCZOS)

    px = vessel.load()
    vw, vh = vessel.size
    # Convert into crisp Deep-Navy graphic silhouette with subtle bright cabin window slits
    for y in range(vh):
        for x in range(vw):
            r, g, b, a = px[x, y]
            if a < 40:
                px[x, y] = (0, 0, 0, 0)
            else:
                lum = (r + g + b) / 3.0
                # Upper decks / bright white cabin bridge stay soft sky-blue/white accent; hull dark navy
                if lum > 195 and y < int(vh * 0.65):
                    px[x, y] = (232, 240, 248, a)
                elif r > g + 60 and g < 115:
                    # Crisp Garuda 50 crimson hull stripe accent
                    px[x, y] = (182, 34, 42, a)
                elif (r > g + 35) or (r > 180 and g > 135 and b < 110):
                    # Hull stripe highlight -> gold-ochre accent
                    px[x, y] = (224, 174, 72, a)
                else:
                    px[x, y] = (18, 52, 82, a)
    return vessel


def build_wide_wave():
    """Build 6480 x 500 Ultra-HD bottom ocean wave via 2x supersampling (12960 x 1000 -> 6480 x 500)."""
    W_out, H_out = 6480, 500
    S = 2
    W, H = W_out * S, H_out * S
    xs = [float(i) for i in range(0, W + 1, 16)]
    if xs[-1] != W:
        xs.append(float(W))

    def norm_eval(knots_norm):
        knots = [(kx * W, ky * H) for kx, ky in knots_norm]
        return eval_spline(knots, xs)

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bot = [float(H + 10)] * len(xs)

    # Layer 1: Upper crest silhouette ribbon (sweeps smoothly across Tile 1 crest -> Tile 2 trough -> Tile 3 swell)
    y_crest = norm_eval([
        (-0.02, 0.56), (0.08, 0.28), (0.20, 0.14), (0.34, 0.26),
        (0.47, 0.44), (0.58, 0.48), (0.68, 0.36), (0.76, 0.30),
        (0.85, 0.21), (0.93, 0.12), (1.02, 0.20),
    ])
    y_gap_top = [
        y + (0.045 + 0.035 * math.sin((x / W) * math.pi * 2.2)) * H
        for x, y in zip(xs, y_crest)
    ]

    # Wait: fill solid base navy starting slightly cleanly under the upper foam gap so portraits never poke through!
    y_main = norm_eval([
        (-0.02, 0.66), (0.08, 0.39), (0.20, 0.22), (0.34, 0.31),
        (0.47, 0.50), (0.58, 0.54), (0.68, 0.43), (0.76, 0.37),
        (0.86, 0.26), (0.94, 0.19), (1.02, 0.27),
    ])
    y_mid = norm_eval([
        (-0.02, 0.80), (0.12, 0.52), (0.26, 0.41), (0.42, 0.52),
        (0.55, 0.64), (0.70, 0.54), (0.83, 0.36), (0.95, 0.34), (1.02, 0.40),
    ])
    y_fore = norm_eval([
        (-0.02, 0.88), (0.14, 0.68), (0.30, 0.60), (0.48, 0.72),
        (0.64, 0.68), (0.78, 0.48), (0.92, 0.42), (1.02, 0.49),
    ])

    # Crisp clean white-mist separator curve UNDER upper crest so no portrait ever leaks in the gap!
    # Paint crisp upper crest ribbon first + pure white foam fill strictly between y_crest and y_main where appropriate:
    fill_wave_band(canvas, xs, y_crest, [y + 12 for y in y_main], (244, 247, 251, 255))
    fill_wave_band(canvas, xs, y_crest, y_gap_top, NAVY_TOP)

    # Main ocean body swells
    fill_wave_band(canvas, xs, y_main, bot, NAVY_MID)
    fill_wave_band(canvas, xs, y_mid, bot, NAVY_DARK)
    fill_wave_band(canvas, xs, y_fore, bot, NAVY_DEEP)

    # Crisp secondary sweeping white seafoam accent curving down-right cleanly below upper swells
    y_foam2_t = norm_eval([
        (0.50, 0.87), (0.60, 0.84), (0.70, 0.72), (0.80, 0.54),
        (0.90, 0.41), (0.98, 0.37), (1.02, 0.40),
    ])
    y_foam2_b = [
        y + (0.036 * math.sin(max(0.0, min(1.0, (x / W - 0.50) / 0.52)) * math.pi)) * H
        for x, y in zip(xs, y_foam2_t)
    ]
    sub_idx = [i for i, x in enumerate(xs) if 0.50 * W <= x <= W]
    fill_wave_band(
        canvas,
        [xs[i] for i in sub_idx],
        [y_foam2_t[i] for i in sub_idx],
        [y_foam2_b[i] for i in sub_idx],
        (242, 246, 250, 235),
    )

    # Garuda 50 Crimson Red Accent Curves — one clean sweeping swoosh per side inside dominant Navy swells
    y_red_l = [0.46 * ym + 0.54 * yd for ym, yd in zip(y_main, y_mid)]
    draw_tapered_ribbon(
        canvas, xs, y_red_l, max_half_w=11.5 * S, x_start=0.01, x_end=0.39, W_total=W,
        color_a=CRIMSON_RICH, color_b=CRIMSON_BRIGHT, shimmer_freq=2.0, p_in=0.55, p_out=1.05,
    )
    y_red_r = [0.38 * ym + 0.62 * yd for ym, yd in zip(y_main, y_mid)]
    draw_tapered_ribbon(
        canvas, xs, y_red_r, max_half_w=11.5 * S, x_start=0.60, x_end=0.99, W_total=W,
        color_a=CRIMSON_RICH, color_b=CRIMSON_BRIGHT, shimmer_freq=2.2, p_in=1.10, p_out=0.55,
    )

    # Crisp high-res Ship positioned neatly inside Tile 3 (x ≈ 0.712, cleanly right of the 0.667 red seam!)
    ship = make_clean_ship_silhouette(target_h=int(H * 0.27))
    ship_x = int(W * 0.712 - ship.width // 2)
    idx_s = min(range(len(xs)), key=lambda i: abs(xs[i] - W * 0.712))
    ship_y = int(y_crest[idx_s] - ship.height * 0.76)
    canvas.alpha_composite(ship, (ship_x, ship_y))

    # Draw delicate metallic gold trim ribbons AFTER ship hull & red accents ("sedikit gold")
    y_gold1 = [y + 0.018 * H for y in y_main]
    draw_tapered_gold_ribbon(canvas, xs, y_gold1, max_half_w=3.6 * S, x_start=0.0, x_end=0.58, W_total=W)

    y_gold2 = [y - 0.012 * H for y in y_main]
    draw_tapered_gold_ribbon(canvas, xs, y_gold2, max_half_w=3.2 * S, x_start=0.45, x_end=0.80, W_total=W)

    y_gold3 = [y + 0.016 * H for y in y_main]
    draw_tapered_gold_ribbon(canvas, xs, y_gold3, max_half_w=3.5 * S, x_start=0.68, x_end=0.98, W_total=W)

    out = canvas.resize((W_out, H_out), Image.Resampling.LANCZOS)
    out.save(LAYERS_DIR / "garuda_bottom_wave_wide.png", "PNG")
    print("Saved 2x Ultra-HD vector wide wave:", out.size)


def build_tall_wave():
    """Build 2240 x 660 Ultra-HD bottom ocean wave for Single Feed via 2x supersampling (4480 x 1320)."""
    W_out, H_out = 2240, 660
    S = 2
    W, H = W_out * S, H_out * S
    xs = [float(i) for i in range(0, W + 1, 8)]
    if xs[-1] != W:
        xs.append(float(W))

    def norm_eval(knots_norm):
        knots = [(kx * W, ky * H) for kx, ky in knots_norm]
        return eval_spline(knots, xs)

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bot = [float(H + 10)] * len(xs)

    y_crest = norm_eval([
        (-0.02, 0.30), (0.14, 0.10), (0.28, 0.08), (0.44, 0.22),
        (0.60, 0.42), (0.74, 0.48), (0.88, 0.34), (1.02, 0.38),
    ])
    y_gap = [y + (0.040 + 0.022 * math.sin((x / W) * math.pi * 1.8)) * H for x, y in zip(xs, y_crest)]
    y_main = norm_eval([
        (-0.02, 0.38), (0.15, 0.16), (0.31, 0.14), (0.48, 0.30),
        (0.64, 0.50), (0.76, 0.54), (0.89, 0.38), (1.02, 0.43),
    ])
    y_mid = norm_eval([
        (-0.02, 0.64), (0.16, 0.36), (0.34, 0.38), (0.54, 0.62),
        (0.72, 0.66), (0.88, 0.46), (1.02, 0.52),
    ])
    y_fore = norm_eval([
        (-0.02, 0.78), (0.20, 0.48), (0.42, 0.58), (0.64, 0.76),
        (0.84, 0.58), (1.02, 0.62),
    ])

    fill_wave_band(canvas, xs, y_crest, [y + 10 for y in y_main], (244, 247, 251, 255))
    fill_wave_band(canvas, xs, y_crest, y_gap, NAVY_TOP)
    fill_wave_band(canvas, xs, y_main, bot, NAVY_MID)
    fill_wave_band(canvas, xs, y_mid, bot, NAVY_DARK)
    fill_wave_band(canvas, xs, y_fore, bot, NAVY_DEEP)

    # White crest foam swoosh near center-right (flowing smoothly beneath main wave edge)
    y_foam = norm_eval([
        (0.50, 0.76), (0.62, 0.74), (0.74, 0.66), (0.86, 0.56), (0.95, 0.52), (1.02, 0.55),
    ])
    y_foam_b = [
        y + (0.036 * math.sin(max(0.0, min(1.0, (x / W - 0.50) / 0.52)) * math.pi)) * H
        for x, y in zip(xs, y_foam)
    ]
    sub_idx = [i for i, x in enumerate(xs) if 0.50 * W <= x <= W]
    fill_wave_band(
        canvas,
        [xs[i] for i in sub_idx],
        [y_foam[i] for i in sub_idx],
        [y_foam_b[i] for i in sub_idx],
        (242, 246, 250, 235),
    )

    # Garuda 50 Crimson Red Accent Swooshes inside dominant blue swells for Single Feed
    y_red_t1 = [0.46 * ym + 0.54 * yd for ym, yd in zip(y_main, y_mid)]
    draw_tapered_ribbon(
        canvas, xs, y_red_t1, max_half_w=9.5 * S, x_start=0.01, x_end=0.52, W_total=W,
        color_a=CRIMSON_RICH, color_b=CRIMSON_BRIGHT, shimmer_freq=2.0, p_in=0.55, p_out=1.05,
    )
    y_red_t2 = [0.38 * ym + 0.62 * yd for ym, yd in zip(y_main, y_mid)]
    draw_tapered_ribbon(
        canvas, xs, y_red_t2, max_half_w=8.5 * S, x_start=0.66, x_end=1.00, W_total=W,
        color_a=CRIMSON_RICH, color_b=CRIMSON_BRIGHT, shimmer_freq=2.4, p_in=1.00, p_out=0.55,
    )

    y_g1 = [y + 0.022 * H for y in y_main]
    draw_tapered_gold_ribbon(canvas, xs, y_g1, max_half_w=3.2 * S, x_start=0.0, x_end=0.72, W_total=W)

    y_g2 = [y + 0.020 * H for y in y_mid]
    draw_tapered_gold_ribbon(canvas, xs, y_g2, max_half_w=3.0 * S, x_start=0.62, x_end=1.00, W_total=W)

    out = canvas.resize((W_out, H_out), Image.Resampling.LANCZOS)
    out.save(LAYERS_DIR / "garuda_bottom_wave_tall.png", "PNG")
    print("Saved 2x Ultra-HD vector tall wave:", out.size)


if __name__ == "__main__":
    build_wide_wave()
    build_tall_wave()
