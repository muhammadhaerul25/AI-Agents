"""
Generate crisp 2x Ultra-HD studio cutouts for Ricky Mushoffa (12 Banten):
  - ricky_batik.png : Clean half/3/4-body cutout from Half body - samping.png (royal-blue & navy Batik Banten)
  - ricky_adat.png  : Clean 3/4-body cutout from Desain tanpa judul (24).png (black-gold Banten Takwa jacket + white inner shirt + Batik Banten udheng & samping)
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
    """Remove any detached studio dust speckles outside the main subject body."""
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


def cutout_ricky_batik(src_path: Path, out_path: Path, target_h: int = 3250) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    crop = full.crop((int(fw * 0.06), int(fh * 0.05), int(fw * 0.94), fh))
    work_h = 1900
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    def is_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        # Cool white/grey studio backdrop & soft floor/arm shadow (his shirt is deep navy/royal blue lum < 155, skin is warm r > b+18)
        if lum >= 178 and sat <= 36 and b >= r - 2:
            return True
        if lum >= 230 and sat <= 18:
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
    for x in range(0, int(w * 0.24)):
        seed(x, h - 1)
    for x in range(int(w * 0.72), w):
        seed(x, h - 1)

    # Seed any cool-white/grey shadow gaps inside his bent arms (both viewer-left & viewer-right lower)
    for gx, gy in [(0.24, 0.78), (0.76, 0.85), (0.78, 0.92)]:
        for dy in range(-80, 81, 4):
            for dx in range(-40, 41, 4):
                sx, sy = int(w * gx) + dx, int(h * gy) + dy
                if 0 <= sx < w and 0 <= sy < h:
                    if is_bg(sx, sy):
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

    alpha = alpha.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(0.9))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=240, search_r=8)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.01, color=1.06, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Ricky Batik 2x cutout {out_path.name}: {out.size}")
    return out


def cutout_ricky_adat(src_path: Path, out_path: Path, target_h: int = 3350) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    # Clean 3/4-body crop (above Batik udheng down past his Batik Banten samping & draped sash, y=0.01..0.79)
    crop = full.crop((int(fw * 0.24), int(fh * 0.01), int(fw * 0.78), int(fh * 0.79)))
    work_h = 1950
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Protected interior core STRICTLY inside his white inner Mandarin shirt & collar!
    # Narrow at top neck collar (y=0.215..0.242), then widening inside the black gold-trimmed lapels (y=0.245..0.46)
    core = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(core)
    cd.polygon([
        (int(w * 0.485), int(h * 0.215)),
        (int(w * 0.610), int(h * 0.215)),
        (int(w * 0.615), int(h * 0.248)),
        (int(w * 0.585), int(h * 0.460)),
        (int(w * 0.410), int(h * 0.460)),
        (int(w * 0.415), int(h * 0.248)),
        (int(w * 0.475), int(h * 0.236)),
    ], fill=255)
    cpx = core.load()

    def is_bg(x: int, y: int) -> bool:
        if cpx[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        if lum >= 178 and sat <= 36 and b >= r - 2:
            return True
        if lum >= 230 and sat <= 18:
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

    # Seed inter-leg gap below Batik samping AND under-elbow shadow gap (viewer-left x~0.24, y~0.52)
    for gx, gy, rx, ry in [(0.50, 0.94, 24, 55), (0.24, 0.52, 35, 55)]:
        for dy in range(-ry, ry + 1, 4):
            for dx in range(-rx, rx + 1, 4):
                sx, sy = int(w * gx) + dx, int(h * gy) + dy
                if 0 <= sx < w and 0 <= sy < h:
                    if is_bg(sx, sy):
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

    alpha = alpha.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(0.9))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=240, search_r=8)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.01, color=1.06, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Ricky Adat 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = cutout_ricky_batik(SRC_DIR / "Half body - samping.png", OUT_DIR / "ricky_batik.png")
    p_adat = cutout_ricky_adat(SRC_DIR / "Desain tanpa judul (24).png", OUT_DIR / "ricky_adat.png")

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 1050
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_ricky_cutouts.jpg", quality=93)
    print("Saved QA:", scratch / "qa_ricky_cutouts.jpg")
