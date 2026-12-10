"""
Build Papua Heritage Assets (20 Papua — Jesica Wambrauw — Flora Matoa / Pometia pinnata):
  1. matoa_hero_plate.png                 : Crisp transparent cutout of 19th-c museum botanical plate Pometia pinnata
  2. papua_bg_jembatan_youtefa_color.png  : Feathered Jembatan Youtefa Jayapura fallback
  3. papua_bg_penari_tifa_color.png       : Feathered Penari Tifa Papua fallback
  4. papua_wastra_batik_papua_real.png    : Straightened, seamless (non-mirrored) Batik Papua ribbon (1360x164)
  5. papua_wastra_watermark.png           : Crisp 2x Deep-Navy Papua Sentani/Tifa geometric filigree watermark (1560x1280)
"""

from collections import deque
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

DELEGATE_DIR = Path(__file__).resolve().parents[1]
REF_DIR = DELEGATE_DIR / "references"
OUT_DIR = DELEGATE_DIR / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_feathered_real_landmark(im: Image.Image, target_w: int = 2200) -> Image.Image:
    im = im.convert("RGB")
    ratio = target_w / im.width
    im = im.resize((target_w, int(im.height * ratio)), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.10)
    im = ImageEnhance.Color(im).enhance(1.12)
    w, h = im.size
    mask = Image.new("L", (w, h), 0)
    mx, my = int(w * 0.17), int(h * 0.17)
    ImageDraw.Draw(mask).ellipse([mx, my, w - mx, h - my], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=max(65, int(min(w, h) * 0.11))))
    md = ImageDraw.Draw(mask)
    for b_i in range(8):
        md.rectangle([b_i, b_i, w - 1 - b_i, h - 1 - b_i], outline=0)
    rgba = im.convert("RGBA")
    rgba.putalpha(mask)
    return rgba


def build_matoa_hero(src_path: Path) -> Image.Image:
    """
    Isolate the 19th-century botanical lithograph Pometia pinnata cleanly onto transparent RGBA:
    trims paper border margins, flood-fills pure/off-white background + enclosed leaf/stem gaps,
    and applies silky watercolor luminance edge feathering.
    """
    src = Image.open(src_path).convert("RGB")
    w0, h0 = src.size
    im = src.crop((int(w0 * 0.03), int(h0 * 0.03), int(w0 * 0.97), int(h0 * 0.97)))
    w, h = im.size
    px = im.load()

    def is_paper(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        return lum >= 228 and sat <= 18

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_paper(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)

    # Seed enclosed pure-white gaps between compound pinnate leaflets & fruit stalks
    for y in range(8, h - 8, 4):
        for x in range(8, w - 8, 4):
            r, g, b = px[x, y]
            if (r + g + b) / 3.0 >= 238 and (max(r, g, b) - min(r, g, b)) <= 12:
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_paper(nx, ny):
                        bg[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0
            else:
                r, g, b = px[x, y]
                lum = (r + g + b) / 3.0
                sat = max(r, g, b) - min(r, g, b)
                if lum > 224 and sat < 18:
                    apx[x, y] = int(max(0, min(255, (242 - lum) * (255.0 / 18.0))))

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.85))
    rgb = ImageEnhance.Color(im).enhance(1.08)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.05)
    rgba = rgb.convert("RGBA")
    rgba.putalpha(alpha)

    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    target_h = 2000
    target_w = int(rgba.width * target_h / rgba.height)
    rgba = rgba.resize((target_w, target_h), Image.Resampling.LANCZOS)

    out_p = OUT_DIR / "matoa_hero_plate.png"
    rgba.save(out_p, "PNG")
    print(f"Saved museum botanical plate Matoa cutout: {rgba.size} -> {out_p.name}")
    return rgba


