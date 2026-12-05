"""
Build 100% Real-First Sulawesi Barat Heritage Assets (Muhammad Haerul — Fauna Burung Maleo):
  1. maleo_hero_1896.png                  : Crisp full-color Maleo bird from 1896 Plate XXXVI lithograph
  2. sulbar_bg_dato_beach_color.png       : Real coastal cliffs & bay of Pantai Dato, Majene (Batik landmark backdrop)
  3. sulbar_bg_rumah_adat_mamuju_color.png: Real Rumah Adat Boyang/Mamuju heritage architecture (Adat cultural backdrop)
  4. sulbar_wastra_sekomandi_real.png     : Straightened, seamless (non-mirrored) Tenun Sekomandi ribbon (1360x164)
  5. sulbar_wastra_watermark.png          : Subtle Deep-Navy Tenun Sekomandi regional texture watermark
"""

from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

REF_DIR = Path(r"d:\Haerul\AI-Agents-Pressmed\Design_Guardians\references\sulbar")
OUT_DIR = Path(r"d:\Haerul\AI-Agents-Pressmed\Design_Guardians\assets_provinces\16_Sulawesi_Barat_Maleo")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def make_feathered_real_landmark(im: Image.Image, target_w: int = 2200) -> Image.Image:
    """Crisp real full-color landscape/architecture with deep oval feathering & strict 0-alpha perimeter."""
    im = im.convert("RGB")
    ratio = target_w / im.width
    im = im.resize((target_w, int(im.height * ratio)), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.14)
    im = ImageEnhance.Color(im).enhance(1.18)
    im = ImageEnhance.Brightness(im).enhance(1.00)

    w, h = im.size
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    mx, my = int(w * 0.17), int(h * 0.17)
    d.ellipse([mx, my, w - mx, h - my], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=max(65, int(min(w, h) * 0.11))))
    md = ImageDraw.Draw(mask)
    for b_i in range(8):
        md.rectangle([b_i, b_i, w - 1 - b_i, h - 1 - b_i], outline=0)

    rgba = im.convert("RGBA")
    rgba.putalpha(mask)
    return rgba


def _flood_white(im: Image.Image, tol: int = 26, interior_white: bool = False) -> Image.Image:
    """Clean edge-connected (plus optional interior pure-white pocket) background removal."""
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def is_w(x: int, y: int) -> bool:
        r, g, b, _ = px[x, y]
        return r >= 255 - tol and g >= 255 - tol and b >= 255 - tol and (max(r, g, b) - min(r, g, b)) <= 22

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_w(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0); seed(x, h - 1)
    for y in range(h):
        seed(0, y); seed(w - 1, y)
    if interior_white:
        for y in range(4, h - 4, 4):
            for x in range(4, w - 4, 4):
                r, g, b, _ = px[x, y]
                if r >= 232 and g >= 232 and b >= 232 and (max(r, g, b) - min(r, g, b)) <= 16:
                    seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_w(nx, ny):
                        bg[idx] = 1
                        q.append((nx, ny))
    alpha = Image.new("L", (w, h), 255)
    ap = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                ap[x, y] = 0
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    return rgba.crop(bb) if bb else rgba


def _extract_pandanus_foliage() -> Image.Image:
    """Extract vivid hand-colored 19th-c Pandanus leaves, cleanly removing only the uncolored grayscale root sketch."""
    im = Image.open(REF_DIR / "blanco_pandanus.jpg").convert("RGB")
    w, h = im.size
    px = im.load()
    # Erase uncolored grayscale sketch region cleanly without slicing across green leaves
    for y in range(int(h * 0.55), h):
        for x in range(0, int(w * 0.45)):
            r, g, b = px[x, y]
            # Uncolored monochrome gray engraving has low saturation; keep vibrant green blades (g - r >= 10)
            if (max(r, g, b) - min(r, g, b)) <= 16 or (g < r + 8 and r < 180):
                px[x, y] = (255, 255, 255)
    d = ImageDraw.Draw(im)
    d.rectangle([0, int(h * 0.64), int(w * 0.42), h], fill=(255, 255, 255))
    d.rectangle([int(w * 0.42), int(h * 0.88), int(w * 0.56), h], fill=(255, 255, 255))
    cut = _flood_white(im, tol=30, interior_white=True)
    rgb = ImageEnhance.Color(cut.convert("RGB")).enhance(0.76)
    rgb = ImageEnhance.Brightness(rgb).enhance(1.04)
    rgb = ImageEnhance.Contrast(rgb).enhance(0.95)
    out = rgb.convert("RGBA")
    out.putalpha(cut.split()[3])
    return out


