"""
GARUDA 50 CIPY — 50th SSEAYP 2027
"Passenger Profile" In-Flight Boarding Pass IG Story Engine (v2)
Native 2x Ultra-HD · IG Story 9:16 · 2160 x 3840 px

Companion series to the Flight-to-Japan countdown (render_countdown.py):
  - Same day = same couple. Left delegate of the countdown pair = Seat A, right = Seat B.
  - Same aerial vista, 3-logo lockup, diplomatic nameplate, and sculpted maritime footer.
  - Baju Adat portrait (normalized via ADAT_METRICS) + Boarding Pass card featuring:
        IN-FLIGHT MEAL  -> Favorite Dish (English, keeping authentic Indonesian food names)
        BEVERAGE        -> Favorite Drink (English)
        NOW PLAYING     -> Real official Album Cover Art + Spotify-style in-flight player
        NOW SHOWING     -> Real official Movie Poster + Admit One cinema ticket
        CABIN NOTE      -> Optional fun fact strip (Rick & Naufal)

Usage:
    python 02_Guardians_of_Nusantara/render_passenger_profile.py --day 10
    python 02_Guardians_of_Nusantara/render_passenger_profile.py --key bengkulu
    python 02_Guardians_of_Nusantara/render_passenger_profile.py --day all
"""

import argparse
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

import render_delegate as rd
import render_grand_contingent as rgc
import render_countdown as rcd

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config" / "delegates.json"
MEDIA_DIR = ROOT / "assets" / "profile_media"
OUT_DIR = ROOT / "outputs" / "04_Passenger_Profile_Story"
OUT_DIR_INDONESIA = ROOT / "outputs" / "04b_Passenger_Profile_Top_Indonesia_Story"

S = rd.S
sc = rd.sc

NAVY = rd.NAVY
NAVY_DARK = rcd.NAVY_DARK
RED = rd.RED
RED_DEEP = rd.RED_DEEP
GOLD = rd.GOLD
WHITE = rd.WHITE
IVORY = (252, 249, 242, 255)
CREAM = (250, 242, 226, 255)
INK_SOFT = (78, 96, 116, 255)

# ---------------------------------------------------------------------------
# Profile data (English, keeping authentic Indonesian food names)
# ---------------------------------------------------------------------------
PROFILES = {
    "jatim": {
        "nick": "Fiki",
        "mafa": "Spesial Soto Boyolali",
        "mifa": "Iced Water",
        "song": "Negoro Angin — Denny Caknan",
        "movie": "Harry Potter Series",
    },
    "jambi": {
        "nick": "Hz",
        "mafa": "All About Seafood",
        "mifa": "Zamzam Water",
        "song": "I Think They Call This Love — Elliot James Reay",
        "movie": "Inside Out",
    },
    "sulsel": {
        "nick": "Dije",
        "mafa": "Bubur Ayam",
        "mifa": "Iced Water",
        "song": "Africa — Toto",
        "movie": "3 Idiots",
    },
    "banten": {
        "nick": "Rick",
        "mafa": "Nasi Goreng",
        "mifa": "Americano",
        "song": "Seperti Rahim Ibu — Efek Rumah Kaca",
        "movie": "Divergent",
        "fun_fact": "Currently hooked on watching tembiluk mukbang",
    },
    "sultra": {
        "nick": "Naufal",
        "mafa": "Ayam Sambal Bawang",
        "mifa": "Chocolate Milk",
        "song": "Break My Heart Again — FINNEAS",
        "movie": "5 Centimeters per Second",
        "fun_fact": "5 cm per second? Honestly a real tearjerker",
    },
    "sumsel": {
        "nick": "Andini",
        "mafa": "Pempek Keriting Candy",
        "mifa": "Cinnamon Chocolate",
        "song": "Soleram",
        "movie": "The Sound of Music",
    },
    "kalsel": {
        "nick": "Gastin",
        "mafa": "Soto Banjar",
        "mifa": "Strong Coffee",
        "song": "About You — The 1975",
        "movie": "Kung Fu Panda Trilogy",
    },
    "ntt": {
        "nick": "Ecy",
        "mafa": "Se'i",
        "mifa": "Hot Chocolate",
        "song": "Any Tulus & Yura Yunita Songs",
        "movie": "Barbie & the Diamond Castle",
    },
    "kalteng": {
        "nick": "Avi",
        "mafa": "Dimsum Mentai",
        "mifa": "Deep Roast Oolong Milk Tea",
        "song": "LANY & NCT Dream Songs",
        "movie": "The Chronicles of Narnia",
    },
    "kaltim": {
        "nick": "Fiza",
        "mafa": "Pisang Goreng",
        "mifa": "Chagee Peach White Oolong",
        "song": "Manusia — Barasuara",
        "movie": "Lion",
    },
    "kepri": {
        "nick": "Awrel",
        "mafa": "Mie Ayam",
        "mifa": "Milk Coffee",
        "song": "On Bended Knee — Boyz II Men",
        "movie": "You're the Apple of My Eye",
    },
    "papua": {
        "nick": "Jes",
        "mafa": "Ikan Teri Medan Rica-Rica",
        "mifa": "Iced Chocolate Caramel",
        "song": "Suga Suga — Baby Bash",
        "movie": "The Adventures of Tintin",
    },
    "aceh": {
        "nick": "Toni",
        "mafa": "Nasi Uduk",
        "mifa": "Soursop Juice",
        "song": "Goodbye to a Lover — Isak Danielson",
        "movie": "Grave of the Fireflies",
    },
    "jakarta": {
        "nick": "Bintang",
        "mafa": "Ketoprak",
        "mifa": "Iced Water",
        "song": "Hold On — Jonas Brothers",
        "movie": "Superman",
    },
    "lampung": {
        "nick": "Afifah",
        "mafa": "Seafood",
        "mifa": "Iced Teh Tarik",
        "song": "Superpowers — Daniel Caesar",
        "movie": "While You Were Sleeping",
    },
    "bengkulu": {
        "nick": "Suri",
        "mafa": "Cheesecake",
        "mifa": "Fresh Milk",
        "song": "Any Coldplay Songs",
        "movie": "Alice in Wonderland",
    },
    "sumut": {
        "nick": "Ainal",
        "mafa": "Anything Spicy & Soupy",
        "mifa": "Orange Juice",
        "song": "Any SZA Songs",
        "movie": "Harry Potter",
    },
    "jabar": {
        "nick": "Giany",
        "mafa": "Sop Burtok",
        "mifa": "Coconut Water",
        "song": "Lush Life — Zara Larsson",
        "movie": "Project Hail Mary",
    },
    "sulbar": {
        "nick": "Haerul",
        "mafa": "Ayam Goreng Kecap",
        "mifa": "Cold Fresh Milk",
        "song": "Piano Man — Billy Joel",
        "movie": "Interstellar",
    },
    "malut": {
        "nick": "Nadia",
        "mafa": "Anything with Peanut Sauce",
        "mifa": "Iced Latte",
        "song": "The Cranberries & Perunggu Songs",
        "movie": "Haikyu!! The Movie",
        "fun_fact": "Peanut sauce lover: ketoprak, sate, gado-gado, tahu telur, rujak buah",
    },
}

