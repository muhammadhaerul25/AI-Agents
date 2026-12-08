"""
Generate crisp 2x Ultra-HD studio cutouts for Naufal (18 Southeast Sulawesi):
  - naufal_batik.png : Clean cutout from WhatsApp Image 2026-11-10 at 23.38.25 (1).jpeg (dark Tenun/Batik modern shirt)
  - naufal_adat.png  : Clean cutout from Samping.png (striped Tenun Buton jacket + Kampurui headdress)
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


def cutout_pure_white_studio(
    src_path: Path,
    out_path: Path,
    target_h: int = 3350,
    is_adat: bool = False,
) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    work_h = 1900
    im = im.resize((int(im.width * work_h / im.height), work_h), Image.Resampling.LANCZOS)

    w, h = im.size
    px = im.load()

    def is_white_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        # Adat has a crisp white inner dress shirt inside the open Tenun jacket,
        # so edge flood-fill stays strictly outside the outer jacket/head/sleeve silhouette!
        if is_adat:
            return r >= 246 and g >= 246 and b >= 246 and (max(r, g, b) - min(r, g, b)) <= 10
        # Slight extra tolerance in top hair zone (y < 28%) to clear tiny stray white specs between curls
        if y < int(h * 0.28):
            return r >= 220 and g >= 220 and b >= 220 and (max(r, g, b) - min(r, g, b)) <= 18
        return r >= 238 and g >= 238 and b >= 238 and (max(r, g, b) - min(r, g, b)) <= 15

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

    # Flood strictly from outer perimeter (top, left, right, and outer bottom corners)
    for x in range(w):
        seed(x, 0)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in range(0, int(w * 0.22)):
        seed(x, h - 1)
    for x in range(int(w * 0.80), w):
        seed(x, h - 1)

    # Seed ONLY the clean enclosed white arm-loop triangle on the Batik pose (left bent elbow x=25..36%, y=58..78%)
    # and the narrow white triangle under Naufal's bent right elbow on Adat (x=22..36%, y=68..82%)
    if not is_adat:
        for y in range(int(h * 0.56), int(h * 0.84), 3):
            for x in range(int(w * 0.24), int(w * 0.37), 3):
                if all(
                    px[x + dx, y + dy][0] >= 244 and px[x + dx, y + dy][1] >= 244 and px[x + dx, y + dy][2] >= 244
                    and (max(px[x + dx, y + dy]) - min(px[x + dx, y + dy]) <= 10)
                    for dx in (-4, 0, 4) for dy in (-4, 0, 4)
                ):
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

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.05))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=5)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"),
        target_h=target_h,
        contrast=1.05,
        brightness=1.01,
        color=1.04,
        clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved enhanced 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = cutout_pure_white_studio(
        SRC_DIR / "WhatsApp Image 2026-11-10 at 23.38.25 (1).jpeg",
        OUT_DIR / "naufal_batik.png",
        target_h=3320,
        is_adat=False,
    )
    p_adat = cutout_pure_white_studio(
        SRC_DIR / "Samping.png",
        OUT_DIR / "naufal_adat.png",
        target_h=3360,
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
    qa.convert("RGB").save(scratch / "qa_naufal_cutouts.jpg", quality=94)
    print("Saved QA:", scratch / "qa_naufal_cutouts.jpg")