def _extract_maleo_egg() -> Image.Image:
    """Isolate real giant terracotta Maleo Egg with pure oval edge choke (zero white corner highlight)."""
    im = Image.open(REF_DIR / "maleo_egg.jpg").convert("RGB")
    w, h = im.size
    egg_crop = im.crop((int(w * 0.14), int(h * 0.04), int(w * 0.88), int(h * 0.51)))
    cut = _flood_white(egg_crop, tol=78, interior_white=False)
    bb = cut.getbbox()
    if bb:
        cut = cut.crop(bb)
    # Trim with a clean inner oval mask matching an egg contour so no studio shadow corner remains
    ew, eh = cut.size
    omask = Image.new("L", (ew, eh), 0)
    ImageDraw.Draw(omask).ellipse([int(ew * 0.015), int(eh * 0.015), int(ew * 0.985), int(eh * 0.985)], fill=255)
    omask = omask.filter(ImageFilter.GaussianBlur(2.0))
    from PIL import ImageChops
    final_a = ImageChops.darker(cut.split()[3], omask)
    rgb = ImageEnhance.Color(cut.convert("RGB")).enhance(0.92)
    rgb = ImageEnhance.Brightness(rgb).enhance(1.10)
    out = rgb.convert("RGBA")
    out.putalpha(final_a)
    return out