PROFILE_VARIANTS = {
    ("sulbar", "v2"): {
        "song": "folklore — Taylor Swift",
        "album_art": "sulbar_v2.jpg",
    },
}

# Universal face scale & eye horizon (100% identical across all 20 delegates!)
UNIFORM_FACE_H = 100
UNIFORM_EYE_Y = 592

# Per-delegate calibration overrides (target_face_h, target_eye_y) so visual face/torso framing
# matches the cohort benchmark without altering shared ADAT_METRICS used by Grand Contingent.
PORTRAIT_TUNING = {
    "sultra": (114, 576),  # Naufal: lift & zoom in slightly to match cohort face scale
    "malut":  (88,  580),  # Nadia: zoom out slightly & lift eyes to match cohort face scale
}


# ---------------------------------------------------------------------------
# Typography helpers
# ---------------------------------------------------------------------------
def text_w(d, text, fnt, tracking=0.0):
    if tracking == 0:
        return d.textlength(text, font=fnt)
    return sum(d.textlength(ch, font=fnt) + tracking for ch in text) - tracking


def draw_left(d, x, y, text, fnt, fill, tracking=0.0):
    """Left-aligned text whose cap top sits at y."""
    bb = d.textbbox((0, 0), "H", font=fnt)
    yy = y - bb[1]
    if tracking == 0:
        d.text((x, yy), text, font=fnt, fill=fill)
        return d.textlength(text, font=fnt)
    cx = x
    for ch in text:
        d.text((cx, yy), ch, font=fnt, fill=fill)
        cx += d.textlength(ch, font=fnt) + tracking
    return cx - x - tracking


def fit_wrap(d, text, font_name, max_size, min_size, max_w, max_lines):
    size = max_size
    while True:
        fnt = rd.font(font_name, sc(size))
        words = text.split()
        lines, cur = [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if d.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        ok = len(lines) <= max_lines and all(d.textlength(l, font=fnt) <= max_w for l in lines)
        if ok or size <= min_size:
            return fnt, lines, size
        size -= 1


def draw_text_block(d, x, y_center, lines, fnt, fill, line_gap_ratio=1.20, align="left", box_w=0):
    asc_bb = d.textbbox((0, 0), "Hg", font=fnt)
    lh = int((asc_bb[3] - asc_bb[1]) * line_gap_ratio)
    total = lh * len(lines)
    y = y_center - total // 2
    for ln in lines:
        lx = x
        if align == "center":
            lx = x + (box_w - d.textlength(ln, font=fnt)) / 2
        d.text((lx, y - asc_bb[1]), ln, font=fnt, fill=fill)
        y += lh


# ---------------------------------------------------------------------------
# Vector icons & media helpers
# ---------------------------------------------------------------------------
def icon_meal(d, cx, cy, r, col=WHITE):
    w = max(2, int(r * 0.11))
    fx = cx - int(r * 0.30)
    top, bot = cy - int(r * 0.52), cy + int(r * 0.55)
    for dx in (-int(r * 0.15), 0, int(r * 0.15)):
        d.line([(fx + dx, top), (fx + dx, cy - int(r * 0.12))], fill=col, width=w)
    d.rounded_rectangle([fx - int(r * 0.19), cy - int(r * 0.16), fx + int(r * 0.19), cy - int(r * 0.02)], radius=w, fill=col)
    d.line([(fx, cy - int(r * 0.05)), (fx, bot)], fill=col, width=int(w * 1.3))
    kx = cx + int(r * 0.28)
    d.polygon([(kx - int(r * 0.06), top), (kx + int(r * 0.17), top + int(r * 0.22)), (kx + int(r * 0.13), cy + int(r * 0.02)), (kx - int(r * 0.06), cy + int(r * 0.02))], fill=col)
    d.line([(kx, cy), (kx, bot)], fill=col, width=int(w * 1.3))


def icon_cup(d, cx, cy, r, col=WHITE):
    w = max(2, int(r * 0.10))
    x0, x1 = cx - int(r * 0.40), cx + int(r * 0.22)
    y0, y1 = cy - int(r * 0.12), cy + int(r * 0.48)
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(r * 0.14), fill=col)
    d.arc([x1 - int(r * 0.12), y0 + int(r * 0.06), x1 + int(r * 0.26), y0 + int(r * 0.40)], start=-90, end=90, fill=col, width=w)
    for sx in (cx - int(r * 0.26), cx - int(r * 0.09), cx + int(r * 0.08)):
        d.arc([sx - int(r * 0.07), cy - int(r * 0.58), sx + int(r * 0.07), cy - int(r * 0.38)], start=90, end=270, fill=col, width=max(2, int(w * 0.8)))
        d.arc([sx - int(r * 0.07), cy - int(r * 0.40), sx + int(r * 0.07), cy - int(r * 0.20)], start=270, end=90, fill=col, width=max(2, int(w * 0.8)))


