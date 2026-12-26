"""
GARUDA 50 CIPY — 50th SSEAYP 2027
Aerial Flight Journey Departure Countdown Story Engine — v3 (H-10 to H-1)
Native 2x Ultra-HD · IG Story 9:16 · 2160 x 3840 px

Design Architecture (v3 — 10-Stage Aerial Flight Journey from Indonesia to Japan):
  - 10 bespoke chronological high-altitude aerial vistas tracing the real Jakarta -> Tokyo flight path:
      D-10: Jakarta Coast & Thousand Islands (Kepulauan Seribu) at Dawn
      D-09: Java Sea & Indonesian Coral Archipelago
      D-08: Heart of Borneo Rainforest & Golden Meandering Rivers
      D-07: Northern Borneo Peaks (Mount Kinabalu) Above the Clouds
      D-06: Open South China Sea & Infinite Stratosphere Cloudscapes
      D-05: Philippine Archipelago (Luzon Coastline & Volcanic Ridges)
      D-04: Western Pacific Towering Golden-Hour Cloud Cathedrals
      D-03: Entering Japan — Okinawa & Ryukyu Turquoise Coral Islands
      D-02: Pacific Golden Sunrise Approaching Mainland Japan (Honshu)
      D-01: Final Approach — Snow-Capped Mount Fuji & Tokyo Bay
  - Zero ship silhouette, zero flora/fauna stickers, zero side wings
  - Luminous upper-sky editorial mist veil for razor-sharp typography + crisp focal aerial vista + selective lower bokeh
  - Open-bottom Nautical Compass medallion flanked by Indonesia <-> Japan coordinates
  - Progressive arched flight path (INDONESIA -> JAPAN) with airplane advancing & pitching day-by-day
  - Official 10-couple CIPY SSEAYP 2027 roster (Ainal & Suri at H-10 -> YL Naufal & AYL Nadia at H-1)
  - Frosted Deep-Navy & Anniversary-Gold floating nameplates + bespoke sculpted Midnight Navy footer

Usage:
    python 02_Guardians_of_Nusantara/render_countdown.py
    python 02_Guardians_of_Nusantara/render_countdown.py --day 10
"""

import argparse
import json
import math
import random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

import render_delegate as rd
import render_grand_contingent as rgc

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config" / "delegates.json"
OUT_DIR = ROOT / "outputs" / "03_Countdown_Departure_Story"
OUT_DIR_INDONESIA = ROOT / "outputs" / "03b_Countdown_Top_Indonesia_Destinations_Story"

S = rd.S  # 2 (Native 2x Ultra-HD -> 2160 x 3840)
sc = rd.sc

# Official Brand Guideline Garuda 50 CIPY SSEAYP 2027 Palette
NAVY = rd.NAVY                   # #123B5D
NAVY_DARK = (10, 32, 54, 255)    # #0A2036 Midnight Maritime Navy
NAVY_MID = (20, 66, 104, 255)    # #144268 Ocean Swell Navy
RED = rd.RED                     # #D71920 Indonesia Red
RED_DEEP = rd.RED_DEEP           # #B01A22 Deep Crimson
GOLD = rd.GOLD                   # #D9A441 Anniversary Gold (accent only)
GOLD_LIGHT = (238, 208, 146, 255)
WHITE = rd.WHITE
SLATE = rd.SLATE

# ---------------------------------------------------------------------------
# Official 10-Day Countdown Couple Roster & Chronological Aerial Flight Journey (Indonesia -> Japan)
# Row 10 (Ainal & Suri) opens at 10 DAYS TO GO -> peaks with YL & AYL (Naufal & Nadia) at 1 DAY TO GO
# ---------------------------------------------------------------------------
COUNTDOWN_SCHEDULE = [
    {
        "day": 10,
        "delegates": ["sumut", "bengkulu"],
        "vista": "assets/countdown_flight_views/day_10_jakarta_thousand_islands.jpg",
        "place": "THOUSAND ISLANDS",
        "region": "JAKARTA · INDONESIA",
        "coords": "5.6° S · 106.5° E",
        "altitude": "CLIMBING · 16,000 FT",
        "veil_rgb": (248, 246, 242),
        "veil_strength": 0.44,
        "quote": "Ten days until Garuda 50 takes flight for Japan.",
        "face_h": 90,
        "eye_y": 1176,
        "pair_dx": 252,
    },
    {
        "day": 9,
        "delegates": ["kepri", "sulsel"],
        "vista": "assets/countdown_flight_views/day_09_java_sea_archipelago.jpg",
        "place": "JAVA SEA",
        "region": "ARCHIPELAGO · INDONESIA",
        "coords": "3.8° S · 109.4° E",
        "altitude": "CRUISE · 33,000 FT",
        "veil_rgb": (246, 248, 250),
        "veil_strength": 0.44,
        "quote": "Nine days — carrying Indonesia’s living heritage to Japan.",
        "face_h": 96,
        "eye_y": 1152,
        "pair_dx": 244,
    },
    {
        "day": 8,
        "delegates": ["sulbar", "kaltim"],
        "vista": "assets/countdown_flight_views/day_08_borneo_rainforest_rivers.jpg",
        "place": "HEART OF BORNEO",
        "region": "KALIMANTAN · INDONESIA",
        "coords": "1.2° N · 114.2° E",
        "altitude": "CRUISE · 35,000 FT",
        "veil_rgb": (249, 247, 242),
        "veil_strength": 0.44,
        "quote": "Eight days — bound for Tokyo, united in SSEAYP solidarity.",
        "face_h": 98,
        "eye_y": 1144,
        "pair_dx": 242,
    },
    {
        "day": 7,
        "delegates": ["aceh", "lampung"],
        "vista": "assets/countdown_flight_views/day_07_borneo_highlands_clouds.jpg",
        "place": "MOUNT KINABALU",
        "region": "NORTHERN BORNEO",
        "coords": "6.1° N · 116.6° E",
        "altitude": "CRUISE · 36,000 FT",
        "veil_rgb": (246, 248, 251),
        "veil_strength": 0.46,
        "quote": "Seven days — fifty years of friendship, one shared horizon.",
        "face_h": 94,
        "eye_y": 1176,
        "pair_dx": 246,
    },
    {
        "day": 6,
        "delegates": ["jakarta", "ntt"],
        "vista": "assets/countdown_flight_views/day_06_south_china_sea_stratosphere.jpg",
        "place": "SOUTH CHINA SEA",
        "region": "HIGH STRATOSPHERE",
        "coords": "11.5° N · 118.4° E",
        "altitude": "CRUISE · 37,000 FT",
        "veil_rgb": (245, 248, 252),
        "veil_strength": 0.45,
        "quote": "Six days — bridging nations, cultures, and generations.",
        "face_h": 96,
        "eye_y": 1148,
        "pair_dx": 244,
    },
    {
        "day": 5,
        "delegates": ["jatim", "jabar"],
        "vista": "assets/countdown_flight_views/day_05_philippines_luzon_coast.jpg",
        "place": "LUZON COAST",
        "region": "PHILIPPINES",
        "coords": "16.4° N · 121.1° E",
        "altitude": "CRUISE · 37,000 FT",
        "veil_rgb": (248, 247, 243),
        "veil_strength": 0.44,
        "quote": "Five days — halfway to the land of the rising sun.",
        "face_h": 95,
        "eye_y": 1158,
        "pair_dx": 242,
    },
    {
        "day": 4,
        "delegates": ["jambi", "sumsel"],
        "vista": "assets/countdown_flight_views/day_04_pacific_golden_clouds.jpg",
        "place": "PHILIPPINE SEA",
        "region": "WESTERN PACIFIC",
        "coords": "21.8° N · 124.6° E",
        "altitude": "CRUISE · 38,000 FT",
        "veil_rgb": (250, 246, 240),
        "veil_strength": 0.44,
        "quote": "Four days — voices of youth, ambassadors of peace.",
        "face_h": 94,
        "eye_y": 1170,
        "pair_dx": 246,
    },
    {
        "day": 3,
        "delegates": ["banten", "kalteng"],
        "vista": "assets/countdown_flight_views/day_03_okinawa_ryukyu_islands.jpg",
        "place": "OKINAWA ISLANDS",
        "region": "RYUKYU · JAPAN",
        "coords": "26.2° N · 127.7° E",
        "altitude": "CRUISE · 36,000 FT",
        "veil_rgb": (246, 248, 251),
        "veil_strength": 0.45,
        "quote": "Three days — every heartbeat aligned for Garuda 50.",
        "face_h": 84,
        "eye_y": 1192,
        "pair_dx": 242,
    },
    {
        "day": 2,
        "delegates": ["kalsel", "papua"],
        "vista": "assets/countdown_flight_views/day_02_honshu_pacific_sunrise.jpg",
        "place": "HONSHU COAST",
        "region": "PACIFIC · JAPAN",
        "coords": "33.4° N · 135.8° E",
        "altitude": "DESCENT · 22,000 FT",
        "veil_rgb": (251, 246, 241),
        "veil_strength": 0.44,
        "quote": "Two days — ready for takeoff, spirits united across Nusantara.",
        "face_h": 96,
        "eye_y": 1178,
        "pair_dx": 242,
    },
    {
        "day": 1,
        "delegates": ["sultra", "malut"],
        "vista": "assets/countdown_flight_views/day_01_mount_fuji_tokyo_bay.jpg",
        "place": "MOUNT FUJI",
        "region": "TOKYO BAY · JAPAN",
        "coords": "35.4° N · 138.7° E",
        "altitude": "APPROACH · 12,000 FT",
        "veil_rgb": (251, 247, 243),
        "veil_strength": 0.42,
        "quote": "Tomorrow we fly to Japan — Indonesia, we carry you with us.",
        "face_h": 98,
        "eye_y": 1164,
        "pair_dx": 244,
    },
    {
        "day": 0,
        "delegates": ["nl"],
        "vista": "assets/countdown_flight_views/day_00_tokyo_skyline_arrival.jpg",
        "place": "TOKYO BAY",
        "region": "TOKYO · JAPAN",
        "coords": "35.6° N · 139.8° E",
        "altitude": "ARRIVAL · TOKYO",
        "veil_rgb": (251, 248, 243),
        "veil_strength": 0.42,
        "quote": "Today we take flight — Garuda 50 rises for Indonesia and Japan.",
        "face_h": 112,
        "eye_y": 1150,
    },
]

PROVINCE_DISPLAY_OVERRIDE = {
    "nl": "NATIONAL LEADER",
}

