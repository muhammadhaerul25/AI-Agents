"""
Postcard Set "West Sulawesi" — v7 FINAL (Authentic Photographic + 3D Chibi Mascot · Uniform Guardians 3x1)
Muhammad Haerul · IPY · SSEAYP 2027 · A6 105x148 mm (+3 mm bleed = 111x154 mm) · 600 dpi

Highlights:
- 85% REAL, authentic, high-res West Sulawesi photography (Wikimedia 6000px HD + 2K Polman stills + archive plates)
- ZERO glossy AI backgrounds — only Haerul's cute, consistent Pixar 3D Chibi character as the friendly mascot/guide!
- Balanced 50/50 outfit showcase: 5 Baju Adat Mandar + 4 Baju Batik Sandeq + 1 Finale with BOTH side-by-side
- 100% UNIFORM Guardians of Nusantara 3x1 Artbook frame from start to finish
- Clean minimal text: ZERO numbering, ZERO airplane icons, ZERO official logos, ZERO duplicates, footer "IPY"
- Japan Post compliant 50/50 back side + press-ready duplex PDF (all 20 pages uniform 111x154mm portrait)
"""
from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
WS = ROOT.parent
FONTS = WS / "02_Guardians_of_Nusantara" / "shared" / "fonts"
LAYERS = WS / "02_Guardians_of_Nusantara" / "shared" / "layers"
CUT_DIR = ROOT / "01_Character" / "cutouts"
REAL_DL = ROOT / "05_Real_Photos"
OUT_DIR = ROOT / "03_Print_Ready"
PREV_DIR = ROOT / "04_Previews"

ARCHIVE = WS / "02_Guardians_of_Nusantara" / "_archive" / "unused_references" / "sulbar"
ASSET_CULT = WS / "02_Guardians_of_Nusantara" / "assets" / "06_Regional_Landmarks_and_Culture" / "01_Full_Bleed_Source_Photos"
ASSET_FAUNA = WS / "02_Guardians_of_Nusantara" / "assets" / "04_Fauna" / "01_Hero_Plates"
ASSET_RIB = WS / "02_Guardians_of_Nusantara" / "assets" / "05_Batik_and_Wastra_Patterns" / "01_Ribbon_Dividers"
ASSET_WM = WS / "02_Guardians_of_Nusantara" / "assets" / "05_Batik_and_Wastra_Patterns" / "02_Watermark_Filigrees"
DEL_REFS = WS / "02_Guardians_of_Nusantara" / "delegates" / "06_West_Sulawesi_Muhammad_Haerul" / "references"

CUTOUTS = {
    "adat_front":     CUT_DIR / "haerul_front.png",
    "adat_34":        CUT_DIR / "haerul_34.png",
    "adat_wave":      CUT_DIR / "adat_wave.png",
    "adat_sail":      CUT_DIR / "adat_sail.png",
    "adat_camera":    CUT_DIR / "adat_camera.png",
    "adat_coffee":    CUT_DIR / "adat_coffee.png",
    "adat_rebana":    CUT_DIR / "adat_rebana.png",
    "batik_wave":     CUT_DIR / "batik_wave.png",
    "batik_camera":   CUT_DIR / "batik_camera.png",
    "batik_thumbsup": CUT_DIR / "batik_thumbsup.png",
}

PHOTOS = {
    # Real West Sulawesi Archive & Wikimedia HD & Clean 2K Polman Stills
    "sandeq_aerial":   ASSET_CULT / "06_West_Sulawesi_Left_Perahu_Sandeq_Bahari.png",
    "sayyang_real":    ASSET_CULT / "06_West_Sulawesi_Right_Sayyang_Pattudu.png",
    "dato_beach":      ARCHIVE / "Dato_Beach_Majene.JPG",
    "majene_sunset":   ARCHIVE / "Coastal_Sunset_Over_Majene.JPG",
    "majene_aerial":   ARCHIVE / "majene_aerial.jpg",
    "ceremony":        ARCHIVE / "Friendship_at_Mandar_Ceremonies.jpg",
    "mandar_costume":  ARCHIVE / "Mandar_Traditional_Costume.jpg",
    "sandeq_fleet":    ARCHIVE / "sandeq_majene.jpg",
    "sandeq_hull":     ARCHIVE / "perahu_sandeq.jpg",
    "rumah_mamuju":    ARCHIVE / "Rumah_Adat_Mamuju.jpg",
    "sekomandi":       ARCHIVE / "sekomandi_rijksmuseum.jpg",
    "maleo_wild":      ARCHIVE / "maleo_pusian.jpg",
    "maleo_plate":     DEL_REFS / "maleo_bird_png.png",
    "maleo_cutout":    ASSET_FAUNA / "06_West_Sulawesi_Macrocephalon_maleo_Maleo_Senkawor.png",
    "barane_hd":       REAL_DL / "pantai_barane_hd.jpg",
    "banua_sura_hd":   REAL_DL / "banua_sura_mamasa_hd.jpg",
    "fishermen_hd":    REAL_DL / "majene_fishermen_hd.jpg",
    "karampuang_hd":   REAL_DL / "karampuang_hd.jpg",
    "islands_aerial":  REAL_DL / "real_islands_aerial.jpg",
    "sandeq_twin":     REAL_DL / "real_sandeq_twin.jpg",
    "beach_pier_2k":   REAL_DL / "real_beach_pier_drone.jpg",
    "tiny_island":     REAL_DL / "real_tiny_island.jpg",
    "clouds_sunset":   REAL_DL / "real_clouds_sunset.jpg",
    "baby_turtles":    REAL_DL / "real_baby_turtles.jpg",
    "polman_mosque":   REAL_DL / "real_polman_mosque.jpg",
    "polman_sea":      REAL_DL / "real_polman_sea.jpg",
    "rebana_mandar":   REAL_DL / "real_rebana_mandar.jpg",
    "sayyang_rider":   REAL_DL / "real_sayyang_rider.jpg",
    "sayyang_field":   REAL_DL / "real_sayyang_field.jpg",
    "lipa_folded":     REAL_DL / "real_lipa_sabe_folded.jpg",
    "lipa_hanging":    REAL_DL / "real_lipa_sabe_hanging.jpg",
    "weaver_loom":     REAL_DL / "real_weaver_loom.jpg",
    "sandeq_lineup":   REAL_DL / "real_sandeq_lineup.jpg",
    "dance_beach":     REAL_DL / "real_mandar_dance_beach.jpg",
    "fan_dancer":      REAL_DL / "real_mandar_fan_dancer.jpg",
    "gusung_toraja":   REAL_DL / "real_gusung_toraja.jpg",
    "sayyang_escort":  REAL_DL / "real_sayyang_escort.jpg",
    "sayyang_aerial":  REAL_DL / "real_sayyang_aerial.jpg",
    "highland_hills":  REAL_DL / "real_highland_hills.jpg",
    "mamasa_valley":   REAL_DL / "real_mamasa_valley_clean.jpg",
    "real_jepa":       REAL_DL / "real_jepa_hd.jpg",
    "real_fish_stew":  REAL_DL / "real_fish_stew2_hd.jpg",
    "real_golla":      REAL_DL / "real_golla_topview_hd.jpg",
    "real_anoa":       REAL_DL / "real_anoa_hd.jpg",
    "real_hornbill":   REAL_DL / "real_hornbill_hd.jpg",
    "real_cuscus":     REAL_DL / "real_cuscus_hd.jpg",
    # Authentic West Sulawesi Wastra & Guardians Frame Layers (100% Lipa' Sa'be & Sekomandi — ZERO Kawung, ZERO logos!)
    "sabe_ribbon":     ASSET_RIB / "06_West_Sulawesi_Lipa_Sabe_Mandar_Ribbon.png",
    "wastra_wm":       ASSET_WM / "06_West_Sulawesi_Lipa_Sabe_Mandar_Watermark.png",
    "wing":            LAYERS / "garuda_wing_cluster.png",
    "wave_tall":       LAYERS / "garuda_bottom_wave_tall.png",
}

