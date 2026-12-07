"""
Generate crisp edge-anti-aliased studio cutouts for Muhammad Haerul (Sulawesi Barat):
  - haerul_batik.png : Clean 3/4 cutout from Batik3.png (neutral lavender-gray studio fill preserving blue/white stripes)
  - haerul_adat.png  : Clean 3/4 cutout from Baju Adat - Formal.png (neutral gray studio fill + clean sarong crop)
"""

from collections import deque
import sys
from pathlib import Path
from PIL import Image, ImageFilter

DELEGATE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DELEGATE_DIR.parents[1] / "shared" / "scripts"))
from portrait_quality import chroma_denoise, decontaminate_cutout_edges, enhance_studio_portrait  # noqa: E402

SRC_DIR = DELEGATE_DIR / "raw"
OUT_DIR = DELEGATE_DIR / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def cutout_white_bg_batik(src_path: Path, out_path: Path, crop_bottom_ratio: float = 0.86, max_h: int = 1900) -> Image.Image:
    im = Image.open(src_path).convert("RGB")
    if crop_bottom_ratio < 1.0:
        im = im.crop((0, 0, im.width, int(im.height * crop_bottom_ratio)))
    if im.height > max_h:
        ratio = max_h / im.height
        im = im.resize((int(im.width * ratio), max_h), Image.Resampling.LANCZOS)

    w, h = im.size
    px = im.load()

    def is_white_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        return r >= 232 and g >= 232 and b >= 232 and (max(r, g, b) - min(r, g, b)) <= 18

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_white_bg(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    # Seed any enclosed solid pure-white pockets inside bent elbows (never touches thin 3px shirt stripes!)
    for y in range(int(h * 0.30), int(h * 0.65), 4):
        for x in range(int(w * 0.50), int(w * 0.80), 4):
            if all(px[x + dx, y + dy][0] >= 245 and px[x + dx, y + dy][1] >= 245 and px[x + dx, y + dy][2] >= 245
                   for dx in (-4, 0, 4) for dy in (-4, 0, 4)):
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_white_bg(nx, ny):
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
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    # Remove studio white rim halo, then upgrade to crisp 2x Ultra-HD studio quality (contrast + clarity)
    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=5)
    target_h = 3350
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.06, brightness=0.99, color=1.05, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    rgba = clean_rgb.convert("RGBA")
    rgba.putalpha(up_alpha)
    rgba.save(out_path, "PNG")
    print(f"Saved enhanced 2x cutout {out_path.name}: {rgba.size}")
    return rgba


def cutout_gray_studio_adat(src_path: Path, out_path: Path, crop_bottom_ratio: float = 0.785, scale_h: int = 1800) -> Image.Image:
    im_orig = Image.open(src_path).convert("RGB")
    # Crop neatly across mid/lower Lipa' Sabbe sarong (before bare feet / black trouser cuffs)
    im = im_orig.crop((0, 0, im_orig.width, int(im_orig.height * crop_bottom_ratio)))
    ratio = scale_h / im.height
    im = im.resize((int(im.width * ratio), scale_h), Image.Resampling.LANCZOS)

    w, h = im.size
    px = im.load()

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

    def is_studio_bg(x: int, y: int) -> bool:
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
        # Entire studio backdrop is neutral lavender-gray (b > r > g) from 68 (vignette corners) to 188 (center lightspot)
        is_lavender_gray = (b >= g + 3) and (r >= g + 1) and (b - r <= 16) and (sat <= 22) and (66 <= lum <= 195)
        return is_lavender_gray or (d <= 22 and sat <= 20 and 66 <= lum <= 195 and (r - b) <= 4)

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
    for x in range(0, int(w * 0.28)):
        seed(x, h - 1)
    for x in range(int(w * 0.72), w):
        seed(x, h - 1)
    # Seed any small enclosed gray pocket inside bent elbows
    for y in range(int(h * 0.42), int(h * 0.68), 3):
        for x in range(int(w * 0.55), int(w * 0.82), 3):
            if all(is_studio_bg(x + dx, y + dy) for dx in (-3, 0, 3) for dy in (-3, 0, 3)):
                seed(x, y)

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

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.1))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    # Remove dark-gray studio edge rim, then progressive-upscale + sharpen to native 2x Ultra-HD (~3400px)
    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=5)
    target_h = 3400
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.03, color=1.05, clarity_pct=52,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    rgba = clean_rgb.convert("RGBA")
    rgba.putalpha(up_alpha)
    rgba.save(out_path, "PNG")
    print(f"Saved enhanced 2x cutout {out_path.name}: {rgba.size}")
    return rgba


def cutout_gray_studio_batik(src_path: Path, out_path: Path, crop_bottom_ratio: float = 0.78, scale_h: int = 1800) -> Image.Image:
    """Clean 3/4 studio cutout for Batik3.png (lavender-gray studio backdrop, preserving crisp blue/white shirt stripes)."""
    im_orig = Image.open(src_path).convert("RGB")
    im = im_orig.crop((0, 0, im_orig.width, int(im_orig.height * crop_bottom_ratio)))
    ratio = scale_h / im.height
    im = im.resize((int(im.width * ratio), scale_h), Image.Resampling.LANCZOS)

    w, h = im.size
    px = im.load()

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

    def is_studio_bg(x: int, y: int) -> bool:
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
        # Neutral lavender-gray studio backdrop (never touches cobalt-blue shirt, bright white stripes, or skin!)
        is_lavender_gray = (b >= g + 2) and (r >= g - 2) and (b - r <= 18) and (sat <= 24) and (72 <= lum <= 198)
        return is_lavender_gray or (d <= 24 and sat <= 22 and 72 <= lum <= 198 and (r - b) <= 4)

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
        seed(x, h - 1)  # Safe: jet-black trousers never match studio gray, clears gap between legs too!
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    # Seed any enclosed studio-gray pockets inside bent arms (requiring 7x7 uniform gray block so thin white stripes are 100% safe!)
    for y in range(int(h * 0.38), int(h * 0.72), 3):
        for x in range(int(w * 0.30), int(w * 0.72), 3):
            if all(is_studio_bg(x + dx, y + dy) for dx in (-4, 0, 4) for dy in (-4, 0, 4)):
                seed(x, y)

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

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=5)
    target_h = 3350
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.02, color=1.05, clarity_pct=48,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    rgba = clean_rgb.convert("RGBA")
    rgba.putalpha(up_alpha)
    rgba.save(out_path, "PNG")
    print(f"Saved enhanced 2x cutout {out_path.name}: {rgba.size}")
    return rgba


if __name__ == "__main__":
    p_batik = cutout_gray_studio_batik(SRC_DIR / "Batik3.png", OUT_DIR / "haerul_batik.png", crop_bottom_ratio=0.78)
    p_adat = Image.open(OUT_DIR / "haerul_adat.png").convert("RGBA")

    # Quick QA collage in artifacts scratch folder
    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\cbfa775a-0e18-42c9-a7aa-4d423a75fcfe\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h = 1000
    i1 = p_batik.resize((int(p_batik.width * h / p_batik.height), h), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h / p_adat.height), h), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h + 40), (18, 165, 110, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_haerul_batik3_cutout.jpg", quality=92)
    print("Saved QA:", scratch / "qa_haerul_batik3_cutout.jpg")