# ---------------------------------------------------------------------------
# Draft 2 (Version B): Top 10 Indonesian Natural Wonders (100% Pure Nature, Colorful 10-Day Spectrum, West -> East)
# Every day has its own distinct color mood (zero repeated blue-green neighbors!)
# ---------------------------------------------------------------------------
TOP_INDONESIA_DESTINATIONS = {
    10: {
        "vista": "assets/countdown_top_indonesia/10_lake_toba_sunset.jpg",
        "place": "LAKE TOBA",
        "region": "SAMOSIR · NORTH SUMATRA",
        "coords": "2.6° N · 98.8° E",
        "altitude": "SUMATRA · INDONESIA",
        "sky_top": (222, 224, 232),
        "sky_horizon": (254, 236, 200),
        "photo_y_pct": 0.38,
        "crop_box": (0.00, 0.14, 1.00, 0.90),
        "photo_centering": (0.48, 0.50),
        "bright": 1.08,
        "sat": 1.16,
        "veil_rgb": (252, 247, 238),
        "veil_strength": 0.34,
    },
    9: {
        "vista": "assets/countdown_top_indonesia/09_tumpak_sewu.jpg",
        "place": "TUMPAK SEWU",
        "region": "LUMAJANG · EAST JAVA",
        "coords": "8.2° S · 112.9° E",
        "altitude": "JAVA · INDONESIA",
        "sky_top": (200, 226, 218),
        "sky_horizon": (240, 248, 240),
        "photo_y_pct": 0.39,
        "crop_box": (0.04, 0.00, 0.96, 0.98),
        "photo_centering": (0.50, 0.45),
        "bright": 1.08,
        "sat": 1.14,
        "veil_rgb": (245, 250, 245),
        "veil_strength": 0.34,
    },
    8: {
        "vista": "assets/countdown_top_indonesia/08_mount_bromo_dawn.jpg",
        "place": "MOUNT BROMO",
        "region": "TENGGER · EAST JAVA",
        "coords": "7.9° S · 112.9° E",
        "altitude": "JAVA · INDONESIA",
        "sky_top": (214, 206, 234),
        "sky_horizon": (248, 222, 226),
        "photo_y_pct": 0.38,
        "crop_box": (0.00, 0.02, 0.96, 0.96),
        "photo_centering": (0.44, 0.44),
        "bright": 1.15,
        "sat": 1.15,
        "veil_rgb": (250, 244, 248),
        "veil_strength": 0.34,
    },
    7: {
        "vista": "assets/countdown_top_indonesia/07_kawah_ijen_lake.jpg",
        "place": "KAWAH IJEN",
        "region": "BANYUWANGI · EAST JAVA",
        "coords": "8.1° S · 114.2° E",
        "altitude": "JAVA · INDONESIA",
        "sky_top": (196, 222, 240),
        "sky_horizon": (238, 248, 250),
        "photo_y_pct": 0.39,
        "crop_box": (0.44, 0.04, 1.00, 0.96),
        "photo_centering": (0.55, 0.48),
        "bright": 1.08,
        "sat": 1.18,
        "veil_rgb": (245, 249, 252),
        "veil_strength": 0.34,
    },
    6: {
        "vista": "assets/countdown_top_indonesia/06_uluwatu_bali_sunset.jpg",
        "place": "ULUWATU CLIFFS",
        "region": "BALI · INDIAN OCEAN",
        "coords": "8.8° S · 115.1° E",
        "altitude": "BALI · INDONESIA",
        "sky_top": (222, 214, 218),
        "sky_horizon": (254, 226, 186),
        "photo_y_pct": 0.38,
        "crop_box": (0.00, 0.24, 1.00, 0.92),
        "photo_centering": (0.50, 0.46),
        "bright": 1.07,
        "sat": 1.18,
        "veil_rgb": (252, 246, 238),
        "veil_strength": 0.34,
    },
    5: {
        "vista": "assets/countdown_top_indonesia/05_mount_rinjani_dawn.jpg",
        "place": "MOUNT RINJANI",
        "region": "SEGARA ANAK · LOMBOK",
        "coords": "8.4° S · 116.5° E",
        "altitude": "LOMBOK · INDONESIA",
        "sky_top": (210, 220, 236),
        "sky_horizon": (250, 236, 228),
        "photo_y_pct": 0.38,
        "crop_box": (0.00, 0.14, 1.00, 0.94),
        "photo_centering": (0.50, 0.48),
        "bright": 1.14,
        "sat": 1.12,
        "veil_rgb": (250, 247, 245),
        "veil_strength": 0.34,
    },
    4: {
        "vista": "assets/countdown_top_indonesia/04_padar_komodo.jpg",
        "place": "PADAR ISLAND",
        "region": "KOMODO · NTT",
        "coords": "8.6° S · 119.6° E",
        "altitude": "FLORES · INDONESIA",
        "sky_top": (188, 216, 242),
        "sky_horizon": (240, 244, 248),
        "photo_y_pct": 0.39,
        "crop_box": (0.00, 0.10, 1.00, 0.95),
        "photo_centering": (0.50, 0.44),
        "bright": 1.05,
        "sat": 1.12,
        "veil_rgb": (246, 248, 252),
        "veil_strength": 0.34,
    },
    3: {
        "vista": "assets/countdown_top_indonesia/03_kelimutu_sunrise.jpg",
        "place": "KELIMUTU LAKES",
        "region": "FLORES · NTT",
        "coords": "8.8° S · 121.8° E",
        "altitude": "FLORES · INDONESIA",
        "sky_top": (204, 218, 236),
        "sky_horizon": (254, 234, 194),
        "photo_y_pct": 0.38,
        "crop_box": (0.00, 0.08, 1.00, 0.98),
        "photo_centering": (0.50, 0.48),
        "bright": 1.10,
        "sat": 1.12,
        "veil_rgb": (252, 247, 239),
        "veil_strength": 0.35,
    },
    2: {
        "vista": "assets/countdown_top_indonesia/02_bunaken_sunset.jpg",
        "place": "BUNAKEN ISLAND",
        "region": "MANADO TUA · SULAWESI",
        "coords": "1.6° N · 124.8° E",
        "altitude": "SULAWESI · INDONESIA",
        "sky_top": (214, 214, 232),
        "sky_horizon": (254, 224, 190),
        "photo_y_pct": 0.38,
        "crop_box": (0.00, 0.08, 1.00, 0.96),
        "photo_centering": (0.48, 0.48),
        "bright": 1.10,
        "sat": 1.12,
        "veil_rgb": (252, 245, 238),
        "veil_strength": 0.35,
    },
    1: {
        "vista": "assets/countdown_top_indonesia/01_raja_ampat_piaynemo.jpg",
        "place": "RAJA AMPAT",
        "region": "PIAYNEMO · PAPUA",
        "coords": "0.5° S · 130.3° E",
        "altitude": "PAPUA · INDONESIA",
        "sky_top": (190, 226, 240),
        "sky_horizon": (236, 249, 250),
        "photo_y_pct": 0.39,
        "crop_box": (0.00, 0.16, 1.00, 0.96),
        "photo_centering": (0.50, 0.50),
        "bright": 1.05,
        "sat": 1.14,
        "veil_rgb": (245, 250, 251),
        "veil_strength": 0.34,
    },
}


def build_schedule(theme: str) -> list[dict]:
    """Return the 11-day schedule for either 'flight' (Draft 1) or 'indonesia' (Draft 2)."""
    if theme == "flight":
        return COUNTDOWN_SCHEDULE
    out = []
    for base in COUNTDOWN_SCHEDULE:
        e = dict(base)
        d = e["day"]
        if d in TOP_INDONESIA_DESTINATIONS:
            e.update(TOP_INDONESIA_DESTINATIONS[d])
            e["horizon_extend"] = True
        out.append(e)
    return out

POSE_X_TWEAK = {
    "sultra": 14,
    "sulsel": -6,
    "bengkulu": 14,
    "jambi": 20,
    "papua": 4,
}

POSE_FACE_SCALE = {
    "sultra": 1.14,  # Naufal: match cohort face/shoulder scale
    "malut":  0.89,  # Nadia: match cohort face/shoulder scale
}

POSE_EYE_Y_TWEAK = {
    "sultra": -11,   # Align actual eye horizon to entry["eye_y"]
    "malut":  -8,
}


def _lerp_rgb(c0: tuple[int, int, int], c1: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(round(c0[0] + (c1[0] - c0[0]) * t)),
        int(round(c0[1] + (c1[1] - c0[1]) * t)),
        int(round(c0[2] + (c1[2] - c0[2]) * t)),
    )


def apply_tactile_cotton_paper(canvas: Image.Image, strength: float = 0.022, seed: int = 202750) -> None:
    """Subtle archival fine-art paper texture eliminating any gradient banding."""
    rng = random.Random(seed)
    gw, gh = 270, 480
    grain = Image.new("L", (gw, gh))
    grain.putdata([rng.randint(110, 146) for _ in range(gw * gh)])
    grain = grain.resize(canvas.size, Image.Resampling.BILINEAR)
    rgb = canvas.convert("RGB")
    grain_rgb = Image.merge("RGB", (grain, grain, grain))
    blended = Image.blend(rgb, grain_rgb, strength)
    canvas.paste(blended.convert("RGBA"), (0, 0))