DPI = 600
MM = DPI / 25.4
BLEED = 3.0
TRIM_W, TRIM_H = 105.0, 148.0

NAVY = (18, 52, 84)
NAVY_DARK = (12, 32, 54)
CRIMSON_DARK = (138, 18, 26)
GOLD = (217, 164, 65)
IVORY = (252, 249, 243)
WHITE = (255, 255, 255)
MUTED = (110, 114, 120)

SABE_COLORS = [(30, 26, 28), (158, 27, 42), (201, 162, 122), (31, 122, 58), (30, 26, 28), (158, 27, 42)]

# 10 Uniform Photographic Cards — 5 Baju Adat + 4 Baju Batik + 1 Dual Finale!
CARDS = [
    {
        "slug": "Greetings_West_Sulawesi",
        "title": "West Sulawesi",
        "ribbon": "From Sea to Highlands",
        "accent": (196, 29, 37), "accent2": (138, 16, 24),
        "tint": (20, 88, 122), "glow": (254, 244, 224),
        "bg": "islands_aerial",
        "mode": "photo_collage",
        "hero": ("islands_aerial", 0.5, 0.5),
        "subs": [("sandeq_aerial", 0.5, 0.55), ("rumah_mamuju", 0.45, 0.50), ("lipa_folded", 0.5, 0.50)],
        "mascot": ("adat_wave", "right"),
        "back_note": "Home of the Mandar people — where turquoise seas, traditional weaving, and lush green hills meet on the western coast of Sulawesi.",
    },
    {
        "slug": "Sandeq_Sailboat",
        "title": "Sandeq",
        "ribbon": "Mandar Maritime Heritage",
        "accent": (12, 108, 148), "accent2": (8, 66, 98),
        "tint": (14, 96, 134), "glow": (228, 246, 254),
        "bg": "sandeq_aerial",
        "mode": "photo_collage",
        "hero": ("sandeq_twin", 0.52, 0.52),
        "subs": [("sandeq_aerial", 0.5, 0.55), ("sandeq_lineup", 0.5, 0.52), ("sandeq_hull", 0.5, 0.55)],
        "mascot": ("adat_sail", "left"),
        "back_note": "The iconic Mandar outrigger sailboat, famed across Indonesia for its slender bow and remarkable speed under wind power alone.",
    },
    {
        "slug": "Coasts_and_Islands",
        "title": "Coasts & Islands",
        "ribbon": "Mamuju · Majene · Polman",
        "accent": (210, 86, 52), "accent2": (152, 48, 26),
        "tint": (20, 106, 118), "glow": (255, 242, 222),
        "bg": "barane_hd",
        "mode": "photo_collage",
        "hero": ("beach_pier_2k", 0.5, 0.5),
        "subs": [("dato_beach", 0.5, 0.55), ("karampuang_hd", 0.5, 0.55), ("gusung_toraja", 0.5, 0.50)],
        "mascot": ("adat_camera", "right"),
        "back_note": "From Karampuang coral reefs in Mamuju and limestone cliffs at Dato Beach in Majene to white-sand island shores in Polewali Mandar.",
    },
    {
        "slug": "Land_of_Mandar",
        "title": "Land of Mandar",
        "ribbon": "Boyang · Hills · Heritage",
        "accent": (32, 116, 74), "accent2": (18, 74, 46),
        "tint": (36, 98, 64), "glow": (236, 248, 228),
        "bg": "clouds_sunset",
        "mode": "photo_collage",
        "hero": ("rumah_mamuju", 0.45, 0.50),
        "subs": [("polman_mosque", 0.5, 0.52), ("highland_hills", 0.5, 0.50), ("clouds_sunset", 0.5, 0.50)],
        "mascot": ("adat_coffee", "left"),
        "back_note": "Traditional wooden stilt houses, iconic landmarks, misty green hills, and highland coffee across Tanah Mandar in West Sulawesi.",
    },
    {
        "slug": "Sayyang_Pattudu",
        "title": "Sayyang Pattu'du",
        "ribbon": "The Dancing Horse Parade",
        "accent": (186, 28, 38), "accent2": (126, 16, 26),
        "tint": (156, 48, 42), "glow": (255, 236, 212),
        "bg": "sayyang_real",
        "mode": "photo_collage",
        "hero": ("sayyang_real", 0.5, 0.30),
        "subs": [("sayyang_rider", 0.5, 0.35), ("sayyang_escort", 0.5, 0.40), ("sayyang_field", 0.5, 0.55)],
        "mascot": ("adat_rebana", "right"),
        "back_note": "A joyful Mandar parade where richly dressed horses dance to the beat of rebana drums to honour children completing their Qur'an reading.",
    },
    {
        "slug": "Taste_of_Mandar",
        "title": "Taste of Mandar",
        "ribbon": "Jepa · Bau Peapi · Golla Kambu",
        "accent": (204, 108, 18), "accent2": (146, 62, 12),
        "tint": (166, 86, 28), "glow": (255, 242, 210),
        "bg": "real_fish_stew",
        "mode": "photo_collage",
        "hero": ("real_jepa", 0.5, 0.50),
        "subs": [("real_fish_stew", 0.5, 0.50), ("real_golla", 0.5, 0.50)],
        "mascot": ("batik_thumbsup", "left"),
        "back_note": "Cassava-and-coconut flatbread (Jepa), tangy turmeric fish stew (Bau Peapi), and palm-sugar sticky rice (Golla Kambu) — classic flavours of Mandar.",
    },
    {
        "slug": "Woven_Heritage",
        "title": "Woven Heritage",
        "ribbon": "Lipa' Sa'be · Sekomandi",
        "accent": (154, 24, 52), "accent2": (96, 12, 34),
        "tint": (112, 26, 46), "glow": (255, 234, 218),
        "bg": "lipa_folded",
        "mode": "photo_collage",
        "hero": ("lipa_hanging", 0.5, 0.50),
        "subs": [("weaver_loom", 0.55, 0.45), ("sekomandi", 0.5, 0.50), ("lipa_folded", 0.5, 0.50)],
        "mascot": ("batik_wave", "right"),
        "back_note": "Hand-woven Mandar silk (Lipa' Sa'be) crafted on wooden looms in Polewali Mandar and Majene, alongside the ancestral Sekomandi ikat of Kalumpang, Mamuju.",
    },
    {
        "slug": "Sounds_and_Dance",
        "title": "Sounds & Dance",
        "ribbon": "Rebana · Tari Pattuddu · Mandar Arts",
        "accent": (64, 60, 144), "accent2": (34, 30, 90),
        "tint": (48, 46, 112), "glow": (238, 234, 254),
        "bg": "rebana_mandar",
        "mode": "photo_collage",
        "hero": ("rebana_mandar", 0.5, 0.45),
        "subs": [("fan_dancer", 0.5, 0.30), ("sayyang_aerial", 0.5, 0.50), ("dance_beach", 0.5, 0.52)],
        "mascot": ("batik_wave", "left"),
        "back_note": "Rhythmic rebana frame drums, the two-stringed kacaping lute, kalindaqdaq poetry, and graceful Tari Pattuddu fan dances bring Mandar celebrations to life.",
    },
    {
        "slug": "Endemic_Fauna",
        "title": "Endemic Fauna",
        "ribbon": "Anoa · Maleo · Hornbill · Cuscus",
        "accent": (34, 114, 64), "accent2": (18, 70, 38),
        "tint": (30, 92, 54), "glow": (236, 248, 218),
        "bg": "maleo_wild",
        "mode": "photo_collage",
        "hero": ("real_hornbill", 0.50, 0.40),
        "subs": [("real_anoa", 0.50, 0.45), ("maleo_wild", 0.50, 0.45), ("real_cuscus", 0.50, 0.35)],
        "mascot": ("batik_camera", "right"),
        "back_note": "Sulawesi shelters rare endemic wildlife found nowhere else on Earth — from the dwarf buffalo Anoa and Maleo to the Sulawesi Hornbill and Bear Cuscus.",
    },
    {
        "slug": "Wonders_of_West_Sulawesi",
        "title": "Wonders of Sulbar",
        "ribbon": "From Coast to Highlands",
        "accent": (188, 36, 62), "accent2": (126, 20, 42),
        "tint": (24, 62, 108), "glow": (246, 238, 248),
        "bg": "barane_hd",
        "mode": "finale",
        "back_note": "Six glimpses of West Sulawesi — Sandeq sails, traditional wooden architecture, turquoise beaches, Dato cliffs, Lipa' Sa'be silk, and Sekomandi weaving.",
    },
]