def build_papua_wastra_ribbon() -> Image.Image:
    """
    Extract crisp, straight, seamlessly tiled 1360x164 Batik Papua (Tifa & Cenderawasih royal-blue/gold)
    capsule-pill divider directly from Jesica Wambrauw's own authentic Batik Papua skirt panel!
    Uses translational crossfade (NEVER mirror pinch!).
    """
    src = DELEGATE_DIR / "raw" / "Jesica Wambrauw - Papua (2).jpg"
    im = Image.open(src).convert("RGB")
    w, h = im.size
    # Clean, flat, crease-free lower-skirt panel displaying royal blue + golden Sentani spirals + Tifa + Cenderawasih!
    swatch = im.crop((int(w * 0.365), int(h * 0.555), int(w * 0.595), int(h * 0.775)))
    # Straighten slight 1.5 deg fabric slope before rotating 90 deg so the blue band runs laser-straight horizontally!
    swatch = swatch.rotate(1.6, resample=Image.Resampling.BICUBIC).crop((10, 10, swatch.width - 10, swatch.height - 10))
    h_tile = swatch.rotate(90, expand=True)
    h_tile = ImageEnhance.Color(h_tile).enhance(1.12)
    h_tile = ImageEnhance.Contrast(h_tile).enhance(1.08)
    tw, th = h_tile.size

    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120
    tile_w = max(160, int(tw * rib_h / th))
    tile = h_tile.resize((tile_w, rib_h), Image.Resampling.LANCZOS).convert("RGBA")

    blend_w = min(42, tile_w // 3)
    band = Image.new("RGBA", (rib_w, rib_h), (0, 0, 0, 255))
    x_pos = 0
    first = True
    while x_pos < rib_w:
        part = tile.copy()
        if not first:
            am = Image.new("L", part.size, 255)
            ap = am.load()
            for bx in range(blend_w):
                a_val = int(255 * bx / blend_w)
                for by in range(rib_h):
                    ap[bx, by] = a_val
            part.putalpha(am)
        band.alpha_composite(part, (x_pos, 0))
        x_pos += tile_w - blend_w
        first = False

    rmask = Image.new("L", (rib_w, rib_h), 0)
    ImageDraw.Draw(rmask).rounded_rectangle([0, 0, rib_w - 1, rib_h - 1], radius=rib_h // 2, fill=255)
    band.putalpha(rmask)

    out = Image.new("RGBA", (w_out, h_out), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    navy = (18, 59, 93, 255)
    gold = (217, 164, 65, 255)
    white = (255, 255, 255, 255)
    ox, oy = (w_out - rib_w) // 2, (h_out - rib_h) // 2

    d.rounded_rectangle([ox - 8, oy - 8, ox + rib_w + 6, oy + rib_h + 6], radius=(rib_h + 16) // 2, fill=white, outline=gold, width=6)
    out.alpha_composite(band, (ox, oy))
    d.rounded_rectangle([ox, oy, ox + rib_w - 1, oy + rib_h - 1], radius=rib_h // 2, outline=(217, 164, 65, 225), width=4)

    cy = h_out // 2
    for side in (-1, 1):
        cx_end = (ox - 38) if side == -1 else (ox + rib_w + 38)
        d.polygon([(cx_end, cy - 18), (cx_end + 22, cy), (cx_end, cy + 18), (cx_end - 22, cy)], fill=navy, outline=gold)

    out_p = OUT_DIR / "papua_wastra_batik_papua_real.png"
    out.save(out_p, "PNG")
    print(f"Saved seamless Batik Papua ribbon: {out.size} -> {out_p.name}")
    return out


def _draw_sentani_spiral(d: ImageDraw.ImageDraw, cx: float, cy: float, r_max: float, col: int, flip: float = 1.0):
    """Authentic Sentani bark-cloth (Khombow) & Batik Papua double-scroll spiral motif."""
    pts = []
    steps = 44
    for i in range(steps):
        t = i / (steps - 1)
        ang = t * 2.6 * math.pi * flip
        rad = r_max * (0.12 + 0.88 * t)
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    d.line(pts, fill=col, width=7, joint="curve")
    # Center spiral eye dot
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=col)


def _draw_tifa_diamond(d: ImageDraw.ImageDraw, cx: float, cy: float, rx: float, ry: float, col: int):
    """Stylized Papuan Tifa hourglass & geometric diamond carved motif."""
    # Hourglass Tifa silhouette
    pts = [
        (cx - rx * 0.55, cy - ry),
        (cx + rx * 0.55, cy - ry),
        (cx + rx * 0.28, cy),
        (cx + rx * 0.55, cy + ry),
        (cx - rx * 0.55, cy + ry),
        (cx - rx * 0.28, cy),
    ]
    d.polygon(pts, outline=col, width=6)
    # Inner carved triangles matching Tifa drum geometric carvings
    d.polygon([(cx, cy - ry * 0.85), (cx + rx * 0.28, cy - ry * 0.20), (cx - rx * 0.28, cy - ry * 0.20)], fill=col)
    d.polygon([(cx, cy + ry * 0.85), (cx + rx * 0.28, cy + ry * 0.20), (cx - rx * 0.28, cy + ry * 0.20)], fill=col)


def build_wastra_watermark_texture() -> Image.Image:
    """
    Crisp 2x Ultra-HD (1560x1280) diagonal Deep-Navy Batik Papua (Sentani Spiral & Tifa) filigree watermark
    matching the golden Sentani scrollwork & Tifa bands in Jesica Wambrauw's authentic Batik Papua dress.
    """
    out_w, out_h = 1560, 1280
    cw, ch = 4400, 4400
    c_full = 255
    c_mid = 195
    c_soft = 140

    sheet = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(sheet)

    band_unit = 380
    pitch = 300
    band_idx = 0

    for base_y in range(-300, ch + 400, band_unit):
        # 1. Sawtooth zigzag Batik Papua border rail (exact serrated gold trim visible on Jesica's Batik dress!)
        sy = base_y + 42
        d.line([(0, sy - 34), (cw, sy - 34)], fill=c_full, width=5)
        d.line([(0, sy + 34), (cw, sy + 34)], fill=c_full, width=5)
        step = 30
        zig = [(x, sy - 16 if (x // step) % 2 == 0 else sy + 16) for x in range(0, cw + step, step)]
        d.line(zig, fill=c_mid, width=4)

        # 2. Alternating Sentani double-scroll spiral & carved Tifa filigree corridor
        by = base_y + 225
        stagger = (pitch // 2) if (band_idx % 2 == 1) else 0
        for idx_x, bx in enumerate(range(-pitch + stagger, cw + pitch, pitch)):
            if (idx_x + band_idx) % 2 == 0:
                _draw_sentani_spiral(d, bx - 44, by, r_max=48, col=c_full, flip=1.0)
                _draw_sentani_spiral(d, bx + 44, by, r_max=48, col=c_mid, flip=-1.0)
            else:
                _draw_tifa_diamond(d, bx, by, rx=56, ry=64, col=c_mid)
                # Micro star dots (matching the white star-dot field in Jesica's blue Batik Papua!)
                for dx, dy in ((-92, -32), (92, -32), (-92, 32), (92, 32)):
                    d.ellipse([bx + dx - 5, by + dy - 5, bx + dx + 5, by + dy + 5], fill=c_soft)
        band_idx += 1

    rot = sheet.rotate(44, resample=Image.Resampling.BICUBIC)
    rx0 = (rot.width - out_w * 2) // 2
    ry0 = (rot.height - out_h * 2) // 2
    crop_hi = rot.crop((rx0, ry0, rx0 + out_w * 2, ry0 + out_h * 2))
    alpha_mask = crop_hi.resize((out_w, out_h), Image.Resampling.LANCZOS)

    rmask = Image.new("L", (out_w, out_h), 0)
    ImageDraw.Draw(rmask).ellipse(
        [int(out_w * 0.08), int(out_h * 0.08), int(out_w * 0.92), int(out_h * 0.92)],
        fill=255,
    )
    rmask = rmask.filter(ImageFilter.GaussianBlur(135))
    rm_px = rmask.load()
    apx = alpha_mask.load()
    for y in range(out_h):
        for x in range(out_w):
            apx[x, y] = int(apx[x, y] * (rm_px[x, y] / 255.0))

    wm = Image.new("RGBA", (out_w, out_h), (18, 59, 93, 255))
    wm.putalpha(alpha_mask)

    out_p = OUT_DIR / "papua_wastra_watermark.png"
    wm.save(out_p, "PNG")
    print(f"Saved crisp 2x Batik Papua watermark: {wm.size} -> {out_p.name}")
    return wm


def main():
    plate_p = REF_DIR / "matoa_botanical_plate.jpg"
    if plate_p.exists():
        build_matoa_hero(plate_p)
    else:
        print("NOTE: matoa_botanical_plate.jpg not present yet — skipping hero cutout.")

    make_feathered_real_landmark(Image.open(REF_DIR / "youtefa_bridge_alt.jpg"), target_w=2200).save(
        OUT_DIR / "papua_bg_jembatan_youtefa_color.png"
    )
    make_feathered_real_landmark(Image.open(REF_DIR / "penari_tifa_papua.jpg"), target_w=2200).save(
        OUT_DIR / "papua_bg_penari_tifa_color.png"
    )

    build_papua_wastra_ribbon()
    build_wastra_watermark_texture()
    print("Papua assets built successfully!")


if __name__ == "__main__":
    main()