def draw_painterly_clouds(
    canvas: Image.Image,
    W: int,
    H: int,
    cx: int,
    horizon_y: int,
    entry: dict,
) -> None:
    """
    Soft, luminous painterly golden-hour clouds (3-pass: atmospheric under-shadow,
    ivory cumulus body, and warm golden sun-kissed rim highlight).
    Eliminates flat pale sky margins while keeping the official 3-logo lockup & countdown crisp.
    """
    cs_r, cs_g, cs_b = entry["cloud_shadow"]
    cr_r, cr_g, cr_b = entry["cloud_rim"]
    rng = random.Random(202750 + entry["day"] * 17)

    # Helper to paint an organic multi-puff cloud cluster with premultiplication-safe alpha-only blur (zero gray fringes!)
    def paint_cluster(
        puffs: list[tuple[int, int, int, int]],
        body_alpha: int,
        shadow_alpha: int,
        rim_alpha: int,
        blur_r: int,
        rim_dy: int = 8,
    ) -> None:
        # 1. Under-shadow pass (shifted slightly lower-outer for true sky volume)
        sh_m = Image.new("L", (W, H), 0)
        sd = ImageDraw.Draw(sh_m)
        for px, py, rx, ry in puffs:
            sd.ellipse(
                [px - rx, py - ry + sc(10), px + rx, py + ry + sc(14)],
                fill=shadow_alpha,
            )
        sh_m = sh_m.filter(ImageFilter.GaussianBlur(blur_r + sc(8)))
        sh_layer = Image.new("RGBA", (W, H), (cs_r, cs_g, cs_b, 255))
        sh_layer.putalpha(sh_m)
        canvas.alpha_composite(sh_layer)

        # 2. Luminous warm-ivory cloud body pass
        bd_m = Image.new("L", (W, H), 0)
        bdd = ImageDraw.Draw(bd_m)
        for px, py, rx, ry in puffs:
            bdd.ellipse([px - rx, py - ry, px + rx, py + ry], fill=body_alpha)
        bd_m = bd_m.filter(ImageFilter.GaussianBlur(blur_r))
        bd_layer = Image.new("RGBA", (W, H), (254, 251, 246, 255))
        bd_layer.putalpha(bd_m)
        canvas.alpha_composite(bd_layer)

        # 3. Sun-kissed golden-hour rim glow facing the horizon sun
        rm_m = Image.new("L", (W, H), 0)
        rmd = ImageDraw.Draw(rm_m)
        for px, py, rx, ry in puffs:
            dx_sun = sc(10) if px < cx else -sc(10)
            rmd.ellipse(
                [px - int(rx * 0.78) + dx_sun, py - int(ry * 0.65) + sc(rim_dy),
                 px + int(rx * 0.78) + dx_sun, py + int(ry * 0.65) + sc(rim_dy)],
                fill=rim_alpha,
            )
        rm_m = rm_m.filter(ImageFilter.GaussianBlur(blur_r + sc(4)))
        rm_layer = Image.new("RGBA", (W, H), (cr_r, cr_g, cr_b, 255))
        rm_layer.putalpha(rm_m)
        canvas.alpha_composite(rm_layer)

    # A. High-Altitude Soft Cirrus Cloud Wisps framing upper-left & upper-right sky (y = 215..560)
    upper_left_wisps = [
        (sc(95), sc(258), sc(195), sc(32)),
        (sc(195), sc(282), sc(155), sc(26)),
        (sc(55), sc(485), sc(175), sc(28)),
        (sc(160), sc(515), sc(145), sc(24)),
    ]
    upper_right_wisps = [
        (W - sc(90), sc(245), sc(200), sc(32)),
        (W - sc(205), sc(272), sc(150), sc(25)),
        (W - sc(60), sc(495), sc(185), sc(28)),
        (W - sc(175), sc(525), sc(145), sc(24)),
    ]
    paint_cluster(upper_left_wisps + upper_right_wisps, body_alpha=115, shadow_alpha=46, rim_alpha=68, blur_r=sc(22), rim_dy=5)

    # B. Billowing Golden-Hour Horizon Cumulus Banks framing the left & right above the Pacific horizon
    j = lambda lo, hi: sc(rng.uniform(lo, hi))
    horizon_left_bank = [
        (sc(40) + j(-15, 15), horizon_y - sc(145), sc(190), sc(86)),
        (sc(165) + j(-12, 12), horizon_y - sc(102), sc(165), sc(74)),
        (sc(285) + j(-10, 10), horizon_y - sc(62), sc(145), sc(56)),
        (sc(90), horizon_y - sc(48), sc(220), sc(58)),
    ]
    horizon_right_bank = [
        (W - sc(40) + j(-15, 15), horizon_y - sc(152), sc(195), sc(88)),
        (W - sc(170) + j(-12, 12), horizon_y - sc(106), sc(168), sc(74)),
        (W - sc(290) + j(-10, 10), horizon_y - sc(64), sc(148), sc(56)),
        (W - sc(90), horizon_y - sc(48), sc(225), sc(58)),
    ]
    paint_cluster(horizon_left_bank + horizon_right_bank, body_alpha=155, shadow_alpha=72, rim_alpha=112, blur_r=sc(26), rim_dy=10)


def draw_golden_light_shimmer(canvas: Image.Image, W: int, H: int, cx: int, horizon_y: int, day: int) -> None:
    """
    Delicate, cinematic golden-hour light bokeh motes and soft pinpoint glints drifting
    across the sunlit sky margins & horizon mist (strictly avoiding faces and text legibility).
    """
    rng = random.Random(202799 + day * 31)

    # 1. Soft Out-of-Focus Golden Bokeh Orbs (alpha-only blur -> pure luminous gold, zero dark rings!)
    bokeh_gold_m = Image.new("L", (W, H), 0)
    bokeh_ivory_m = Image.new("L", (W, H), 0)
    bgd = ImageDraw.Draw(bokeh_gold_m)
    bid = ImageDraw.Draw(bokeh_ivory_m)
    bokeh_zones = [
        (sc(50), sc(210), sc(280), sc(560)),          # upper-left sky
        (W - sc(280), sc(210), W - sc(50), sc(560)),  # upper-right sky
        (sc(55), sc(775), W - sc(55), horizon_y + sc(40)),  # sunlit horizon band
        (sc(45), horizon_y + sc(60), sc(210), sc(1420)),     # far-left ocean shimmer
        (W - sc(210), horizon_y + sc(60), W - sc(45), sc(1420)),  # far-right ocean shimmer
    ]
    for z in bokeh_zones:
        count = 10 if (z[2] - z[0]) > sc(400) else 5
        for _ in range(count):
            bx = rng.randint(z[0], z[2])
            by = rng.randint(z[1], z[3])
            br = sc(rng.uniform(5.5, 16.5))
            ba = rng.randint(48, 108)
            if rng.random() < 0.65:
                bgd.ellipse([bx - br, by - br, bx + br, by + br], fill=ba)
            else:
                bid.ellipse([bx - br, by - br, bx + br, by + br], fill=ba)
    bokeh_gold_m = bokeh_gold_m.filter(ImageFilter.GaussianBlur(sc(6.5)))
    bokeh_ivory_m = bokeh_ivory_m.filter(ImageFilter.GaussianBlur(sc(6.5)))
    gl_g = Image.new("RGBA", (W, H), (255, 238, 186, 255))
    gl_g.putalpha(bokeh_gold_m)
    gl_i = Image.new("RGBA", (W, H), (255, 253, 244, 255))
    gl_i.putalpha(bokeh_ivory_m)
    canvas.alpha_composite(gl_g)
    canvas.alpha_composite(gl_i)

    # 2. Delicate Crisp 4-Point Sunlight Sparkles & Micro Gold Motes
    glints = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glints)
    sparkle_zones = [
        (sc(65), sc(230), sc(250), sc(520)),
        (W - sc(250), sc(230), W - sc(65), sc(520)),
        (sc(80), sc(795), W - sc(80), horizon_y - sc(18)),
    ]
    for z in sparkle_zones:
        n_sp = 9 if (z[2] - z[0]) > sc(400) else 4
        for _ in range(n_sp):
            sx = rng.randint(z[0], z[2])
            sy = rng.randint(z[1], z[3])
            sr = sc(rng.uniform(4.0, 9.5))
            sa = rng.randint(120, 210)
            col = (255, 244, 212, sa) if rng.random() < 0.6 else (238, 200, 118, sa)
            rgc.draw_four_point_star(gd, sx, sy, int(sr), fill=col)
            # Soft tiny glow around each glint
            gd.ellipse([sx - sc(2), sy - sc(2), sx + sc(2), sy + sc(2)], fill=(255, 255, 255, min(255, sa + 35)))
    canvas.alpha_composite(glints)


