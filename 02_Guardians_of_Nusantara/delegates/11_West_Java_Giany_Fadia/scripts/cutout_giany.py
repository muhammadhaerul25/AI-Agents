"""
Generate crisp 2x Ultra-HD studio cutouts for Giany Fadia (11 West Java):
  - giany_batik.png : Clean half/3/4-body cutout from Half Body Depan - Batik Giany.JPG (cream-navy Batik Sunda kebaya + white trousers)
  - giany_adat.png  : Clean 3/4-body cutout from Full Body Depan - Baju Adat Giany.png (emerald-gold Tari Merak Sunda + golden Siger crown)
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


def cutout_giany_batik(src_path: Path, out_path: Path, target_h: int = 3300) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    # Trim cleanly around Giany's Batik kebaya (stop right at lower scalloped kebaya hem y=0.96 so pure white pants don't look floating!)
    crop = full.crop((int(fw * 0.08), int(fh * 0.03), int(fw * 0.92), int(fh * 0.99)))
    work_h = 2000
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Protect ONLY the bottom center white trouser band strictly inside the scalloped kebaya hem (x=0.22..0.78, y=0.92..1.00)
    core = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(core)
    cd.rectangle([int(w * 0.25), int(h * 0.93), int(w * 0.77), h], fill=255)
    cpx = core.load()

    def is_white_bg(x: int, y: int) -> bool:
        if cpx[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        # Pure studio white (#FFFFFF, lum >= 242, sat <= 9) — hijab & cream kebaya are warm (r - b >= 14)
        if lum >= 242 and sat <= 9:
            return True
        return False

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_white_bg(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in range(0, int(w * 0.20)):
        seed(x, h - 1)
    for x in range(int(w * 0.80), w):
        seed(x, h - 1)

    # Seed the two small pure-white gaps inside her left & right bent elbows (x~0.25 & x~0.75, y~0.68)
    for gx, gy in [(0.26, 0.67), (0.74, 0.67)]:
        for dy in range(-36, 37, 4):
            for dx in range(-24, 25, 4):
                sx, sy = int(w * gx) + dx, int(h * gy) + dy
                if 0 <= sx < w and 0 <= sy < h:
                    r, g, b = px[sx, sy]
                    if (r + g + b) / 3.0 >= 244 and (max(r, g, b) - min(r, g, b)) <= 8:
                        seed(sx, sy)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_white_bg(nx, ny):
                        bg[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.9))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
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
    print(f"Saved Giany Batik 2x cutout {out_path.name}: {out.size}")
    return out


def cutout_giany_adat(src_path: Path, out_path: Path, target_h: int = 3500) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    # Clean 3/4-body crop (above golden Merak Siger crown down to emerald peacock skirt above bare feet, y=0.04..0.88)
    crop = full.crop((int(fw * 0.06), int(fh * 0.04), int(fw * 0.94), int(fh * 0.88)))
    work_h = 2000
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    def is_white_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        # Pure solid white studio backdrop (lum >= 238, sat <= 14)
        return lum >= 238 and sat <= 14

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_white_bg(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)

    # Seed any small pure-white gaps inside translucent peacock cape mesh beside her elbows!
    for y in range(int(h * 0.42), int(h * 0.72), 4):
        for x in range(int(w * 0.18), int(w * 0.82), 4):
            r, g, b = px[x, y]
            if (r + g + b) / 3.0 >= 244 and (max(r, g, b) - min(r, g, b)) <= 8:
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_white_bg(nx, ny):
                        bg[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.9))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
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
    print(f"Saved Giany Adat 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = cutout_giany_batik(SRC_DIR / "Half Body Depan - Batik Giany.JPG", OUT_DIR / "giany_batik.png")
    p_adat = cutout_giany_adat(SRC_DIR / "Full Body Depan - Baju Adat Giany.png", OUT_DIR / "giany_adat.png")

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 1050
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_giany_cutouts.jpg", quality=93)
    print("Saved QA:", scratch / "qa_giany_cutouts.jpg")
