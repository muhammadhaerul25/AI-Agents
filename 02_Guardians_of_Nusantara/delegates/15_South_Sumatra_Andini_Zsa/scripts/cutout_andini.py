"""
Generate crisp 2x Ultra-HD studio cutouts for Andini Zsa (15 South Sumatra):
  - andini_batik.png : Clean 3/4-body cutout from DSC00018 (1).JPG (cream-navy Batik Palembang + indigo jumputan skirt)
  - andini_adat.png  : Clean 3/4-body cutout from DSC00026.JPG (crimson-gold Aesan Paksangko + Songket Palembang + golden crown)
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


def _keep_largest_fg_component(bg: bytearray, w: int, h: int) -> bytearray:
    visited = bytearray(w * h)
    best_comp = []
    for sy in range(h):
        off = sy * w
        for sx in range(w):
            idx = off + sx
            if not bg[idx] and not visited[idx]:
                comp = []
                q = deque([(sx, sy)])
                visited[idx] = 1
                while q:
                    x, y = q.popleft()
                    comp.append(y * w + x)
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if not bg[nidx] and not visited[nidx]:
                                visited[nidx] = 1
                                q.append((nx, ny))
                if len(comp) > len(best_comp):
                    best_comp = comp
    new_bg = bytearray([1] * (w * h))
    for idx in best_comp:
        new_bg[idx] = 0
    return new_bg


def cutout_andini_batik(src_path: Path, out_path: Path, target_h: int = 3350) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    # Clean 3/4-body crop (above hair down into deep indigo Palembang skirt, y=0.08..0.82)
    crop = full.crop((int(fw * 0.14), int(fh * 0.08), int(fw * 0.86), int(fh * 0.82)))
    work_h = 2000
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    def is_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        # Cool light-grey studio sweep (b >= r - 2, sat <= 13, lum >= 186); her cream sleeves are warm (r > b + 4)!
        if lum >= 186 and sat <= 13 and (b - r) >= -1:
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
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in range(0, int(w * 0.25)):
        seed(x, h - 1)
    for x in range(int(w * 0.75), w):
        seed(x, h - 1)

    # Seed the two light-grey studio gaps inside her bent elbows (left & right waist gaps)
    for gx, gy in [(0.34, 0.56), (0.68, 0.56)]:
        for dy in range(-45, 46, 4):
            for dx in range(-30, 31, 4):
                sx, sy = int(w * gx) + dx, int(h * gy) + dy
                if 0 <= sx < w and 0 <= sy < h and is_bg(sx, sy):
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

    bg = _keep_largest_fg_component(bg, w, h)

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

    rgba = decontaminate_cutout_edges(rgba, core_alpha=235, search_r=7)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.01, color=1.06, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Andini Batik 2x cutout {out_path.name}: {out.size}")
    return out


def cutout_andini_adat(src_path: Path, out_path: Path, target_h: int = 3500) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    # Clean 3/4-body crop (above golden Aesan Paksangko cempaka sprigs down through Songket Palembang skirt, y=0.05..0.82)
    crop = full.crop((int(fw * 0.14), int(fh * 0.05), int(fw * 0.86), int(fh * 0.82)))
    work_h = 2050
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    def is_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        # Cool light-grey studio sweep (sat <= 15, b >= r - 2, lum >= 182) — gold crown/red cape/orange songket are all super warm (r >> b)!
        if lum >= 182 and sat <= 15 and (b - r) >= -2:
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
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in range(0, int(w * 0.25)):
        seed(x, h - 1)
    for x in range(int(w * 0.75), w):
        seed(x, h - 1)

    # Seed interior gaps inside the delicate golden cempaka crown filigree & bent elbows!
    for y in range(0, int(h * 0.30), 4):
        for x in range(int(w * 0.12), int(w * 0.88), 4):
            r, g, b = px[x, y]
            if (r + g + b) / 3.0 >= 200 and (max(r, g, b) - min(r, g, b)) <= 12 and (b - r) >= -1:
                seed(x, y)
    for gx, gy in [(0.34, 0.56), (0.68, 0.56)]:
        for dy in range(-50, 51, 4):
            for dx in range(-32, 33, 4):
                sx, sy = int(w * gx) + dx, int(h * gy) + dy
                if 0 <= sx < w and 0 <= sy < h and is_bg(sx, sy):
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

    # Strip tiny disconnected background dust specks ONLY below y=0.30 (preserve delicate floating crown cempaka sprigs above y=0.30!)
    visited_fg = bytearray(w * h)
    for sy in range(int(h * 0.30), h):
        off = sy * w
        for sx in range(w):
            idx = off + sx
            if not bg[idx] and not visited_fg[idx]:
                comp = []
                cq = deque([(sx, sy)])
                visited_fg[idx] = 1
                while cq:
                    cx, cy = cq.popleft()
                    comp.append(cy * w + cx)
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if not bg[nidx] and not visited_fg[nidx]:
                                visited_fg[nidx] = 1
                                cq.append((nx, ny))
                if len(comp) < 2500:
                    for cidx in comp:
                        bg[cidx] = 1

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=230, search_r=6)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.01, color=1.06, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Andini Adat 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = cutout_andini_batik(SRC_DIR / "DSC00018 (1).JPG", OUT_DIR / "andini_batik.png")
    p_adat = cutout_andini_adat(SRC_DIR / "DSC00026.JPG", OUT_DIR / "andini_adat.png")

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 1050
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_andini_cutouts.jpg", quality=93)
    print("Saved QA:", scratch / "qa_andini_cutouts.jpg")
