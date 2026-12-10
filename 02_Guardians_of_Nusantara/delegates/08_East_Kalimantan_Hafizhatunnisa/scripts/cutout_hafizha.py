"""
Generate crisp 2x Ultra-HD studio cutouts for Hafizhatunnisa (08 East Kalimantan):
  - hafizha_batik.png : Clean 3/4-body cutout from IMG_8086 (1).jpg (lime/forest-green East Kalimantan Batik + taupe hijab)
  - hafizha_adat.png  : Clean 3/4-body cutout from DSC08600.jpg (black-gold Royal Kutai Takwo velvet tunic + golden tajuk crown)
Uses verified cool-white/window-glass vs warm hijab/gold/batik separation + decontaminate_cutout_edges + enhance_studio_portrait.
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


def cutout_hafizha_batik(src_path: Path, out_path: Path, target_h: int = 3300) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    # Trim cleanly around Hafizha (x=0.14..0.92, y=0.05..1.00)
    crop = full.crop((int(fw * 0.14), int(fh * 0.05), int(fw * 0.92), fh))
    work_h = 2000
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Protected interior core strictly inside Hafizha's taupe hijab, face/glasses & Batik torso
    core = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(core)
    # Hijab & face (strictly inside outer contour)
    cd.ellipse([int(w * 0.31), int(h * 0.085), int(w * 0.62), int(h * 0.34)], fill=255)
    # Neck/drape + Batik shoulders, arms, hands & lower tunic
    cd.polygon([
        (int(w * 0.33), int(h * 0.31)),
        (int(w * 0.61), int(h * 0.31)),
        (int(w * 0.77), int(h * 0.42)),
        (int(w * 0.85), int(h * 0.61)),
        (int(w * 0.76), int(h * 0.78)),
        (int(w * 0.77), h),
        (int(w * 0.21), h),
        (int(w * 0.20), int(h * 0.76)),
        (int(w * 0.14), int(h * 0.66)),
        (int(w * 0.22), int(h * 0.43)),
    ], fill=255)
    cpx = core.load()

    def is_studio_bg(x: int, y: int) -> bool:
        if cpx[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        xf, yf = x / w, y / h

        # Clean vertical wall/window frame edge strictly to the left of her taupe hijab (xf < 0.325, yf < 0.35)
        if xf < 0.325 and yf < 0.35:
            if lum >= 135 and sat <= 22 and (r - b) <= 18:
                return True

        # Bottom-right pale warm wooden window sill strictly outside Batik hem (xf > 0.79, yf > 0.84)
        if xf > 0.79 and yf > 0.84:
            if lum >= 170 and (g - b) < 16:
                return True

        # Keep dark fabric/shadows & rich green Batik (g - b >= 14 or lum < 175)
        if lum < 172:
            return False
        if (g - b) >= 15 and g >= r + 4:
            return False
        # Keep warm taupe-pink hijab & skin (r - b >= 11 and r > g + 4)
        if (r - b) >= 11 and (r - g) >= 4:
            return False
        # Studio white wall, white mullions & pale sage-grey window glass
        if sat <= 16 and lum >= 182 and (r - b) <= 9:
            return True
        if lum >= 225 and sat <= 20 and (g - b) <= 14:
            return True
        return False

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_studio_bg(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in range(0, int(w * 0.18)):
        seed(x, h - 1)
    for x in range(int(w * 0.82), w):
        seed(x, h - 1)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_studio_bg(nx, ny):
                        bg_mask[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x]:
                apx[x, y] = 0

    # Keep only the single largest connected foreground component
    fg_vis = bytearray(w * h)
    best_comp = []
    for sy in range(0, h, 4):
        for sx in range(0, w, 4):
            idx0 = sy * w + sx
            if apx[sx, sy] > 0 and not fg_vis[idx0]:
                comp = []
                cq = deque([(sx, sy)])
                fg_vis[idx0] = 1
                while cq:
                    cx, cy = cq.popleft()
                    comp.append((cx, cy))
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if not fg_vis[nidx] and apx[nx, ny] > 0:
                                fg_vis[nidx] = 1
                                cq.append((nx, ny))
                if len(comp) > len(best_comp):
                    best_comp = comp

    clean_a = Image.new("L", (w, h), 0)
    capx = clean_a.load()
    for cx, cy in best_comp:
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
        contrast=1.05, brightness=1.01, color=1.06, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Hafizha Batik 2x cutout {out_path.name}: {out.size}")
    return out


def cutout_hafizha_adat(src_path: Path, out_path: Path, target_h: int = 3300) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    crop = full.crop((int(fw * 0.16), int(fh * 0.02), int(fw * 0.88), fh))
    work_h = 1900
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Protected interior core for black hijab, face, golden tajuk interior, velvet tunic & white-brown Batik skirt
    core = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(core)
    # Face & hijab
    cd.ellipse([int(w * 0.34), int(h * 0.08), int(w * 0.63), int(h * 0.28)], fill=255)
    # Torso, sleeves, hands & Batik skirt (tapered strictly inside collar->shoulder slope, leaving arm gap open!)
    cd.polygon([
        (int(w * 0.42), int(h * 0.28)),
        (int(w * 0.58), int(h * 0.28)),
        (int(w * 0.72), int(h * 0.35)),
        (int(w * 0.82), int(h * 0.42)),
        (int(w * 0.87), int(h * 0.56)),
        (int(w * 0.77), int(h * 0.67)),
        (int(w * 0.78), int(h * 0.87)),
        (int(w * 0.73), h),
        (int(w * 0.28), h),
        (int(w * 0.25), int(h * 0.87)),
        (int(w * 0.28), int(h * 0.68)),
        (int(w * 0.31), int(h * 0.54)),
        (int(w * 0.24), int(h * 0.40)),
        (int(w * 0.31), int(h * 0.33)),
    ], fill=255)
    cpx = core.load()

    def is_studio_bg(x: int, y: int) -> bool:
        if cpx[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        xf, yf = x / w, y / h
        # Keep warm golden tajuk hair ornament (r - b >= 6 or g - b >= 6) in upper right crown zone
        if yf < 0.18 and xf > 0.50:
            if (r - b) >= 6 or (g - b) >= 6:
                return False
        # Keep dark black velvet, hijab, brown/gold details
        if lum < 192:
            return False
        # Keep warm skin/gold embroidery
        if (r - b) >= 9:
            return False
        # Cool-neutral white/grey studio background (r - b <= 5, low sat)
        if sat <= 12 and (r - b) <= 5 and lum >= 195:
            return True
        return False

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_studio_bg(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in range(0, int(w * 0.22)):
        seed(x, h - 1)
    for x in range(int(w * 0.78), w):
        seed(x, h - 1)

    # Seed tiny left elbow/torso gap (original x=0.355 -> in crop 0.16..0.88 => xf=0.271, yf=0.54)
    for dy in range(-12, 13, 3):
        for dx in range(-10, 11, 3):
            sx = int(w * 0.271) + dx
            sy = int(h * 0.545) + dy
            if 0 <= sx < w and 0 <= sy < h:
                r, g, b = px[sx, sy]
                if (r + g + b) / 3.0 >= 180 and (max(r, g, b) - min(r, g, b)) <= 10:
                    seed(sx, sy)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_studio_bg(nx, ny):
                        bg_mask[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x]:
                apx[x, y] = 0

    # Keep only single largest connected foreground component
    fg_vis = bytearray(w * h)
    best_comp = []
    for sy in range(0, h, 4):
        for sx in range(0, w, 4):
            idx0 = sy * w + sx
            if apx[sx, sy] > 0 and not fg_vis[idx0]:
                comp = []
                cq = deque([(sx, sy)])
                fg_vis[idx0] = 1
                while cq:
                    cx, cy = cq.popleft()
                    comp.append((cx, cy))
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if not fg_vis[nidx] and apx[nx, ny] > 0:
                                fg_vis[nidx] = 1
                                cq.append((nx, ny))
                if len(comp) > len(best_comp):
                    best_comp = comp

    clean_a = Image.new("L", (w, h), 0)
    capx = clean_a.load()
    for cx, cy in best_comp:
        capx[cx, cy] = 255

    clean_a = clean_a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    rgba = im.convert("RGBA")
    rgba.putalpha(clean_a)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=6)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.06, brightness=1.01, color=1.06, clarity_pct=48,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Hafizha Adat 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = cutout_hafizha_batik(SRC_DIR / "IMG_8086 (1).jpg", OUT_DIR / "hafizha_batik.png")
    p_adat = cutout_hafizha_adat(SRC_DIR / "DSC08600.jpg", OUT_DIR / "hafizha_adat.png")

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 1050
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_hafizha_cutouts.jpg", quality=93)
    print("Saved QA:", scratch / "qa_hafizha_cutouts.jpg")
