"""
Postcard Set "West Sulawesi" — FINAL (Authentic Photographic + 3D Chibi Mascot · Uniform Wastra Mandar Frame)
A6 105x148 mm (+3 mm bleed = 111x154 mm) · 600 dpi

Highlights:
- 85% REAL, authentic, high-res West Sulawesi photography (Wikimedia 6000px HD + 2K Polman stills + archive plates)
- ZERO glossy AI backgrounds — only Haerul's cute, consistent Pixar 3D Chibi character as the friendly mascot/guide!
- Balanced 50/50 outfit showcase: 5 Baju Adat Mandar + 4 Baju Batik Sandeq + 1 Finale with BOTH side-by-side (11 unique poses & props)
- 100% UNIFORM West Sulawesi frame with crisp Sandeq outrigger title icons and straight Lipa' Sa'be + Sekomandi footer
- Clean minimal text: ZERO numbering, ZERO airplane icons, ZERO official logos, ZERO name/IPY, ZERO wave footer
- Japan Post compliant asymmetric back side (wider 71 mm MESSAGE + compact 43.5 mm TO:) + press-ready duplex PDF (20 pages)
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
    "batik_wave":       CUT_DIR / "batik_wave.png",
    "batik_camera":     CUT_DIR / "batik_camera.png",
    "batik_thumbsup":   CUT_DIR / "batik_thumbsup.png",
    "batik_food":       CUT_DIR / "batik_food.png",
    "batik_weaving":    CUT_DIR / "batik_weaving.png",
    "batik_kacaping":   CUT_DIR / "batik_kacaping.png",
    "batik_binoculars": CUT_DIR / "batik_binoculars.png",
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
    "sandeq_majene":   ARCHIVE / "sandeq_majene.jpg",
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
    "real_fish_stew":  REAL_DL / "real_fish_stew_hd.jpg",
    "real_golla":      REAL_DL / "real_golla_topview_hd.jpg",
    "real_anoa":       REAL_DL / "real_anoa_hd.jpg",
    "real_hornbill":   REAL_DL / "real_hornbill_hd.jpg",
    "real_cuscus":     REAL_DL / "real_cuscus_hd.jpg",
    "real_mandar_dengkur": REAL_DL / "real_mandar_dengkur_hd.jpg",
    # Authentic West Sulawesi Wastra & Guardians Frame Layers (100% Lipa' Sa'be & Sekomandi — ZERO Kawung, ZERO logos!)
    "sabe_ribbon":     ASSET_RIB / "06_West_Sulawesi_Lipa_Sabe_Mandar_Ribbon.png",
    "wastra_wm":       ASSET_WM / "06_West_Sulawesi_Lipa_Sabe_Mandar_Watermark.png",
    "wing":            ROOT / "02_Elements" / "sulbar_sandeq_emblem.png",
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
        "hero": ("sandeq_aerial", 0.5, 0.55),
        "subs": [("sandeq_majene", 0.48, 0.54), ("sandeq_lineup", 0.5, 0.52), ("sandeq_hull", 0.5, 0.55)],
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
        "subs": [("polman_mosque", 0.5, 0.52), ("banua_sura_hd", 0.45, 0.48), ("clouds_sunset", 0.5, 0.50)],
        "mascot": ("adat_coffee", "left"),
        "back_note": "Traditional wooden stilt houses, iconic landmarks, misty green hills, and highland coffee across Tanah Mandar in West Sulawesi.",
    },
    {
        "slug": "Sayyang_Pattudu",
        "title": "Sayyang Pattu'du",
        "ribbon": "The Dancing Horse Parade",
        "accent": (186, 28, 38), "accent2": (126, 16, 26),
        "tint": (156, 48, 42), "glow": (255, 236, 212),
        "bg": "sayyang_field",
        "mode": "photo_collage",
        "hero": ("sayyang_field", 0.44, 0.48),
        "subs": [("sayyang_real", 0.52, 0.05), ("sayyang_rider", 0.5, 0.25), ("sayyang_escort", 0.5, 0.40)],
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
        "hero": ("real_jepa", 0.50, 0.48),
        "subs": [("real_fish_stew", 0.62, 0.50), ("real_golla", 0.50, 0.50)],
        "mascot": ("batik_food", "left"),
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
        "hero": ("lipa_hanging", 0.5, 0.72),
        "subs": [("weaver_loom", 0.55, 0.45), ("sekomandi", 0.5, 0.50), ("lipa_folded", 0.5, 0.50)],
        "mascot": ("batik_weaving", "right"),
        "back_note": "Hand-woven Mandar silk (Lipa' Sa'be) crafted in Polewali Mandar and Majene, alongside the ancestral Sekomandi ikat of Kalumpang, Mamuju.",
    },
    {
        "slug": "Sounds_and_Dance",
        "title": "Sounds & Dance",
        "ribbon": "Rebana · Tari Pattuddu · Mandar Arts",
        "accent": (64, 60, 144), "accent2": (34, 30, 90),
        "tint": (48, 46, 112), "glow": (238, 234, 254),
        "bg": "rebana_mandar",
        "mode": "photo_collage",
        "hero": ("rebana_mandar", 0.5, 0.50),
        "subs": [("fan_dancer", 0.5, 0.08), ("sayyang_aerial", 0.5, 0.50), ("dance_beach", 0.5, 0.52)],
        "mascot": ("batik_kacaping", "left"),
        "back_note": "Rhythmic rebana frame drums, the two-stringed kacaping lute, kalindaqdaq poetry, and graceful Tari Pattuddu fan dances bring Mandar celebrations to life.",
    },
    {
        "slug": "Endemic_Fauna",
        "title": "Endemic Fauna",
        "ribbon": "Mandar Dengkur · Anoa · Maleo · Hornbill",
        "accent": (34, 114, 64), "accent2": (18, 70, 38),
        "tint": (30, 92, 54), "glow": (236, 248, 218),
        "bg": "maleo_wild",
        "mode": "photo_collage",
        "hero": ("real_hornbill", 0.50, 0.40),
        "subs": [("real_anoa", 0.50, 0.42), ("maleo_wild", 0.65, 0.42), ("real_mandar_dengkur", 0.50, 0.36)],
        "mascot": ("batik_binoculars", "right"),
        "back_note": "West Sulawesi's mascot Mandar Dengkur (Snoring Rail) shares Sulawesi's forests with rare endemics: the dwarf buffalo Anoa, Maleo, and Sulawesi Hornbill.",
    },
    {
        "slug": "Wonders_of_West_Sulawesi",
        "title": "Wonders of Sulbar",
        "ribbon": "From Coast to Highlands",
        "accent": (188, 36, 62), "accent2": (126, 20, 42),
        "tint": (24, 62, 108), "glow": (246, 238, 248),
        "bg": "barane_hd",
        "mode": "finale",
        "back_note": "Six glimpses of West Sulawesi — Sandeq sails, traditional wooden architecture, golden sunset piers, island shores, Lipa' Sa'be silk, and Sekomandi weaving.",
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


def draw_rich_centered(d, cx: float, y_top: float, segments: list[tuple], fill) -> float:
    """Draw centered tracked text segments supporting superscripts.
    Each segment is (text, font_obj, tracking_px, y_offset_px, extra_gap_after_px)."""
    widths = [tracked_width(d, txt, f, tr) + gap for txt, f, tr, _yo, gap in segments]
    total_w = sum(widths)
    x = cx - total_w / 2
    for (txt, f, tr, yo, gap), seg_w in zip(segments, widths):
        off = d.textbbox((0, 0), txt, font=f)[1]
        draw_tracked(d, x, y_top + yo - off, txt, f, fill, tr, "l")
        x += seg_w
    return total_w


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


def warm_grade(im: Image.Image, r_mult: float = 1.0, g_mult: float = 1.0, b_mult: float = 1.0) -> Image.Image:
    """Gentle white-balance / editorial tone shift per channel."""
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * r_mult)))
    g = g.point(lambda v: min(255, int(v * g_mult)))
    b = b.point(lambda v: min(255, int(v * b_mult)))
    return Image.merge("RGB", (r, g, b))


def load_img(key: str) -> Image.Image:
    im = Image.open(PHOTOS[key]).convert("RGB")
    if key == "sandeq_aerial":
        w, h = im.size
        im = im.crop((0, int(h * 0.14), int(w * 0.96), h))
        im = ImageEnhance.Contrast(im).enhance(1.06)
        im = ImageEnhance.Sharpness(im).enhance(1.18)
    elif key == "islands_aerial":
        # Lift dark shadows & reveal crystal turquoise coral reef clarity
        im = ImageEnhance.Brightness(im).enhance(1.13)
        im = warm_grade(im, 0.98, 1.03, 1.07)
        im = ImageEnhance.Contrast(im).enhance(1.06)
        im = ImageEnhance.Color(im).enhance(1.10)
        im = ImageEnhance.Sharpness(im).enhance(1.12)
    elif key == "beach_pier_2k":
        # Brighten tropical shadows so white sand & emerald water sparkle
        im = ImageEnhance.Brightness(im).enhance(1.13)
        im = ImageEnhance.Contrast(im).enhance(1.04)
        im = ImageEnhance.Color(im).enhance(1.10)
        im = ImageEnhance.Sharpness(im).enhance(1.12)
    elif key == "sandeq_lineup":
        # Calm slightly bright sky so crisp white Sandeq sails pop against azure horizon
        im = ImageEnhance.Brightness(im).enhance(0.95)
        im = warm_grade(im, 0.97, 1.01, 1.06)
        im = ImageEnhance.Contrast(im).enhance(1.10)
        im = ImageEnhance.Color(im).enhance(1.12)
    elif key == "sandeq_majene":
        # Clean coastal Sandeq fleet — subtle azure-sky clarity boost (zero sponsor glare!)
        im = warm_grade(im, 0.96, 1.01, 1.09)
        im = ImageEnhance.Contrast(im).enhance(1.10)
        im = ImageEnhance.Color(im).enhance(1.16)
        im = ImageEnhance.Sharpness(im).enhance(1.15)
    elif key == "karampuang_hd":
        # Lift slightly dark olive reef water to luminous tropical turquoise
        im = ImageEnhance.Brightness(im).enhance(1.14)
        im = warm_grade(im, 0.94, 1.05, 1.14)
        im = ImageEnhance.Contrast(im).enhance(1.05)
    elif key == "banua_sura_hd":
        # Crisp Mamasa highland timber & lush mountain foliage
        im = ImageEnhance.Contrast(im).enhance(1.07)
        im = ImageEnhance.Color(im).enhance(1.08)
        im = ImageEnhance.Sharpness(im).enhance(1.14)
    elif key == "sayyang_real":
        # Exact non-black content bounds (0.100..0.899) — preserves rider's crown & horse ears!
        w, h = im.size
        im = im.crop((0, int(h * 0.103), w, int(h * 0.896)))
        im = ImageEnhance.Brightness(im).enhance(1.05)
        im = ImageEnhance.Contrast(im).enhance(1.08)
        im = ImageEnhance.Sharpness(im).enhance(1.18)
    elif key == "sayyang_escort":
        # Lift dark shadows so black horse & crimson/white Mandar attire shine
        im = ImageEnhance.Brightness(im).enhance(1.16)
        im = ImageEnhance.Contrast(im).enhance(1.04)
        im = ImageEnhance.Color(im).enhance(1.08)
    elif key == "sayyang_field":
        im = ImageEnhance.Color(im).enhance(1.08)
        im = ImageEnhance.Contrast(im).enhance(1.07)
        im = ImageEnhance.Sharpness(im).enhance(1.16)
    elif key == "real_jepa":
        # Tighter editorial food crop on cassava-coconut flatbread, calm down neon-green plastic plate & busy mat
        w, h = im.size
        im = im.crop((int(w * 0.06), int(h * 0.08), int(w * 0.84), int(h * 0.80)))
        im = ImageEnhance.Color(im).enhance(0.80)
        im = warm_grade(im, 1.06, 0.99, 0.92)
        im = ImageEnhance.Brightness(im).enhance(1.04)
        im = ImageEnhance.Contrast(im).enhance(1.06)
        im = ImageEnhance.Sharpness(im).enhance(1.14)
    elif key == "real_fish_stew":
        # 4K Bau Peapi source: crop gently right to minimize left spoon handle while preserving full appetizing bowl rim
        w, h = im.size
        im = im.crop((int(w * 0.14), int(h * 0.12), int(w * 0.94), int(h * 0.88)))
        im = warm_grade(im, 1.06, 1.02, 0.92)
        im = ImageEnhance.Contrast(im).enhance(1.07)
        im = ImageEnhance.Sharpness(im).enhance(1.14)
    elif key == "lipa_hanging":
        # Crop lower rich silk weave to eliminate blown-out white top-right glare & lift jewel tones
        w, h = im.size
        im = im.crop((0, int(h * 0.28), w, h))
        im = ImageEnhance.Brightness(im).enhance(1.14)
        im = ImageEnhance.Contrast(im).enhance(1.08)
        im = ImageEnhance.Color(im).enhance(1.14)
    elif key == "lipa_folded":
        # Gentle luminance lift so authentic Lipa' Sa'be silk weaves glow richly
        im = ImageEnhance.Brightness(im).enhance(1.10)
        im = ImageEnhance.Contrast(im).enhance(1.06)
        im = ImageEnhance.Color(im).enhance(1.10)
        im = ImageEnhance.Sharpness(im).enhance(1.12)
    elif key == "rebana_mandar":
        # Clean editorial stage crop WITH comfortable headroom above every musician's songkok (exact 1.89 AR!)
        w, h = im.size
        im = im.crop((int(w * 0.175), int(h * 0.145), int(w * 0.80), int(h * 0.88)))
        im = warm_grade(im, 1.05, 1.01, 0.95)
        im = ImageEnhance.Brightness(im).enhance(1.06)
        im = ImageEnhance.Contrast(im).enhance(1.08)
        im = ImageEnhance.Sharpness(im).enhance(1.16)
    elif key == "real_hornbill":
        im = ImageEnhance.Sharpness(im).enhance(1.22)
        im = ImageEnhance.Contrast(im).enhance(1.06)
    elif key == "maleo_wild":
        im = ImageEnhance.Brightness(im).enhance(1.15)
        im = ImageEnhance.Contrast(im).enhance(1.07)
        im = ImageEnhance.Color(im).enhance(1.08)
    elif key == "real_anoa":
        # Lift dark fur detail gently so Anoa features stand out cleanly
        im = ImageEnhance.Brightness(im).enhance(1.12)
        im = warm_grade(im, 1.04, 1.01, 0.95)
        im = ImageEnhance.Contrast(im).enhance(1.06)
        im = ImageEnhance.Sharpness(im).enhance(1.12)
    elif key == "sekomandi":
        # Lift exposure significantly (was luma=47!) so ancestral red-gold-ochre ikat diamonds shine clearly
        w, h = im.size
        im = im.crop((int(w * 0.11), int(h * 0.10), int(w * 0.89), int(h * 0.90)))
        im = ImageEnhance.Brightness(im).enhance(1.32)
        im = warm_grade(im, 1.06, 1.01, 0.94)
        im = ImageEnhance.Contrast(im).enhance(1.12)
        im = ImageEnhance.Color(im).enhance(1.16)
        im = ImageEnhance.Sharpness(im).enhance(1.12)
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


def tile_mirrored_strip(src_crop: Image.Image, w_px: int, h_px: int, scale_mult: float = 1.0,
                        sat: float = 1.18, con: float = 1.10, bright: float = 1.0,
                        navy_blend: float = 0.0) -> Image.Image:
    """Symmetrically center-aligned mirror-tiled authentic textile band with zero hard seams."""
    tw = max(12, int(src_crop.width * (h_px / src_crop.height) * scale_mult))
    tile = src_crop.resize((tw, h_px), Image.LANCZOS)
    if abs(sat - 1.0) > 0.01:
        tile = ImageEnhance.Color(tile).enhance(sat)
    if abs(con - 1.0) > 0.01:
        tile = ImageEnhance.Contrast(tile).enhance(con)
    if abs(bright - 1.0) > 0.01:
        tile = ImageEnhance.Brightness(tile).enhance(bright)
    if navy_blend > 0:
        tile = Image.blend(tile, Image.new("RGB", tile.size, (14, 28, 46)), navy_blend)
    tile_flip = tile.transpose(Image.FLIP_LEFT_RIGHT)
    n_tiles = (w_px // tw) + 3
    if n_tiles % 2 == 0:
        n_tiles += 1
    big = Image.new("RGB", (n_tiles * tw, h_px))
    for i in range(n_tiles):
        big.paste(tile if i % 2 == 0 else tile_flip, (i * tw, 0))
    ox = (big.width - w_px) // 2
    return big.crop((ox, 0, ox + w_px, h_px))


def real_sabe_strip(w_px: int, h_px: int) -> Image.Image:
    """Real photographic Lipa' Sa'be Mandar silk texture strip tiled seamlessly to exact width."""
    rb = Image.open(PHOTOS["sabe_ribbon"]).convert("RGB")
    rw, rh = rb.size
    # Crop pure interior silk weave (excluding rounded gold border & green edge sliver)
    core = rb.crop((int(rw * 0.14), int(rh * 0.22), int(rw * 0.86), int(rh * 0.80)))
    return tile_mirrored_strip(core, w_px, h_px, sat=1.18, con=1.08, bright=1.0)


def sabe_thin_stripe(canvas: Image.Image, x0: int, y0: int, x1: int, h_px: int):
    """Authentic photographic Lipa' Sa'be Mandar woven trim strip."""
    strip = real_sabe_strip(x1 - x0, h_px).convert("RGBA")
    canvas.alpha_composite(strip, (x0, y0))


def add_mandar_wastra_footer(canvas: Image.Image, W: int, H: int, cx: int) -> int:
    """Clean straight museum-grade West Sulawesi wastra footer (ZERO waves!):
    Burnished gold hairline + authentic Lipa' Sa'be Mandar silk + deep-navy rule + authentic unrotated Sekomandi ikat."""
    h_gold1 = max(3, px(0.45))
    h_sabe = px(3.1)
    h_navy = max(4, px(0.70))
    h_gold2 = max(3, px(0.42))
    h_sek_vis = px(11.6)
    h_bleed = px(BLEED)
    total_h = h_gold1 + h_sabe + h_navy + h_gold2 + h_sek_vis + h_bleed
    top_y = H - total_h

    # Subtle upward shadow so the straight woven footer rests cleanly above the collage stage
    sh = Image.new("RGBA", (W, px(2.6)), (8, 16, 28, 0))
    ImageDraw.Draw(sh).rectangle([0, px(1.2), W, px(2.6)], fill=(8, 16, 28, 115))
    sh = sh.filter(ImageFilter.GaussianBlur(px(0.5)))
    canvas.alpha_composite(sh, (0, top_y - px(1.7)))

    d = ImageDraw.Draw(canvas)
    y = top_y
    # 1. Top burnished gold rule
    d.rectangle([0, y, W, y + h_gold1], fill=GOLD + (255,))
    y += h_gold1

    # 2. Razor-straight authentic Lipa' Sa'be Mandar silk band
    sabe = real_sabe_strip(W, h_sabe).convert("RGBA")
    canvas.alpha_composite(sabe, (0, y))
    y += h_sabe

    # 3. Crisp deep-navy divider + gold hairline
    d.rectangle([0, y, W, y + h_navy], fill=NAVY_DARK + (255,))
    y += h_navy
    d.rectangle([0, y, W, y + h_gold2], fill=GOLD + (255,))
    y += h_gold2

    # 4. Authentic unrotated Rijksmuseum Sekomandi geometric hooked-diamond ikat band (mirrored seamlessly!)
    sek_start = y
    sek_raw = Image.open(PHOTOS["sekomandi"]).convert("RGB")
    sw, sh_img = sek_raw.size
    sek_crop = sek_raw.crop((int(sw * 0.23), int(sh_img * 0.22), int(sw * 0.77), int(sh_img * 0.56)))
    sek = tile_mirrored_strip(sek_crop, W, H - y, scale_mult=1.0,
                              sat=1.20, con=1.14, bright=0.92, navy_blend=0.10).convert("RGBA")
    canvas.alpha_composite(sek, (0, y))

    # Clean ivory-gold identity pill centered vertically inside visible Sekomandi band (no name, no IPY)
    pw, ph = px(64), px(7.4)
    vis_bot = H - h_bleed
    py = sek_start + (vis_bot - sek_start - ph) // 2
    pill = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=ph // 2, fill=(252, 249, 242, 250),
                         outline=GOLD, width=max(2, px(0.30)))
    draw_text(pd, pw / 2, px(1.45), "WEST SULAWESI, INDONESIA", font("Cinzel-700.ttf", 2.05), NAVY_DARK, px(0.38), "m")
    f_sub = font("Montserrat-700.ttf", 1.38)
    f_sup = font("Montserrat-700.ttf", 0.84)
    draw_rich_centered(pd, pw / 2, px(4.35), [
        ("50", f_sub, px(0.18), 0, px(0.06)),
        ("th", f_sup, px(0.06), -px(0.14), px(0.55)),
        ("SSEAYP 2027", f_sub, px(0.34), 0, 0),
    ], CRIMSON_DARK)
    soft_shadow_paste(canvas, pill, (cx - pw // 2, py), blur=px(0.85), alpha=0.34, offset=(0, px(0.4)))
    return top_y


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
    add_wastra_corners(canvas, W, H, alpha_scale=0.18, bottom=False)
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
        # Card 10: Grand Finale — Balanced Sekomandi Center Anchor + 6 Fresh Crisp Real HD Photos + BOTH 3D Chibi Mascots!
        add_sekomandi_medallion(canvas, X(52.5), Y(65.5), 50, opacity=0.40)
        grid_vigs = [
            ("barane_hd",     29.5, 19.0, 21.8, 46.5, -2.8),
            ("tiny_island",   29.5, 19.0, 83.2, 46.5,  2.8),
            ("sandeq_aerial", 29.5, 19.0, 21.8, 72.0,  2.4),
            ("rumah_mamuju",  29.5, 19.0, 83.2, 72.0, -2.4),
            ("lipa_folded",   29.5, 19.0, 21.8, 97.5, -2.6),
            ("sekomandi",     29.5, 19.0, 83.2, 97.5,  2.6),
        ]
        for k, wm, hm, cx_mm, cy_mm, ang in grid_vigs:
            add_photo_card(canvas, k, wm, hm, X(cx_mm), Y(cy_mm), angle=ang)
        paste_cutout(canvas, "adat_front", 54.5, X(41.5), Y(130.0))
        paste_cutout(canvas, "batik_wave", 52.5, X(64.5), Y(130.0))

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
    add_wings(canvas, cx, ty + th_px // 2 - px(0.3), int(tw / 2) + px(2.0), wing_h_mm=10.6)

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

    # 4. Clean straight Mandar Wastra Footer + crisp outer gold book-plate border meeting flush at top edge
    footer_top = add_mandar_wastra_footer(canvas, W, H, cx)
    d = ImageDraw.Draw(canvas)
    fi = 3.2
    bw = max(2, px(0.24))
    d.line([(X(fi), Y(fi)), (X(TRIM_W - fi), Y(fi))], fill=GOLD + (235,), width=bw)
    d.line([(X(fi), Y(fi)), (X(fi), footer_top)], fill=GOLD + (235,), width=bw)
    d.line([(X(TRIM_W - fi), Y(fi)), (X(TRIM_W - fi), footer_top)], fill=GOLD + (235,), width=bw)
    return canvas


# ================================================================
# BOUTIQUE MUSEUM-GRADE POSTCARD BACK (Japan Post compliant)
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
    d.rectangle([X(m), Y(m), X(TW - m), Y(TH - m)], outline=(214, 206, 190), width=max(1, px(0.18)))

    # Symmetrical authentic Lipa' Sa'be Mandar woven trim (1.8 mm) framed by crisp burnished-gold hairlines!
    trim_h = px(1.8)
    gold_w = max(2, px(0.24))
    sabe_thin_stripe(canvas, X(m), Y(m), X(TW - m), trim_h)
    d.line([(X(m), Y(m) + trim_h), (X(TW - m), Y(m) + trim_h)], fill=GOLD, width=gold_w)
    d.line([(X(m), Y(TH - m) - trim_h), (X(TW - m), Y(TH - m) - trim_h)], fill=GOLD, width=gold_w)
    sabe_thin_stripe(canvas, X(m), Y(TH - m) - trim_h, X(TW - m), trim_h)

    # Asymmetric split: wider MESSAGE area (left ~60%), compact TO/address area (right ~40%)
    dvx = X(88.0)
    draw_text(d, X(TW / 2.0), Y(10.6), "POST CARD", font("Montserrat-700.ttf", 2.05), NAVY, px(0.65), "m")

    lx, lw = 11.0, 71.0
    draw_text(d, X(lx), Y(16.0), card["title"].upper(), font("BebasNeue-Regular.ttf", 7.2), NAVY_DARK, px(0.32))
    d.line([(X(lx), Y(23.8)), (X(lx + 16), Y(23.8))], fill=GOLD, width=max(2, px(0.34)))

    # Editorial left vertical gold accent bar alongside description text
    f_note = font("Montserrat-500.ttf", 2.35)
    note_lines = wrap(d, card["back_note"], f_note, px(lw - 3.2))
    y_note_start = Y(26.8)
    y = y_note_start
    for line in note_lines:
        draw_text(d, X(lx + 3.0), y, line, f_note, (46, 54, 66))
        y += px(3.65)
    d.line([(X(lx + 0.4), y_note_start + px(0.3)), (X(lx + 0.4), y - px(1.0))],
           fill=GOLD + (210,), width=max(2, px(0.36)))

    # Balanced MESSAGE section with 6 comfortable evenly-spaced gel-pen lines (7.2 mm pitch)
    msg_y = max(y + px(3.8), Y(40.2))
    draw_text(d, X(lx), msg_y, "MESSAGE", font("Montserrat-700.ttf", 1.85), NAVY, px(0.38))
    first_line_y = msg_y + px(7.4)
    line_pitch = px(7.2)
    last_line_y = first_line_y + 5 * line_pitch
    for li in range(6):
        ly_ = first_line_y + li * line_pitch
        if ly_ <= Y(86.2):
            d.line([(X(lx), ly_), (X(lx + lw), ly_)], fill=(198, 192, 180), width=max(1, px(0.14)))
            last_line_y = ly_

    # Vertical divider aligned cleanly with the bottom writing line
    d.line([(dvx, Y(16.2)), (dvx, last_line_y + px(2.2))], fill=(182, 176, 164), width=max(1, px(0.18)))

    # Boutique STAMP box: refined double-hairline + gold corner ticks + ultra-faint Sandeq watermark (~7% opacity)
    sw, sh = 22.0, 27.0
    sx1, sy0 = TW - 11.0, 12.2
    sx0, sy1 = sx1 - sw, sy0 + sh
    # Subtle faint Sandeq silhouette watermark centered inside empty stamp box
    sdq = Image.open(PHOTOS["wing"]).convert("RGBA")
    sw_wm = px(15.5)
    sh_wm = int(sdq.height * (sw_wm / sdq.width))
    sdq = sdq.resize((sw_wm, sh_wm), Image.LANCZOS)
    sdq_tint = Image.new("RGBA", sdq.size, NAVY + (255,))
    sdq_tint.putalpha(sdq.split()[3].point(lambda v: int(v * 0.08)))
    canvas.alpha_composite(sdq_tint, (X((sx0 + sx1) / 2) - sw_wm // 2, Y((sy0 + sy1) / 2) - sh_wm // 2))
    d = ImageDraw.Draw(canvas)
    d.rectangle([X(sx0), Y(sy0), X(sx1), Y(sy1)], outline=(168, 172, 178), width=max(1, px(0.16)))
    in_p = px(0.85)
    d.rectangle([X(sx0) + in_p, Y(sy0) + in_p, X(sx1) - in_p, Y(sy1) - in_p],
                outline=(200, 196, 188), width=max(1, px(0.11)))
    # Crisp tiny gold corner ticks on stamp box
    tick = px(2.2)
    tw_g = max(2, px(0.24))
    for cx_s, cy_s, sx_dir, sy_dir in ((X(sx0), Y(sy0), 1, 1), (X(sx1), Y(sy0), -1, 1),
                                        (X(sx0), Y(sy1), 1, -1), (X(sx1), Y(sy1), -1, -1)):
        d.line([(cx_s, cy_s), (cx_s + sx_dir * tick, cy_s)], fill=GOLD, width=tw_g)
        d.line([(cx_s, cy_s), (cx_s, cy_s + sy_dir * tick)], fill=GOLD, width=tw_g)
    draw_text(d, X((sx0 + sx1) / 2), Y(sy1 - 4.4), "STAMP",
              font("Montserrat-600.ttf", 1.55), (146, 152, 160), px(0.42), "m")

    ax0, ax1 = 93.5, TW - 11.0
    draw_text(d, X(ax0), Y(45.5), "TO:", font("Montserrat-700.ttf", 1.9), NAVY, px(0.38))
    yy = Y(54.8)
    for _ in range(4):
        d.line([(X(ax0), yy), (X(ax1), yy)], fill=(186, 180, 168), width=max(1, px(0.15)))
        yy += px(8.4)
    draw_text(d, X(ax1), Y(82.4), "COUNTRY IN CAPITALS", font("Montserrat-500.ttf", 1.3), (166, 162, 154), px(0.2), "r")

    # Footer text delicately flanked by two tiny burnished-gold diamonds (with superscript 50th)
    ff = font("Montserrat-600.ttf", 1.78)
    ff_sup = font("Montserrat-600.ttf", 1.08)
    ftw = draw_rich_centered(d, X(TW / 2), Y(91.3), [
        ("WEST SULAWESI, INDONESIA  ·  50", ff, px(0.36), 0, px(0.08)),
        ("th", ff_sup, px(0.08), -px(0.18), px(0.68)),
        ("SSEAYP 2027", ff, px(0.36), 0, 0),
    ], MUTED)
    fcy = Y(92.15)
    dr = px(0.75)
    for fx_d in (X(TW / 2) - ftw / 2 - px(3.0), X(TW / 2) + ftw / 2 + px(3.0)):
        d.polygon([(fx_d, fcy - dr), (fx_d + dr, fcy), (fx_d, fcy + dr), (fx_d - dr, fcy)], fill=GOLD)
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