def icon_note(d, cx, cy, r, col=WHITE):
    w = max(2, int(r * 0.12))
    hx1, hy1 = cx - int(r * 0.30), cy + int(r * 0.34)
    hx2, hy2 = cx + int(r * 0.30), cy + int(r * 0.22)
    rr = int(r * 0.17)
    d.ellipse([hx1 - rr, hy1 - int(rr * 0.8), hx1 + rr, hy1 + int(rr * 0.8)], fill=col)
    d.ellipse([hx2 - rr, hy2 - int(rr * 0.8), hx2 + rr, hy2 + int(rr * 0.8)], fill=col)
    t1, t2 = (hx1 + rr - w // 2, cy - int(r * 0.42)), (hx2 + rr - w // 2, cy - int(r * 0.54))
    d.line([(t1[0], hy1), t1], fill=col, width=w)
    d.line([(t2[0], hy2), t2], fill=col, width=w)
    d.polygon([t1, t2, (t2[0], t2[1] + int(r * 0.20)), (t1[0], t1[1] + int(r * 0.20))], fill=col)


def icon_plane(d, cx, cy, size, col):
    s = size / 36.0
    def p(x, y):
        return (cx + x * s, cy + y * s)
    for poly in (
        [p(4, -1.6), p(-5.8, -14.5), p(-10, -14.5), p(-3.8, -1.6)],
        [p(4, 1.6), p(-5.8, 14.5), p(-10, 14.5), p(-3.8, 1.6)],
        [p(-11, -1.3), p(-15.6, -6.8), p(-18, -6.8), p(-14.8, -1.3)],
        [p(-11, 1.3), p(-15.6, 6.8), p(-18, 6.8), p(-14.8, 1.3)],
        [p(-17, -1.8), p(11.8, -2.2), p(18.2, 0), p(11.8, 2.2), p(-17, 1.8)],
    ):
        d.polygon(poly, fill=col)


def disc_icon(d, cx, cy, r, fill, kind):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    d.ellipse([cx - r + sc(3), cy - r + sc(3), cx + r - sc(3), cy + r - sc(3)], outline=(255, 255, 255, 90), width=max(1, sc(1)))
    {"meal": icon_meal, "cup": icon_cup, "note": icon_note}[kind](d, cx, cy, int(r * 0.78))


def load_rounded_media(
    path: Path,
    size: tuple[int, int],
    radius: int,
    border_col=(255, 255, 255, 110),
    warm_grade: bool = False,
    centering: tuple[float, float] = (0.5, 0.5),
) -> Image.Image | None:
    if not path.exists():
        return None
    raw = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    img_rgb = ImageOps.fit(raw, size, method=Image.Resampling.LANCZOS, centering=centering)
    if warm_grade:
        img_rgb = ImageEnhance.Color(img_rgb).enhance(1.08)
        img_rgb = ImageEnhance.Contrast(img_rgb).enhance(1.05)
        img_rgb = ImageEnhance.Brightness(img_rgb).enhance(1.02)
        warm_tint = Image.new("RGB", size, (252, 244, 228))
        img_rgb = Image.blend(img_rgb, warm_tint, 0.06)
    img = img_rgb.convert("RGBA")
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=255)
    img.putalpha(mask)
    if border_col:
        bd = ImageDraw.Draw(img)
        bd.rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius, outline=border_col, width=max(2, sc(1.4)))
    return img


def draw_barcode(d, x0, y0, x1, y1, seed, col=NAVY_DARK, vertical=False):
    import random
    rng = random.Random(seed)
    if vertical:
        y = y0
        while y < y1:
            bw = rng.choice([1, 1, 2, 3]) * max(1, sc(1.6))
            if rng.random() < 0.62:
                d.rectangle([x0, y, x1, min(y1, y + bw - 1)], fill=col)
            y += bw + max(1, sc(1.4))
    else:
        x = x0
        while x < x1:
            bw = rng.choice([1, 1, 2, 3]) * max(1, sc(1.6))
            if rng.random() < 0.62:
                d.rectangle([x, y0, min(x1, x + bw - 1), y1], fill=col)
            x += bw + max(1, sc(1.4))


