"""
Extract clean full-color transparent PNG layers for Bengkulu's Signature Flora:
  - rafflesia_hero_1864.png : Full bloom + tropical leaves + vine & buds (1864 Plate 01, pure white bg)
  - rafflesia_side_bloom.png: 3D side-profile Rafflesia bloom (Planche botanique de Rafflesia arnoldii)
"""

from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

REF_DIR = Path(r"d:\Haerul\AI-Agents-Pressmed\Design_Guardians\references\bengkulu")
OUT_DIR = Path(r"d:\Haerul\AI-Agents-Pressmed\Design_Guardians\assets_provinces\05_Bengkulu_Rafflesia")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def flood_remove_bg(im: Image.Image, bg_rgb: tuple[int, int, int], tol: int = 30, erode: bool = True, extra_seeds=None) -> Image.Image:
    """Edge-connected flood fill (plus optional enclosed hole seeds) removing background cleanly."""
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    br, bg, bb = bg_rgb

    def dist(r, g, b):
        return max(abs(r - br), abs(g - bg), abs(b - bb))

    visited = bytearray(w * h)
    is_bg = bytearray(w * h)
    q = deque()

    def seed(sx, sy):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx]:
                r, g, b, _ = px[sx, sy]
                if dist(r, g, b) <= tol:
                    visited[idx] = 1
                    is_bg[idx] = 1
                    q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    if extra_seeds:
        for (fx, fy) in extra_seeds:
            seed(int(w * fx), int(h * fy))

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    r, g, b, _ = px[nx, ny]
                    if dist(r, g, b) <= tol:
                        is_bg[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if is_bg[off + x]:
                apx[x, y] = 0

    if erode:
        alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.1))
    else:
        alpha = alpha.filter(ImageFilter.GaussianBlur(1.0))

    rgba.putalpha(alpha)
    bbox = rgba.getbbox()
    return rgba.crop(bbox) if bbox else rgba


def extract_rafflesia_hero():
    im = Image.open(REF_DIR / "rafflesia_1864.jpg").convert("RGB")
    w, h = im.size
    # Paint over the tiny bottom plate caption "RAFFLESIA ARNOLDI R.BROWN." with pure white before keying
    d = ImageDraw.Draw(im)
    d.rectangle([int(w * 0.34), int(h * 0.945), int(w * 0.51), h], fill=(255, 255, 255))
    # Also clean tiny scan shadow edge at very top/bottom 4px
    d.rectangle([0, 0, w, 4], fill=(255, 255, 255))
    d.rectangle([0, h - 4, w, h], fill=(255, 255, 255))

    # Extra interior seeds for the enclosed white gaps between leaves, vine stem, and right petal
    cut = flood_remove_bg(
        im, bg_rgb=(255, 255, 255), tol=26, erode=True,
        extra_seeds=[(0.62, 0.28), (0.70, 0.24), (0.81, 0.24), (0.86, 0.56), (0.80, 0.65), (0.89, 0.72), (0.78, 0.76)]
    )

    # Also clean interior white loop inside the curling tendril / between stem and petal on right
    cw, ch = cut.size
    px = cut.load()
    # Keep colors rich, harmonious & slightly editorial-bright
    rgb = cut.convert("RGB")
    rgb = ImageEnhance.Color(rgb).enhance(1.05)
    rgb = ImageEnhance.Brightness(rgb).enhance(1.03)
    out = rgb.convert("RGBA")
    out.putalpha(cut.split()[3])

    out_path = OUT_DIR / "rafflesia_hero_1864.png"
    out.save(out_path, "PNG")
    print("Saved hero Rafflesia:", out.size, "->", out_path)


def extract_rafflesia_side():
    im = Image.open(REF_DIR / "rafflesia_planche.jpg").convert("RGB")
    w, h = im.size
    # Crop specifically around the gorgeous 3D side-view bloom (middle-left of plate)
    side = im.crop((int(w * 0.04), int(h * 0.46), int(w * 0.59), int(h * 0.695)))
    bg = side.getpixel((10, 10))
    cut = flood_remove_bg(side, bg_rgb=bg, tol=42, erode=True)

    rgb = cut.convert("RGB")
    rgb = ImageEnhance.Brightness(rgb).enhance(1.06)
    rgb = ImageEnhance.Color(rgb).enhance(1.08)
    out = rgb.convert("RGBA")
    out.putalpha(cut.split()[3])

    out_path = OUT_DIR / "rafflesia_side_bloom.png"
    out.save(out_path, "PNG")
    print("Saved side 3D Rafflesia:", out.size, "->", out_path)


if __name__ == "__main__":
    extract_rafflesia_hero()
    extract_rafflesia_side()
