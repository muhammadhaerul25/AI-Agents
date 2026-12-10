"""
Generate crisp 2x Ultra-HD studio cutouts for Fiki Andriansah (10 East Java):
  - fiki_batik.png : Clean 3/4-body red-screen cutout from Batik Full Body - Fiki Andriansah.png (yellow-green East Java Batik)
  - fiki_adat.png  : Clean 3/4-body grey-studio cutout from Half Body - Fiki Andriansah.png (black Beskap + Udheng & Jarik East Java)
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


def cutout_fiki_batik(src_path: Path, out_path: Path, target_h: int = 3200) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    # Clean 3/4-body crop (above head down to upper-mid thighs black trousers)
    crop = full.crop((int(fw * 0.22), int(fh * 0.08), int(fw * 0.74), int(fh * 0.72)))
    work_h = 1850
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Tiny center-chest core only (yellow-green Batik completely seals internal red flower motifs from flood-fill!)
    core = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(core)
    cd.rectangle([int(w * 0.46), int(h * 0.26), int(w * 0.57), int(h * 0.56)], fill=255)
    cpx = core.load()

    def is_red_screen(x: int, y: int) -> bool:
        if cpx[x, y] > 0:
            return False
        r, g, b = px[x, y]
        # Vivid uniform red studio backdrop: R >> G and R >> B, with G ~ B (not warm yellow/peach!)
        if r >= 135 and (r - g) >= 75 and (r - b) >= 75 and abs(g - b) <= 32:
            return True
        return False

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_red_screen(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)

    # Seed elbow gaps & inter-leg red triangle!
    for gx, gy in [(0.31, 0.48), (0.68, 0.48), (0.50, 0.92)]:
        for dy in range(-40, 41, 4):
            for dx in range(-28, 29, 4):
                sx, sy = int(w * gx) + dx, int(h * gy) + dy
                if 0 <= sx < w and 0 <= sy < h and cpx[sx, sy] == 0:
                    r, g, b = px[sx, sy]
                    if r >= 160 and (r - g) >= 90 and (r - b) >= 90:
                        seed(sx, sy)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_red_screen(nx, ny):
                        bg[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0

    # Slightly stronger 3px erosion + edge decontamination to remove 100% of red backdrop spill along yellow shirt & dark hair!
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=238, search_r=8)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.01, color=1.05, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Fiki Batik 2x cutout {out_path.name}: {out.size}")
    return out


def cutout_fiki_adat(src_path: Path, out_path: Path, target_h: int = 3200) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    crop = full.crop((int(fw * 0.10), int(fh * 0.10), int(fw * 0.88), fh))
    work_h = 1850
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Tiny interior core strictly for silver Beskap buttons (black jacket, warm skin & red udheng/jarik never match grey!)
    core = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(core)
    cd.rectangle([int(w * 0.44), int(h * 0.40), int(w * 0.56), int(h * 0.80)], fill=255)
    cpx = core.load()

    def is_grey_studio(x: int, y: int) -> bool:
        if cpx[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        # Keep dark Beskap jacket, hair, udheng & warm skin/red jarik
        if lum < 118:
            return False
        if (r - b) >= 16 or (g - b) >= 10:
            return False
        # Mottled cool/neutral grey studio backdrop (lum 120..225, low sat <= 19, r - b <= 14)
        if sat <= 19 and (r - b) <= 14:
            return True
        return False

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_grey_studio(sx, sy):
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
    for x in range(int(w * 0.78), w):
        seed(x, h - 1)

    # Seed BOTH left & right arm-to-torso grey triangle gaps!
    for gx, gy in [(0.24, 0.58), (0.76, 0.68)]:
        for dy in range(-45, 46, 4):
            for dx in range(-22, 23, 4):
                sx, sy = int(w * gx) + dx, int(h * gy) + dy
                if 0 <= sx < w and 0 <= sy < h and cpx[sx, sy] == 0:
                    r, g, b = px[sx, sy]
                    if (r + g + b) / 3.0 >= 130 and (max(r, g, b) - min(r, g, b)) <= 19:
                        seed(sx, sy)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_grey_studio(nx, ny):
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
        contrast=1.05, brightness=1.01, color=1.06, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Fiki Adat 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = cutout_fiki_batik(SRC_DIR / "Batik Full Body - Fiki Andriansah.png", OUT_DIR / "fiki_batik.png")
    p_adat = cutout_fiki_adat(SRC_DIR / "Half Body - Fiki Andriansah.png", OUT_DIR / "fiki_adat.png")

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 1050
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_fiki_cutouts.jpg", quality=93)
    print("Saved QA:", scratch / "qa_fiki_cutouts.jpg")
