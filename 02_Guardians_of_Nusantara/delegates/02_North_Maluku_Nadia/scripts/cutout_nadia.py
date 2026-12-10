"""
Generate crisp 2x Ultra-HD studio cutouts for Nadia (19 North Maluku):
  - nadia_batik.png : Clean 3/4-body cutout from Full Body_Nadia.jpg (cobalt Batik Maluku Utara + crimson skirt)
  - nadia_adat.png  : Clean half/3/4-body cutout from Half Body_Nadia.jpg (ivory-gold Royal Ternate costume + jeweled crown & yellow feathers)
Uses mathematically verified cool-grey marble (b >= r + 1, low sat) vs warm ivory/gold/vivid garment separation!
"""

from collections import deque
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageOps

DELEGATE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DELEGATE_DIR.parents[1] / "shared" / "scripts"))
from portrait_quality import decontaminate_cutout_edges, enhance_studio_portrait  # noqa: E402

SRC_DIR = DELEGATE_DIR / "raw"
OUT_DIR = DELEGATE_DIR / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def cutout_nadia_batik(src_path: Path, out_path: Path, target_h: int = 3320) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    # Crop neatly to 3/4 body (above head down to upper-thigh red skirt)
    crop = full.crop((int(fw * 0.24), int(fh * 0.12), int(fw * 0.76), int(fh * 0.65)))
    work_h = 1900
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Precision smooth hijab silhouette measured directly from Full Body_Nadia.jpg (y=0.12..0.65, x=0.24..0.76)
    # Preserves 100% of her natural curved cream hijab contour against the light-grey marble backdrop!
    hijab_poly_frac = [
        (0.500, 0.072), (0.532, 0.074), (0.560, 0.082), (0.584, 0.098),
        (0.602, 0.118), (0.613, 0.144), (0.619, 0.172), (0.616, 0.200),
        (0.606, 0.228), (0.598, 0.252), (0.602, 0.272), (0.616, 0.290),
        (0.624, 0.302), (0.394, 0.302), (0.395, 0.282), (0.394, 0.256),
        (0.397, 0.232), (0.388, 0.202), (0.382, 0.172), (0.385, 0.142),
        (0.398, 0.116), (0.418, 0.096), (0.444, 0.081), (0.472, 0.074),
    ]
    hijab_pts = [(int(fx * w), int(fy * h)) for fx, fy in hijab_poly_frac]
    core = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(core)
    cd.polygon(hijab_pts, fill=255)
    # Torso & clasped hands
    cd.polygon([
        (int(w * 0.34), int(h * 0.30)),
        (int(w * 0.66), int(h * 0.30)),
        (int(w * 0.74), int(h * 0.56)),
        (int(w * 0.68), h),
        (int(w * 0.32), h),
        (int(w * 0.26), int(h * 0.56)),
    ], fill=255)
    cpx = core.load()

    def is_marble_wall(x: int, y: int) -> bool:
        if cpx[x, y] > 0:
            return False
        # Above shoulder line (y < 0.295), everything outside her exact hijab silhouette is marble wall!
        if y < int(h * 0.295):
            return True
        r, g, b = px[x, y]
        sat = max(r, g, b) - min(r, g, b)
        lum = (r + g + b) / 3.0
        # Vivid cobalt blue batik (b - r > 32), crimson skirt (r - g > 35), or warm skin/hands
        if b - r > 30:
            return False
        if r - g > 25 and r > b + 20:
            return False
        # Cool/neutral grey-white marble backdrop (r - b <= 3, low sat <= 24)
        if sat <= 26 and (r - b) <= 4 and lum >= 70:
            return True
        return False

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_marble_wall(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in range(0, int(w * 0.28)):
        seed(x, h - 1)
    for x in range(int(w * 0.72), w):
        seed(x, h - 1)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_marble_wall(nx, ny):
                        bg_mask[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x]:
                apx[x, y] = 0

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.1))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=5)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.01, color=1.05, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Nadia Batik 2x cutout {out_path.name}: {out.size}")
    return out


