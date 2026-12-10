"""
Generate crisp 2x Ultra-HD studio cutouts for Awrel Chendion (18 Riau Islands):
  - awrel_batik.png : Clean upscaled & refined cutout from Lowres_Kepri_Awrel Chendion Harianja.png (already transparent PNG)
  - awrel_adat.png  : Clean checkerboard-stripped cutout from KEPRI_AWREL CHENDION_MELAYU.JPEG (emerald-gold Teluk Belanga Melayu + Tanjak)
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


def cutout_awrel_batik(src_path: Path, out_path: Path, target_h: int = 3250) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGBA")
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    # Trim very gently and decontaminate edge halo before 2x upscale
    alpha = im.split()[3].filter(ImageFilter.GaussianBlur(0.5))
    im.putalpha(alpha)
    im = decontaminate_cutout_edges(im, core_alpha=235, search_r=4)

    clean_rgb = enhance_studio_portrait(
        im.convert("RGB"), target_h=target_h,
        contrast=1.06, brightness=1.02, color=1.08, clarity_pct=58,
    )
    up_alpha = im.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    # Crisp up upscaled alpha edge slightly
    up_alpha = up_alpha.point(lambda a: 0 if a < 24 else (255 if a > 225 else int((a - 24) * 255 / 201)))
    up_alpha = up_alpha.filter(ImageFilter.GaussianBlur(1.2))
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Awrel Batik 2x cutout {out_path.name}: {out.size}")
    return out


def cutout_awrel_adat(src_path: Path, out_path: Path, target_h: int = 3400) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    w, h = im.size
    px = im.load()

    def is_checker_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        # Photoshop checkerboard squares are neutral white (~255) & neutral light grey (~204..218), sat <= 14
        return lum >= 184 and sat <= 14

    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_checker_bg(sx, sy):
                visited[idx] = 1
                bg[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
        seed(x, h - 1)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)

    # Also seed enclosed checkerboard triangle inside his bent arms (viewer-left x~0.34, y~0.56) & between legs (x~0.51, y~0.96)
    for gx, gy, rx, ry in [(0.34, 0.56, 30, 50), (0.67, 0.58, 22, 40), (0.51, 0.96, 20, 30)]:
        for dy in range(-ry, ry + 1, 3):
            for dx in range(-rx, rx + 1, 3):
                sx, sy = int(w * gx) + dx, int(h * gy) + dy
                if 0 <= sx < w and 0 <= sy < h and is_checker_bg(sx, sy):
                    seed(sx, sy)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_checker_bg(nx, ny):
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

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=235, search_r=6)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.01, color=1.06, clarity_pct=48,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Awrel Adat 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = cutout_awrel_batik(SRC_DIR / "Lowres_Kepri_Awrel Chendion Harianja.png", OUT_DIR / "awrel_batik.png")
    p_adat = cutout_awrel_adat(SRC_DIR / "KEPRI_AWREL CHENDION_MELAYU.JPEG", OUT_DIR / "awrel_adat.png")

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 1050
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_awrel_cutouts.jpg", quality=93)
    print("Saved QA:", scratch / "qa_awrel_cutouts.jpg")
