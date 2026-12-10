"""
High-precision 2x studio cutout & quality pipeline for Gastin Gabriel (15 South Kalimantan):
- Cleanly extracts both Batik (Foto Full Body - Gastin.png) & Banjar Adat (Full Body - Gastin Gabriel J.png)
- Uses strictly interior-only protection polygons (eyes/glasses lenses, front shirt buttons, jacket interior)
  leaving neck sides & inter-leg triangle completely open to flood-fill
- Runs shared enhance_studio_portrait (~3050px target height) + decontaminate_cutout_edges
"""

import sys
from collections import deque
from pathlib import Path
from PIL import Image, ImageFilter

BASE_DIR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(BASE_DIR / "shared" / "scripts"))
from portrait_quality import decontaminate_cutout_edges, enhance_studio_portrait  # noqa: E402

DELEGATE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = DELEGATE_DIR / "raw"
OUT_DIR = DELEGATE_DIR / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def point_in_poly(x: float, y: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def cutout_studio_full(
    src_path: Path,
    out_path: Path,
    protected_polys: list[list[tuple[float, float]]],
    crop_bot_ratio: float,
    lum_thresh: float = 236.0,
    sat_thresh: float = 16.0,
    target_h: int = 3050,
) -> tuple[int, int]:
    im = Image.open(src_path).convert("RGB")
    im = im.crop((0, 0, im.width, int(im.height * crop_bot_ratio)))
    w, h = im.size
    px = im.load()

    def is_protected(xf: float, yf: float) -> bool:
        return any(point_in_poly(xf, yf, poly) for poly in protected_polys)

    def is_bg(x: int, y: int) -> bool:
        xf, yf = x / w, y / h
        if is_protected(xf, yf):
            return False
        r, g, b = px[x, y]
        lum = (r + g + b) / 3.0
        sat = max(r, g, b) - min(r, g, b)
        local_lum = lum_thresh - (12.0 if yf > 0.72 else 0.0)
        return lum >= local_lum and sat <= sat_thresh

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

    fg_vis = bytearray(w * h)
    comps = []
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            idx = y * w + x
            if not bg[idx] and not fg_vis[idx]:
                cq = deque([(x, y)])
                fg_vis[idx] = 1
                pts = []
                while cq:
                    cx0, cy0 = cq.popleft()
                    pts.append((cx0, cy0))
                    for nx, ny in ((cx0 - 1, cy0), (cx0 + 1, cy0), (cx0, cy0 - 1), (cx0, cy0 + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if not bg[nidx] and not fg_vis[nidx]:
                                fg_vis[nidx] = 1
                                cq.append((nx, ny))
                comps.append(pts)

    if len(comps) > 1:
        comps.sort(key=len, reverse=True)
        for small in comps[1:]:
            if len(small) < 4000:
                for sx, sy in small:
                    bg[sy * w + sx] = 1

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        off = y * w
        for x in range(w):
            if bg[off + x]:
                apx[x, y] = 0
            elif not is_protected(x / w, y / h):
                r, g, b = px[x, y]
                lum = (r + g + b) / 3.0
                sat = max(r, g, b) - min(r, g, b)
                if lum > 220 and sat < 18:
                    apx[x, y] = int(max(0, min(255, (lum_thresh - lum) * (255.0 / (lum_thresh - 220.0)))))

    alpha = alpha.filter(ImageFilter.GaussianBlur(0.55))

    enhanced_rgb = enhance_studio_portrait(im, target_h=target_h, contrast=1.04, brightness=1.01, color=1.06, clarity_pct=44)
    scaled_w, scaled_h = enhanced_rgb.size
    alpha_hi = alpha.resize((scaled_w, scaled_h), Image.Resampling.LANCZOS)

    rgba = enhanced_rgb.convert("RGBA")
    rgba.putalpha(alpha_hi)

    bb = rgba.getbbox()
    if bb:
        rgba = rgba.crop(bb)

    rgba = decontaminate_cutout_edges(rgba, core_alpha=232, search_r=5)
    rgba.save(out_path, "PNG")
    print(f"Saved crisp cutout: {out_path.name} -> {rgba.size}")
    return rgba.size


def main():
    batik_polys = [
        # Strictly inside face/glasses lenses
        [(0.465, 0.165), (0.550, 0.165), (0.545, 0.255), (0.470, 0.255)],
        # Tapered inside neck -> shoulder slope -> jacket interior (zero overhang beside neck!)
        [(0.478, 0.275), (0.534, 0.275), (0.592, 0.355), (0.642, 0.425), (0.630, 0.720), (0.378, 0.720), (0.355, 0.425), (0.402, 0.355)],
    ]
    cutout_studio_full(
        RAW_DIR / "Foto Full Body - Gastin.png",
        OUT_DIR / "gastin_batik.png",
        protected_polys=batik_polys,
        crop_bot_ratio=0.76,
        lum_thresh=236.0,
        sat_thresh=16.0,
        target_h=3050,
    )

    adat_polys = [
        # Strictly inside face/glasses lenses
        [(0.460, 0.115), (0.545, 0.115), (0.542, 0.215), (0.464, 0.215)],
        # Tapered inside collar -> shoulder slope -> crimson velvet suit interior (zero overhang!)
        [(0.468, 0.245), (0.532, 0.245), (0.598, 0.295), (0.642, 0.355), (0.620, 0.760), (0.375, 0.760), (0.350, 0.355), (0.396, 0.295)],
    ]
    cutout_studio_full(
        RAW_DIR / "Full Body - Gastin Gabriel J.png",
        OUT_DIR / "gastin_adat.png",
        protected_polys=adat_polys,
        crop_bot_ratio=0.80,
        lum_thresh=237.0,
        sat_thresh=15.0,
        target_h=3050,
    )


if __name__ == "__main__":
    main()
