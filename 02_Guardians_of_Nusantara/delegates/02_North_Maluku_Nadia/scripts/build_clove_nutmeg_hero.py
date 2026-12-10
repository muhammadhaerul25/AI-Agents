"""
Compose a unified 19th-century museum botanical specimen plate for North Maluku (Nadia Idris):
  Cengkeh & Pala (Syzygium aromaticum & Myristica fragrans)
Combines:
  - Authentic 19th-c. BHL Medical Botany Clove branch (clove_hero_plate.png, cleaned)
  - Authentic 19th-c. Medical Botany Nutmeg specimens (nutmeg_medical_botany.jpg):
      * Split-open golden-apricot Nutmeg fruit showing scarlet mace
      * Cross-sectioned Nutmeg fruit revealing scarlet lacy mace & glossy seed
      * Whole scarlet mace-wrapped Nutmeg seed
"""

from collections import deque
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

DELEGATE_DIR = Path(__file__).resolve().parents[1]
REF_DIR = DELEGATE_DIR / "references"
OUT_DIR = DELEGATE_DIR / "assets"


def cutout_cream_plate(im: Image.Image) -> Image.Image:
    im = im.convert("RGB")
    w, h = im.size
    px = im.load()

    def is_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        return lum >= 224 and sat <= 20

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

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgba = ImageEnhance.Color(im).enhance(1.12).convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    return rgba.crop(bb) if bb else rgba


def clean_clove(im: Image.Image) -> Image.Image:
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    # Completely strip the faint rectangular parchment haze around the upper clove blossom band
    for y in range(int(h * 0.27)):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a > 0:
                lum = (r + g + b) / 3.0
                if x < int(w * 0.24) or x > int(w * 0.72):
                    px[x, y] = (r, g, b, 0)
                elif a < 140 and lum > 200:
                    px[x, y] = (r, g, b, 0)
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def main():
    clove = clean_clove(Image.open(OUT_DIR / "clove_hero_plate.png"))
    nut_src = Image.open(REF_DIR / "nutmeg_medical_botany.jpg").convert("RGB")
    nw, nh = nut_src.size

    # Extract 3 pristine nutmeg specimens (clear of small letter labels & rawpixel watermark!)
    nut_split = cutout_cream_plate(nut_src.crop((int(nw * 0.04), int(nh * 0.32), int(nw * 0.30), int(nh * 0.72))))
    nut_cross = cutout_cream_plate(nut_src.crop((int(nw * 0.75), int(nh * 0.26), int(nw * 0.96), int(nh * 0.69))))
    nut_mace = cutout_cream_plate(nut_src.crop((int(nw * 0.84), int(nh * 0.74), int(nw * 0.98), int(nh * 0.955))))

    # Compose cohesive 2050px-tall dual Spice Islands specimen plate
    cw, ch = 1750, 2050
    comp = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    # 1. Clove branch prominently sweeping upper-left to center
    clove_r = clove.rotate(6, resample=Image.Resampling.BICUBIC, expand=True)
    clove_r = clove_r.resize((int(clove_r.width * 1720 / clove_r.height), 1720), Image.Resampling.LANCZOS)
    comp.alpha_composite(clove_r, (40, 25))

    # 2. Split-open golden Nutmeg fruit showing scarlet mace (nestled right beneath Clove foliage at lower-right)
    ns = nut_split.rotate(-8, resample=Image.Resampling.BICUBIC, expand=True)
    ns = ns.resize((int(ns.width * 690 / ns.height), 690), Image.Resampling.LANCZOS)
    comp.alpha_composite(ns, (945, 1060))

    # 3. Cross-sectioned Nutmeg fruit revealing crimson lacy mace (lower-center)
    nc = nut_cross.rotate(10, resample=Image.Resampling.BICUBIC, expand=True)
    nc = nc.resize((int(nc.width * 560 / nc.height), 560), Image.Resampling.LANCZOS)
    comp.alpha_composite(nc, (600, 1290))

    # 4. Whole glossy scarlet mace-wrapped Nutmeg seed nestled beside the split fruit
    nm = nut_mace.rotate(-18, resample=Image.Resampling.BICUBIC, expand=True)
    nm = nm.resize((int(nm.width * 340 / nm.height), 340), Image.Resampling.LANCZOS)
    comp.alpha_composite(nm, (1085, 1545))

    bb = comp.getbbox()
    if bb:
        comp = comp.crop(bb)
    target_h = 2050
    target_w = int(comp.width * target_h / comp.height)
    comp = comp.resize((target_w, target_h), Image.Resampling.LANCZOS)

    out_p = OUT_DIR / "clove_nutmeg_hero_plate.png"
    comp.save(out_p, "PNG")
    print(f"Saved Dual Spice Islands (Clove & Nutmeg) plate: {comp.size} -> {out_p.name}")

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    qa_im = comp.resize((int(comp.width * 900 / comp.height), 900), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (qa_im.width + 80, qa_im.height + 60), (18, 59, 93, 255))
    qa.alpha_composite(qa_im, (40, 30))
    qa.convert("RGB").save(scratch / "qa_clove_nutmeg.jpg", quality=93)
    print("Saved QA:", scratch / "qa_clove_nutmeg.jpg")


if __name__ == "__main__":
    main()