def build_maleo_hero():
    """
    Pure cohesive 1896 Natural History Museum Lithograph Maleo Senkawor:
      - Keeps Maleo's own unaltered coastal beach sand & volcanic pebbles stippling directly beneath its claws
        via soft watercolor vignette fade (zero cloned textures, zero airbrushed egg stickers).
      - Pairs ONE asymmetric dark-olive archival Pandanus spray arching behind its right back/tail,
        harmonizing in ink weight and palette with the 1864 Rafflesia botanical lithograph.
    """
    im = Image.open(REF_DIR / "maleo_bird_png.png").convert("RGB")
    w, h = im.size

    d = ImageDraw.Draw(im)
    d.rectangle([int(w * 0.78), 0, w, int(h * 0.08)], fill=(255, 255, 255))
    d.rectangle([int(w * 0.35), int(h * 0.90), int(w * 0.65), h], fill=(255, 255, 255))

    # Bridge the tiny white highlight speck on left upper leg joint so the plumage connects cleanly
    px_raw = im.load()
    for yy in range(int(h * 0.628), int(h * 0.648)):
        for xx in range(int(w * 0.488), int(w * 0.515)):
            r, g, b = px_raw[xx, yy]
            if (r + g + b) / 3.0 > 165:
                px_raw[xx, yy] = (54, 48, 42)

    poly_frac = [
        (0.130, 0.335), (0.195, 0.275), (0.275, 0.240), (0.310, 0.285), (0.295, 0.390),
        (0.415, 0.290), (0.555, 0.290), (0.715, 0.395), (0.765, 0.480), (0.740, 0.505),
        (0.870, 0.630), (0.862, 0.668), (0.775, 0.665), (0.676, 0.602), (0.580, 0.630),
        (0.576, 0.735), (0.630, 0.752), (0.562, 0.782), (0.524, 0.805), (0.505, 0.778),
        (0.552, 0.730), (0.542, 0.635), (0.515, 0.635), (0.525, 0.680), (0.500, 0.805),
        (0.560, 0.822), (0.486, 0.840), (0.432, 0.884), (0.422, 0.875), (0.448, 0.835),
        (0.388, 0.832), (0.392, 0.808), (0.458, 0.790), (0.484, 0.632), (0.440, 0.635),
        (0.365, 0.608), (0.300, 0.552), (0.248, 0.505), (0.215, 0.405), (0.130, 0.342),
    ]
    poly_px = [(int(fx * w), int(fy * h)) for fx, fy in poly_frac]
    sil_mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sil_mask).polygon(poly_px, fill=255)
    sil_mask = sil_mask.filter(ImageFilter.MaxFilter(9))
    sm_px = sil_mask.load()
    px = im.load()

    def is_plate_bg(x: int, y: int) -> bool:
        if sm_px[x, y] == 0:
            return True
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        if y < int(h * 0.56):
            return (b >= r - 2 and lum >= 160) or (lum >= 224 and r - b <= 18)
        if int(w * 0.486) <= x <= int(w * 0.518) and int(h * 0.610) <= y <= int(h * 0.660):
            return False
        return ((r - b >= 22) and lum >= 92 and not (y <= int(h * 0.630) and r - g >= 28)) or (lum >= 218 and b >= r - 6)

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_plate_bg(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    seed(int(w * 0.525), int(h * 0.700))
    seed(int(w * 0.720), int(h * 0.640))

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_plate_bg(nx, ny):
                        bg_mask[idx] = 1
                        q.append((nx, ny))

    bird_a = Image.new("L", (w, h), 255)
    bapx = bird_a.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x] or sm_px[x, y] == 0:
                bapx[x, y] = 0
    bird_a = bird_a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))

    # Clean all dark pebble/dropping blotches on the sand outside the Maleo's legs/claws
    sand_y0 = int(h * 0.68)
    bapx = bird_a.load()
    blotch = Image.new("L", (w, h), 0)
    blpx = blotch.load()
    for y in range(sand_y0, h):
        for x in range(int(w * 0.18), int(w * 0.82)):
            if bapx[x, y] >= 45:
                continue
            r, g, b = px[x, y]
            lum = (r + g + b) / 3.0
            if (lum < 142) or (r < 145) or (r - b < 32 and lum < 200):
                blpx[x, y] = 255
    blotch_clean = blotch.filter(ImageFilter.MaxFilter(25))
    bclpx = blotch_clean.load()

    # Inpaint flagged sand blotches from clean nearby lithograph sand stipple (deterministic offset avoids banding)
    px_copy = im.copy().load()
    for y in range(sand_y0, h):
        for x in range(int(w * 0.18), int(w * 0.82)):
            if bclpx[x, y] == 0 or bapx[x, y] >= 45:
                continue
            found = None
            jseed = (x * 17 + y * 31) % 5 - 2
            for dist in range(14, 180, 6):
                for sign in (1, -1):
                    sx = x + sign * dist
                    sy = min(h - 1, max(sand_y0, y + jseed * 3))
                    if 0 <= sx < w and bclpx[sx, sy] == 0 and bapx[sx, sy] < 20:
                        sr, sg, sb = px_copy[sx, sy]
                        if (sr + sg + sb) / 3.0 >= 158:
                            found = (sr, sg, sb)
                            break
                if found is not None:
                    break
            px[x, y] = found if found is not None else (228, 188, 152)

    # Preserve soft, clean 1896 coastal beach wash directly under the Maleo's feet (zero dark droppings)
    gmask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(gmask).ellipse([int(w * 0.27), int(h * 0.720), int(w * 0.71), int(h * 0.890)], fill=255)
    gmask = gmask.filter(ImageFilter.GaussianBlur(54))
    gm_px = gmask.load()
    final_a = Image.new("L", (w, h), 0)
    fapx = final_a.load()
    for y in range(h):
        for x in range(w):
            ba = bapx[x, y]
            r, g, b = px[x, y]
            lum = (r + g + b) / 3.0
            ga_w = gm_px[x, y] / 255.0
            if ga_w > 0.01 and y >= sand_y0:
                ink_a = int(max(0, min(255, (244 - lum) * 2.5)) * ga_w)
                fapx[x, y] = max(ba, ink_a)
            else:
                fapx[x, y] = ba

    rgb = ImageEnhance.Color(im).enhance(1.12)
    rgb = ImageEnhance.Brightness(rgb).enhance(1.06)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.03)
    bird_vignette = rgb.convert("RGBA")
    bird_vignette.putalpha(final_a)
    bb = bird_vignette.getbbox()
    if bb:
        bird_vignette = bird_vignette.crop(bb)

    # ONE single muted dark-olive botanical Pandanus spray arching behind right back (zero cloned bushes!)
    pan = _extract_pandanus_foliage()
    prgb = ImageEnhance.Color(pan.convert("RGB")).enhance(0.50)
    prgb = ImageEnhance.Brightness(prgb).enhance(0.90)
    rc, gc, bc = prgb.split()
    bc = bc.point(lambda p: int(p * 0.84))
    rc = rc.point(lambda p: min(255, int(p * 1.05)))
    pan_muted = Image.merge("RGBA", (rc, gc, bc, pan.split()[3]))
    pm = pan_muted.resize((int(pan_muted.width * 1340 / pan_muted.height), 1340), Image.Resampling.LANCZOS).rotate(
        -15, resample=Image.Resampling.BICUBIC, expand=True
    )
    pma = pm.split()[3].load()
    for py in range(int(pm.height * 0.72), pm.height):
        fac = max(0.0, 1.0 - (py - int(pm.height * 0.72)) / (pm.height * 0.28))
        for pxi in range(pm.width):
            pma[pxi, py] = int(pma[pxi, py] * fac)

    comp = Image.new("RGBA", (2600, 1850), (0, 0, 0, 0))
    comp.alpha_composite(pm, (960, 115))
    comp.alpha_composite(bird_vignette, (180, 220))

    bbox = comp.getbbox()
    if bbox:
        comp = comp.crop(bbox)
    out_p = OUT_DIR / "maleo_hero_1896.png"
    comp.save(out_p, "PNG")
    print(f"Saved cohesive 1896 lithograph Maleo + Habitat cutout: {comp.size} -> {out_p.name}")
    return comp


