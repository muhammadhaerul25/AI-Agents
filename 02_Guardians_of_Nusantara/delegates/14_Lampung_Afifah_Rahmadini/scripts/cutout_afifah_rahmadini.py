"""
Generate crisp 2x Ultra-HD studio cutouts for Afifah Rahmadini (07 Lampung):
  - afifah_batik.png : Studio Portrait in Traditional Batik.png (slate-blue backdrop + elbow pockets + 2x enhance)
  - afifah_adat.png  : _MG_2731.JPG (EXIF upright 4160x6240 DSLR -> 3400px native Siger & Baju Kurung + Tapis skirt)
"""

from collections import deque
import sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageOps

DELEGATE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DELEGATE_DIR.parents[1] / "shared" / "scripts"))
from portrait_quality import decontaminate_cutout_edges, enhance_studio_portrait  # noqa: E402

SRC_DIR = DELEGATE_DIR / "raw"
OUT_DIR = DELEGATE_DIR / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _bilinear_studio_flood(
    im: Image.Image,
    is_bg_fn,
    seed_bottom_corners: float = 0.25,
    interior_boxes: list[tuple[float, float, float, float, int]] | None = None,
    interior_check_fn=None,
) -> Image.Image:
    """Shared edge-connected + bilinear studio flood-fill returning soft anti-aliased RGBA cutout."""
    w, h = im.size
    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_bg_fn(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in range(0, int(w * seed_bottom_corners)):
        seed(x, h - 1)
    for x in range(int(w * (1.0 - seed_bottom_corners)), w):
        seed(x, h - 1)

    if interior_boxes and interior_check_fn:
        for xf0, yf0, xf1, yf1, step in interior_boxes:
            for y in range(int(h * yf0), int(h * yf1), step):
                for x in range(int(w * xf0), int(w * xf1), step):
                    if interior_check_fn(x, y):
                        seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_bg_fn(nx, ny):
                        bg_mask[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x]:
                apx[x, y] = 0

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.25))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    return rgba.crop(bb) if bb else rgba


def _row_edge_profile(px, w: int, h: int):
    left_bg, right_bg = [], []
    for y in range(h):
        lr = sum(px[x, y][0] for x in range(4, 12)) / 8.0
        lg = sum(px[x, y][1] for x in range(4, 12)) / 8.0
        lb = sum(px[x, y][2] for x in range(4, 12)) / 8.0
        rr = sum(px[x, y][0] for x in range(w - 12, w - 4)) / 8.0
        rg = sum(px[x, y][1] for x in range(w - 12, w - 4)) / 8.0
        rb = sum(px[x, y][2] for x in range(w - 12, w - 4)) / 8.0
        left_bg.append((lr, lg, lb))
        right_bg.append((rr, rg, rb))
    return left_bg, right_bg


def cutout_afifah_batik(src_path: Path, out_path: Path) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    # Crop slightly above bottom hem smudge & top blank gray wall
    im = im.crop((0, int(im.height * 0.22), im.width, int(im.height * 0.992)))
    work_h = 1850
    im = im.resize((int(im.width * work_h / im.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()
    left_bg, right_bg = _row_edge_profile(px, w, h)

    def is_slate_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        t = x / (w - 1)
        lr, lg, lb = left_bg[y]
        rr, rg, rb = right_bg[y]
        er = lr * (1 - t) + rr * t
        eg = lg * (1 - t) + rg * t
        eb = lb * (1 - t) + rb * t
        d = max(abs(r - er), abs(g - eg), abs(b - eb))
        is_cool_slate = (b >= g + 7) and (g >= r + 7) and (58 <= r <= 155) and (b <= 185)
        return is_cool_slate and d <= 52

    def is_elbow_slate(x: int, y: int) -> bool:
        return all(
            (px[x + dx, y + dy][2] - px[x + dx, y + dy][1] >= 14)
            and (px[x + dx, y + dy][1] - px[x + dx, y + dy][0] >= 14)
            and (86 <= px[x + dx, y + dy][0] <= 125)
            for dx in (-3, 0, 3) for dy in (-3, 0, 3)
        )

    rgba = _bilinear_studio_flood(
        im,
        is_bg_fn=is_slate_bg,
        seed_bottom_corners=0.22,
        interior_boxes=[(0.22, 0.55, 0.78, 0.86, 3)],
        interior_check_fn=is_elbow_slate,
    )
    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=5)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=3300,
        contrast=1.05, brightness=1.01, color=1.04, clarity_pct=44,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved enhanced 2x cutout {out_path.name}: {out.size}")
    return out


def cutout_afifah_adat(src_path: Path, out_path: Path) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    # Preserve gold Tapis skirt cleanly while excluding bottom studio floor margin
    im = im.crop((0, 0, im.width, int(im.height * 0.965)))
    work_h = 3400
    im = im.resize((int(im.width * work_h / im.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()
    left_bg, right_bg = _row_edge_profile(px, w, h)

    def is_neutral_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        t = x / (w - 1)
        lr, lg, lb = left_bg[y]
        rr, rg, rb = right_bg[y]
        er = lr * (1 - t) + rr * t
        eg = lg * (1 - t) + rg * t
        eb = lb * (1 - t) + rb * t
        d = max(abs(r - er), abs(g - eg), abs(b - eb))
        sat = max(r, g, b) - min(r, g, b)
        lum = (r + g + b) / 3.0
        # Studio backdrop is neutral light gray; protect bright white lace sleeves & warm gold Siger jewels
        return (d <= 22 and sat <= 14 and lum >= 166 and (r - b) <= 6)

    def is_enclosed_gray(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        sat = max(r, g, b) - min(r, g, b)
        lum = (r + g + b) / 3.0
        if not (sat <= 12 and 136 <= lum <= 220 and (r - b) <= 4):
            return False
        # Must agree over a 5px square so silver rhinestones in Siger are never touched
        return all(
            (max(px[x + dx, y + dy]) - min(px[x + dx, y + dy]) <= 12) and (136 <= sum(px[x + dx, y + dy]) / 3.0 <= 220)
            for dx in (-2, 0, 2) for dy in (-2, 0, 2)
        )

    rgba = _bilinear_studio_flood(
        im,
        is_bg_fn=is_neutral_bg,
        seed_bottom_corners=0.25,
        interior_boxes=[
            (0.24, 0.04, 0.76, 0.215, 2), # Strictly upper Siger Lampung open arches (never touch solid band/jewel or face/eyes!)
            (0.20, 0.44, 0.80, 0.68, 3),  # Enclosed spaces inside bent elbows
            (0.75, 0.92, 0.99, 0.99, 4),  # Clear any isolated floor corner smudge
        ],
        interior_check_fn=is_enclosed_gray,
    )
    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=6)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=rgba.height,
        contrast=1.04, brightness=1.01, color=1.04, clarity_pct=36,
    )
    out = clean_rgb.convert("RGBA")
    out.putalpha(rgba.split()[3])
    out.save(out_path, "PNG")
    print(f"Saved enhanced 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = cutout_afifah_batik(SRC_DIR / "Studio Portrait in Traditional Batik.png", OUT_DIR / "afifah_batik.png")
    p_adat = cutout_afifah_adat(SRC_DIR / "_MG_2731.JPG", OUT_DIR / "afifah_adat.png")

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\66476a22-719b-4e48-86f1-82575fbd8cd1\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 950
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_afifah_cutouts.jpg", quality=94)
    print("Saved QA:", scratch / "qa_afifah_cutouts.jpg")
