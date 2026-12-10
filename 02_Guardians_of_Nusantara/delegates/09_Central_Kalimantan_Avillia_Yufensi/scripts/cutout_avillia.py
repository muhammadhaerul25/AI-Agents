"""
Generate crisp 2x Ultra-HD studio cutouts for Avillia Yufensi (09 Central Kalimantan):
  - avillia_batik.png : Clean 3/4-body cutout from Foto Full Body_Avillia Yufensi Ngagalan.png (magenta Batik Benang Bintik + Dayak beaded stole)
  - avillia_adat.png  : Clean 3/4-body cutout from Half Body_Avillia Yufensi Ngagalan.JPG (towering lime-yellow woven janur Dayak crown + black-gold gown)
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


def cutout_avillia_batik(src_path: Path, out_path: Path, target_h: int = 3200) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    # Clean 3/4-body crop (above head down to below magenta Batik hem, leaving legs/shoes out for clean Grid/Feed parity)
    crop = full.crop((int(fw * 0.28), int(fh * 0.18), int(fw * 0.78), int(fh * 0.76)))
    work_h = 1800
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Tiny interior-only core (skin, dark hair & magenta dress never match cool bluish-white bg!)
    core = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(core)
    cd.rectangle([int(w * 0.44), int(h * 0.30), int(w * 0.62), int(h * 0.72)], fill=255)
    cpx = core.load()

    def is_bg(x: int, y: int) -> bool:
        if cpx[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        # Cool bluish-white studio backdrop (b > r + 2, high lum)
        if lum >= 210 and b >= r + 2 and sat <= 26:
            return True
        if lum >= 235 and sat <= 14:
            return True
        return False

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_bg(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)

    # Seed left/right arm-to-waist studio gaps & inter-knee gap
    for gx, gy in [(0.34, 0.50), (0.69, 0.50), (0.53, 0.94)]:
        for dy in range(-32, 33, 4):
            for dx in range(-22, 23, 4):
                sx, sy = int(w * gx) + dx, int(h * gy) + dy
                if 0 <= sx < w and 0 <= sy < h:
                    r, g, b = px[sx, sy]
                    if (r + g + b) / 3.0 >= 210 and b >= r + 2:
                        seed(sx, sy)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_bg(nx, ny):
                        bg[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=6)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.01, color=1.07, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Avillia Batik 2x cutout {out_path.name}: {out.size}")
    return out


def cutout_avillia_adat(src_path: Path, out_path: Path, target_h: int = 3600) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    crop = full.crop((int(fw * 0.14), 0, int(fw * 0.86), fh))
    work_h = 2100
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Tight interior core strictly inside face, neck/chest, and black skirt (zero overhang on right shadow wall!)
    core = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(core)
    cd.ellipse([int(w * 0.42), int(h * 0.28), int(w * 0.58), int(h * 0.38)], fill=255)
    cd.polygon([
        (int(w * 0.42), int(h * 0.42)),
        (int(w * 0.56), int(h * 0.42)),
        (int(w * 0.62), int(h * 0.52)),
        (int(w * 0.60), int(h * 0.74)),
        (int(w * 0.62), h),
        (int(w * 0.32), h),
        (int(w * 0.34), int(h * 0.72)),
        (int(w * 0.34), int(h * 0.52)),
    ], fill=255)
    cpx = core.load()

    def is_studio_wall(x: int, y: int) -> bool:
        if cpx[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        xf, yf = x / w, y / h
        # Cleanly remove warm-shadowed studio wall behind her lower-right side beside jet-black satin skirt
        if xf > 0.64 and yf > 0.44:
            if lum >= 165 and sat <= 30 and (g - b) < 30 and (r - g) <= 10:
                return True
        if xf > 0.62 and yf > 0.68:
            if lum >= 130 and sat <= 36:
                return True
        # Keep dark hair, black lace/gown, dark gold embroidery
        if lum < 175:
            return False
        # Keep vivid lime-yellow janur crown & hanging tassels (g - b >= 24 or r - b >= 24) and warm skin
        if (g - b) >= 24 or (r - b) >= 24:
            return False
        # Pale warm-neutral studio wall: RGB ~(225..238, 223..236, 210..226), sat <= 21, lum >= 190
        if lum >= 190 and sat <= 22:
            return True
        return False

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_studio_wall(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in range(0, int(w * 0.22)):
        seed(x, h - 1)
    for x in range(int(w * 0.76), w):
        seed(x, h - 1)

    # Seed ALL enclosed studio wall triangles inside the woven janur crown & between hanging tassels & arms!
    for y in range(0, int(h * 0.72), 4):
        for x in range(int(w * 0.14), int(w * 0.86), 4):
            if cpx[x, y] == 0:
                r, g, b = px[x, y]
                lum = (r + g + b) / 3.0
                sat = max(r, g, b) - min(r, g, b)
                if lum >= 205 and sat <= 18 and (g - b) < 20 and (r - b) < 20:
                    seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_studio_wall(nx, ny):
                        bg[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0

    # Bridge 1px breaks on delicate janur strands before largest-component cleanup
    ab = alpha.filter(ImageFilter.MaxFilter(3))
    abpx = ab.load()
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

    clean_a = clean_a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.9))
    rgba = im.convert("RGBA")
    rgba.putalpha(clean_a)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=6)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.06, brightness=1.01, color=1.06, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Avillia Adat 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = cutout_avillia_batik(SRC_DIR / "Foto Full Body_Avillia Yufensi Ngagalan.png", OUT_DIR / "avillia_batik.png")
    p_adat = cutout_avillia_adat(SRC_DIR / "Half Body_Avillia Yufensi Ngagalan.JPG", OUT_DIR / "avillia_adat.png")

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 1050
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_avillia_cutouts.jpg", quality=93)
    print("Saved QA:", scratch / "qa_avillia_cutouts.jpg")