def cutout_nadia_adat(src_path: Path, out_path: Path, target_h: int = 3800) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    # Full-body crop from above golden cunduk mentul hairpins down past bottom gown hem
    crop = full.crop((int(fw * 0.22), int(fh * 0.14), int(fw * 0.80), int(fh * 0.96)))
    work_h = 2200
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Protected interior core strictly inside Nadia's crown, face, ivory pearl cape, sleeves, hands & full flared gown
    core = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(core)
    # Crown & face
    cd.ellipse([int(w * 0.41), int(h * 0.10), int(w * 0.57), int(h * 0.25)], fill=255)
    # Pearl collar, full white-gold cape, torso, sleeves, clasped hands & full flared lace skirt
    cd.polygon([
        (int(w * 0.42), int(h * 0.235)),
        (int(w * 0.55), int(h * 0.235)),
        (int(w * 0.65), int(h * 0.265)),
        (int(w * 0.70), int(h * 0.295)),
        (int(w * 0.71), int(h * 0.40)),
        (int(w * 0.62), int(h * 0.47)),
        (int(w * 0.67), int(h * 0.60)),
        (int(w * 0.71), int(h * 0.72)),
        (int(w * 0.77), int(h * 0.87)),
        (int(w * 0.68), int(h * 0.92)),
        (int(w * 0.48), int(h * 0.94)),
        (int(w * 0.30), int(h * 0.92)),
        (int(w * 0.21), int(h * 0.87)),
        (int(w * 0.26), int(h * 0.72)),
        (int(w * 0.30), int(h * 0.60)),
        (int(w * 0.34), int(h * 0.47)),
        (int(w * 0.25), int(h * 0.40)),
        (int(w * 0.28), int(h * 0.295)),
        (int(w * 0.33), int(h * 0.265)),
    ], fill=255)
    cpx = core.load()

    def is_marble_wall(x: int, y: int) -> bool:
        if cpx[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        xf, yf = x / w, y / h
        # Protect luminous pure-white pearl cape highlights on upper shoulders
        if 0.235 <= yf <= 0.33 and 0.25 <= xf <= 0.74 and lum >= 208:
            return False
        # Cleanly remove warm-shadowed marble curtain drape fold on the lower-left outside her skirt
        if yf >= 0.48 and xf <= 0.31:
            if lum < 178 and sat <= 22 and (r - b) <= 17:
                return True
        # Keep dark black velvet crown & dark jewelry details
        if lum < 76:
            return False
        # Keep vivid yellow feathers, warm ivory/gold/champagne gown, skin & pearls (r - b >= 6 or g - b >= 9)
        if (r - b) >= 6 or (g - b) >= 9:
            return False
        # Cool grey-blue marble backdrop & white/cool studio floor
        if sat <= 26 and (r - b) <= 5:
            return True
        return False

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_marble_wall(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)

    # Seed marble gaps between the golden hairpins (cunduk mentul) & yellow feathers at top of crown
    for y in range(int(h * 0.03), int(h * 0.14), 3):
        for x in range(int(w * 0.34), int(w * 0.66), 3):
            r, g, b = px[x, y]
            if b >= r and (max(r, g, b) - min(r, g, b)) <= 18 and (r + g + b) / 3.0 >= 115:
                seed(x, y)

    # Seed marble gaps strictly beside face/earrings (above collar line y < 0.232)
    for y in range(int(h * 0.16), int(h * 0.232), 3):
        for x in range(int(w * 0.34), int(w * 0.64), 3):
            r, g, b = px[x, y]
            if b >= r + 1 and (max(r, g, b) - min(r, g, b)) <= 16 and (r + g + b) / 3.0 >= 120:
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_marble_wall(nx, ny):
                        bg_mask[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x]:
                apx[x, y] = 0

    # Keep the single largest connected foreground component (bridge tiny 1px breaks on fine hairpins first)
    alpha_bridged = alpha.filter(ImageFilter.MaxFilter(3))
    abpx = alpha_bridged.load()
    fg_vis = bytearray(w * h)
    best_comp = []
    for sy in range(0, h, 4):
        for sx in range(0, w, 4):
            idx0 = sy * w + sx
            if abpx[sx, sy] > 0 and not fg_vis[idx0]:
                comp = []
                cq = deque([(sx, sy)])
                fg_vis[idx0] = 1
                while cq:
                    cx, cy = cq.popleft()
                    comp.append((cx, cy))
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if not fg_vis[nidx] and abpx[nx, ny] > 0:
                                fg_vis[nidx] = 1
                                cq.append((nx, ny))
                if len(comp) > len(best_comp):
                    best_comp = comp

    clean_a = Image.new("L", (w, h), 0)
    capx = clean_a.load()
    for cx, cy in best_comp:
        if apx[cx, cy] > 0:
            capx[cx, cy] = 255

    clean_a = clean_a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.1))
    rgba = im.convert("RGBA")
    rgba.putalpha(clean_a)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=6)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.01, color=1.05, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Nadia Adat Full-Body 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = Image.open(OUT_DIR / "nadia_batik.png").convert("RGBA") if (OUT_DIR / "nadia_batik.png").exists() else cutout_nadia_batik(SRC_DIR / "Full Body_Nadia.jpg", OUT_DIR / "nadia_batik.png")
    p_adat = cutout_nadia_adat(SRC_DIR / "Adat - Full Body_Nadia.jpg", OUT_DIR / "nadia_adat.png")

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 1100
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_nadia_cutouts.jpg", quality=94)
    print("Saved QA:", scratch / "qa_nadia_cutouts.jpg")