# ---------------------------------------------------------------------------
# Boarding pass card (with real Album Cover Art & Movie Poster)
# ---------------------------------------------------------------------------
def build_boarding_pass(key: str, cfg: dict, prof: dict, seat: str, day: int) -> Image.Image:
    CW, CH = sc(968), sc(676)
    pad = sc(28)
    card = Image.new("RGBA", (CW, CH), IVORY)
    d = ImageDraw.Draw(card)

    # 1. Header strip (deep navy gradient)
    hh = sc(62)
    grad = Image.new("RGBA", (CW, 1))
    gp = grad.load()
    for x in range(CW):
        r, g, b = rcd._lerp_rgb((10, 32, 54), (24, 70, 110), x / float(CW - 1))
        gp[x, 0] = (r, g, b, 255)
    card.paste(grad.resize((CW, hh), Image.Resampling.NEAREST), (0, 0))
    d = ImageDraw.Draw(card)
    icon_plane(d, pad + sc(18), hh // 2, sc(32), GOLD)
    f_h = rd.font("Montserrat-800.ttf", sc(18.5))
    draw_left(d, pad + sc(46), hh // 2 - sc(7), "BOARDING PASS", f_h, WHITE, tracking=4.2 * S)
    f_hr = rd.font("Montserrat-700.ttf", sc(13))
    route = "INDONESIA   ·   JAPAN"
    rw = text_w(d, route, f_hr, 2.6 * S)
    draw_left(d, CW - pad - rw, hh // 2 - sc(5), route, f_hr, (238, 208, 146, 255), tracking=2.6 * S)

    # 2. Provincial wastra ribbon under the header
    wastra_h = sc(14)
    try:
        wst = rd.load_img(cfg["batik_divider"]).convert("RGBA")
        if wst.height > wst.width:
            wst = wst.rotate(90, expand=True)
        cw0 = int(wst.width * 0.08)
        wst = wst.crop((cw0, 0, wst.width - cw0, wst.height))
        wst = ImageOps.fit(wst, (CW, wastra_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        card.alpha_composite(wst, (0, hh))
    except Exception:
        d.rectangle([0, hh, CW, hh + wastra_h], fill=RED)
    d = ImageDraw.Draw(card)
    d.line([(0, hh + wastra_h), (CW, hh + wastra_h)], fill=GOLD, width=sc(2))

    # 3. Flight route & boarding info row: FROM <PROVINCE>  ✈  TO TOKYO | FLIGHT | SEAT | BOARDING
    iy = hh + wastra_h + sc(18)
    avail = CW - pad * 2
    f_lbl = rd.font("Montserrat-700.ttf", sc(11.5))

    # Column widths (generous room for long provinces + crisp TO TOKYO)
    w_from = int(avail * 0.34)
    w_arr  = sc(44)
    w_to   = int(avail * 0.17)
    w_flt  = int(avail * 0.13)
    w_seat = int(avail * 0.14)
    w_brd  = avail - (w_from + w_arr + w_to + w_flt + w_seat)

    def draw_col(cx0: int, cw: int, lbl: str, val: str, col, draw_div: bool = True):
        draw_left(d, cx0, iy, lbl, f_lbl, INK_SOFT, tracking=2.0 * S)
        vs = 39
        while vs > 20:
            f_val = rd.font("BebasNeue-Regular.ttf", sc(vs))
            if text_w(d, val, f_val, 1.4 * S) <= cw - sc(18):
                break
            vs -= 1
        draw_left(d, cx0, iy + sc(21), val, f_val, col, tracking=1.4 * S)
        if draw_div:
            d.line([(cx0 + cw - sc(10), iy - sc(2)), (cx0 + cw - sc(10), iy + sc(56))], fill=(18, 59, 93, 40), width=max(1, sc(1)))

    x = pad
    draw_col(x, w_from, "FROM", cfg["province"].upper(), NAVY, draw_div=False)
    x += w_from
    # Small gold airplane icon bridging FROM -> TO
    icon_plane(d, x + w_arr // 2 - sc(4), iy + sc(38), sc(26), GOLD)
    x += w_arr
    draw_col(x, w_to, "TO", "TOKYO", RED_DEEP, draw_div=True)
    x += w_to
    draw_col(x, w_flt, "FLIGHT", "G50", NAVY, draw_div=True)
    x += w_flt
    draw_col(x, w_seat, "SEAT", seat, RED_DEEP, draw_div=True)
    x += w_seat
    draw_col(x, w_brd, "BOARDING", f"H-{day}" if day > 0 else "D-DAY", RED_DEEP, draw_div=False)

    # 4. Perforation line
    perf_y = iy + sc(74)
    dash, gap = sc(10), sc(8)
    xx = sc(30)
    while xx < CW - sc(30):
        d.line([(xx, perf_y), (min(CW - sc(30), xx + dash), perf_y)], fill=(18, 59, 93, 80), width=max(2, sc(1.6)))
        xx += dash + gap

    # 5. Row 1 — In-Flight Meal & Beverage tiles (with centered, warm-graded culinary photo thumbnails!)
    ty = perf_y + sc(18)
    th = sc(158)
    tgap = sc(20)
    tw = (CW - pad * 2 - tgap) // 2
    MEDIA_CENTERING = {
        ("food", "jabar"):   (0.22, 0.55),
        ("food", "kaltim"):  (0.76, 0.36),
        ("food", "sultra"):  (0.66, 0.55),
        ("drink", "jabar"):  (0.50, 0.85),
    }
    tiles = [
        ("IN-FLIGHT MEAL", "Favorite Dish", prof["mafa"], RED, "meal", MEDIA_DIR / "foods" / f"{key}.jpg", MEDIA_CENTERING.get(("food", key), (0.5, 0.5))),
        ("BEVERAGE", "Favorite Drink", prof["mifa"], NAVY, "cup", MEDIA_DIR / "drinks" / f"{key}.jpg", MEDIA_CENTERING.get(("drink", key), (0.5, 0.5))),
    ]
    for i, (lbl, sub, val, col, kind, media_path, ctr) in enumerate(tiles):
        tx = pad + i * (tw + tgap)
        d.rounded_rectangle([tx, ty, tx + tw, ty + th], radius=sc(14), fill=(255, 255, 255, 255), outline=(217, 164, 65, 150), width=max(2, sc(1.4)))

        thumb_sz = sc(122)
        thumb_x = tx + sc(16)
        thumb_y = ty + (th - thumb_sz) // 2
        thumb = load_rounded_media(media_path, (thumb_sz, thumb_sz), radius=sc(12), border_col=(217, 164, 65, 210), warm_grade=True, centering=ctr)
        if thumb is not None:
            rd.paste_soft_shadow(card, thumb, (thumb_x, thumb_y), alpha_scale=0.24, blur=sc(7), offset=(0, sc(3)))
            d = ImageDraw.Draw(card)
            # Small subtle corner badge disc anchored at top-left of thumbnail
            br = sc(15)
            disc_icon(d, thumb_x + sc(8) + br, thumb_y + sc(8) + br, br, col, kind)
            text_x = thumb_x + thumb_sz + sc(18)
            text_w_max = (tx + tw - sc(16)) - text_x
            f_t = rd.font("Montserrat-800.ttf", sc(13.5))
            draw_left(d, text_x, ty + sc(20), lbl, f_t, col if col != NAVY else NAVY, tracking=2.0 * S)
            f_s = rd.font("Montserrat-500.ttf", sc(11.5))
            draw_left(d, text_x, ty + sc(41), sub, f_s, INK_SOFT)
            f_v, lines, _ = fit_wrap(d, val, "PlayfairDisplay-Italic-700.ttf", 29, 17, text_w_max, 3)
            draw_text_block(d, text_x, ty + sc(104), lines, f_v, NAVY_DARK, line_gap_ratio=1.18)
        else:
            ir = sc(25)
            disc_icon(d, tx + sc(20) + ir, ty + sc(18) + ir, ir, col, kind)
            f_t = rd.font("Montserrat-800.ttf", sc(15))
            draw_left(d, tx + sc(80), ty + sc(23), lbl, f_t, col if col != NAVY else NAVY, tracking=2.4 * S)
            f_s = rd.font("Montserrat-500.ttf", sc(12.5))
            draw_left(d, tx + sc(80), ty + sc(46), sub, f_s, INK_SOFT)
            f_v, lines, _ = fit_wrap(d, val, "PlayfairDisplay-Italic-700.ttf", 34, 20, tw - sc(44), 2)
            draw_text_block(d, tx + sc(22), ty + sc(114), lines, f_v, NAVY_DARK, line_gap_ratio=1.20)

    # 6. Row 2 — Now Playing (with real official Album Cover Art!)
    py = ty + th + sc(16)
    ph = sc(124)
    px0, px1 = pad, CW - pad
    pl = Image.new("RGBA", (px1 - px0, ph), (0, 0, 0, 0))
    pg = Image.new("RGBA", (px1 - px0, 1))
    pgp = pg.load()
    for x in range(px1 - px0):
        r, g, b = rcd._lerp_rgb((12, 36, 60), (22, 62, 98), x / float(px1 - px0 - 1))
        pgp[x, 0] = (r, g, b, 255)
    pg = pg.resize((px1 - px0, ph), Image.Resampling.NEAREST)
    pm = Image.new("L", (px1 - px0, ph), 0)
    ImageDraw.Draw(pm).rounded_rectangle([0, 0, px1 - px0 - 1, ph - 1], radius=sc(16), fill=255)
    pg.putalpha(pm)
    pl.alpha_composite(pg)
    card.alpha_composite(pl, (px0, py))
    d = ImageDraw.Draw(card)

    # Real Album Cover Art (fallback to gradient note if missing)
    aa = sc(94)
    ax, ay = px0 + sc(15), py + (ph - aa) // 2
    album_file = prof.get("album_art", f"{key}.jpg")
    album_art = load_rounded_media(MEDIA_DIR / "albums" / album_file, (aa, aa), radius=sc(10), border_col=(255, 255, 255, 130))
    if album_art is not None:
        rd.paste_soft_shadow(card, album_art, (ax, ay), alpha_scale=0.35, blur=sc(8), offset=(0, sc(3)))
    else:
        art = Image.new("RGBA", (aa, aa))
        ap = art.load()
        for yy in range(aa):
            for xx2 in range(aa):
                t = (xx2 + yy) / float(2 * aa - 2)
                r, g, b = rcd._lerp_rgb((215, 25, 32), (217, 164, 65), t)
                ap[xx2, yy] = (r, g, b, 255)
        am = Image.new("L", (aa, aa), 0)
        ImageDraw.Draw(am).rounded_rectangle([0, 0, aa - 1, aa - 1], radius=sc(10), fill=255)
        art.putalpha(am)
        icon_note(ImageDraw.Draw(art), aa // 2, aa // 2, int(aa * 0.40))
        card.alpha_composite(art, (ax, ay))
    d = ImageDraw.Draw(card)

    tx0 = ax + aa + sc(22)
    ctrl_w = sc(150)
    max_song_w = px1 - tx0 - ctrl_w - sc(10)
    f_np = rd.font("Montserrat-700.ttf", sc(12))
    draw_left(d, tx0, py + sc(16), "NOW PLAYING  ·  FAVORITE SONG", f_np, GOLD, tracking=2.2 * S)

    song_raw = prof["song"]
    if " — " in song_raw:
        s_title, s_artist = song_raw.split(" — ", 1)
        f_song, s_lines, _ = fit_wrap(d, s_title, "Montserrat-700.ttf", 26, 16, max_song_w, 1)
        draw_left(d, tx0, py + sc(38), s_lines[0], f_song, WHITE)
        f_art, a_lines, _ = fit_wrap(d, s_artist, "Montserrat-500.ttf", 16.5, 13, max_song_w, 1)
        draw_left(d, tx0, py + sc(71), a_lines[0], f_art, (218, 228, 240, 230))
    else:
        f_song, s_lines, _ = fit_wrap(d, song_raw, "Montserrat-700.ttf", 27, 16, max_song_w, 1)
        draw_left(d, tx0, py + sc(45), s_lines[0], f_song, WHITE)

    # Progress bar
    bar_y = py + ph - sc(20)
    bx0, bx1 = tx0, px1 - sc(24)
    d.rounded_rectangle([bx0, bar_y - sc(2), bx1, bar_y + sc(2)], radius=sc(2), fill=(255, 255, 255, 70))
    prog = bx0 + int((bx1 - bx0) * 0.42)
    d.rounded_rectangle([bx0, bar_y - sc(2), prog, bar_y + sc(2)], radius=sc(2), fill=GOLD)
    d.ellipse([prog - sc(5.5), bar_y - sc(5.5), prog + sc(5.5), bar_y + sc(5.5)], fill=WHITE)

    # Playback controls
    ccx, ccy = px1 - sc(80), py + sc(48)
    pr = sc(20)
    d.ellipse([ccx - pr, ccy - pr, ccx + pr, ccy + pr], fill=WHITE)
    d.rectangle([ccx - sc(7), ccy - sc(8), ccx - sc(3), ccy + sc(8)], fill=NAVY_DARK)
    d.rectangle([ccx + sc(3), ccy - sc(8), ccx + sc(7), ccy + sc(8)], fill=NAVY_DARK)
    for sgn in (-1, 1):
        bx = ccx + sgn * sc(46)
        tri = [(bx - sgn * sc(7), ccy - sc(8)), (bx - sgn * sc(7), ccy + sc(8)), (bx + sgn * sc(5), ccy)]
        d.polygon(tri, fill=(255, 255, 255, 220))
        d.line([(bx + sgn * sc(7), ccy - sc(8)), (bx + sgn * sc(7), ccy + sc(8))], fill=(255, 255, 255, 220), width=sc(2.4))

    # 7. Row 3 — Now Showing (Cinema Ticket with real official Movie Poster!)
    ky = py + ph + sc(16)
    kh = sc(148)
    kx0, kx1 = pad, CW - pad
    stub_l, stub_r = sc(60), sc(104)
    d.rounded_rectangle([kx0, ky, kx1, ky + kh], radius=sc(12), fill=CREAM, outline=(217, 164, 65, 160), width=max(2, sc(1.4)))
    d.rounded_rectangle([kx0, ky, kx0 + stub_l, ky + kh], radius=sc(12), fill=RED_DEEP)
    d.rectangle([kx0 + stub_l - sc(14), ky, kx0 + stub_l, ky + kh], fill=RED_DEEP)
    nr = sc(9)
    for sx in (kx0 + stub_l, kx1 - stub_r):
        for sy in (ky, ky + kh):
            d.ellipse([sx - nr, sy - nr, sx + nr, sy + nr], fill=IVORY)
        yy = ky + nr + sc(6)
        while yy < ky + kh - nr - sc(6):
            d.line([(sx, yy), (sx, yy + sc(6))], fill=(18, 59, 93, 90) if sx != kx0 + stub_l else (255, 255, 255, 140), width=max(1, sc(1.4)))
            yy += sc(12)

    # Vertical CINEMA stub label
    f_ad = rd.font("Montserrat-800.ttf", sc(14.5))
    adm = Image.new("RGBA", (kh, stub_l), (0, 0, 0, 0))
    add = ImageDraw.Draw(adm)
    aw = text_w(add, "CINEMA", f_ad, 3.6 * S)
    draw_left(add, (kh - aw) / 2, stub_l // 2 - sc(6.5), "CINEMA", f_ad, WHITE, tracking=3.6 * S)
    adm = adm.rotate(90, expand=True)
    card.alpha_composite(adm, (kx0, ky))
    d = ImageDraw.Draw(card)

    # Real Movie Poster thumbnail inside the ticket
    post_h = kh - sc(22)
    post_w = int(round(post_h * 0.67))
    post_x = kx0 + stub_l + sc(18)
    post_y = ky + (kh - post_h) // 2
    poster = load_rounded_media(MEDIA_DIR / "movies" / f"{key}.jpg", (post_w, post_h), radius=sc(8), border_col=(217, 164, 65, 200))
    if poster is not None:
        rd.paste_soft_shadow(card, poster, (post_x, post_y), alpha_scale=0.30, blur=sc(8), offset=(0, sc(3)))
        mx0 = post_x + post_w + sc(22)
    else:
        mx0 = kx0 + stub_l + sc(24)
    d = ImageDraw.Draw(card)

    mx1 = kx1 - stub_r - sc(18)
    f_ns = rd.font("Montserrat-800.ttf", sc(12.5))
    draw_left(d, mx0, ky + sc(20), "NOW SHOWING  ·  FAVORITE MOVIE", f_ns, RED_DEEP, tracking=2.1 * S)
    f_mv, m_lines, _ = fit_wrap(d, prof["movie"], "PlayfairDisplay-Italic-700.ttf", 34, 19, mx1 - mx0, 2)
    draw_text_block(d, mx0, ky + sc(78), m_lines, f_mv, NAVY_DARK, line_gap_ratio=1.18)
    f_sub_mv = rd.font("Montserrat-600.ttf", sc(11.5))
    draw_left(d, mx0, ky + kh - sc(26), f"IN-FLIGHT CINEMA  ·  SEAT {seat}", f_sub_mv, INK_SOFT, tracking=1.6 * S)

    # Stub barcode
    draw_barcode(d, kx1 - stub_r + sc(22), ky + sc(18), kx1 - sc(20), ky + kh - sc(18), seed=hash(prof["nick"]) & 0xFFFF, vertical=True)

    # 8. Final card silhouette: rounded corners + punched side notches at perforation
    mask = Image.new("L", (CW, CH), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, CW - 1, CH - 1], radius=sc(22), fill=255)
    nr2 = sc(17)
    md.ellipse([-nr2, perf_y - nr2, nr2, perf_y + nr2], fill=0)
    md.ellipse([CW - nr2, perf_y - nr2, CW + nr2, perf_y + nr2], fill=0)
    card.putalpha(ImageChops.multiply(card.split()[3], mask))
    edge = mask.filter(ImageFilter.FIND_EDGES).point(lambda p: 255 if p > 40 else 0)
    edge = edge.filter(ImageFilter.MaxFilter(3))
    gold = Image.new("RGBA", (CW, CH), GOLD)
    gold.putalpha(ImageChops.multiply(edge, mask))
    card.alpha_composite(gold)
    return card


# ---------------------------------------------------------------------------
# Story composition
# ---------------------------------------------------------------------------
def seat_lookup(theme: str = "flight") -> dict:
    out = {}
    for e in rcd.build_schedule(theme):
        for i, k in enumerate(e["delegates"]):
            out[k] = (e, f"{e['day']}{'AB'[i]}" if e["day"] > 0 else "1K")
    return out


def draw_clean_nameplate(canvas: Image.Image, cx: int, top_y: int, name: str, card_max_w: int) -> None:
    """Sleek enamel Indonesia crimson-red & anniversary-gold nameplate (pops cleanly above the navy Boarding Pass header)."""
    name_txt = name.upper()
    tmp = ImageDraw.Draw(canvas)
    sz = 34
    trk = 2.8 * S
    while sz >= 16:
        f_name = rd.font("Cinzel-700.ttf", sc(sz))
        ntw = sum(tmp.textlength(ch, font=f_name) + trk for ch in name_txt) - trk
        if ntw <= card_max_w - sc(56):
            break
        sz -= 1

    nw = min(card_max_w, max(sc(390), int(ntw) + sc(64)))
    nh = sc(60)
    plaque = rd.make_enamel_crimson_ribbon(nw, nh, radius=sc(10), border_w=sc(2.2))
    pd = ImageDraw.Draw(plaque)
    ins = sc(4)
    pd.rounded_rectangle([ins, ins, nw - 1 - ins, nh - 1 - ins], radius=max(3, sc(10) - ins), outline=(255, 255, 255, 48), width=max(1, S // 2))
    _, nth = rd._cap_bbox_metrics(pd, name_txt, f_name)
    rd.draw_tracked_text(pd, nw // 2, round((nh - nth) / 2.0), name_txt, f_name, WHITE, tracking=trk)
    rd.paste_soft_shadow(canvas, plaque, (cx - nw // 2, top_y), alpha_scale=0.34, blur=sc(14), offset=(0, sc(6)))


def make_profile_backdrop(W: int, H: int, entry: dict) -> Image.Image:
    """
    Studio-grade seamless 9:16 backdrop:
      - Samples and softly extends the real photo's own top sky pixels upward (zero color/hue mismatch!).
      - Uses a single continuous, Mach-band-free atmospheric curve ((1 - t)^2.2) from y=0 to y=38%
        so the 3 official logos & PASSENGER PROFILE title stay razor-crisp while the transition is invisible.
    """
    vista_path = ROOT / entry["vista"]
    raw = ImageOps.exif_transpose(Image.open(vista_path)).convert("RGB")

    if entry.get("horizon_extend"):
        src_img = raw
        if "crop_box" in entry:
            cx0, cy0, cx1, cy1 = entry["crop_box"]
            rw, rh = src_img.size
            src_img = src_img.crop((int(rw * cx0), int(rh * cy0), int(rw * cx1), int(rh * cy1)))

        y_start = int(H * 0.14)
        ph_h = H - y_start
        photo = ImageOps.fit(
            src_img, (W, ph_h), method=Image.Resampling.LANCZOS, centering=entry.get("photo_centering", (0.5, 0.45))
        )
        photo = photo.filter(ImageFilter.UnsharpMask(radius=1.1, percent=48, threshold=3))
        photo = ImageEnhance.Brightness(photo).enhance(entry.get("bright", 1.06))
        photo = ImageEnhance.Color(photo).enhance(entry.get("sat", 1.15) * 1.04)
        photo = ImageEnhance.Contrast(photo).enhance(1.05)

        # Seamlessly mirror-extend the real photo's own top sky rows upward + heavy Gaussian blur
        # Must extend past y_start + fade_h so the photo reaches 100% opacity long before ext ends!
        fade_h = sc(420)
        sample_h = min(ph_h, sc(260))
        top_slice = photo.crop((0, 0, W, sample_h))
        ext = ImageOps.flip(top_slice).resize((W, y_start + fade_h + sc(80)), Image.Resampling.LANCZOS)
        ext = ext.filter(ImageFilter.GaussianBlur(radius=sc(60)))

        bg_canvas = Image.new("RGBA", (W, H), (240, 242, 246, 255))
        bg_canvas.paste(ext.convert("RGBA"), (0, 0))

        # Ultra-silky 420 logical px dissolve of the real photo onto its own blurred sky extension
        am = Image.new("L", (1, ph_h), 255)
        apx = am.load()
        for y in range(min(fade_h, ph_h)):
            t = y / float(max(1, fade_h - 1))
            st = t * t * t * (t * (t * 6.0 - 15.0) + 10.0)  # C2 quintic smootherstep (zero Mach bands!)
            apx[0, y] = int(round(255 * st))
        photo_rgba = photo.convert("RGBA")
        photo_rgba.putalpha(am.resize((W, ph_h), Image.Resampling.NEAREST))
        bg_canvas.alpha_composite(photo_rgba, (0, y_start))
        canvas = bg_canvas
    else:
        bg = ImageOps.fit(raw, (W, H), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        bg = bg.filter(ImageFilter.UnsharpMask(radius=1.2, percent=50, threshold=3))
        bg = ImageEnhance.Color(bg).enhance(1.09)
        bg = ImageEnhance.Contrast(bg).enhance(1.05)
        canvas = bg.convert("RGBA")

    # Single continuous C2-smooth atmospheric morning-light lift from y=0 -> y=38% (zero plateau, zero seam!)
    vr, vg, vb = entry["veil_rgb"]
    max_v = 0.62 if entry.get("horizon_extend") else 0.34
    y_end = int(H * 0.38)
    veil_strip = Image.new("L", (1, H), 0)
    vpx = veil_strip.load()
    for y in range(min(H, y_end)):
        t = y / float(max(1, y_end - 1))
        # Quintic smootherstep decay -> silky invisible fade to 0% at y=38%
        s = 1.0 - (t * t * t * (t * (t * 6.0 - 15.0) + 10.0))
        ratio = max_v * (s ** 1.35)
        vpx[0, y] = int(round(255 * ratio))
    veil_layer = Image.new("RGBA", (W, H), (vr, vg, vb, 255))
    veil_layer.putalpha(veil_strip.resize((W, H), Image.Resampling.NEAREST))
    canvas.alpha_composite(veil_layer)

    vig = Image.new("RGBA", (W, H), (10, 32, 56, 255))
    vm = Image.new("L", (W, H), 255)
    ImageDraw.Draw(vm).ellipse([sc(55), sc(55), W - sc(55), H - sc(180)], fill=0)
    vm = vm.filter(ImageFilter.GaussianBlur(sc(165)))
    vig.putalpha(vm.point(lambda p: int(p * 0.12)))
    canvas.alpha_composite(vig)
    return canvas


def render_profile(cfg_all: dict, key: str, theme: str = "flight", out_dir: Path | None = None, variant: str | None = None) -> Path:
    entry, seat = seat_lookup(theme)[key]
    day = entry["day"]
    cfg = cfg_all[key]
    prof = dict(PROFILES[key])
    if variant:
        v_override = PROFILE_VARIANTS.get((key, variant))
        if not v_override:
            raise ValueError(f"Unknown profile variant ({key!r}, {variant!r})")
        prof.update(v_override)
    target_dir = out_dir or (OUT_DIR if theme == "flight" else OUT_DIR_INDONESIA)

    W, H = sc(1080), sc(1920)
    cx = W // 2

    # 1. Vibrant, clear vista backdrop (no milky white upper haze!) + subtle grain
    canvas = make_profile_backdrop(W, H, entry)
    rcd.apply_tactile_cotton_paper(canvas, strength=0.014, seed=202800 + day)

    # 2. Baju Adat portrait — uniform face ratio & eye line across all 20 delegates
    card_y = sc(978)
    face_h_val, eye_y_val = PORTRAIT_TUNING.get(key, (UNIFORM_FACE_H, UNIFORM_EYE_Y))
    im, (px, py) = rgc.prepare_cutout(
        cfg_all,
        key=key,
        target_face_h=sc(face_h_val),
        target_cx=cx,
        target_eye_y=sc(eye_y_val),
        fade_below_y_canvas=None,
        aerial_lift=0.0,
        mirror=False,
    )
    if key == "papua":
        im = rgc.smooth_papua_hair_notch(im)

    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rgc.composite_member(fg, canvas, im, (px, py), shadow_alpha=0.26, shadow_blur=sc(20), shadow_offset=(0, sc(10)), lightwrap=0.14)
    clip = Image.new("L", (W, H), 255)
    ImageDraw.Draw(clip).rectangle([0, card_y + sc(40), W, H], fill=0)
    fg.putalpha(ImageChops.multiply(fg.split()[3], clip))
    canvas.alpha_composite(fg)

    # 3. Official 3-logo diplomatic lockup + Uniform Title block (no oval smudge halo!)
    rcd.draw_balanced_logo_header(canvas, cx=cx, top_y=sc(52), scale=0.74 * S)
    d = ImageDraw.Draw(canvas)
    f_k = rd.font("Montserrat-700.ttf", sc(14))
    f_t = rd.font("Cinzel-700.ttf", sc(56))
    kick = "GARUDA 50  ·  ON BOARD"
    kw = text_w(d, kick, f_k, 4.8 * S)
    rd.draw_tracked_text(d, cx, sc(136), kick, f_k, RED_DEEP, tracking=4.8 * S)
    for sgn in (-1, 1):
        x0 = cx + sgn * (kw / 2 + sc(16))
        x1 = cx + sgn * (kw / 2 + sc(64))
        d.line([(x0, sc(143)), (x1, sc(143))], fill=GOLD, width=sc(2))
    rd.draw_tracked_text(d, cx, sc(162), "PASSENGER PROFILE", f_t, NAVY, tracking=2.4 * S)

    # 5. Footer waves + text
    footer_waves, _ = rcd.build_sculpted_maritime_footer(W, H)
    canvas.alpha_composite(footer_waves)
    rcd.draw_maritime_editorial_footer_text(canvas, W, H, cx)

    # 6. Boarding pass card
    card = build_boarding_pass(key, cfg, prof, seat, day)
    rd.paste_soft_shadow(canvas, card, (cx - card.width // 2, card_y), alpha_scale=0.34, blur=sc(18), offset=(0, sc(10)))

    # 7. Diplomatic nameplate riding cleanly on top of the card (no duplicate province!)
    draw_clean_nameplate(canvas, cx=cx, top_y=card_y - sc(46), name=cfg["name"], card_max_w=sc(580))

    target_dir.mkdir(parents=True, exist_ok=True)
    suffix = f"_{variant}" if variant else ""
    out = target_dir / f"Profile_H{day:02d}_Seat{seat}_{prof['nick']}{suffix}_Story_{W}x{H}.png"
    canvas.convert("RGB").save(out, "PNG")
    print(f"Saved [{theme}] {out.name}")
    return out


def build_contact_sheet(paths: list[Path], out_dir: Path = OUT_DIR, theme: str = "flight") -> Path:
    """Create a dark-navy overview contact sheet of all rendered passenger profile stories."""
    tw, th = 420, 746
    pad = 22
    header_h = 92
    cols = 5
    rows = (len(paths) + cols - 1) // cols
    cw = cols * tw + (cols + 1) * pad
    ch = header_h + rows * th + (rows + 1) * pad

    sheet = Image.new("RGB", (cw, ch), (10, 30, 50))
    d = ImageDraw.Draw(sheet)
    if theme == "indonesia":
        title = "GARUDA 50 CIPY SSEAYP 2027  •  PASSENGER PROFILES — TOP 10 INDONESIAN WONDERS (H-10 TO H-1)"
        sheet_name = "Passenger_Profile_Indonesia_H10_to_H01_Overview_Contact_Sheet.png"
    else:
        title = "GARUDA 50 CIPY SSEAYP 2027  •  PASSENGER PROFILE STORIES (H-10 TO H-1)"
        sheet_name = "Passenger_Profile_H10_to_H01_Overview_Contact_Sheet.png"
    f_hdr = rd.font("Cinzel-700.ttf", 34 if theme == "indonesia" else 36)
    bb = d.textbbox((0, 0), title, font=f_hdr)
    d.text(((cw - (bb[2] - bb[0])) // 2 - bb[0], (header_h - (bb[3] - bb[1])) // 2 - bb[1]), title, font=f_hdr, fill=(246, 236, 212))

    for idx, p in enumerate(paths):
        r, c = divmod(idx, cols)
        in_row = min(cols, len(paths) - r * cols)
        row_w = in_row * tw + (in_row - 1) * pad
        x0 = (cw - row_w) // 2
        x = x0 + c * (tw + pad)
        y = header_h + pad + r * (th + pad)
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        d.rectangle([x - 2, y - 2, x + tw + 1, y + th + 1], outline=(217, 164, 65), width=2)
        sheet.paste(im, (x, y))

    sheet_path = out_dir / sheet_name
    sheet.save(sheet_path, "PNG")
    print(f"Saved Contact Sheet: {sheet_path.name} ({cw}x{ch})")
    return sheet_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", type=str, default=None)
    ap.add_argument("--key", type=str, default=None)
    ap.add_argument("--theme", type=str, choices=["flight", "indonesia"], default="flight")
    ap.add_argument("--variant", type=str, default=None)
    args = ap.parse_args()
    cfg_all = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    out_dir = OUT_DIR if args.theme == "flight" else OUT_DIR_INDONESIA
    keys = []
    if args.key:
        keys = [args.key]
    else:
        days = [e for e in rcd.build_schedule(args.theme) if e["day"] > 0]
        if args.day and args.day != "all":
            days = [e for e in days if e["day"] == int(args.day)]
        keys = [k for e in days for k in e["delegates"]]
    rendered = []
    for k in keys:
        if k in PROFILES:
            rendered.append(render_profile(cfg_all, k, theme=args.theme, out_dir=out_dir, variant=args.variant))
        else:
            print(f"Skip {k}: no profile data yet")
    if (args.day is None or args.day == "all") and not args.key and len(rendered) > 2:
        build_contact_sheet(rendered, out_dir=out_dir, theme=args.theme)


if __name__ == "__main__":
    main()
