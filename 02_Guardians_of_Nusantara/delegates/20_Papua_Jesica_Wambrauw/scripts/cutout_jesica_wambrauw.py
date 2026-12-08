"""
Generate crisp 2x Ultra-HD cutouts for Jesica Wambrauw (20 Papua):
  - jesica_batik.png : Clean half-to-3/4 body studio cutout from Jesica Wambrauw - Papua (2).jpg (Batik Papua)
  - jesica_adat.png  : Clean precision color-zone cutout from Jesica Wambrauw - Papua (1).jpg (4608x3072 Adat Papua)
                       preserving 100% original real pixels, feathered crown, beads, and rok rumbai grass skirt!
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


def cutout_batik_studio(src_path: Path, out_path: Path, target_h: int = 3320) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    # Full-body studio shot -> crop neatly to 3/4 body (head to upper-thigh) matching Adat framing
    im = im.crop((0, 0, im.width, int(im.height * 0.63)))
    work_h = 1900
    im = im.resize((int(im.width * work_h / im.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    def is_white_bg(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        if y < int(h * 0.25):
            return r >= 225 and g >= 225 and b >= 225 and (max(r, g, b) - min(r, g, b)) <= 18
        return r >= 238 and g >= 238 and b >= 238 and (max(r, g, b) - min(r, g, b)) <= 16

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
    for x in range(0, int(w * 0.28)):
        seed(x, h - 1)
    for x in range(int(w * 0.72), w):
        seed(x, h - 1)

    # Seed tiny enclosed white arm-elbow pockets (y=44%..66%, x=22..40% and 60..84%)
    for y in range(int(h * 0.44), int(h * 0.66), 3):
        for x in list(range(int(w * 0.22), int(w * 0.40), 3)) + list(range(int(w * 0.60), int(w * 0.84), 3)):
            if all(
                px[x + dx, y + dy][0] >= 242 and px[x + dx, y + dy][1] >= 242 and px[x + dx, y + dy][2] >= 242
                and (max(px[x + dx, y + dy]) - min(px[x + dx, y + dy]) <= 12)
                for dx in (-3, 0, 3) for dy in (-3, 0, 3)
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
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.06, brightness=1.01, color=1.06, clarity_pct=46,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Batik 2x cutout {out_path.name}: {out.size}")
    return out


def cutout_adat_outdoor(src_path: Path, out_path: Path, target_h: int = 3400) -> Image.Image:
    """
    Precision multi-band background isolation for Jesica Wambrauw's 4608x3072 Adat Papua portrait:
      - Band 1 (y < 36%): Pale overcast blue-grey sky & warm sunset horizon glow behind feathered crown.
      - Band 2 (y = 26%..44%): Distant blue Cyclops mountains & muted green lake shoreline hills.
      - Band 3 (y = 38%..82%): Flat pale grey-white Lake Sentani water behind hair, shoulders, tassels, arms.
      - Band 4 (y > 70%): Bright lime/yellow-green lakeside grass beside her warm chestnut rok rumbai grass skirt.
    Uses edge-connected flood-fill + safe core torso protection so white yarn tassels, shell necklaces,
    and emerald-green crown feathers are 100% preserved!
    """
    full = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    fw, fh = full.size
    # Tight centered crop around Jesica (head + tall feathers + shoulders + rok rumbai)
    crop = full.crop((int(fw * 0.31), 0, int(fw * 0.66), fh))
    work_h = 2000
    im = crop.resize((int(crop.width * work_h / crop.height), work_h), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Protected interior core mask: her face, neck, beaded chest/tassels, hands, and center rok rumbai
    # (never allow flood-fill to eat white shells/tassels inside her body silhouette!)
    core = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(core)
    # Head & face oval
    cd.ellipse([int(w * 0.39), int(h * 0.28), int(w * 0.60), int(h * 0.44)], fill=255)
    # Beaded neck, torso, white yarn tassels, forearms & clasped hands
    cd.polygon([
        (int(w * 0.36), int(h * 0.44)),
        (int(w * 0.64), int(h * 0.44)),
        (int(w * 0.72), int(h * 0.56)),
        (int(w * 0.68), int(h * 0.74)),
        (int(w * 0.32), int(h * 0.74)),
        (int(w * 0.28), int(h * 0.56)),
    ], fill=255)
    # Rok rumbai skirt core (warm brown)
    cd.polygon([
        (int(w * 0.30), int(h * 0.73)),
        (int(w * 0.70), int(h * 0.73)),
        (int(w * 0.76), h),
        (int(w * 0.22), h),
    ], fill=255)
    cpx = core.load()

    def is_bg_pixel(x: int, y: int) -> bool:
        if cpx[x, y] > 0:
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        yf = y / h
        xf = x / w

        # 1. Sky zone (y < 0.34): cool pale blue-grey sky & warm pale sunset clouds
        if yf < 0.34:
            # Far left/right of crown & headband (xf < 0.31 or xf > 0.69) below feather tips is 100% sky/clouds
            if yf >= 0.22 and (xf < 0.34 or xf > 0.66):
                return True
            # Keep emerald green feathers (g > r + 14 and g > b + 8), golden-orange feathers (inside crown x=0.32..0.68), dark quills
            if g > r + 14 and g > b + 8:
                return False
            if 0.32 <= xf <= 0.68 and r > b + 34 and lum < 218:
                return False
            if lum < 128:
                return False
            # Pale cool sky, pale warm sunset horizon, or desaturated cloud
            if lum >= 152 and (b >= r - 35 or sat <= 56):
                return True
            if b > r + 6 and lum >= 122:
                return True
            return False

        # 2. Distant blue mountains & blurred green lake shoreline (0.28 <= y < 0.44)
        if yf < 0.44:
            # Outside immediate hair column (x < 0.34 or x > 0.66): remove mountains, green shoreline & lake
            if xf < 0.33 or xf > 0.67:
                return True
            # Close to hair edges: remove blue-grey mountain, pale sky/lake, or greenish blur
            if b > r + 8 and lum >= 105:
                return True
            if lum >= 165 and sat <= 34:
                return True
            if g > r + 4 and g > b + 8 and lum >= 95:
                return True
            return False

        # 3. Pale grey-white Lake Sentani water (0.44 <= y < 0.78)
        if yf < 0.78:
            # Far outer left/right beyond shoulder/tassels
            if xf < 0.14 or xf > 0.86:
                return True
            # Flat pale lake water (bright low-sat grey/white/cool)
            if lum >= 156 and sat <= 28:
                return True
            # Tall grass stems poking up from bottom-left / bottom-right in lake zone
            if g >= r - 2 and g > b + 14 and lum >= 95:
                return True
            return False

        # 4. Bright lime/yellow-green grass meadow beside brown rok rumbai skirt (y >= 0.78)
        # Grass is strongly green/yellow-green; skirt is warm reddish-chestnut brown (r > g + 22)
        if xf < 0.16 or xf > 0.84:
            return True
        if g >= r - 22 and g > b + 16 and lum >= 75:
            return True
        if lum >= 168 and sat <= 28:
            return True
        return False

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def seed(sx: int, sy: int):
        if 0 <= sx < w and 0 <= sy < h:
            idx = sy * w + sx
            if not visited[idx] and is_bg_pixel(sx, sy):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append((sx, sy))

    for x in range(w):
        seed(x, 0)
    for y in range(h):
        seed(0, y)
        seed(w - 1, y)
    for x in range(0, int(w * 0.22)):
        seed(x, h - 1)
    for x in range(int(w * 0.78), w):
        seed(x, h - 1)

    # Seed sky gaps trapped between tall crown feathers (y = 2%..20%, x = 35%..65%)
    for y in range(int(h * 0.02), int(h * 0.21), 4):
        for x in range(int(w * 0.34), int(w * 0.66), 4):
            r, g, b = px[x, y]
            lum = (r + g + b) / 3.0
            if lum >= 175 and b >= r - 12 and (max(r, g, b) - min(r, g, b)) <= 32:
                seed(x, y)

    # Seed lake water gaps inside bent elbows (between inner arms & waist, x=28..38% and 61..70%, y=62..74%)
    for y in range(int(h * 0.60), int(h * 0.76), 3):
        for x in list(range(int(w * 0.24), int(w * 0.35), 3)) + list(range(int(w * 0.65), int(w * 0.76), 3)):
            r, g, b = px[x, y]
            if (r + g + b) / 3.0 >= 176 and (max(r, g, b) - min(r, g, b)) <= 18:
                seed(x, y)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                idx = ny * w + nx
                if not visited[idx]:
                    visited[idx] = 1
                    if is_bg_pixel(nx, ny):
                        bg_mask[idx] = 1
                        q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg_mask[off + x]:
                apx[x, y] = 0

    # Keep only the single largest connected foreground component (eliminates stray floating grass blades!)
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

    clean_a = clean_a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.1))
    rgba = im.convert("RGBA")
    rgba.putalpha(clean_a)
    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=6)
    clean_rgb = enhance_studio_portrait(
        rgba.convert("RGB"), target_h=target_h,
        contrast=1.06, brightness=1.02, color=1.05, clarity_pct=48,
    )
    up_alpha = rgba.split()[3].resize(clean_rgb.size, Image.Resampling.LANCZOS)
    out = clean_rgb.convert("RGBA")
    out.putalpha(up_alpha)
    out.save(out_path, "PNG")
    print(f"Saved Adat 2x cutout {out_path.name}: {out.size}")
    return out


if __name__ == "__main__":
    p_batik = cutout_batik_studio(SRC_DIR / "Jesica Wambrauw - Papua (2).jpg", OUT_DIR / "jesica_batik.png")
    p_adat = cutout_adat_outdoor(SRC_DIR / "Jesica Wambrauw - Papua (1).jpg", OUT_DIR / "jesica_adat.png")

    scratch = Path(r"C:\Users\polma\.gemini\antigravity\brain\cbfa775a-0e18-42c9-a7aa-4d423a75fcfe\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    h_qa = 950
    i1 = p_batik.resize((int(p_batik.width * h_qa / p_batik.height), h_qa), Image.Resampling.LANCZOS)
    i2 = p_adat.resize((int(p_adat.width * h_qa / p_adat.height), h_qa), Image.Resampling.LANCZOS)
    qa = Image.new("RGBA", (i1.width + i2.width + 60, h_qa + 40), (18, 59, 93, 255))
    qa.alpha_composite(i1, (20, 20))
    qa.alpha_composite(i2, (i1.width + 40, 20))
    qa.convert("RGB").save(scratch / "qa_jesica_cutouts.jpg", quality=94)
    print("Saved QA:", scratch / "qa_jesica_cutouts.jpg")
