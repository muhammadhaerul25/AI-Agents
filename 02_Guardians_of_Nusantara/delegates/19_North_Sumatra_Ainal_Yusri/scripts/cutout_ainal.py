"""
Generate crisp 2x Ultra-HD studio cutouts for Ainal Yusri (19 North Sumatra):
  - ainal_batik.png : Clean 3/4-body cutout from 8A316488-F064-4DD5-9FAD-8EFE030C949E.png (dark-maroon & bronze Batik)
  - ainal_adat.png  : Clean 3/4-body cutout from IMG_5865.jpg (crimson-gold Mandailing Adat + Ulos + Ampu headdress)
"""

import sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageOps
from rembg import new_session, remove

DELEGATE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DELEGATE_DIR.parents[1] / "shared" / "scripts"))
from portrait_quality import decontaminate_cutout_edges, enhance_studio_portrait  # noqa: E402

SRC_DIR = DELEGATE_DIR / "raw"
OUT_DIR = DELEGATE_DIR / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def cutout_portrait(src_path: Path, out_path: Path, session, target_h: int, crop_box) -> Image.Image:
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    crop = full.crop((int(fw * crop_box[0]), int(fh * crop_box[1]), int(fw * crop_box[2]), int(fh * crop_box[3])))
    work_h = min(1850, max(crop.height, 1200))
    work = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    cut = remove(
        work, session=session, alpha_matting=True,
        alpha_matting_foreground_threshold=235,
        alpha_matting_background_threshold=15,
        alpha_matting_erode_size=8,
    ).convert("RGBA")

    alpha = cut.split()[3].resize(crop.size, Image.Resampling.LANCZOS)
    alpha = alpha.point(lambda a: 0 if a < 22 else (255 if a > 235 else int((a - 22) * 255 / 213)))
    alpha = alpha.filter(ImageFilter.GaussianBlur(0.8))

    rgba = crop.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=238, search_r=7)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.05, brightness=1.02, color=1.06, clarity_pct=50,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Ainal 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    session = new_session("isnet-general-use")
    # Batik: closer 3/4-body studio shot (y=0.25..0.95)
    p_batik = cutout_portrait(SRC_DIR / "8A316488-F064-4DD5-9FAD-8EFE030C949E.png", OUT_DIR / "ainal_batik.png", session, target_h=3300, crop_box=(0.14, 0.25, 0.88, 0.94))
    # Adat: full-body Mandailing velvet & Ulos -> 3/4-body crop from above Ampu down past Ulos fringes & gold hem (y=0.24..0.75)
    p_adat = cutout_portrait(SRC_DIR / "IMG_5865.jpg", OUT_DIR / "ainal_adat.png", session, target_h=3400, crop_box=(0.24, 0.24, 0.78, 0.75))

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\150040d3-c407-435e-a299-fa665422cee0\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 1050
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_ainal_cutouts.jpg", quality=93)
    print("Saved QA:", scratch / "qa_ainal_cutouts.jpg")
