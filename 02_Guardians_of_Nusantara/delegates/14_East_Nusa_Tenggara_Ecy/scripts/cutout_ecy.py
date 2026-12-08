"""
Generate crisp 2x Ultra-HD studio cutouts for Ecy (14 East Nusa Tenggara):
  - ecy_batik.png : Clean 3/4-body cutout from Full Body - Tenun NTT.png (royal-blue Tenun Ikat blazer)
  - ecy_adat.png  : Clean 3/4-body cutout from Full body - Baju Adat Rote NTT.png (golden Bulan crown + Tenun Rote)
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


def cutout_ecy(src_path: Path, out_path: Path, y_range: tuple[float, float], target_h: int, is_adat: bool) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    w0, h0 = im.size
    im = im.crop((0, int(h0 * y_range[0]), w0, int(h0 * y_range[1])))
    work_h = 1800
    im = im.resize((int(im.width * work_h / im.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Protect interior white ikat patterns on Rote Adat dress so flood-fill never enters the skirt
    core = Image.new("L", (w, h), 0)
    if is_adat:
        cd = ImageDraw.Draw(core)
        cd.polygon([
            (int(w * 0.36), int(h * 0.40)),
            (int(w * 0.64), int(h * 0.40)),
            (int(w * 0.62), h),
            (int(w * 0.38), h),
        ], fill=255)
    cpx = core.load()

    def is_studio_bg(x: int, y: int) -> bool:
        if cpx[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        if is_adat:
            # Pure crisp white studio backdrop around golden Bulan crown & dark Rote Tenun
            return lum >= 224 and sat <= 16 and b >= r - 6
        # Soft light-cool studio wall + subtle shadow around royal-blue Tenun blazer
        if lum >= 178 and sat <= 22 and b >= r - 4:
            return True
        return False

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
    for x in range(0, int(w * 0.32)):
        seed(x, h - 1)
    for x in range(int(w * 0.68), w):
        seed(x, h - 1)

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

    # Keep only single largest connected foreground component (eliminates stray edge specks)
    fg_vis = bytearray(w * h)
    best_comp = []
    for sy in range(0, h, 4):
        for sx in range(0, w, 4):
            idx0 = sy * w + sx
            if apx[sx, sy] > 0 and not fg_vis[idx0]:
                comp = []
                cq = deque([(sx, sy)])
                fg_vis[idx0] = 1
                while cq:
                    cx, cy = cq.popleft()
                    comp.append((cx, cy))
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if not fg_vis[nidx] and apx[nx, ny] > 0:
                                fg_vis[nidx] = 1
                                cq.append((nx, ny))
                if len(comp) > len(best_comp):
                    best_comp = comp
    clean_a = Image.new("L", (w, h), 0)
    capx = clean_a.load()
    for cx, cy in best_comp:
        capx[cx, cy] = 255

    alpha = clean_a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=5)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.06, brightness=1.01, color=1.05, clarity_pct=48,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Ecy 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = cutout_ecy(
        SRC_DIR / "Full Body - Tenun NTT.png",
        OUT_DIR / "ecy_batik.png",
        y_range=(0.10, 0.62),
        target_h=3320,
        is_adat=False,
    )
    p_adat = cutout_ecy(
        SRC_DIR / "Full body - Baju Adat Rote NTT.png",
        OUT_DIR / "ecy_adat.png",
        y_range=(0.12, 0.66),
        target_h=3380,
        is_adat=True,
    )

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\cbfa775a-0e18-42c9-a7aa-4d423a75fcfe\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 950
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_ecy_cutouts.jpg", quality=94)
    print("Saved QA:", scratch / "qa_ecy_cutouts.jpg")