def _prepare_lipa_sabe_swatch() -> Image.Image:
    """Extract clean straightened silk swatch directly from Muhammad Haerul's authentic Lipa' Sa'be Mandar."""
    src = Path(r"d:\Haerul\AI-Agents-Pressmed\02_Delegate_Raw_Photos\16_Sulawesi_Barat_Muhammad_Haerul\Baju Adat - Formal.png")
    im = Image.open(src).convert("RGB")
    w, h = im.size
    swatch = im.crop((int(w * 0.365), int(h * 0.585), int(w * 0.642), int(h * 0.775)))
    # Measured raw stripe slope is -2.86 deg; rotate +2.9 deg CCW so warp bands align strictly plumb
    swatch = swatch.rotate(2.9, resample=Image.Resampling.BICUBIC).crop((16, 12, swatch.width - 16, swatch.height - 12))
    swatch = ImageEnhance.Color(swatch).enhance(1.18)
    swatch = ImageEnhance.Contrast(swatch).enhance(1.10)
    return swatch


def build_sulbar_wastra_ribbon():
    """
    Create a straight, seamlessly tiled 1360x164 Lipa' Sa'be Mandar (Sure' Bunga) capsule-pill ribbon
    using real horizontal silk bands + gold bunga diamonds from Haerul's own Mandar sarong.
    """
    swatch = _prepare_lipa_sabe_swatch()
    # Rotate 90 deg so the polychrome Sure' stripes + golden Bunga lozenges flow horizontally along the pill
    h_tile = swatch.rotate(90, expand=True).crop((4, 8, swatch.height - 10, swatch.width - 4))
    # Crop symmetrical balanced height showing Emerald -> Pinstripe -> Cream -> Pinstripe -> Crimson -> Black+Gold
    tw, th = h_tile.size

    w_out, h_out = 1360, 164
    rib_w, rib_h = 1200, 120
    tile_w = max(80, int(tw * rib_h / th))
    tile = h_tile.resize((tile_w, rib_h), Image.Resampling.LANCZOS).convert("RGBA")

    blend_w = min(36, tile_w // 3)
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

    out_path = OUT_DIR / "sulbar_wastra_lipa_sabe_real.png"
    out.save(out_path, "PNG")
    print(f"Saved seamless pill-framed Lipa' Sa'be Mandar ribbon: {out.size}")
    return out


def _draw_lipa_sabe_bunga_spire(d: ImageDraw.ImageDraw, cx: float, cy: float, half_len: float, half_w: float, col: int):
    """
    Draw the exact elongated 3.2:1 stepped ikat 'Bunga' spire from Haerul's center Lipa' Sa'be capsule pill:
    pointed woven needle ends + crisp stepped ikat shoulders + delicate inner filigree eye.
    """
    # Multi-tiered ikat steps matching the exact golden Bunga diamond spires in the colored Lipa' Sa'be ribbon
    tiers = [
        (1.00, 0.08),
        (0.84, 0.24),
        (0.66, 0.46),
        (0.46, 0.72),
        (0.24, 1.00),
    ]
    pts = []
    # Right half top -> tip -> bottom
    pts.append((cx - half_len, cy))
    for lx, wy in tiers:
        pts.append((cx - half_len * lx, cy - half_w * wy))
    pts.append((cx, cy - half_w))
    for lx, wy in reversed(tiers):
        pts.append((cx + half_len * lx, cy - half_w * wy))
    pts.append((cx + half_len, cy))
    for lx, wy in tiers:
        pts.append((cx + half_len * lx, cy + half_w * wy))
    pts.append((cx, cy + half_w))
    for lx, wy in reversed(tiers):
        pts.append((cx - half_len * lx, cy + half_w * wy))
    d.polygon(pts, fill=col)

    # Crisp inner diamond weave hollow + central thread bead for airy filigree delicacy
    ih, iw = half_len * 0.46, half_w * 0.44
    d.polygon([(cx - ih, cy), (cx, cy - iw), (cx + ih, cy), (cx, cy + iw)], fill=0)
    d.polygon([(cx - ih * 0.45, cy), (cx, cy - iw * 0.48), (cx + ih * 0.45, cy), (cx, cy + iw * 0.48)], fill=col)


def build_wastra_watermark_texture() -> Image.Image:
    """
    Create a razor-crisp, seamless 2x Ultra-HD (1560x1280) diagonal Deep-Navy Lipa' Sa'be Mandar watermark
    reproducing the EXACT motif pattern of the colored center-tile capsule pill (Sure' parallel warp pinstripe
    corridors alternating with staggered elongated 3:1 Bunga ikat spires) — ZERO tiling seams or muddy blocks.
    """
    out_w, out_h = 1560, 1280
    cw, ch = 4400, 4400
    c_full = 255
    c_mid = 195
    c_soft = 140
    c_fine = 95

    sheet = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(sheet)

    # Exact Lipa' Sa'be Sure' Bunga proportion matching sulbar_wastra_lipa_sabe_real.png:
    # Alternating wide open silk bands (bearing staggered Bunga spires) & narrow 5-thread Sure' pinstripe bands
    band_unit = 380  # 1 pinstripe Sure' band + 1 wide Bunga silk band (4 bands = 1520 repeats cleanly)
    bunga_pitch = 460

    band_idx = 0
    for base_y in range(-300, ch + 400, band_unit):
        # 1. Narrow Sure' Pinstripe Corridor (~92px height at 2x canvas): crisp 5-line silk warp + beaded gold border rails
        sy = base_y + 46
        # Outer metallic gold-thread edge rails (micro dotted-line silk glint just like lipa_swatch_check.png)
        for edge_y in (sy - 44, sy + 44):
            d.line([(0, edge_y), (cw, edge_y)], fill=c_full, width=5)
            for gx in range(0, cw, 26):
                d.ellipse([gx - 4, edge_y - 4, gx + 4, edge_y + 4], fill=c_full)

        # Interior parallel Sure' silk warp threads (crisp fine pinstripes, zero solid murky fill)
        for dy, w_l, c_l in ((-26, 3, c_soft), (-13, 4, c_mid), (0, 3, c_fine), (13, 4, c_mid), (26, 3, c_soft)):
            d.line([(0, sy + dy), (cw, sy + dy)], fill=c_l, width=w_l)

        # 2. Wide Open Silk Band (~288px height): Staggered Elongated Bunga Lipa' Sa'be Spires!
        by = base_y + 235
        stagger = (bunga_pitch // 2) if (band_idx % 2 == 1) else 0
        # Slight alternating offset on sub-bands (mirroring crimson vs cream vs emerald corridors of center pill)
        col_spire = c_full if (band_idx % 2 == 0) else c_mid
        for bx in range(-bunga_pitch + stagger, cw + bunga_pitch, bunga_pitch):
            _draw_lipa_sabe_bunga_spire(d, bx, by, half_len=92, half_w=30, col=col_spire)

        band_idx += 1

    # Rotate +44 deg so stripes & Bunga spires sweep gracefully bottom-left -> top-right matching master standard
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

    out_p = OUT_DIR / "sulbar_wastra_watermark.png"
    wm.save(out_p, "PNG")
    print(f"Saved exact center-matched Lipa' Sa'be watermark: {wm.size}")
    return wm


def main():
    build_maleo_hero()

    # 1. Landmark Backdrop (Batik/Kemeja): Pemandangan Laut Bahari & Perahu Sandeq khas Sulawesi Barat
    sandeq = Image.open(REF_DIR / "sandeq_bahari_frame.png")
    sw, sh = sandeq.size
    # Exclude top-right broadcast corner logo cleanly
    sandeq_crop = sandeq.crop((int(sw * 0.02), int(sh * 0.06), int(sw * 0.86), int(sh * 0.96)))
    make_feathered_real_landmark(sandeq_crop, target_w=2200).save(OUT_DIR / "sulbar_bg_sandeq_bahari_color.png")

    # 2. Cultural Backdrop (Baju Adat): Tradisi Kuda Menari Sayyang Pattu'du khas Mandar, Sulawesi Barat
    sayyang = Image.open(REF_DIR / "sayyang_pattudu_frame.png").convert("RGB")
    yw, yh = sayyang.size
    # Crop symmetrically around the horse + handlers + Pissawe riders (center ~0.563, zero empty left awning / right sleeve)
    sayyang_crop = sayyang.crop((int(yw * 0.23), int(yh * 0.108), int(yw * 0.895), int(yh * 0.890)))
    # Lift midtones gently so horse regalia & Pissawe rider read brightly through 0.35 opacity mist
    sayyang_crop = ImageEnhance.Brightness(sayyang_crop).enhance(1.18)
    make_feathered_real_landmark(sayyang_crop, target_w=2200).save(OUT_DIR / "sulbar_bg_sayyang_pattudu_color.png")

    build_sulbar_wastra_ribbon()
    build_wastra_watermark_texture()
    print("All 5 Sulawesi Barat assets (Sandeq + Sayyang Pattuqduq + Maleo + Sekomandi) built successfully!")


if __name__ == "__main__":
    main()