def px(mm: float) -> int:
    return round(mm * MM)


def font(name: str, size_mm: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), max(8, px(size_mm)))


def tracked_width(d, text: str, f, tr: float) -> float:
    return sum(d.textlength(ch, font=f) for ch in text) + tr * max(0, len(text) - 1)


def draw_tracked(d, x: float, y: float, text: str, f, fill, tr: float = 0.0, anchor: str = "l"):
    w = tracked_width(d, text, f, tr)
    if anchor == "m":
        x -= w / 2
    elif anchor == "r":
        x -= w
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + tr
    return w


def draw_text(d, x, y_top, text, f, fill, tr=0.0, anchor="l"):
    off = d.textbbox((0, 0), text, font=f)[1]
    return draw_tracked(d, x, y_top - off, text, f, fill, tr, anchor)


def wrap(d, text: str, f, max_w: float) -> list[str]:
    lines, cur = [], ""
    for w_ in text.split():
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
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


def soft_shadow_paste(canvas: Image.Image, im: Image.Image, xy, blur=14, alpha=0.32, offset=(0, 8)):
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    sh = Image.new("RGBA", im.size, (10, 20, 34, 0))
    sh.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    pad = blur * 3
    big = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    big.paste(sh, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(big, (int(xy[0]) - pad + offset[0], int(xy[1]) - pad + offset[1]))
    canvas.alpha_composite(im, (int(xy[0]), int(xy[1])))


def load_img(key: str) -> Image.Image:
    im = Image.open(PHOTOS[key]).convert("RGB")
    if key == "sandeq_aerial":
        w, h = im.size
        im = im.crop((0, int(h * 0.14), int(w * 0.96), h))
    elif key == "sayyang_real":
        w, h = im.size
        im = im.crop((0, int(h * 0.14), w, int(h * 0.86)))
    elif key == "sekomandi":
        w, h = im.size
        im = im.crop((int(w * 0.11), int(h * 0.10), int(w * 0.89), int(h * 0.90)))
    elif key == "maleo_plate":
        w, h = im.size
        im = im.crop((int(w * 0.08), int(h * 0.10), int(w * 0.92), int(h * 0.90)))
    return im


def cover(im: Image.Image, tw: int, th: int, ax: float = 0.5, ay: float = 0.5,
          sat: float = 1.14, con: float = 1.06) -> Image.Image:
    k = max(tw / im.width, th / im.height)
    r = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)), Image.LANCZOS)
    ox = int((r.width - tw) * ax)
    oy = int((r.height - th) * ay)
    out = r.crop((ox, oy, ox + tw, oy + th))
    if abs(sat - 1.0) > 0.01:
        out = ImageEnhance.Color(out).enhance(sat)
    if abs(con - 1.0) > 0.01:
        out = ImageEnhance.Contrast(out).enhance(con)
    return out


