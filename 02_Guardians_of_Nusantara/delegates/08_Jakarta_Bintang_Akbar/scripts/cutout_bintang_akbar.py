"""
Generate crisp 2x Ultra-HD studio cutouts for Muhammad Bintang Akbar (08 DKI Jakarta):
  - bintang_batik.png : Clean cutout from Batik_Muhammad Bintang Akbar Hatta.png (white bg + elbow pockets + 2x clarify)
  - bintang_adat.png  : Clean cutout from Baju Adat_Muhammad Bintang Akbar Hatta.jpeg (Baju Demang Betawi + bright orange Lokcan)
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
    # Crop neatly above any tiny edge margins while preserving orange Betawi waist sash & batik blazer hem
    if is_adat:
        im = im.crop((0, 0, im.width, int(im.height * 0.965)))
    work_h = 1900
    im = im.resize((int(im.width * work_h / im.height), work_h), Image.Resampling.LANCZOS)

    w, h = im.size
    px = im.load()

    def is_white_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        if is_adat:
            return r >= 245 and g >= 245 and b >= 245 and (max(r, g, b) - min(r, g, b)) <= 12
        return r >= 234 and g >= 234 and b >= 234 and (max(r, g, b) - min(r, g, b)) <= 16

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
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in range(0, int(w * 0.25)):
        seed(x, h - 1)
    for x in range(int(w * 0.75), w):
        seed(x, h - 1)

    # Seed enclosed white pockets inside bent elbows ONLY on Batik (Adat arms hug torso tightly)
    if not is_adat:
        for y in range(int(h * 0.48), int(h * 0.90), 3):
            for x in range(int(w * 0.14), int(w * 0.88), 3):
                if all(px[x + dx, y + dy][0] >= 242 and px[x + dx, y + dy][1] >= 242 and px[x + dx, y + dy][2] >= 242
                       and (max(px[x + dx, y + dy]) - min(px[x + dx, y + dy]) <= 12)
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

    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.05))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    # Remove white rim spill around curly black hair & black Demang coat, then upgrade 2x studio clarity
    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=5)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.00, color=1.04, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved enhanced 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = cutout_pure_white_studio(
        SRC_DIR / "Batik_Muhammad Bintang Akbar Hatta.png",
        OUT_DIR / "bintang_batik.png",
        target_h=3320,
        is_adat=False,
    )
    p_adat = cutout_pure_white_studio(
        SRC_DIR / "Baju Adat_Muhammad Bintang Akbar Hatta.jpeg",
        OUT_DIR / "bintang_adat.png",
        target_h=3360,
        is_adat=True,
    )

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\66476a22-719b-4e48-86f1-82575fbd8cd1\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 950
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_bintang_cutouts.jpg", quality=94)
    print("Saved QA:", scratch / "qa_bintang_cutouts.jpg")