def make_flight_vista_backdrop(W: int, H: int, entry: dict) -> Image.Image:
    """
    Full-bleed 9:16 editorial vista backdrop supporting both:
      - Native vertical 9:16 aerial flight vistas (Draft 1: Indonesia -> Japan)
      - Horizon-extended real panoramic destination photos (Draft 2: Top 10 Indonesian Destinations),
        which place the full landmark cleanly in the lower 63% and dissolve seamlessly upward into
        a luminous sky matching the real photograph's atmosphere.
    """
    vista_path = ROOT / entry["vista"]
    raw = ImageOps.exif_transpose(Image.open(vista_path)).convert("RGB")

    if entry.get("horizon_extend"):
        # Build luminous upper sky canvas harmonized to the real destination photograph
        sky_top = entry.get("sky_top", (204, 222, 238))
        sky_hor = entry.get("sky_horizon", (246, 244, 238))
        strip = Image.new("RGB", (1, H))
        spx = strip.load()
        for y in range(H):
            t = min(1.0, y / float(int(H * 0.48)))
            st = t * t * (3.0 - 2.0 * t)
            spx[0, y] = _lerp_rgb(sky_top, sky_hor, st)
        bg_canvas = strip.resize((W, H), Image.Resampling.NEAREST).convert("RGBA")

        y_start = int(H * entry.get("photo_y_pct", 0.37))
        ph_h = H - y_start
        src_img = raw
        if "crop_box" in entry:
            cx0, cy0, cx1, cy1 = entry["crop_box"]
            rw, rh = src_img.size
            src_img = src_img.crop((int(rw * cx0), int(rh * cy0), int(rw * cx1), int(rh * cy1)))
        photo = ImageOps.fit(
            src_img, (W, ph_h), method=Image.Resampling.LANCZOS, centering=entry.get("photo_centering", (0.5, 0.45))
        )
        photo = photo.filter(ImageFilter.UnsharpMask(radius=1.1, percent=44, threshold=3))
        photo = ImageEnhance.Brightness(photo).enhance(entry.get("bright", 1.06))
        photo = ImageEnhance.Color(photo).enhance(entry.get("sat", 1.08))
        photo = ImageEnhance.Contrast(photo).enhance(1.03)

        # Selective lower bokeh behind the couple's lower torsos
        photo_soft = photo.filter(ImageFilter.GaussianBlur(radius=sc(2.4)))
        dof_s = Image.new("L", (1, ph_h), 0)
        dpx = dof_s.load()
        bs0, bs1 = int(ph_h * 0.48), int(ph_h * 0.80)
        for y in range(ph_h):
            if y > bs0:
                t = min(1.0, (y - bs0) / float(max(1, bs1 - bs0)))
                dpx[0, y] = int(round(155 * (t * t * (3.0 - 2.0 * t))))
        photo = Image.composite(photo_soft, photo, dof_s.resize((W, ph_h), Image.Resampling.NEAREST))

        # Ultra-silky cosine-power top dissolve so the real photo melts seamlessly into the open sky
        fade_h = sc(195)
        am = Image.new("L", (1, ph_h), 255)
        apx = am.load()
        for y in range(min(fade_h, ph_h)):
            t = y / float(max(1, fade_h - 1))
            apx[0, y] = int(round(255 * ((0.5 * (1.0 - math.cos(math.pi * t))) ** 1.15)))
        photo_rgba = photo.convert("RGBA")
        photo_rgba.putalpha(am.resize((W, ph_h), Image.Resampling.NEAREST))
        bg_canvas.alpha_composite(photo_rgba, (0, y_start))
        canvas = bg_canvas
    else:
        bg = ImageOps.fit(raw, (W, H), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        bg = bg.filter(ImageFilter.UnsharpMask(radius=1.2, percent=48, threshold=3))
        bg = ImageEnhance.Color(bg).enhance(1.04)
        bg = ImageEnhance.Contrast(bg).enhance(1.03)

        bg_soft = bg.filter(ImageFilter.GaussianBlur(radius=sc(2.4)))
        dof_strip = Image.new("L", (1, H), 0)
        dpx = dof_strip.load()
        y_top_clear = int(H * 0.36)
        y_bot_soft_start = int(H * 0.67)
        y_bot_soft_full = int(H * 0.86)
        for y in range(H):
            if y < y_top_clear:
                t = 1.0 - (y / float(max(1, y_top_clear)))
                dpx[0, y] = int(round(170 * (t * t * (3.0 - 2.0 * t))))
            elif y > y_bot_soft_start:
                t = min(1.0, (y - y_bot_soft_start) / float(max(1, y_bot_soft_full - y_bot_soft_start)))
                dpx[0, y] = int(round(165 * (t * t * (3.0 - 2.0 * t))))
            else:
                dpx[0, y] = 0
        bg = Image.composite(bg_soft, bg, dof_strip.resize((W, H), Image.Resampling.NEAREST))
        canvas = bg.convert("RGBA")

    cx = W // 2
    horizon_y = sc(870)

    # Luminous Upper-Sky Reading Veil (fades cleanly to 0% right at y = 43% so the aerial horizon shines unobstructed!)
    vr, vg, vb = entry["veil_rgb"]
    max_v = entry["veil_strength"]
    veil_strip = Image.new("L", (1, H), 0)
    vpx = veil_strip.load()
    y_v_fade0 = int(H * 0.24)
    y_v_fade1 = int(H * 0.44)
    for y in range(H):
        if y <= y_v_fade0:
            ratio = max_v * (1.0 - 0.14 * (y / float(max(1, y_v_fade0))))
        elif y < y_v_fade1:
            t = (y - y_v_fade0) / float(max(1, y_v_fade1 - y_v_fade0))
            st = t * t * (3.0 - 2.0 * t)
            ratio = (max_v * 0.86) * (1.0 - st)
        else:
            ratio = 0.0
        vpx[0, y] = int(round(255 * ratio))
    veil_layer = Image.new("RGBA", (W, H), (vr, vg, vb, 255))
    veil_layer.putalpha(veil_strip.resize((W, H), Image.Resampling.NEAREST))
    canvas.alpha_composite(veil_layer)

    # Soft pearl breathing halos tucked strictly behind the top 3 logos & quote band for 100% contrast on any sky
    rgc.clean_soft_halo(canvas, cx, sc(118), sc(430), sc(110), color=(254, 252, 248, 180))
    rgc.clean_soft_halo(canvas, cx, sc(732), sc(470), sc(76), color=(254, 251, 246, 136))

    # Subtle alpha-safe golden sunlight bokeh & glints kissing the upper sky margins
    draw_golden_light_shimmer(canvas, W, H, cx, horizon_y, entry["day"])

    # Refined cinematic outer vignette framing the panoramic aerial vista
    vig = Image.new("RGBA", (W, H), (10, 32, 56, 255))
    vm = Image.new("L", (W, H), 255)
    ImageDraw.Draw(vm).ellipse([sc(55), sc(55), W - sc(55), H - sc(180)], fill=0)
    vm = vm.filter(ImageFilter.GaussianBlur(sc(165)))
    vig.putalpha(vm.point(lambda p: int(p * 0.20)))
    canvas.alpha_composite(vig)

    return canvas


def _draw_fitted_tracked_line(
    d: ImageDraw.ImageDraw,
    cx: int,
    y: int,
    text: str,
    font_name: str,
    base_size: float,
    tracking_logical: float,
    max_w: int,
    fill,
) -> None:
    """Draw tracked telemetry text auto-fitted cleanly inside max_w so no flanking label ever touches border or compass."""
    sz = base_size
    trk = tracking_logical * S
    while sz >= 8.5:
        fnt = rd.font(font_name, sc(sz))
        w = sum(d.textlength(ch, font=fnt) + trk for ch in text) - trk
        if w <= max_w:
            break
        sz -= 0.5
        trk = max(0.6 * S, trk * 0.92)
    rd.draw_tracked_text(d, cx, y, text, fnt, fill, tracking=trk)


def draw_nautical_architecture(canvas: Image.Image, W: int, H: int, cx: int, med_cy: int, entry: dict) -> None:
    """
    Pure luxury maritime architectural linework (NO flora/fauna, NO Kawung, NO wings):
      - Razor-thin editorial inner frame with notched nautical corner brackets
      - Subtle curved latitude/longitude nautical chart meridians & dotted sea-route arc
      - Open-bottom nautical astrolabe compass arch framing the countdown numeral
      - Real Indonesia <-> Japan maritime coordinates flanking the compass
    """
    # Warm champagne museum glow behind the countdown medallion
    rgc.clean_soft_halo(canvas, cx, med_cy, sc(300), sc(250), color=(255, 251, 242, 160))
    rgc.clean_soft_halo(canvas, cx, med_cy, sc(205), sc(195), color=(255, 254, 251, 215))

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # 1. Architectural Editorial Inner Frame with Nautical Corner Notches (fades smoothly before sleek footer wave)
    m = sc(34)
    y_bot_frame = sc(1706)
    notch = sc(18)
    line_col = (217, 164, 65, 72)
    lw = max(1, sc(0.9))
    d.line([(m + notch, m), (W - m - notch, m)], fill=line_col, width=lw)
    # Side vertical rules tapering smoothly to 0 alpha near the lower ocean swell
    y_fade_start = sc(1540)
    d.line([(m, m + notch), (m, y_fade_start)], fill=(18, 59, 93, 42), width=lw)
    d.line([(W - m, m + notch), (W - m, y_fade_start)], fill=(18, 59, 93, 42), width=lw)
    for seg in range(24):
        ya = y_fade_start + int((y_bot_frame - y_fade_start) * (seg / 24.0))
        yb = y_fade_start + int((y_bot_frame - y_fade_start) * ((seg + 1) / 24.0))
        a_seg = int(round(42 * (1.0 - (seg + 0.5) / 24.0)))
        if a_seg > 1:
            d.line([(m, ya), (m, yb)], fill=(18, 59, 93, a_seg), width=lw)
            d.line([(W - m, ya), (W - m, yb)], fill=(18, 59, 93, a_seg), width=lw)
    # Architectural L-brackets at top-left & top-right corners
    for sx, dx_s in [(m, 1), (W - m, -1)]:
        d.line([(sx, m + notch), (sx + dx_s * notch, m)], fill=GOLD, width=max(2, sc(1.2)))
        d.line([(sx, m + sc(4)), (sx, m + notch + sc(20))], fill=GOLD, width=max(2, sc(1.2)))
        d.line([(sx + dx_s * sc(4), m), (sx + dx_s * (notch + sc(20)), m)], fill=GOLD, width=max(2, sc(1.2)))

    # 2. Subtle Nautical Cartography Meridians & Equatorial Hairlines in Upper Sky
    for r_arc, alpha in [(sc(315), 24), (sc(465), 18), (sc(630), 13)]:
        d.ellipse(
            [cx - r_arc, med_cy - r_arc, cx + r_arc, med_cy + r_arc],
            outline=(18, 59, 93, alpha),
            width=max(1, sc(0.85)),
        )

    # Delicate horizontal equatorial hairlines flanking compass
    d.line([(m + sc(22), med_cy), (cx - sc(222), med_cy)], fill=(18, 59, 93, 38), width=max(1, sc(0.8)))
    d.line([(cx + sc(222), med_cy), (W - m - sc(22), med_cy)], fill=(18, 59, 93, 38), width=max(1, sc(0.8)))

    # 3. Nautical Compass Astrolabe Arch (open-bottom for DAYS TO GO on H-10..H-1; full closed royal ring for D-DAY)
    is_dday = (entry["day"] == 0)
    r_tick_in = sc(194)
    r_tick_out = sc(206)
    for deg in range(0, 360, 10):
        if not is_dday and (46 <= deg <= 134):
            continue
        rad = math.radians(deg)
        is_cardinal = (deg % 90 == 0)
        is_major = (deg % 30 == 0)
        r0 = r_tick_in - (sc(6) if is_cardinal else 0)
        r1 = r_tick_out + (sc(7) if is_cardinal else (sc(3) if is_major else 0))
        col = (217, 164, 65, 130) if is_major else (18, 59, 93, 44)
        w_line = max(2, sc(1.4)) if is_cardinal else max(1, sc(0.8))
        d.line(
            [
                (cx + math.cos(rad) * r0, med_cy + math.sin(rad) * r0),
                (cx + math.cos(rad) * r1, med_cy + math.sin(rad) * r1),
            ],
            fill=col,
            width=w_line,
        )

    r_med = sc(176)
    r_out = r_med + sc(15)
    r_in = r_med - sc(12)

    disc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(disc).ellipse([cx - r_med, med_cy - r_med, cx + r_med, med_cy + r_med], fill=(255, 255, 255, 190))
    if not is_dday:
        disc = rgc.apply_bottom_fade(disc, med_cy + sc(82), med_cy + r_med + sc(8))
    canvas.alpha_composite(disc)

    if is_dday:
        d.ellipse([cx - r_out, med_cy - r_out, cx + r_out, med_cy + r_out], outline=(217, 164, 65, 96), width=max(1, sc(1.0)))
        d.ellipse([cx - r_med, med_cy - r_med, cx + r_med, med_cy + r_med], outline=GOLD, width=sc(2.6))
        d.ellipse([cx - r_in, med_cy - r_in, cx + r_in, med_cy + r_in], outline=(18, 59, 93, 56), width=sc(1.5))
        cardinals = (0, 90, 180, 270)
    else:
        arc_start = 136
        arc_end = 44
        d.arc([cx - r_out, med_cy - r_out, cx + r_out, med_cy + r_out], start=arc_start, end=arc_end, fill=(217, 164, 65, 96), width=max(1, sc(1.0)))
        d.arc([cx - r_med, med_cy - r_med, cx + r_med, med_cy + r_med], start=arc_start, end=arc_end, fill=GOLD, width=sc(2.6))
        d.arc([cx - r_in, med_cy - r_in, cx + r_in, med_cy + r_in], start=arc_start, end=arc_end, fill=(18, 59, 93, 56), width=sc(1.5))
        for ang_deg in (arc_start, arc_end):
            rad = math.radians(ang_deg)
            tx = cx + math.cos(rad) * r_med
            ty = med_cy + math.sin(rad) * r_med
            dr = sc(3.5)
            d.ellipse([tx - dr, ty - dr, tx + dr, ty + dr], fill=GOLD)
        cardinals = (0, 180, 270)

    for ang_deg in cardinals:
        rad = math.radians(ang_deg)
        tx = cx + math.cos(rad) * r_med
        ty = med_cy + math.sin(rad) * r_med
        ds = sc(6.5)
        pts = [(tx, ty - ds), (tx + ds, ty), (tx, ty + ds), (tx - ds, ty)]
        d.polygon(pts, fill=GOLD if ang_deg in (90, 270) else RED_DEEP)

    # 4. Live In-Flight Aerial Telemetry Flanking the Compass (mobile-legible crisp navy/crimson contrast)
    #    Left: Current Landmark & Region  |  Right: Exact Real Coordinates & Flight Altitude
    left_geo_cx = sc(180)
    right_geo_cx = W - sc(180)
    max_side_w = sc(256)
    sub_ink = (20, 54, 84, 238)

    # Subtle airy sky cushions directly behind left/right telemetry for effortless smartphone legibility
    rgc.clean_soft_halo(canvas, left_geo_cx, med_cy, sc(136), sc(48), color=(254, 252, 248, 118))
    rgc.clean_soft_halo(canvas, right_geo_cx, med_cy, sc(136), sc(48), color=(254, 252, 248, 118))

    _draw_fitted_tracked_line(
        d, left_geo_cx, med_cy - sc(27), entry["place"],
        "Montserrat-700.ttf", 15.0, 1.9, max_side_w, NAVY,
    )
    _draw_fitted_tracked_line(
        d, left_geo_cx, med_cy + sc(11), entry["region"],
        "Montserrat-600.ttf", 12.2, 1.0, max_side_w, sub_ink,
    )
    _draw_fitted_tracked_line(
        d, right_geo_cx, med_cy - sc(27), entry["coords"],
        "Montserrat-700.ttf", 14.6, 1.4, max_side_w, RED_DEEP,
    )
    _draw_fitted_tracked_line(
        d, right_geo_cx, med_cy + sc(11), entry["altitude"],
        "Montserrat-600.ttf", 12.2, 1.0, max_side_w, sub_ink,
    )

    for gx in (left_geo_cx, right_geo_cx):
        ds2 = sc(3.0)
        d.polygon([(gx, med_cy - ds2), (gx + ds2, med_cy), (gx, med_cy + ds2), (gx - ds2, med_cy)], fill=GOLD)

    canvas.alpha_composite(ov)


def draw_balanced_logo_header(canvas: Image.Image, cx: int, top_y: int, scale: float) -> int:
    """Official 3-logo diplomatic lockup (Kemenpora | SSEAYP Indonesia | Garuda 50) with crisp vertical hairlines."""
    l_kem = rd.resize_h(rd.load_img("shared/layers/logo_kemenpora_horizontal.png"), int(70 * scale))
    l_sse = rd.resize_h(rd.load_img("shared/layers/logo_sseayp_indonesia.png"), int(82 * scale))
    l_g50 = rd.resize_h(rd.load_img("shared/layers/logo_garuda50_vertical.png"), int(86 * scale))

    gap = int(38 * scale)
    total_w = l_kem.width + l_sse.width + l_g50.width + gap * 2
    max_h = max(l_kem.height, l_sse.height, l_g50.height)

    x = cx - total_w // 2
    canvas.alpha_composite(l_kem, (x, top_y + (max_h - l_kem.height) // 2))
    div1_x = x + l_kem.width + gap // 2 - int(2 * scale)
    x += l_kem.width + gap
    canvas.alpha_composite(l_sse, (x, top_y + (max_h - l_sse.height) // 2))
    div2_x = x + l_sse.width + gap // 2
    x += l_sse.width + gap
    canvas.alpha_composite(l_g50, (x, top_y + (max_h - l_g50.height) // 2))

    div_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(div_layer)
    dy1 = top_y + int(max_h * 0.20)
    dy2 = top_y + int(max_h * 0.80)
    line_w = max(2, int(round(1.2 * S)))
    for dx in (div1_x, div2_x):
        dd.line([(dx, dy1), (dx, dy2)], fill=(18, 59, 93, 66), width=line_w)
    canvas.alpha_composite(div_layer)
    return top_y + max_h


def render_gradient_numeral(
    text: str,
    font_size: int,
    top_rgb=(215, 25, 32),
    bot_rgb=(142, 16, 24),
) -> Image.Image:
    """Render an ultra-crisp vertical crimson-garnet display numeral."""
    fnt = rd.font("Cinzel-700.ttf", font_size)
    tmp = ImageDraw.Draw(Image.new("L", (10, 10)))
    bb = tmp.textbbox((0, 0), text, font=fnt)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = sc(14)

    mask = Image.new("L", (tw + pad * 2, th + pad * 2), 0)
    ImageDraw.Draw(mask).text((pad - bb[0], pad - bb[1]), text, font=fnt, fill=255)

    grad = Image.new("RGBA", (1, mask.height), (0, 0, 0, 255))
    gpx = grad.load()
    for y in range(mask.height):
        t = max(0.0, min(1.0, (y - pad) / max(1, th)))
        r, g, b = _lerp_rgb(top_rgb, bot_rgb, t)
        gpx[0, y] = (r, g, b, 255)

    out = grad.resize(mask.size, Image.Resampling.NEAREST)
    out.putalpha(mask)
    return out


def draw_voyage_progress_bar(canvas: Image.Image, cx: int, y_mid: int, day_num: int, bar_w: int) -> None:
    """
    Progressive Mid-Flight Route Arc: INDONESIA ● ━━━ ✈ ┄┄┄ ● JAPAN
    - Airplane flies directly ON the arched trajectory, advancing day-by-day from near Indonesia (H-10, t=0.11)
      to final approach very near Japan (H-1, t=0.89), gently pitched along the flight curve tangent.
    """
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    f_lbl = rd.font("Montserrat-700.ttf", sc(14.0))
    lbl_l, lbl_r = "INDONESIA", "JAPAN"
    bb_l = d.textbbox((0, 0), lbl_l, font=f_lbl)
    bb_r = d.textbbox((0, 0), lbl_r, font=f_lbl)
    wl, hl = bb_l[2] - bb_l[0], bb_l[3] - bb_l[1]
    wr, hr = bb_r[2] - bb_r[0], bb_r[3] - bb_r[1]

    x_left_edge = cx - bar_w // 2
    x_right_edge = cx + bar_w // 2
    d.text((x_left_edge - bb_l[0], y_mid - hl // 2 - bb_l[1]), lbl_l, font=f_lbl, fill=NAVY)
    d.text((x_right_edge - wr - bb_r[0], y_mid - hr // 2 - bb_r[1]), lbl_r, font=f_lbl, fill=RED_DEEP)

    track_x0 = x_left_edge + wl + sc(24)
    track_x1 = x_right_edge - wr - sc(24)
    span = track_x1 - track_x0
    arc_lift = sc(18)

    def arc_pt(t: float) -> tuple[float, float]:
        return (track_x0 + span * t, y_mid - arc_lift * math.sin(t * math.pi))

    # Map H-10 (step=0) -> t=0.11 ... H-1 (step=9) -> t=0.89 ... D-Day (day=0) -> t=0.95 (arriving right at Japan!)
    if day_num == 0:
        step_idx = 10
        t_plane = 0.945
    else:
        step_idx = 10 - day_num
        t_plane = 0.11 + (0.89 - 0.11) * (step_idx / 9.0)
    gap_t = sc(24) / float(span)  # clean breathing gap around airplane nose & tail

    # Completed solid crimson-gold flight trail behind the airplane (t = 0.0 -> t_plane - gap_t)
    t_left_end = max(0.015, t_plane - gap_t)
    n_left = max(12, int(round(60 * t_left_end)))
    left_pts = [arc_pt(i / float(n_left) * t_left_end) for i in range(n_left + 1)]
    if len(left_pts) >= 2:
        d.line(left_pts, fill=GOLD, width=sc(3.0))
        d.line(left_pts, fill=RED_DEEP, width=max(2, sc(1.4)))

    # Remaining dashed flight trajectory ahead of the airplane (t_plane + gap_t -> 0.99)
    t_right_start = min(0.985, t_plane + gap_t)
    rem_span = 0.99 - t_right_start
    if rem_span > 0.015:
        n_dashes = max(1, int(round(rem_span * 24)))
        step_t = rem_span / float(n_dashes)
        for i in range(n_dashes):
            ta = t_right_start + i * step_t
            tb = min(0.99, ta + step_t * 0.56)
            d.line([arc_pt(ta), arc_pt(tb)], fill=(18, 59, 93, 128), width=max(2, sc(1.6)))

    # Subtle tiny intermediate day markers along the completed trail for visual voyage rhythm
    for i in range(step_idx):
        tm = 0.11 + (0.89 - 0.11) * (i / 9.0)
        if tm < t_left_end - 0.015:
            mx, my = arc_pt(tm)
            rm = sc(2.6)
            d.ellipse([mx - rm, my - rm, mx + rm, my + rm], fill=WHITE, outline=GOLD, width=max(1, sc(1.0)))

    # Origin dot (INDONESIA — Deep Navy + Gold) & Destination dot (JAPAN — Indonesia Red + Gold)
    r_end = sc(5.2)
    r_in = sc(2.6)
    p_orig = arc_pt(0.0)
    p_dest = arc_pt(1.0)
    d.ellipse([p_orig[0] - r_end, p_orig[1] - r_end, p_orig[0] + r_end, p_orig[1] + r_end], fill=WHITE, outline=NAVY, width=sc(2.0))
    d.ellipse([p_orig[0] - r_in, p_orig[1] - r_in, p_orig[0] + r_in, p_orig[1] + r_in], fill=NAVY)
    d.ellipse([p_dest[0] - r_end, p_dest[1] - r_end, p_dest[0] + r_end, p_dest[1] + r_end], fill=WHITE, outline=GOLD, width=sc(2.0))
    d.ellipse([p_dest[0] - r_in, p_dest[1] - r_in, p_dest[0] + r_in, p_dest[1] + r_in], fill=RED)

    # Sleek Vector Airplane pitched naturally along the arc tangent at t_plane
    nx, sy = arc_pt(t_plane)
    dx_dt = float(span)
    dy_dt = -arc_lift * math.pi * math.cos(t_plane * math.pi)
    ang = math.atan2(dy_dt, dx_dt)
    cos_a, sin_a = math.cos(ang), math.sin(ang)

    def rot(lx: float, ly: float) -> tuple[float, float]:
        return (nx + lx * cos_a - ly * sin_a, sy + lx * sin_a + ly * cos_a)

    rgc.clean_soft_halo(canvas, int(nx), int(sy), sc(26), sc(20), color=(255, 253, 248, 175))

    wing_top = [rot(sc(4.0), sc(-1.6)), rot(sc(-5.8), sc(-14.5)), rot(sc(-10.0), sc(-14.5)), rot(sc(-3.8), sc(-1.6))]
    wing_bot = [rot(sc(4.0), sc(1.6)), rot(sc(-5.8), sc(14.5)), rot(sc(-10.0), sc(14.5)), rot(sc(-3.8), sc(1.6))]
    tail_top = [rot(sc(-11.0), sc(-1.3)), rot(sc(-15.6), sc(-6.8)), rot(sc(-18.0), sc(-6.8)), rot(sc(-14.8), sc(-1.3))]
    tail_bot = [rot(sc(-11.0), sc(1.3)), rot(sc(-15.6), sc(6.8)), rot(sc(-18.0), sc(6.8)), rot(sc(-14.8), sc(1.3))]
    fuselage = [
        rot(sc(-17.0), sc(-1.8)),
        rot(sc(11.8), sc(-2.2)),
        rot(sc(18.2), 0.0),
        rot(sc(11.8), sc(2.2)),
        rot(sc(-17.0), sc(1.8)),
    ]
    for poly in (wing_top, wing_bot, tail_top, tail_bot, fuselage):
        d.polygon(poly, fill=NAVY)
    d.line([rot(sc(-11.0), 0.0), rot(sc(13.2), 0.0)], fill=RED, width=max(2, sc(1.4)))

    canvas.alpha_composite(ov)


def composite_hero_nippon_maru(canvas: Image.Image, cx: int, horizon_y: int) -> None:
    """
    Prominent, atmospherically integrated Nippon Maru sailing across the sunlit ocean horizon
    with subtle golden-hour rim harmony and soft glistening sea-wake reflection.
    """
    ship_raw = rd.resize_w(rd.load_img("shared/layers/nippon_maru_hero.png"), sc(770))

    # Keep authentic navy/red/gold ship presence with gentle aerial horizon perspective
    rgb = ImageEnhance.Color(ship_raw.convert("RGB")).enhance(0.88)
    rgb = ImageEnhance.Brightness(rgb).enhance(1.06)
    rgb = ImageEnhance.Contrast(rgb).enhance(0.96)
    veil = Image.new("RGB", rgb.size, (242, 240, 234))
    rgb = Image.blend(rgb, veil, 0.22)
    ship = rgb.convert("RGBA")
    ship.putalpha(ship_raw.split()[3].point(lambda p: int(p * 0.72)))
    # Soft atmospheric feather along the bottom wake so Nippon Maru sits seamlessly ON the Pacific sea
    ship = rgc.apply_bottom_fade(ship, int(ship.height * 0.74), ship.height)

    # Soft sea-foam wake & inverted water reflection right beneath the ship's waterline
    refl = ImageOps.flip(ship)
    refl = refl.resize((refl.width, max(1, int(refl.height * 0.34))), Image.Resampling.BILINEAR)
    refl = refl.filter(ImageFilter.GaussianBlur(sc(6)))
    refl.putalpha(refl.split()[3].point(lambda p: int(p * 0.24)))
    refl = rgc.apply_bottom_fade(refl, int(refl.height * 0.15), refl.height)

    # Seat the ship's waterline genuinely below the distant horizon so the sea stretches behind its hull
    waterline_y = horizon_y + sc(42)
    ship_y = waterline_y - int(ship.height * 0.80)
    ship_x = cx - ship.width // 2 + sc(8)

    # Luminous sunlit mist halo directly behind the ship's superstructure
    rgc.clean_soft_halo(canvas, cx, horizon_y - sc(38), sc(420), sc(145), color=(255, 250, 238, 125))
    canvas.alpha_composite(refl, (ship_x, waterline_y - sc(16)))
    canvas.alpha_composite(ship, (ship_x, ship_y))

    # Crisp glistening white sea-foam wake streaking right along the ship's waterline
    wake = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(wake)
    wd.ellipse([cx - sc(320), waterline_y - sc(8), cx + sc(345), waterline_y + sc(8)], fill=(250, 252, 255, 138))
    wake = wake.filter(ImageFilter.GaussianBlur(sc(5)))
    canvas.alpha_composite(wake)


def build_sculpted_maritime_footer(W: int, H: int) -> tuple[Image.Image, list[int]]:
    """
    Sleek, Low-Profile 4x-Supersampled Luxury Maritime Footer (~195 logical px tall):
      - Compact refined ocean swell profile (y ≈ 1712..1920) giving +120px more room to portraits & vistas
      - Rendered at 2x extra supersampling (4x physical) and downsampled with LANCZOS for razor-smooth curves
      - Delicate gleaming Anniversary Gold specular rim + sleek tapered crimson-garnet micro-ribbon
      - Rich radial-lit Midnight Navy base (subtle warm-navy center sheen, never a flat dark slab)
    """
    band_top = sc(1660)
    band_h = H - band_top
    SS = 2  # Extra 2x supersampling on top of native 2x -> silky 4x anti-aliased vector curves
    SW, SH = W * SS, band_h * SS

    def y_back_swell(xn: float) -> float:
        return sc(1716 + 18 * math.sin(xn * math.pi * 1.40 - 0.50) + 6 * math.cos(xn * math.pi * 2.3))

    def y_mid_navy(xn: float) -> float:
        return sc(1730 + 20 * math.sin(xn * math.pi * 1.32 - 0.28) - 5 * math.sin(xn * math.pi * 2.4 + 0.35))

    def y_deep_base(xn: float) -> float:
        return sc(1752 + 14 * math.sin(xn * math.pi * 1.25 + 0.15) - 4 * math.cos(xn * math.pi * 2.1))

    hi = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(hi)

    step = 4
    xs = list(range(0, W + step, step))
    if xs[-1] != W - 1:
        xs.append(W - 1)

    def to_hi(x: float, y_canvas: float) -> tuple[float, float]:
        return (x * SS, (y_canvas - band_top) * SS)

    pts_back = [to_hi(x, y_back_swell(x / float(W - 1))) for x in xs]
    pts_mid = [to_hi(x, y_mid_navy(x / float(W - 1))) for x in xs]
    pts_deep = [to_hi(x, y_deep_base(x / float(W - 1))) for x in xs]

    # 1. Back Translucent Maritime Blue Swell + delicate luminous mist edge
    d.polygon(pts_back + [(SW - 1, SH), (0, SH)], fill=(24, 68, 108, 205))
    d.line(pts_back, fill=(224, 238, 250, 125), width=int(sc(1.6) * SS))

    # 2. Mid Official Deep Navy (#123B5D) Wave
    d.polygon(pts_mid + [(SW - 1, SH), (0, SH)], fill=NAVY)

    # 3. Razor-Sleek Tapered Anniversary Gold Rim riding the mid-wave crest
    gold_u, gold_l = [], []
    for x in xs:
        xn = x / float(W - 1)
        yc = y_mid_navy(xn) - sc(1.2)
        thick = sc(2.8) * (0.28 + 0.72 * max(0.0, math.sin(xn * math.pi)))
        gold_u.append(to_hi(x, yc - thick * 0.5))
        gold_l.append(to_hi(x, yc + thick * 0.5))
    d.polygon(gold_u + list(reversed(gold_l)), fill=GOLD)

    # 4. Refined Tapered Indonesia Red Micro-Ribbon nestled cleanly between mid & deep swells
    red_u, red_l = [], []
    for x in xs:
        xn = x / float(W - 1)
        ym = y_mid_navy(xn)
        yd = y_deep_base(xn)
        yr = ym + (yd - ym) * (0.50 + 0.12 * math.sin(xn * math.pi * 2.0))
        taper = max(0.0, math.sin(xn * math.pi)) ** 0.85
        thick = sc(5.8) * taper
        red_u.append(to_hi(x, yr - thick * 0.5))
        red_l.append(to_hi(x, yr + thick * 0.5))
    d.polygon(red_u + list(reversed(red_l)), fill=RED)

    # 5. Foreground Midnight Maritime Navy Base with Subtle Radial Center Depth Sheen
    deep_mask = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(deep_mask).polygon(pts_deep + [(SW - 1, SH), (0, SH)], fill=255)
    base_grad = Image.new("RGBA", (1, SH), (0, 0, 0, 255))
    bgpx = base_grad.load()
    for y in range(SH):
        t = max(0.0, min(1.0, y / float(max(1, SH - 1))))
        r, g, b = _lerp_rgb((15, 48, 78), (7, 23, 40), t)
        bgpx[0, y] = (r, g, b, 255)
    base_grad = base_grad.resize((SW, SH), Image.Resampling.NEAREST)
    base_grad.putalpha(deep_mask)
    hi.alpha_composite(base_grad)

    # Delicate gold-navy crest shimmer along the foreground deep wave
    crest_ov = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ImageDraw.Draw(crest_ov).line(pts_deep, fill=(217, 164, 65, 92), width=int(sc(1.1) * SS))
    hi.alpha_composite(crest_ov)

    # Downsample 2x with LANCZOS -> buttery-smooth 4x anti-aliased footer!
    band_smooth = hi.resize((W, band_h), Image.Resampling.LANCZOS)

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(band_smooth, (0, band_top))

    # Subtle radial oceanic sheen centered cleanly behind the social handles (adds depth without flatness)
    rgc.clean_soft_halo(layer, W // 2, sc(1838), sc(420), sc(76), color=(28, 78, 120, 44))

    top_curve_y = [int(round(y_back_swell(x / float(W - 1)))) for x in range(W)]
    return layer, top_curve_y


def draw_maritime_editorial_footer_text(canvas: Image.Image, W: int, H: int, cx: int) -> None:
    """
    Compact, Balanced Direct-on-Navy Luxury Editorial Footer:
      - Fading Anniversary Gold hairline rule with centered 4-point nautical star (y = 1796)
      - Crisp minimalist white vector icons + social handles separated by fine gold hairlines (y = 1840)
    """
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # 1. Architectural Gold Rule with Centered 4-Point Nautical Star
    rule_y = sc(1796)
    rule_half = sc(440)
    segs = 48
    for i in range(segs):
        t0 = i / float(segs)
        t1 = (i + 1) / float(segs)
        tm = 0.5 * (t0 + t1)
        x0 = cx - rule_half + int(t0 * rule_half * 2)
        x1 = cx - rule_half + int(t1 * rule_half * 2)
        if abs((x0 + x1) * 0.5 - cx) < sc(15):
            continue
        fade = math.sin(tm * math.pi) ** 0.85
        a = int(round(165 * fade))
        d.line([(x0, rule_y), (x1, rule_y)], fill=(217, 164, 65, a), width=max(2, sc(1.0)))

    rgc.draw_four_point_star(d, cx, rule_y, sc(7.5), fill=GOLD)

    # 2. Minimalist White Social Row Directly on Midnight Maritime Navy
    row_cy = sc(1840)
    ic = sc(21)
    f_soc = rd.font("Montserrat-600.ttf", sc(14.5))
    f_in = rd.font("Montserrat-800.ttf", int(ic * 0.60))
    f_fb = rd.font("Montserrat-800.ttf", int(ic * 0.76))

    items = [
        ("in", "SSEAYP International Indonesia"),
        ("ig", "@sseaypindonesia"),
        ("fb", "SSEAYP International Indonesia"),
    ]
    icon_gap = sc(9)
    item_gap = sc(34)

    widths = [
        ic + icon_gap + (d.textbbox((0, 0), txt, font=f_soc)[2] - d.textbbox((0, 0), txt, font=f_soc)[0])
        for _, txt in items
    ]
    total_w = sum(widths) + item_gap * (len(items) - 1)
    x = cx - total_w // 2

    for idx, ((kind, txt), iw) in enumerate(zip(items, widths)):
        iy1 = row_cy - ic // 2
        iy2 = iy1 + ic
        ix2 = x + ic
        r_ic = max(4, ic // 5)
        if kind == "in":
            d.rounded_rectangle([x, iy1, ix2, iy2], radius=r_ic, fill=(255, 255, 255, 238))
            bb_in = d.textbbox((0, 0), "in", font=f_in)
            tw_i, th_i = bb_in[2] - bb_in[0], bb_in[3] - bb_in[1]
            d.text((x + (ic - tw_i) // 2 - bb_in[0], iy1 + (ic - th_i) // 2 - bb_in[1] - 1), "in", font=f_in, fill=NAVY_DARK)
        elif kind == "ig":
            st = max(2, ic // 9)
            d.rounded_rectangle([x, iy1, ix2, iy2], radius=int(ic * 0.28), outline=(255, 255, 255, 238), width=st)
            lcx, lcy = x + ic // 2, row_cy
            lr = int(ic * 0.23)
            d.ellipse([lcx - lr, lcy - lr, lcx + lr, lcy + lr], outline=(255, 255, 255, 238), width=st)
            dr = max(2, ic // 12)
            d.ellipse([x + int(ic * 0.74) - dr, iy1 + int(ic * 0.26) - dr, x + int(ic * 0.74) + dr, iy1 + int(ic * 0.26) + dr], fill=(255, 255, 255, 238))
        else:
            d.rounded_rectangle([x, iy1, ix2, iy2], radius=r_ic, fill=(255, 255, 255, 238))
            bb_f = d.textbbox((0, 0), "f", font=f_fb)
            tw_f, th_f = bb_f[2] - bb_f[0], bb_f[3] - bb_f[1]
            d.text((x + (ic - tw_f) // 2 - bb_f[0] + max(1, ic // 12), iy2 - th_f - bb_f[1] - max(1, ic // 14)), "f", font=f_fb, fill=NAVY_DARK)

        tbb = d.textbbox((0, 0), txt, font=f_soc)
        tth = tbb[3] - tbb[1]
        d.text((x + ic + icon_gap - tbb[0], row_cy - tth // 2 - tbb[1]), txt, font=f_soc, fill=(250, 251, 253, 242))

        if idx < len(items) - 1:
            sep_x = x + iw + item_gap // 2
            d.line([(sep_x, row_cy - sc(8)), (sep_x, row_cy + sc(8))], fill=(217, 164, 65, 130), width=max(1, S // 2))
        x += iw + item_gap

    canvas.alpha_composite(ov)


def draw_navy_glass_nameplate(
    canvas: Image.Image,
    cx: int,
    top_y: int,
    name: str,
    province: str,
    card_max_w: int,
) -> None:
    """
    Sleek Frosted Deep-Navy & Anniversary-Gold Diplomatic Nameplate:
      - Translucent midnight-navy frosted card (#0B253E, 92% alpha) with crisp Gold border & subtle top glass sheen
      - Crisp luminous white Cinzel-700 name
      - Embossed crimson-gold province pill bridging naturally into the ocean wave below
    """
    name_txt = name.upper()
    prov_txt = province.upper()
    tmp = ImageDraw.Draw(canvas)

    base_sz = 33
    trk = 2.6 * S
    sz = base_sz
    while sz >= 16:
        f_name = rd.font("Cinzel-700.ttf", sc(sz))
        advs = [tmp.textlength(ch, font=f_name) + trk for ch in name_txt]
        ntw = sum(advs) - trk
        if ntw <= card_max_w - sc(48):
            break
        sz -= 1

    nw = min(card_max_w, max(sc(370), int(ntw) + sc(54)))
    nh = sc(58)

    plaque = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    # Subtle vertical navy depth gradient inside frosted glass card
    grad = Image.new("RGBA", (1, nh), (0, 0, 0, 0))
    gpx = grad.load()
    for y in range(nh):
        t = y / max(1, nh - 1)
        r, g, b = _lerp_rgb((18, 56, 90), (9, 29, 49), t)
        gpx[0, y] = (r, g, b, 238)
    grad = grad.resize((nw, nh), Image.Resampling.NEAREST)
    pmask = Image.new("L", (nw, nh), 0)
    r_card = sc(10)
    ImageDraw.Draw(pmask).rounded_rectangle([0, 0, nw - 1, nh - 1], radius=r_card, fill=255)
    grad.putalpha(ImageChops.multiply(grad.split()[3], pmask))
    plaque.alpha_composite(grad)

    pd = ImageDraw.Draw(plaque)
    pd.rounded_rectangle([0, 0, nw - 1, nh - 1], radius=r_card, outline=GOLD, width=sc(2.2))
    ins = sc(4)
    pd.rounded_rectangle([ins, ins, nw - 1 - ins, nh - 1 - ins], radius=max(3, r_card - ins), outline=(255, 255, 255, 42), width=max(1, S // 2))

    _, nth = rd._cap_bbox_metrics(pd, name_txt, f_name)
    rd.draw_tracked_text(pd, nw // 2, round((nh - nth) / 2.0), name_txt, f_name, WHITE, tracking=trk)
    rd.paste_soft_shadow(canvas, plaque, (cx - nw // 2, top_y), alpha_scale=0.34, blur=sc(14), offset=(0, sc(6)))

    # Embossed Crimson-Gold Province Ribbon
    p_sz = 16.5
    p_trk = 4.0 * S
    while p_sz >= 10:
        f_prov = rd.font("Montserrat-700.ttf", sc(p_sz))
        advs_p = [tmp.textlength(ch, font=f_prov) + p_trk for ch in prov_txt]
        ptw = sum(advs_p) - p_trk
        if ptw <= nw - sc(32):
            break
        p_sz -= 0.8

    pw = max(sc(236), int(ptw) + sc(48))
    ph = sc(35)
    rib = rd.make_enamel_crimson_ribbon(pw, ph, radius=sc(7), border_w=sc(1.8))
    rd_d = ImageDraw.Draw(rib)
    _, pth = rd._cap_bbox_metrics(rd_d, prov_txt, f_prov)
    rd.draw_tracked_text(rd_d, pw // 2, round((ph - pth) / 2.0), prov_txt, f_prov, WHITE, tracking=p_trk)
    rd.paste_soft_shadow(canvas, rib, (cx - pw // 2, top_y + nh - sc(5)), alpha_scale=0.30, blur=sc(10), offset=(0, sc(4)))


def mask_layer_to_wave_curve(fg_layer: Image.Image, wave_top_y: list[int], pad_below: int = 12) -> Image.Image:
    """Clip foreground portraits smoothly behind the upper maritime wave crest."""
    W, H = fg_layer.size
    clip_mask = Image.new("L", (W, H), 255)
    mpx = clip_mask.load()
    fade_h = sc(10)
    for x_i in range(W):
        wy = wave_top_y[x_i] + sc(pad_below)
        y0 = max(0, wy - fade_h)
        for y_i in range(y0, H):
            if y_i >= wy:
                mpx[x_i, y_i] = 0
            else:
                t = (wy - y_i) / float(fade_h)
                mpx[x_i, y_i] = int(round(255 * t))
    out = fg_layer.copy()
    out.putalpha(ImageChops.multiply(out.split()[3], clip_mask))
    return out


def render_countdown_day(cfg_all: dict, entry: dict, out_dir: Path = OUT_DIR) -> Path:
    day = entry["day"]
    keys = entry["delegates"]

    W = sc(1080)
    H = sc(1920)
    cx = W // 2
    med_cy = sc(420)
    horizon_y = sc(1068)

    # 1. Bespoke Aerial Flight Vista (Indonesia -> Japan) + Subtle Archival Grain
    canvas = make_flight_vista_backdrop(W, H, entry)
    apply_tactile_cotton_paper(canvas, strength=0.016, seed=202700 + day)

    # 2. Pure Editorial Architecture (Inner Gold Frame + Chart Arcs + Open-Bottom Compass + Live Location Telemetry)
    draw_nautical_architecture(canvas, W, H, cx, med_cy, entry)

    # 3. Top Official 3-Logo Diplomatic Lockup (optically centered between top gold frame & compass)
    draw_balanced_logo_header(canvas, cx=cx, top_y=sc(76), scale=0.88 * S)

    # 5. Monumental Countdown Centerpiece (10..1 + DAYS TO GO, or clean closed-ring D-DAY without subtitle)
    if day == 0:
        d_sz = 94
        while d_sz > 54:
            num_img = render_gradient_numeral("D-DAY", sc(d_sz), top_rgb=(215, 25, 32), bot_rgb=(140, 15, 23))
            if num_img.width <= sc(292):
                break
            d_sz -= 2
        num_xy = (cx - num_img.width // 2, med_cy - num_img.height // 2 - sc(2))
        rd.paste_soft_shadow(canvas, num_img, num_xy, alpha_scale=0.18, blur=sc(12), offset=(0, sc(6)))
        d = ImageDraw.Draw(canvas)
        rib_y = med_cy + sc(220)
    else:
        num_str = str(day)
        num_font_sz = sc(218 if day >= 10 else 242)
        num_img = render_gradient_numeral(num_str, num_font_sz, top_rgb=(215, 25, 32), bot_rgb=(140, 15, 23))
        num_xy = (cx - num_img.width // 2, med_cy - num_img.height // 2 - sc(24))
        rd.paste_soft_shadow(canvas, num_img, num_xy, alpha_scale=0.18, blur=sc(12), offset=(0, sc(6)))

        rgc.clean_soft_halo(canvas, cx, sc(552), sc(260), sc(48), color=(255, 254, 251, 210))
        d = ImageDraw.Draw(canvas)
        unit_txt = "DAY TO GO" if day == 1 else "DAYS TO GO"
        f_unit = rd.font("BebasNeue-Regular.ttf", sc(78))
        u_y = sc(518)
        u_w = rd.draw_tracked_text(d, cx, u_y, unit_txt, f_unit, NAVY, tracking=4.8 * S)
        ubb = d.textbbox((0, 0), unit_txt, font=f_unit)
        uh = ubb[3] - ubb[1]
        ux0 = cx - int(u_w / 2)
        ux1 = cx + int(u_w / 2)
        d.line([(ux0 + int(u_w * 0.58), u_y - sc(9)), (ux1, u_y - sc(9))], fill=GOLD, width=sc(3.0))
        d.line([(ux0, u_y + uh + sc(9)), (ux0 + int(u_w * 0.42), u_y + uh + sc(9))], fill=GOLD, width=sc(3.0))
        rib_y = u_y + uh + sc(20)

    # Enamel Crimson-Gold Program Banner (crisp single-line: ROAD TO 50TH SSEAYP 2027)
    f_rib = rd.font("Cinzel-700.ttf", sc(23.5))
    rib_txt = "ROAD TO 50TH SSEAYP 2027"
    r_trk = 3.2 * S
    r_adv = sum(d.textlength(ch, font=f_rib) + r_trk for ch in rib_txt) - r_trk
    rpw = int(r_adv) + sc(76)
    rph = sc(48)
    t_rib = rd.make_enamel_crimson_ribbon(rpw, rph, radius=sc(6), border_w=sc(2.2))
    td = ImageDraw.Draw(t_rib)
    _, rth = rd._cap_bbox_metrics(td, rib_txt, f_rib)
    rd.draw_tracked_text(td, rpw // 2, round((rph - rth) / 2.0), rib_txt, f_rib, WHITE, tracking=r_trk)
    rd.paste_soft_shadow(canvas, t_rib, (cx - rpw // 2, rib_y), alpha_scale=0.22, blur=sc(10), offset=(0, sc(4)))

    d = ImageDraw.Draw(canvas)
    rib_mid_y = rib_y + rph // 2
    for side in (-1, 1):
        x_f0 = cx + side * (rpw // 2 + sc(12))
        x_f1 = cx + side * (rpw // 2 + sc(56))
        d.line([(x_f0, rib_mid_y), (x_f1, rib_mid_y)], fill=GOLD, width=max(2, sc(1.3)))
        dd = sc(3.2)
        d.polygon([(x_f0, rib_mid_y - dd), (x_f0 + dd, rib_mid_y), (x_f0, rib_mid_y + dd), (x_f0 - dd, rib_mid_y)], fill=GOLD)

    # Progressive Arched Flight Route (INDONESIA ● ━━━ ✈ ┄┄┄ ● JAPAN)
    prog_y = rib_y + rph + (sc(38) if day == 0 else sc(44))
    draw_voyage_progress_bar(canvas, cx=cx, y_mid=prog_y, day_num=day, bar_w=sc(760))

    # Daily Editorial Poetic Theme Line
    d = ImageDraw.Draw(canvas)
    quote_y = prog_y + (sc(26) if day == 0 else sc(28))
    f_q = rd.font("PlayfairDisplay-Italic-700.ttf", sc(26.0))
    q_txt = f"“{entry['quote']}”"
    qbb = d.textbbox((0, 0), q_txt, font=f_q)
    qw = qbb[2] - qbb[0]
    q_sz = 26.0
    while qw > sc(920) and q_sz > 18:
        q_sz -= 0.8
        f_q = rd.font("PlayfairDisplay-Italic-700.ttf", sc(q_sz))
        qbb = d.textbbox((0, 0), q_txt, font=f_q)
        qw = qbb[2] - qbb[0]
    d.text((cx - qw // 2 - qbb[0], quote_y - qbb[1]), q_txt, font=f_q, fill=NAVY_DARK)

    # 6. Build Bespoke Sculpted Multi-Layer Maritime Footer FIRST so portraits clip seamlessly behind swell
    footer_waves, wave_top_y = build_sculpted_maritime_footer(W, H)

    # 7. Composite Featured Delegate(s) — Solo National Leader Hero (D-Day) or Official Couple (H-10..H-1)
    fg_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    is_solo = (len(keys) == 1)
    if is_solo:
        k0 = keys[0]
        placements = [
            (
                k0,
                cx + sc(POSE_X_TWEAK.get(k0, 0)),
                sc(entry["eye_y"] + POSE_EYE_Y_TWEAK.get(k0, 0)),
                sc(entry["face_h"] * POSE_FACE_SCALE.get(k0, 1.0)),
                True,
            ),
        ]
    else:
        dx = sc(entry["pair_dx"])
        k0, k1 = keys[0], keys[1]
        placements = [
            (
                k0,
                cx - dx + sc(POSE_X_TWEAK.get(k0, 0)),
                sc(entry["eye_y"] + POSE_EYE_Y_TWEAK.get(k0, 0)),
                sc(entry["face_h"] * POSE_FACE_SCALE.get(k0, 1.0)),
                False,
            ),
            (
                k1,
                cx + dx + sc(POSE_X_TWEAK.get(k1, 0)),
                sc(entry["eye_y"] + POSE_EYE_Y_TWEAK.get(k1, 0)),
                sc(entry["face_h"] * POSE_FACE_SCALE.get(k1, 1.0)),
                False,
            ),
        ]

    for key, t_cx, t_ey, t_fh, is_hero in placements:
        im, xy = rgc.prepare_cutout(
            cfg_all,
            key=key,
            target_face_h=t_fh,
            target_cx=t_cx,
            target_eye_y=t_ey,
            fade_below_y_canvas=None,
            aerial_lift=0.0,
            mirror=False,
        )
        if key == "papua":
            im = rgc.smooth_papua_hair_notch(im)
        rgc.composite_member(
            fg_layer,
            canvas,
            im,
            xy,
            shadow_alpha=0.26,
            shadow_blur=sc(20),
            shadow_offset=(0, sc(10)),
            lightwrap=0.17,
            is_hero=is_hero,
        )

    fg_clipped = mask_layer_to_wave_curve(fg_layer, wave_top_y, pad_below=16)
    canvas.alpha_composite(fg_clipped)

    # 8. Composite Bespoke Sculpted Ocean Waves Footer
    canvas.alpha_composite(footer_waves)

    # 9. Sleek Frosted Deep-Navy & Gold Diplomatic Nameplate(s) (aligned cleanly above compact wave)
    plate_y = sc(1608)
    if is_solo:
        key = keys[0]
        cfg = cfg_all[key]
        prov_label = PROVINCE_DISPLAY_OVERRIDE.get(key, cfg["province"])
        draw_navy_glass_nameplate(
            canvas,
            cx=cx,
            top_y=plate_y,
            name=cfg["name"],
            province=prov_label,
            card_max_w=sc(520),
        )
    else:
        for idx, key in enumerate(keys):
            cfg = cfg_all[key]
            pcx = cx - sc(252) if idx == 0 else cx + sc(252)
            prov_label = PROVINCE_DISPLAY_OVERRIDE.get(key, cfg["province"])
            draw_navy_glass_nameplate(
                canvas,
                cx=pcx,
                top_y=plate_y,
                name=cfg["name"],
                province=prov_label,
                card_max_w=sc(452),
            )

    # 10. Integrated Direct-on-Navy Luxury Editorial Footer Typography
    draw_maritime_editorial_footer_text(canvas, W, H, cx)

    out_dir.mkdir(parents=True, exist_ok=True)
    if day == 0:
        out_path = out_dir / f"Countdown_D00_D_Day_Story_{W}x{H}.png"
    else:
        unit_slug = "Day" if day == 1 else "Days"
        out_path = out_dir / f"Countdown_D{day:02d}_{day:02d}_{unit_slug}_To_Go_Story_{W}x{H}.png"
    canvas.convert("RGB").save(out_path, "PNG")
    print(f"Saved D-{day:02d} ({', '.join(keys)}): {out_path.name}")
    return out_path


def build_contact_sheet(
    paths: list[Path],
    out_dir: Path = OUT_DIR,
    title: str = "GARUDA 50 CIPY SSEAYP 2027  •  FLIGHT TO JAPAN COUNTDOWN STORIES (H-10 TO D-DAY)",
    sheet_name: str = "Countdown_H10_to_D_Day_Overview_Contact_Sheet.png",
) -> Path:
    """Create a luxury dark-navy gallery contact sheet of all countdown stories (supports 10 or 11 stories cleanly)."""
    tw, th = 500, 888
    pad = 26
    header_h = 96
    if len(paths) == 11:
        row_counts = [6, 5]
    else:
        row_counts = [5, max(1, len(paths) - 5)]
    max_cols = max(row_counts)
    cw = max_cols * tw + (max_cols + 1) * pad
    ch = header_h + len(row_counts) * th + (len(row_counts) + 1) * pad

    sheet = Image.new("RGB", (cw, ch), (10, 30, 50))
    d = ImageDraw.Draw(sheet)
    f_hdr = rd.font("Cinzel-700.ttf", 38)
    bb = d.textbbox((0, 0), title, font=f_hdr)
    d.text(((cw - (bb[2] - bb[0])) // 2 - bb[0], (header_h - (bb[3] - bb[1])) // 2 - bb[1]), title, font=f_hdr, fill=(246, 236, 212))

    idx = 0
    for r, cnt in enumerate(row_counts):
        row_w = cnt * tw + (cnt - 1) * pad
        x0 = (cw - row_w) // 2
        y = header_h + pad + r * (th + pad)
        for c in range(cnt):
            if idx >= len(paths):
                break
            im = Image.open(paths[idx]).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            x = x0 + c * (tw + pad)
            d.rectangle([x - 2, y - 2, x + tw + 1, y + th + 1], outline=(217, 164, 65), width=2)
            sheet.paste(im, (x, y))
            idx += 1

    sheet_path = out_dir / sheet_name
    sheet.save(sheet_path, "PNG")
    print(f"Saved Contact Sheet: {sheet_path.name} ({cw}x{ch})")
    return sheet_path


def main():
    parser = argparse.ArgumentParser(description="Render Garuda 50 Departure Countdown IG Stories (H-10 to D-Day)")
    parser.add_argument("--day", type=str, default="all", help="Day number (0..10) or 'all'")
    parser.add_argument("--theme", type=str, choices=["flight", "indonesia"], default="flight", help="Background theme: 'flight' (Draft 1) or 'indonesia' (Draft 2)")
    args = parser.parse_args()

    cfg_all = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    schedule = build_schedule(args.theme)
    out_dir = OUT_DIR if args.theme == "flight" else OUT_DIR_INDONESIA

    if args.day.lower() == "all":
        rendered = [render_countdown_day(cfg_all, entry, out_dir=out_dir) for entry in schedule]
        if args.theme == "flight":
            build_contact_sheet(
                rendered,
                out_dir=out_dir,
                title="GARUDA 50 CIPY SSEAYP 2027  •  FLIGHT TO JAPAN COUNTDOWN STORIES (H-10 TO D-DAY)",
                sheet_name="Countdown_H10_to_D_Day_Overview_Contact_Sheet.png",
            )
        else:
            build_contact_sheet(
                rendered,
                out_dir=out_dir,
                title="GARUDA 50 CIPY SSEAYP 2027  •  TOP 10 INDONESIAN NATURAL WONDERS COUNTDOWN (H-10 TO D-DAY)",
                sheet_name="Countdown_Indonesia_H10_to_D_Day_Overview_Contact_Sheet.png",
            )
    else:
        target = int(args.day)
        matches = [e for e in schedule if e["day"] == target]
        if not matches:
            raise SystemExit(f"Invalid --day {target}. Choose 0..10 or 'all'.")
        render_countdown_day(cfg_all, matches[0], out_dir=out_dir)


if __name__ == "__main__":
    main()
