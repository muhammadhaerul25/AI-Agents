"""
Generate crisp 2x Ultra-HD cutouts for Khodijah (South Sulawesi — Borassus flabellifer):
  - khodijah_batik.png : Clean cutout from FOTO BATIK DJ NEW.jpeg (pure white studio + inner sleeve/scarf pocket)
  - khodijah_adat.png  : Clean cutout from HALF BODY fix Recommended .JPG (Maroon Baju Bodo + Bando emas + Lipa' Sabbe)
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


def cutout_khodijah_batik(src_path: Path, out_path: Path, target_h: int = 3320) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    work_h = 2000
    im = im.resize((int(im.width * work_h / im.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Protect ONLY strictly interior pale details (face, acrylic glasses, silver brooch, inner white tenun weave)
    protect = Image.new("L", (w, h), 0)
    poly = [
        (0.42, 0.21), (0.52, 0.21), (0.55, 0.30), (0.54, 0.36),
        (0.62, 0.45), (0.64, 0.65), (0.60, 0.97), (0.23, 0.97),
        (0.24, 0.65), (0.28, 0.45), (0.40, 0.40), (0.41, 0.34), (0.39, 0.26),
    ]
    ImageDraw.Draw(protect).polygon([(int(fx * w), int(fy * h)) for fx, fy in poly], fill=255)
    pr_px = protect.load()

    def is_white_studio(x: int, y: int) -> bool:
        if pr_px[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        chroma = max(r, g, b) - min(r, g, b)
        return lum >= 232 and chroma <= 18

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_white_studio(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in list(range(0, int(w * 0.20))) + list(range(int(w * 0.72), w)):
        seed(x, h - 1)

    # Seed enclosed pure-white triangular pocket between dangling left tenun scarf and sleeve elbow
    for y in range(int(h * 0.73), int(h * 0.85), 3):
        for x in range(int(w * 0.72), int(w * 0.84), 3):
            r, g, b = px[x, y]
            if (r + g + b) / 3.0 >= 242 and (max(r, g, b) - min(r, g, b)) <= 12:
                visited[y * w + x] = 1
                bg_mask[y * w + x] = 1
                q.append((x, y))

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_white_studio(nx, ny):
                        bg_mask[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x]:
                apx[x, y] = 0
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))

    # Strip small disconnected white-studio dust specks cleanly
    apx = alpha.load()
    seen = bytearray(w * h)
    for sy in range(h):
        for sx in range(w):
            i0 = sy * w + sx
            if not seen[i0] and apx[sx, sy] > 24:
                comp = []
                cq = deque([(sx, sy)])
                seen[i0] = 1
                while cq:
                    cx0, cy0 = cq.popleft()
                    comp.append((cx0, cy0))
                    for nx, ny in ((cx0 - 1, cy0), (cx0 + 1, cy0), (cx0, cy0 - 1), (cx0, cy0 + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            ni = ny * w + nx
                            if not seen[ni] and apx[nx, ny] > 24:
                                seen[ni] = 1
                                cq.append((nx, ny))
                if len(comp) < 1500:
                    for cx0, cy0 in comp:
                        apx[cx0, cy0] = 0

    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)
    alpha_up = alpha if not bb else alpha.crop(bb)
    rgb_enh = enhance_studio_portrait(rgba, target_h=target_h, color=1.04, contrast=1.04, clarity_pct=46)
    alpha_up = alpha_up.resize(rgb_enh.size, Image.Resampling.LANCZOS)
    out_rgba = rgb_enh.convert("RGBA")
    out_rgba.putalpha(alpha_up)
    out_rgba = decontaminate_cutout_edges(out_rgba, core_alpha=232, search_r=5)
    out_rgba.save(out_path, "PNG")
    return out_rgba


def cutout_khodijah_adat(src_path: Path, out_path: Path, target_h: int = 3350) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    # Crop tightly around Khodijah from crown top down to flowing Lipa' Sabbe skirt (zero red side blocks / concrete floor)
    im = im.crop((int(im.width * 0.22), int(im.height * 0.25), int(im.width * 0.72), int(im.height * 0.785)))
    work_h = 2000
    im = im.resize((int(im.width * work_h / im.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Protect strictly interior hijab, face, pearls, gold medallions, and blue/gold Lipa' Sabbe skirt stripes
    core_protect = Image.new("L", (w, h), 0)
    core_poly = [
        (0.56, 0.16), (0.63, 0.20), (0.65, 0.30), (0.64, 0.38),
        (0.81, 0.45), (0.82, 0.65), (0.87, 0.99), (0.38, 0.99),
        (0.39, 0.72), (0.44, 0.45), (0.50, 0.35), (0.49, 0.22),
    ]
    ImageDraw.Draw(core_protect).polygon([(int(fx * w), int(fy * h)) for fx, fy in core_poly], fill=255)
    # Protect exact white/pink floral cluster on right side of hijab
    ImageDraw.Draw(core_protect).ellipse([int(w * 0.63), int(h * 0.20), int(w * 0.73), int(h * 0.31)], fill=255)
    cp_px = core_protect.load()

    def is_slate_wall(x: int, y: int) -> bool:
        if cp_px[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        # Matte charcoal-slate studio wall consistently has B >= R + 4, G >= R - 2, low-to-mid lum,
        # cleanly separating from warm maroon (R > B + 18), gold (R > B + 25), skin, & pink roses.
        return (b >= r + 4) and (g >= r - 2) and (lum <= 122)

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_slate_wall(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in list(range(0, int(w * 0.36))) + list(range(int(w * 0.94), w)):
        seed(x, h - 1)

    # Seed slate wall pockets between golden Bando crown spikes
    for y in range(int(h * 0.04), int(h * 0.23), 3):
        for x in range(int(w * 0.34), int(w * 0.76), 3):
            r, g, b = px[x, y]
            if (b >= r + 10) and (g >= r) and ((r + g + b) / 3.0 <= 115):
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_slate_wall(nx, ny):
                        bg_mask[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x]:
                apx[x, y] = 0
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))

    # Strip tiny stray wall pixels cleanly
    apx = alpha.load()
    seen = bytearray(w * h)
    for sy in range(h):
        for sx in range(w):
            i0 = sy * w + sx
            if not seen[i0] and apx[sx, sy] > 24:
                comp = []
                cq = deque([(sx, sy)])
                seen[i0] = 1
                while cq:
                    cx0, cy0 = cq.popleft()
                    comp.append((cx0, cy0))
                    for nx, ny in ((cx0 - 1, cy0), (cx0 + 1, cy0), (cx0, cy0 - 1), (cx0, cy0 + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            ni = ny * w + nx
                            if not seen[ni] and apx[nx, ny] > 24:
                                seen[ni] = 1
                                cq.append((nx, ny))
                if len(comp) < 1200:
                    for cx0, cy0 in comp:
                        apx[cx0, cy0] = 0

    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)
    alpha_up = alpha if not bb else alpha.crop(bb)
    rgb_enh = enhance_studio_portrait(rgba, target_h=target_h, color=1.06, contrast=1.05, clarity_pct=50)
    alpha_up = alpha_up.resize(rgb_enh.size, Image.Resampling.LANCZOS)
    out_rgba = rgb_enh.convert("RGBA")
    out_rgba.putalpha(alpha_up)
    out_rgba = decontaminate_cutout_edges(out_rgba, core_alpha=230, search_r=5)
    out_rgba.save(out_path, "PNG")
    return out_rgba


def main():
    p_batik = cutout_khodijah_batik(SRC_DIR / "FOTO BATIK DJ NEW.jpeg", OUT_DIR / "khodijah_batik.png")
    p_adat = cutout_khodijah_adat(SRC_DIR / "FOTO FULL BODY_7697.JPG", OUT_DIR / "khodijah_adat.png")
    print(f"Khodijah cutouts saved cleanly: Batik {p_batik.size}, Adat {p_adat.size}")

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\66476a22-719b-4e48-86f1-82575fbd8cd1\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    qa = Image.new("RGBA", (2200, 1450), (14, 34, 56, 255))
    for i, fg in enumerate((p_batik, p_adat)):
        r = 1380 / fg.height
        sm = fg.resize((int(fg.width * r), 1380), Image.Resampling.LANCZOS)
        qa.alpha_composite(sm, (550 + i * 1100 - sm.width // 2, 1430 - sm.height))
    qa.convert("RGB").save(scratch / "qa_khodijah_cutouts.jpg", quality=94)
    print("Saved QA:", scratch / "qa_khodijah_cutouts.jpg")


if __name__ == "__main__":
    main()
