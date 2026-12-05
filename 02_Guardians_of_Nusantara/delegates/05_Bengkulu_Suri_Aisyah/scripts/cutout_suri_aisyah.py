"""
Precision studio-backdrop cutout for Suri Aisyah (Bengkulu) real portraits:
  - Opsi 1 - Half body.JPG     -> suri_aisyah_batik.png (Batik Besurek Bengkulu + lilac hijab)
  - Opsi 1 - Half body (1).jpg -> suri_aisyah_adat.png  (Baju Adat Bengkulu + golden Mahkota)

Exploits the clean cool-cyan studio backdrop signature (B > G > R, high brightness, low saturation)
combined with a smooth bilinear studio-lighting model and edge-connected + enclosed-gap flood fill,
preserving 100% of the lilac hijab (R > G), skin tones, gold filigree, and velvet details.
"""

from collections import deque
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

DELEGATE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DELEGATE_DIR.parents[1] / "shared" / "scripts"))
from portrait_quality import decontaminate_cutout_edges, enhance_studio_portrait  # noqa: E402

SRC_DIR = DELEGATE_DIR / "raw"
OUT_DIR = DELEGATE_DIR / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def cutout_studio_portrait(src_path: Path, out_path: Path, max_h: int = 3400, is_adat: bool = False):
    im = Image.open(src_path).convert("RGB")
    # Downscale to crisp 2000px working height for fast, anti-aliased cutout
    if im.height > max_h:
        ratio = max_h / im.height
        im = im.resize((int(im.width * ratio), max_h), Image.Resampling.LANCZOS)

    w, h = im.size
    px = im.load()

    # Sample smooth vertical studio backdrop profile on left & right borders (every row averaged over 6px strip)
    left_bg = []
    right_bg = []
    for y in range(h):
        lr = sum(px[x, y][0] for x in range(4, 10)) / 6.0
        lg = sum(px[x, y][1] for x in range(4, 10)) / 6.0
        lb = sum(px[x, y][2] for x in range(4, 10)) / 6.0
        rr = sum(px[x, y][0] for x in range(w - 10, w - 4)) / 6.0
        rg = sum(px[x, y][1] for x in range(w - 10, w - 4)) / 6.0
        rb = sum(px[x, y][2] for x in range(w - 10, w - 4)) / 6.0
        left_bg.append((lr, lg, lb))
        right_bg.append((rr, rg, rb))

    def is_studio_bg(x, y):
        r, g, b = px[x, y]
        t = x / (w - 1)
        lr, lg, lb = left_bg[y]
        rr, rg, rb = right_bg[y]
        er = lr * (1 - t) + rr * t
        eg = lg * (1 - t) + rg * t
        eb = lb * (1 - t) + rb * t

        # Euclidean/max distance from expected studio backdrop color at (x, y)
        d = max(abs(r - er), abs(g - eg), abs(b - eb))
        # Cool studio backdrop ALWAYS has blue >= green >= red (unlike lilac hijab where r >= g!)
        is_cool_white = (b >= g + 3) and (g >= r + 1) and (r >= 158)
        if is_adat:
            # For Baju Adat, also allow slightly brighter white-blue studio gaps between gold tassels
            return (d <= 28 and is_cool_white) or (r >= 205 and g >= 215 and b >= 228 and (b - r) >= 8 and (g - r) >= 3)
        else:
            # For Batik Besurek, protect specular flash highlights on top-right of lilac hijab!
            if y < int(h * 0.32) and int(w * 0.34) < x < int(w * 0.72):
                not_lilac = (g - r) >= 10
                return d <= 18 and is_cool_white and not_lilac
            not_lilac = (g - r) >= 5
            return d <= 25 and is_cool_white and not_lilac

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx, sy):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_studio_bg(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    # Seed from top, left, right borders (and bottom corners)
    for x in range(w):
        seed(x, 0)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in range(0, int(w * 0.22)):
        seed(x, h - 1)
    for x in range(int(w * 0.78), w):
        seed(x, h - 1)

    if is_adat:
        # Also seed interior gaps inside her raised arms & small pockets between golden crown hanging tassels!
        for y in range(int(h * 0.03), int(h * 0.56), 2):
            for x in range(int(w * 0.16), int(w * 0.84), 2):
                r, g, b = px[x, y]
                if r >= 204 and g >= 215 and b >= 229 and (g - r) >= 5 and (b - g) >= 5:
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

    # Build clean smooth alpha mask
    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x]:
                apx[x, y] = 0

    # Slight edge choke scaled cleanly to working height + anti-alias feather
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.4))

    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=6)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=rgba.height,
        contrast=1.04, brightness=1.01, color=1.04, clarity_pct=36,
    )
    rgba_out = clean_rgb.convert("RGBA")
    rgba_out.putalpha(rgba.split()[3])
    rgba_out.save(out_path, "PNG")
    print(f"Saved enhanced 2x cutout {out_path.name}: {rgba_out.size}")
    return rgba_out


def make_qa_preview(img1: Image.Image, img2: Image.Image, out_qa: Path):
    """Put both cutouts side-by-side on a deep navy background so any white/cyan edge defects show immediately."""
    h = 900
    i1 = img1.resize((int(img1.width * h / img1.height), h), Image.Resampling.LANCZOS)
    i2 = img2.resize((int(img2.width * h / img2.height), h), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(out_qa)


if __name__ == "__main__":
    p_batik = cutout_studio_portrait(SRC_DIR / "Opsi 1 - Half body.JPG", OUT_DIR / "suri_aisyah_batik.png", is_adat=False)
    p_adat = cutout_studio_portrait(SRC_DIR / "Opsi 1 - Half body (1).jpg", OUT_DIR / "suri_aisyah_adat.png", is_adat=True)
    print(f"Cutouts saved cleanly: suri_aisyah_batik.png {p_batik.size}, suri_aisyah_adat.png {p_adat.size}")