def make_enamel_ribbon(w: int, h: int, c_top: tuple, c_bot: tuple) -> Image.Image:
    mid_c = tuple((c_top[i] + c_bot[i]) // 2 for i in range(3))
    rib = vertical_gradient(w, h, [(0, c_top), (0.5, mid_c), (1, c_bot)]).convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=px(1.0), fill=255)
    rib.putalpha(mask)
    d = ImageDraw.Draw(rib)
    bw = max(2, px(0.24))
    d.rounded_rectangle([bw, bw, w - 1 - bw, h - 1 - bw], radius=px(0.8), outline=GOLD, width=bw)
    d.line([(px(1.5), bw * 3), (w - px(1.5), bw * 3)], fill=(255, 255, 255, 90), width=bw)
    return rib


def sparkle(d, cx, cy, r, fill):
    pts = []
    for k in range(8):
        ang = math.radians(k * 45)
        rr = r if k % 2 == 0 else r * 0.24
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    d.polygon(pts, fill=fill)


def soft_halo(canvas: Image.Image, cx: int, cy: int, rx: int, ry: int, rgba: tuple):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=rgba)
    layer = layer.filter(ImageFilter.GaussianBlur(max(4, min(rx, ry) // 3)))
    canvas.alpha_composite(layer)


def add_sekomandi_medallion(canvas: Image.Image, cx: int, cy: int, w_mm: float, opacity: float = 0.28):
    """Authentic West Sulawesi Sekomandi geometric diamond/hook woven ornament (replaces Javanese Kawung!)."""
    s = px(w_mm)
    # Extract crisp geometric tile from authentic Sekomandi Rijksmuseum textile and mask into a diamond medallion
    sek = load_img("sekomandi")
    tile = cover(sek, s, s, ax=0.5, ay=0.5, sat=1.30, con=1.18).convert("RGBA")
    # Diamond + soft feathered radial mask
    mask = Image.new("L", (s, s), 0)
    md = ImageDraw.Draw(mask)
    h = s // 2
    md.polygon([(h, 4), (s - 4, h), (h, s - 4), (4, h)], fill=255)
    # Subtle golden Sekomandi nested diamond outline overlay
    od = ImageDraw.Draw(tile)
    for pad_frac, al in ((0.06, 220), (0.14, 175), (0.24, 140)):
        p = int(s * pad_frac)
        od.polygon([(h, p), (s - p, h), (h, s - p), (p, h)], outline=GOLD + (al,), width=max(2, px(0.18)))
    mask = mask.filter(ImageFilter.GaussianBlur(px(0.5)))
    tile.putalpha(mask.point(lambda v: int(v * opacity)))
    canvas.alpha_composite(tile, (cx - h, cy - h))


def add_wastra_corners(canvas: Image.Image, W: int, H: int, alpha_scale: float = 0.18, bottom: bool = False):
    """Authentic Lipa' Sa'be Mandar diagonal striped sure' diamond watermark in corners."""
    wm = Image.open(PHOTOS["wastra_wm"]).convert("RGBA")
    tw = px(34)
    th = int(wm.height * (tw / wm.width))
    wm = wm.resize((tw, th), Image.LANCZOS)
    tint = Image.new("RGBA", wm.size, NAVY + (255,))
    tint.putalpha(wm.split()[3].point(lambda v: int(v * alpha_scale)))
    wl = tint.transpose(Image.FLIP_TOP_BOTTOM)
    wr = wl.transpose(Image.FLIP_LEFT_RIGHT)
    canvas.alpha_composite(wl, (-px(4), -px(3)))
    canvas.alpha_composite(wr, (W - tw + px(4), -px(3)))
    if bottom:
        bl = tint
        br = tint.transpose(Image.FLIP_LEFT_RIGHT)
        canvas.alpha_composite(bl, (-px(4), H - th + px(3)))
        canvas.alpha_composite(br, (W - tw + px(4), H - th + px(3)))


def add_wings(canvas: Image.Image, cx: int, cy: int, half_span_px: int, wing_h_mm: float = 7.4):
    wg = Image.open(PHOTOS["wing"]).convert("RGBA")
    wh = px(wing_h_mm)
    ww = int(wg.width * (wh / wg.height))
    wg = wg.resize((ww, wh), Image.LANCZOS)
    canvas.alpha_composite(wg.transpose(Image.FLIP_LEFT_RIGHT), (cx - half_span_px - ww, cy - wh // 2))
    canvas.alpha_composite(wg, (cx + half_span_px, cy - wh // 2))


def add_sabe_divider(canvas: Image.Image, cx: int, cy: int, w_mm: float = 34.0):
    rb = Image.open(PHOTOS["sabe_ribbon"]).convert("RGBA")
    tw = px(w_mm)
    th = int(rb.height * (tw / rb.width))
    rb = rb.resize((tw, th), Image.LANCZOS)
    soft_shadow_paste(canvas, rb, (cx - tw // 2, cy - th // 2), blur=px(0.55), alpha=0.25, offset=(0, px(0.28)))


def add_photo_card(canvas: Image.Image, key: str, w_mm: float, h_mm: float, cx_px: int, cy_px: int,
                   angle: float = 0.0, ax: float = 0.5, ay: float = 0.5, border_mm: float = 1.05,
                   radius_mm: float = 0.0, sat: float = 1.15):
    """Crisp, authentic white-and-gold framed real photograph with soft shadow."""
    pw, ph = px(w_mm), px(h_mm)
    b = px(border_mm)
    cw, ch = pw + b * 2, ph + b * 2
    frame = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    photo = cover(load_img(key), pw, ph, ax=ax, ay=ay, sat=sat, con=1.06)

    if radius_mm > 0:
        rad = px(radius_mm)
        bg_m = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(bg_m).rounded_rectangle([0, 0, cw - 1, ch - 1], radius=rad, fill=255)
        frame.paste(IVORY + (255,), (0, 0), bg_m)
        pm = Image.new("L", (pw, ph), 0)
        ImageDraw.Draw(pm).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=max(2, rad - b), fill=255)
        frame.paste(photo, (b, b), pm)
        ImageDraw.Draw(frame).rounded_rectangle([b, b, b + pw - 1, b + ph - 1],
                                                radius=max(2, rad - b), outline=GOLD + (230,), width=max(2, px(0.2)))
    else:
        frame.paste(IVORY + (255,), [0, 0, cw, ch])
        frame.paste(photo, (b, b))
        fd = ImageDraw.Draw(frame)
        fd.rectangle([b, b, b + pw - 1, b + ph - 1], outline=GOLD + (215,), width=max(1, px(0.16)))
        fd.rectangle([0, 0, cw - 1, ch - 1], outline=(228, 220, 206, 255), width=max(1, px(0.1)))

    if abs(angle) > 0.05:
        frame = frame.rotate(angle, resample=Image.BICUBIC, expand=True)
    soft_shadow_paste(canvas, frame, (cx_px - frame.width // 2, cy_px - frame.height // 2),
                      blur=px(1.25), alpha=0.36, offset=(0, px(0.6)))


def paste_cutout(canvas: Image.Image, key: str, h_mm: float, cx_px: int, bot_y_px: int, shadow_alpha: float = 0.42):
    im = Image.open(CUTOUTS[key]).convert("RGBA")
    th = px(h_mm)
    tw = int(im.width * (th / im.height))
    im = im.resize((tw, th), Image.LANCZOS)
    soft_shadow_paste(canvas, im, (cx_px - tw // 2, bot_y_px - th),
                      blur=px(1.6), alpha=shadow_alpha, offset=(0, px(0.7)))


def real_sabe_strip(w_px: int, h_px: int) -> Image.Image:
    """Real photographic Lipa' Sa'be Mandar silk texture strip tiled seamlessly to exact width."""
    rb = Image.open(PHOTOS["sabe_ribbon"]).convert("RGB")
    rw, rh = rb.size
    # Crop pure interior silk weave (inside the rounded gold border of the ribbon asset)
    core = rb.crop((int(rw * 0.10), int(rh * 0.17), int(rw * 0.90), int(rh * 0.83)))
    # Scale proportionally so silk weave height matches h_px, then tile horizontally
    tw = max(4, int(core.width * (h_px / core.height)))
    tile = core.resize((tw, h_px), Image.LANCZOS)
    tile = ImageEnhance.Color(tile).enhance(1.12)
    out = Image.new("RGB", (w_px, h_px))
    x = 0
    while x < w_px:
        out.paste(tile, (x, 0))
        x += tw
    return out


def sabe_thin_stripe(canvas: Image.Image, x0: int, y0: int, x1: int, h_px: int):
    """Authentic photographic Lipa' Sa'be Mandar woven trim strip."""
    strip = real_sabe_strip(x1 - x0, h_px).convert("RGBA")
    canvas.alpha_composite(strip, (x0, y0))


def add_garuda_wave_footer(canvas: Image.Image, W: int, H: int, cx: int):
    """Uniform 3x1 sculpted wave infused with AUTHENTIC Lipa' Sa'be Mandar & Sekomandi woven patterns!"""
    wave = Image.open(PHOTOS["wave_tall"]).convert("RGBA")
    target_h = px(24.0)
    target_w = int(wave.width * (target_h / wave.height))
    wave = wave.resize((max(W, target_w), target_h), Image.LANCZOS)
    ox = (wave.width - W) // 2
    wave = wave.crop((ox, 0, ox + W, target_h))
    wave_alpha = wave.split()[3]

    # 1. Weave real Sekomandi ikat geometric texture subtly into the sculpted deep-navy wave body!
    sek = load_img("sekomandi")
    sw = px(32)
    sh = int(sek.height * (sw / sek.width))
    sek_tile = sek.resize((sw, sh), Image.LANCZOS)
    sek_tile = ImageEnhance.Color(sek_tile).enhance(1.25)
    sek_full = Image.new("RGB", (W, target_h))
    for yy in range(0, target_h, sh):
        for xx in range(0, W, sw):
            sek_full.paste(sek_tile, (xx, yy))
    # Blend Sekomandi richly into the lower navy area of the wave (keeping crisp red/white/gold top crest intact!)
    sek_rgba = sek_full.convert("RGBA")
    # Vertical mask: 0 at top red/white wave crest, ~115 opacity in the deep navy lower body
    vm = Image.new("L", (1, target_h), 0)
    for y in range(target_h):
        t = y / max(1, target_h - 1)
        val = 0 if t < 0.30 else int(115 * min(1.0, (t - 0.30) / 0.28))
        vm.putpixel((0, y), val)
    sek_mask = ImageChops.multiply(wave_alpha, vm.resize((W, target_h)))
    sek_rgba.putalpha(sek_mask)

    # 2. Add a crisp sculpted band of REAL Lipa' Sa'be Mandar silk along the upper-mid wave curve!
    sabe_h = px(3.0)
    sabe_tex = real_sabe_strip(W, sabe_h).convert("RGBA")
    # Place along the lower edge of the white crest (~40% down the wave) clipped cleanly inside wave_alpha
    sabe_layer = Image.new("RGBA", (W, target_h), (0, 0, 0, 0))
    # Follow a gentle wave curve matching wave_tall
    for x in range(W):
        dy = int(px(1.3) * math.sin(x / W * math.pi * 2.0 + 0.55))
        y_pos = int(target_h * 0.34) + dy
        col = sabe_tex.crop((x, 0, x + 1, sabe_h))
        sabe_layer.paste(col, (x, max(0, min(target_h - sabe_h, y_pos))))
    # Thin gold trim lines hugging the Lipa' Sa'be band
    sd = ImageDraw.Draw(sabe_layer)
    pts_top = [(x, max(0, int(target_h * 0.34) + int(px(1.3) * math.sin(x / W * math.pi * 2.0 + 0.55)))) for x in range(0, W, 6)]
    pts_bot = [(x, y + sabe_h) for x, y in pts_top]
    sd.line(pts_top, fill=GOLD + (245,), width=max(2, px(0.22)))
    sd.line(pts_bot, fill=GOLD + (245,), width=max(2, px(0.22)))
    sabe_layer.putalpha(ImageChops.multiply(sabe_layer.split()[3], wave_alpha))

    # Composite: wave base -> Sekomandi woven navy texture -> Lipa' Sa'be sculpted silk band!
    combined = wave.copy()
    combined.alpha_composite(sek_rgba)
    combined.alpha_composite(sabe_layer)
    canvas.alpha_composite(combined, (0, H - target_h))

    # Clean ivory-gold identity pill resting over the Mandar-patterned footer
    pw, ph = px(82), px(7.4)
    py = H - px(10.4)
    pill = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=ph // 2, fill=(252, 249, 242, 248),
                         outline=GOLD, width=max(2, px(0.28)))
    draw_text(pd, pw / 2, px(1.5), "MUHAMMAD HAERUL  ·  WEST SULAWESI", font("Cinzel-700.ttf", 1.85), NAVY_DARK, px(0.26), "m")
    draw_text(pd, pw / 2, px(4.3), "IPY  ·  SSEAYP 2027", font("Montserrat-700.ttf", 1.38), CRIMSON_DARK, px(0.28), "m")
    soft_shadow_paste(canvas, pill, (cx - pw // 2, py), blur=px(0.85), alpha=0.32, offset=(0, px(0.4)))


# ================================================================
# FRONT (85% REAL PHOTOGRAPHY + CUTE 3D CHIBI MASCOT · UNIFORM 3x1)
# ================================================================
def render_front(idx: int) -> Image.Image:
    card = CARDS[idx]
    W, H = px(TRIM_W + 2 * BLEED), px(TRIM_H + 2 * BLEED)
    B = BLEED
    cx = W // 2
    def X(mm): return px(mm + B)
    def Y(mm): return px(mm + B)

    accent, accent2 = card["accent"], card["accent2"]
    tint, glow = card["tint"], card["glow"]

    # 1. Full-bleed atmospheric real-photo backdrop + luminous pastel top glow
    bg_full = cover(load_img(card["bg"]), W, H, sat=1.30, con=1.02)
    bg_full = ImageEnhance.Brightness(bg_full).enhance(0.76).filter(ImageFilter.GaussianBlur(px(1.8)))
    canvas = Image.blend(bg_full, Image.new("RGB", (W, H), tint), 0.36).convert("RGBA")

    top_h = px(56)
    top_grad = vertical_gradient(W, top_h, [(0, glow), (0.50, glow), (1, tint)]).convert("RGBA")
    ramp = Image.new("L", (1, top_h))
    for y in range(top_h):
        ramp.putpixel((0, y), int(238 * (1 - (y / top_h) ** 1.4)))
    top_grad.putalpha(ramp.resize((W, top_h)))
    canvas.alpha_composite(top_grad, (0, 0))

    # Authentic Lipa' Sa'be filigree corners + Sekomandi geometric medallions (ZERO Javanese Kawung!)
    add_wastra_corners(canvas, W, H, alpha_scale=0.18, bottom=True)
    add_sekomandi_medallion(canvas, X(6), Y(76), 28, opacity=0.34)
    add_sekomandi_medallion(canvas, X(99), Y(76), 28, opacity=0.34)

    sp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sp)
    rnd = random.Random((idx + 1) * 53)
    for _ in range(18):
        sparkle(sd, rnd.randint(px(8), W - px(8)), rnd.randint(px(6), px(120)),
                px(rnd.uniform(0.55, 1.3)), (255, 248, 212, rnd.randint(135, 225)))
    canvas.alpha_composite(sp)

    # 2. MAIN REAL-PHOTOGRAPHY STAGE + 3D CHIBI MASCOT
    mode = card["mode"]
    if mode == "photo_collage":
        hero_k, hax, hay = card["hero"]
        # Large, crisp, gold-rimmed REAL hero photo occupying upper stage (Y=34 -> Y=81)
        add_photo_card(canvas, hero_k, 87.5, 46.5, cx, Y(57.8), angle=0.0,
                       ax=hax, ay=hay, border_mm=1.25, radius_mm=2.4, sat=1.18)

        # 3 crisp REAL secondary photos arranged cleanly below hero, leaving a dedicated stage for Haerul mascot!
        subs = card["subs"]
        m_key, m_side = card["mascot"]
        if len(subs) == 2:
            # Spacious 2-photo right stack (e.g. Taste of Mandar: Bau Peapi + Golla Kambu beside hero Jepa!)
            k0, ax0, ay0 = subs[0]
            k1, ax1, ay1 = subs[1]
            add_photo_card(canvas, k0, 49.0, 21.5, X(69.5), Y(94.2), angle=-1.6, ax=ax0, ay=ay0)
            add_photo_card(canvas, k1, 49.0, 21.5, X(71.5), Y(117.5), angle=1.8, ax=ax1, ay=ay1)
            paste_cutout(canvas, m_key, 48.5, X(24.0), Y(130.0))
        elif m_side == "right":
            # Left/center-left holds 3 crisp real photos (2 top + 1 wider bottom-left), Mascot stands proudly on right!
            k0, ax0, ay0 = subs[0]
            k1, ax1, ay1 = subs[1]
            k2, ax2, ay2 = subs[2]
            add_photo_card(canvas, k0, 32.0, 20.5, X(24.0), Y(94.8), angle=-2.5, ax=ax0, ay=ay0)
            add_photo_card(canvas, k1, 32.0, 20.5, X(59.0), Y(93.8), angle=2.2, ax=ax1, ay=ay1)
            add_photo_card(canvas, k2, 46.0, 21.0, X(32.5), Y(117.5), angle=-1.5, ax=ax2, ay=ay2)
            paste_cutout(canvas, m_key, 48.0, X(81.0), Y(130.0))
        else:
            # Mascot stands proudly on left; center/right holds 3 crisp real photos!
            k0, ax0, ay0 = subs[0]
            k1, ax1, ay1 = subs[1]
            k2, ax2, ay2 = subs[2]
            add_photo_card(canvas, k0, 32.0, 20.5, X(46.0), Y(93.8), angle=-2.2, ax=ax0, ay=ay0)
            add_photo_card(canvas, k1, 32.0, 20.5, X(81.0), Y(94.8), angle=2.5, ax=ax1, ay=ay1)
            add_photo_card(canvas, k2, 46.0, 21.0, X(72.5), Y(117.5), angle=1.5, ax=ax2, ay=ay2)
            paste_cutout(canvas, m_key, 48.0, X(24.0), Y(130.0))

    elif mode == "maleo":
        # Card 09: Iconic 3x1 Gold Circle Maleo + Sekomandi Diamonds + 3 Real Wildlife Assets!
        add_sekomandi_medallion(canvas, X(18), Y(59.0), 34, opacity=0.45)
        add_sekomandi_medallion(canvas, X(87), Y(59.0), 34, opacity=0.45)
        r_px = px(22.0)
        disc = Image.new("RGBA", (r_px * 2 + px(3), r_px * 2 + px(3)), (0, 0, 0, 0))
        ImageDraw.Draw(disc).ellipse([px(1.5), px(1.5), px(1.5) + r_px * 2, px(1.5) + r_px * 2],
                                     fill=(255, 253, 245, 238), outline=GOLD, width=max(2, px(0.42)))
        canvas.alpha_composite(disc, (cx - disc.width // 2, Y(59.0) - disc.height // 2))
        maleo = Image.open(PHOTOS["maleo_cutout"]).convert("RGBA")
        mh = px(41)
        mw = int(maleo.width * (mh / maleo.height))
        maleo = maleo.resize((mw, mh), Image.LANCZOS)
        soft_shadow_paste(canvas, maleo, (cx - mw // 2, Y(59.0) - mh // 2 + px(1.0)), blur=px(1.4), alpha=0.35, offset=(0, px(0.6)))
        # 3 crisp wildlife photo cards: 1896 Plate + Wild Maleo + Real Baby Sea Turtles (Mampie Beach Polman!)
        add_photo_card(canvas, "maleo_plate", 28.0, 18.0, X(22.0), Y(93.5), angle=-3.0)
        add_photo_card(canvas, "maleo_wild",  28.0, 18.0, X(83.0), Y(93.5), angle=3.0)
        add_photo_card(canvas, "baby_turtles", 28.0, 17.0, X(22.5), Y(116.5), angle=2.0)
        paste_cutout(canvas, "batik_camera", 47.0, X(58.5), Y(130.0))

    elif mode == "finale":
        # Card 10: Grand Finale — Sekomandi Diamond + 6 Crisp Real HD Photos + BOTH 3D Chibi Adat & Batik!
        add_sekomandi_medallion(canvas, X(52.5), Y(68), 44, opacity=0.34)
        grid_vigs = [
            ("sandeq_aerial", 26.5, 17.0, 21.0, 50.0, -3.0),
            ("rumah_mamuju",  26.5, 17.0, 84.0, 50.0,  3.0),
            ("beach_pier_2k", 26.5, 17.0, 21.0, 75.5,  2.5),
            ("dato_beach",    26.5, 17.0, 84.0, 75.5, -2.5),
            ("lipa_folded",   26.5, 17.0, 21.0, 101.0, -2.8),
            ("sekomandi",     26.5, 17.0, 84.0, 101.0,  2.8),
        ]
        for k, wm, hm, cx_mm, cy_mm, ang in grid_vigs:
            add_photo_card(canvas, k, wm, hm, X(cx_mm), Y(cy_mm), angle=ang)
        paste_cutout(canvas, "adat_front", 53.0, X(42.0), Y(129.5))
        paste_cutout(canvas, "batik_wave", 51.0, X(65.0), Y(129.5))

    # 3. UNIFORM CLEAN GUARDIANS WINGED HEADER (Title + 1 Ribbon + Lipa' Sa'be Bar)
    soft_halo(canvas, cx, Y(16.5), px(45), px(15), (255, 253, 246, 205))
    d = ImageDraw.Draw(canvas)

    f_t = font("BebasNeue-Regular.ttf", 9.0)
    t, tr = card["title"].upper(), px(0.32)
    while tracked_width(d, t, f_t, tr) > px(64):
        f_t = ImageFont.truetype(str(FONTS / "BebasNeue-Regular.ttf"), int(f_t.size * 0.94))
    ty = Y(8.6)
    tw = draw_text(d, cx, ty, t, f_t, NAVY_DARK, tr, "m")
    th_px = d.textbbox((0, 0), t, font=f_t)[3] - d.textbbox((0, 0), t, font=f_t)[1]
    d.line([(cx - tw / 2, ty - px(1.0)), (cx + tw / 2, ty - px(1.0))], fill=GOLD, width=max(2, px(0.26)))
    d.line([(cx - tw / 2, ty + th_px + px(1.0)), (cx + tw / 2, ty + th_px + px(1.0))], fill=GOLD, width=max(2, px(0.26)))
    add_wings(canvas, cx, ty + th_px // 2, int(tw / 2) + px(1.8), wing_h_mm=7.6)

    f_r = font("Cinzel-700.ttf", 2.02)
    rtxt, rtr = card["ribbon"].upper(), px(0.25)
    while tracked_width(d, rtxt, f_r, rtr) > px(74):
        f_r = ImageFont.truetype(str(FONTS / "Cinzel-700.ttf"), int(f_r.size * 0.94))
    rw, rh = int(tracked_width(d, rtxt, f_r, rtr)) + px(8.5), px(5.35)
    ry = ty + th_px + px(2.8)
    rib = make_enamel_ribbon(rw, rh, accent, accent2)
    rd_ = ImageDraw.Draw(rib)
    rbb = rd_.textbbox((0, 0), rtxt, font=f_r)
    draw_text(rd_, rw / 2, (rh - (rbb[3] - rbb[1])) / 2 - px(0.18), rtxt, f_r, WHITE, rtr, "m")
    soft_shadow_paste(canvas, rib, (cx - rw // 2, ry), blur=px(0.8), alpha=0.28, offset=(0, px(0.35)))
    add_sabe_divider(canvas, cx, ry + rh + px(2.6), w_mm=34.0)

    # 4. Crisp outer gold book-plate border + UNIFORM Garuda Wave Footer
    d = ImageDraw.Draw(canvas)
    fi = 3.2
    d.rectangle([X(fi), Y(fi), X(TRIM_W - fi), Y(TRIM_H - fi)], outline=GOLD + (235,), width=max(2, px(0.24)))
    add_garuda_wave_footer(canvas, W, H, cx)
    return canvas


# ================================================================
# CLEAN CLASSIC POSTCARD BACK (Japan Post compliant · 50/50 split)
# ================================================================
def render_back(idx: int) -> Image.Image:
    card = CARDS[idx]
    W, H = px(TRIM_H + 2 * BLEED), px(TRIM_W + 2 * BLEED)
    B = BLEED
    TW, TH = TRIM_H, TRIM_W
    def X(mm): return px(mm + B)
    def Y(mm): return px(mm + B)

    canvas = Image.new("RGBA", (W, H), IVORY + (255,))
    # Authentic Lipa' Sa'be Mandar corner filigree (all 4 corners, ultra-light & totally writable!)
    add_wastra_corners(canvas, W, H, alpha_scale=0.07, bottom=True)

    d = ImageDraw.Draw(canvas)
    m = 5.5
    d.rectangle([X(m), Y(m), X(TW - m), Y(TH - m)], outline=(216, 208, 192), width=max(1, px(0.18)))
    # Authentic photographic Lipa' Sa'be Mandar woven trim at BOTH top border AND bottom footer edge!
    sabe_thin_stripe(canvas, X(m), Y(m), X(TW - m), px(2.0))
    sabe_thin_stripe(canvas, X(m), Y(TH - m) - px(1.6), X(TW - m), px(1.6))

    dvx = X(TW / 2.0)
    draw_text(d, dvx, Y(10.2), "POST CARD", font("Montserrat-700.ttf", 2.05), NAVY, px(0.65), "m")
    d.line([(dvx, Y(15.8)), (dvx, Y(88.5))], fill=(182, 176, 164), width=max(1, px(0.18)))

    lx, lw = 11.5, 56.5
    draw_text(d, X(lx), Y(16.0), card["title"].upper(), font("BebasNeue-Regular.ttf", 7.2), NAVY_DARK, px(0.32))
    d.line([(X(lx), Y(23.8)), (X(lx + 15), Y(23.8))], fill=GOLD, width=max(2, px(0.32)))

    f_note = font("Montserrat-500.ttf", 2.35)
    y = Y(26.8)
    for line in wrap(d, card["back_note"], f_note, px(lw)):
        draw_text(d, X(lx), y, line, f_note, (50, 58, 68))
        y += px(3.55)

    msg_y = max(y + px(3.8), Y(44.2))
    draw_text(d, X(lx), msg_y, "MESSAGE", font("Montserrat-700.ttf", 1.85), NAVY, px(0.38))
    yy = msg_y + px(7.6)
    line_count = 0
    while yy <= Y(86.5) and line_count < 6:
        d.line([(X(lx), yy), (X(lx + lw), yy)], fill=(202, 196, 184), width=max(1, px(0.13)))
        yy += px(7.0)
        line_count += 1

    sw, sh = 22.0, 27.0
    sx1, sy0 = TW - 11.0, 12.0
    sx0, sy1 = sx1 - sw, sy0 + sh
    d.rectangle([X(sx0), Y(sy0), X(sx1), Y(sy1)], outline=(142, 150, 160), width=max(1, px(0.2)))
    draw_text(d, X((sx0 + sx1) / 2), Y((sy0 + sy1) / 2 - 1.1), "STAMP",
              font("Montserrat-600.ttf", 1.75), (142, 150, 160), px(0.42), "m")

    ax0, ax1 = TW / 2.0 + 6.5, TW - 11.0
    draw_text(d, X(ax0), Y(45.5), "TO:", font("Montserrat-700.ttf", 1.9), NAVY, px(0.38))
    yy = Y(54.8)
    for _ in range(4):
        d.line([(X(ax0), yy), (X(ax1), yy)], fill=(186, 180, 168), width=max(1, px(0.15)))
        yy += px(8.4)
    draw_text(d, X(ax1), Y(82.4), "COUNTRY IN CAPITALS", font("Montserrat-500.ttf", 1.3), (168, 164, 156), px(0.2), "r")

    draw_text(d, X(TW / 2), Y(91.5), "MUHAMMAD HAERUL  ·  WEST SULAWESI  ·  IPY  ·  SSEAYP 2027",
              font("Montserrat-600.ttf", 1.8), MUTED, px(0.32), "m")
    return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--card", type=int, default=0)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PREV_DIR.mkdir(exist_ok=True)
    pages = []
    for i, c in enumerate(CARDS):
        if args.card and (i + 1) != args.card:
            continue
        slug = f"Postcard_{c['slug']}"
        fr = render_front(i).convert("RGB")
        bk = render_back(i).convert("RGB")
        fr.save(OUT_DIR / f"{slug}_FRONT_111x154mm_600dpi.png", dpi=(DPI, DPI))
        bk.save(OUT_DIR / f"{slug}_BACK_154x111mm_600dpi.png", dpi=(DPI, DPI))
        pages += [fr, bk]
        s = 0.25
        f2 = fr.resize((int(fr.width * s), int(fr.height * s)), Image.LANCZOS)
        b2 = bk.resize((int(bk.width * s), int(bk.height * s)), Image.LANCZOS)
        sh = Image.new("RGB", (f2.width + b2.width + 60, max(f2.height, b2.height) + 40), (20, 28, 42))
        sh.paste(f2, (20, 20))
        sh.paste(b2, (f2.width + 40, 20 + (f2.height - b2.height) // 2))
        sh.save(PREV_DIR / f"{slug}_preview.jpg", quality=92)
        print("rendered", slug)

    if pages and not args.card:
        duplex_pages = [im if (idx % 2 == 0) else im.rotate(90, expand=True) for idx, im in enumerate(pages)]
        pdf_path = OUT_DIR / "Postcard_Set_West_Sulawesi_All_Cards_600dpi.pdf"
        duplex_pages[0].save(pdf_path, save_all=True, append_images=duplex_pages[1:], resolution=DPI)
        for side_idx, side_name in ((0, "FRONT"), (1, "BACK")):
            imgs = pages[side_idx::2]
            tw, th = (540, 748) if side_name == "FRONT" else (748, 540)
            cols, rows, pad, hdr = 5, 2, 26, 90
            sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, hdr + rows * th + (rows + 1) * pad), (12, 22, 36))
            sd = ImageDraw.Draw(sheet)
            f_hdr = ImageFont.truetype(str(FONTS / "BebasNeue-Regular.ttf"), 46)
            title = f"WEST SULAWESI POSTCARDS  ·  {side_name} OVERVIEW  (REAL PHOTOGRAPHY + 3D CHIBI MASCOT)"
            tb = sd.textbbox((0, 0), title, font=f_hdr)
            sd.text(((sheet.width - (tb[2] - tb[0])) // 2, 22), title, font=f_hdr, fill=GOLD)
            for j, im in enumerate(imgs):
                r, c = divmod(j, cols)
                sheet.paste(im.resize((tw, th), Image.LANCZOS), (pad + c * (tw + pad), hdr + pad + r * (th + pad)))
            sheet.save(PREV_DIR / f"Overview_{side_name}_All_10_Cards.jpg", quality=92)
        print("PDF & overviews saved:", pdf_path.name)


if __name__ == "__main__":
    main()
