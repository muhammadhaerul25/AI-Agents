# GARUDA 50 — **THE GUARDIANS OF NUSANTARA**
## Male vs. Female Consistency Cross-Check, Improvement Notes & Delegate Production Template

**Reference Benchmarks Verified:**
- **Female Master (`bengkulu`):** `16_Bengkulu_Suri_Aisyah` · Flora Edition (*Rafflesia arnoldii*)
- **Female Benchmark #2 (`lampung`):** `14_Lampung_Afifah_Rahmadini` · Flora Edition (*Mirabilis jalapa*)
- **Male Master (`sulbar`):** `06_West_Sulawesi_Muhammad_Haerul` · Fauna Edition (*Macrocephalon maleo*) & **Male Benchmark #2 (`jakarta`):** `13_Jakarta_Bintang_Akbar` (*Haliastur indus*)
- **Engine & Config:** [render_delegate.py](render_delegate.py) · [delegates.json](config/delegates.json) · [build_vector_waves.py](shared/scripts/build_vector_waves.py)

---

## 1. Cross-Check Consistency: Female (`bengkulu`) vs. Male (`sulbar`)

| Aspect | Female (`16_Bengkulu_Suri_Aisyah`) | Male (`06_West_Sulawesi_Muhammad_Haerul`) | Status |
| :--- | :--- | :--- | :---: |
| **Canvas & Exports** | 2× Ultra-HD (`6480×2880` Grid, 3× `2160×2880` Tiles, `2160×2880` Single Feed Adat/Batik/No_Photo) | Identical dimensions & 9 output files | ✅ Consistent |
| **Official Header & Title** | `Kemenpora` + `SSEAYP` + `Garuda 50` + `Bebas Neue` title + `Montserrat` subtitle | Identical sizes, y-positions, and Gold `#D9A441` accents | ✅ Consistent |
| **Bottom Vector Ocean Wave** | `garuda_bottom_wave_wide.png` (`6480×500`) & `garuda_bottom_wave_tall.png` (`2240×660`) — Blue dominant + Crimson accent + Gold trim + Nippon Maru | Identical native 2× vector waves & portrait bottom wave-mask clipping | ✅ Consistent |
| **Social Bar Pill** | Vector-drawn `draw_social_pill()` with `Montserrat-600` (`in`, `ig`, `fb`) | Identical vector pill | ✅ Consistent |
| **Uniform Kawung Series Pattern** | `nusantara_kawung.png` flanking Tile 2 emblem + `nusantara_kawung_curve.png` + `garuda_wave_line.png` in Tiles 1 & 3 | Identical uniform Kawung & Curve layer stack | ✅ Consistent |
| **Headline Flanking Wings** | `shared/layers/garuda_feather_1.png` (`h=142`, offset `432`, opacity `0.86`) | `shared/layers/garuda_wing_cluster.png` (`h=132`, offset `436`, opacity `0.88`) | ✅ Intentionally Gendered |
| **Portrait Scale & Symmetry** | Batik `h=1175` / Adat tall Sunting `h=1235` (1:1 eye/chin level) | Batik `h=1650` / Adat Songkok `h=1690` (`bottom=1945`, waist belt + Lipa' Sa'be visible) | ✅ Balanced |
| **Backdrop Logic** | Batik → Marlborough Aerial · Adat → Festival Tabot (Daylight Color, `0.35` / `0.34`) | Batik → Perahu Sandeq Bahari · Adat → Sayyang Pattu'du (Centered Color, `0.35` / `0.34`) | ✅ Consistent |
| **Center Wastra Divider** | `1360×164` straightened Batik Besurek (translational crossfade) | `1360×164` straightened Lipa' Sa'be Mandar (`+2.9°` calibrated) | ✅ Consistent |
| **Corner Wastra Watermark** | `1520×1240` Batik Besurek filigree (`opacity 0.11` / `0.08`) | `1560×1280` Lipa' Sa'be *Sure' Bunga* filigree (`opacity 0.17` / `0.13` to match visual density) | ✅ Harmonized |
| **Single Feed Hero Logic** | Unified centered hero (`cy=685`, `opacity 0.46`, `fit 1020×820`) | Unified centered hero (`cy=635`, `opacity 0.41`, `fit 1030×670`) | ✅ Unified |

---

## 2. Consistency Improvements Applied (Engine + Assets)

1. ✅ **Equalized Corner Watermark Contrast & Resolution (`wastra_watermark_opacity`):** Added `"wastra_watermark_opacity"` / `"wastra_watermark_opacity_single"` in `delegates.json` (`0.17` / `0.13` for Sulbar's delicate pinstripe filigree vs `0.11` / `0.08` for Bengkulu's dense Batik Besurek) and upgraded `bengkulu_wastra_watermark.png` to native 2× (`1520×1240`).
2. ✅ **Dynamic Face `soft_halo` Centering (`render_delegate.py`):** Replaced hardcoded Tile 1/Tile 3 halo coordinates with dynamic `(l_cx, sc(480))` & `(r_cx, sc(520))`.
3. ✅ **Unified Centered `render_single_feed` Hero Placement:** Removed the legacy dual-mirrored `else` hero fallback so ALL delegates (Male & Female) use centered single-feed hero placement with safe edition defaults (`cy=685` Flora / `cy=635` Fauna).
4. ✅ **Updated [MASTER_STANDARD.md](MASTER_STANDARD.md) Schema:** Synced example JSON block to include `wastra_watermark_opacity` and `hero_single_centered` instead of deprecated `hero_pos_single` keys.
5. **Onboarding Guard for Tall Headwear (*Sunting / Siger / Tanjak*):**
   - Keep tall golden crowns cleanly below `y = 335` (`670 px` at 2×) on Single Feed so ~`10–30 px` air gap stays open beneath the `BOTANICAL/WILDLIFE GUARDIAN` pill (`cy = 304`).

---

## 3. Production Template: What Stays the Same vs. What Differs

### A. WHAT STAYS IDENTICAL (Locked Brand System — Never Change)

| Element | Fixed Asset / Rule |
| :--- | :--- |
| **Output Sizes** | `01_Grid_3x1_Tiles` (`2160×2880` × 3) · `02_Single_Feed` (`_Adat`, `_Batik`, `2160×2880`) · `03_Previews` (`Panorama 6480×2880`, `Tile_Guides`) · `04_Templates_No_Photo` (`Grid_3x1`, `Single_Feed`) |
| **Top Logos** | `logo_kemenpora_horizontal.png`, `logo_sseayp_indonesia.png`, `logo_garuda50_vertical.png` (`top_y=36`) |
| **Title & Subtitle** | `Bebas Neue` (`THE GUARDIANS OF NUSANTARA`) + Gold lines + `Montserrat-500` (`50th Ship... 2027`) |
| **Corner Wings** | `shared/layers/garuda_wing_corner.png` (mirrored top-left & top-right corners on both Grid & Single Feed) |
| **Kawung & Wave Accents** | `shared/layers/nusantara_kawung.png` (center emblem flanks), `shared/layers/nusantara_kawung_curve.png` (Tiles 1 & 3), `shared/layers/garuda_wave_line.png` |
| **Center Medallion Frame** | Gold & Navy double ring (`radius=226`, `y=566`), Crimson-Gold diamond markers, Royal `Cinzel` Name, Crimson `Montserrat` Province pill |
| **Bottom Ocean Footer** | `shared/layers/garuda_bottom_wave_wide.png` (Grid) & `shared/layers/garuda_bottom_wave_tall.png` (Single Feed) + Vector Social Pill |
| **Portrait Bottom Clipping** | Both Grid 3×1 and Single Feed portraits clip strictly behind the exact wave curve (`wave_top_y`) |
| **Outfit ↔ Backdrop Pairing** | **Batik / Semi-Formal** → Real Provincial Landmark/Landscape · **Baju Adat** → Real Cultural Procession/Tradition (`opacity ~0.34–0.35`, feathered oval) |
| **Center Wastra Alignment** | Real cloth swatch straightened plumb (`1360×164`), tiled **translationally** (one-way crossfade, never mirrored) |
| **No Floating Stickers** | Zero separate cultural cut-out objects pasted in blank corners (`culture_left`/`culture_right` omitted) |

---

### B. WHAT DIFFERS (Male vs. Female + Per-Province Customization)

| Dimension | **Female Delegate (`"gender": "female"`)** | **Male Delegate (`"gender": "male"`)** |
| :--- | :--- | :--- |
| **Edition & Hero Type** | **`"edition": "flora"`** · Signature Endemic Plant/Flower (18th–19th c. Botanical Lithograph or crisp natural photo) | **`"edition": "fauna"`** · Signature Endemic Animal/Bird (19th c. Zoological Lithograph or crisp natural photo) |
| **Badge & Species Typography** | `"BOTANICAL GUARDIAN  •  <LATIN BINOMIAL>"` — all botanical species use official Latin binomials, e.g. *`Rafflesia arnoldii`*, *`Mirabilis jalapa`* (`Montserrat-700` + crimson `Lobster Two` on Single Feed; `Playfair Italic` on Grid) | `"WILDLIFE GUARDIAN  •  <LATIN BINOMIAL>"` — all wildlife species use official Latin binomials, e.g. *`Macrocephalon maleo`*, *`Haliastur indus`* (`Montserrat-700` + crimson `Lobster Two` on Single Feed; `Playfair Italic` on Grid) |
| **Title Flanking Garuda Wings** | **`shared/layers/garuda_feather_1.png`** (sleek single stylized plume, `h=142`, offset `432`) | **`shared/layers/garuda_wing_cluster.png`** (multi-feather wing cluster, `h=132`, offset `436`) |
| **Mist Canvas Tint** | `"warm_flora"` (blush coral + sage + horizon blue) or `"cool_flora"` (emerald/jade foliage tones) | `"warm_fauna"` (warm sandstone + ochre + maritime horizon blue) |
| **Hero Framing Inside Ring** | Round/Square flora (`hero_scale_grid: ~540`); `Single Feed` centered (`fit 1020×820`, `opacity 0.46`) | Horizontal fauna (`hero_scale_grid: ~510–525` + width bleed); `Single Feed` centered (`hero_single_centered: true`, `fit 1030×670`, `opacity 0.41`) |
| **Portrait Cropping & Height Rule** | Compensate tall headdresses (*Sunting / Siger / Kembang Goyang*): increase `right_height_grid` or trim crown headroom carefully so **face/eye sizes match 1:1** between Batik & Adat and crown clears `y=335` on Single Feed | Show **Songkok/Peci/Tanjak** cleanly + keep Adat **waist belt (*sabuk/bengkung*) & traditional sarong (*Lipa'/Songket*)** visible above the wave crest (`left/right_bottom_grid ~1945` for waist-up cutouts) |
| **4 Province Assets (`delegates/<slug>/assets/`)** | 1. Hero Flora PNG (`~1300–2200 px`)<br>2. Landmark Photo (`2200 px` oval mist)<br>3. Culture Photo (`2200 px` oval mist)<br>4. Wastra Pill (`1360×164`) + Matching Watermark (`1560×1280` Navy filigree) | 1. Hero Fauna PNG (`~2200 px`, clean ground, zero clutter/droppings)<br>2. Landmark Photo (`2200 px` oval mist)<br>3. Culture Photo (`2200 px` oval mist)<br>4. Wastra Pill (`1360×164`) + Matching Watermark (`1560×1280` Navy filigree matching pill pattern) |

---

### C. Ready-to-Use JSON Templates (`02_Guardians_of_Nusantara/config/delegates.json`)

#### Template 1 — Next **Female** Delegate (`edition: "flora"`)
```json
  "<prov_id>": {
    "slug": "<No>_<Provinsi>_<Nama_Lengkap>",
    "name": "<NAMA DELEGASI KAPITAL>",
    "province": "<English Province Name>",
    "gender": "female",
    "edition": "flora",
    "guardian_badge": "BOTANICAL GUARDIAN  •  <NAMA LATIN KAPITAL>",
    "guardian_subtitle": "<Genus species (Nama Latin)>",
    "mist_tone": "warm_flora",
    "hero_asset": "delegates/<No>_<Provinsi>_<Nama>/assets/<flora_hero>.png",
    "landscape_left": "delegates/<No>_<Provinsi>_<Nama>/assets/<landmark_batik_bg>.png",
    "landscape_right": "delegates/<No>_<Provinsi>_<Nama>/assets/<culture_adat_bg>.png",
    "landscape_opacity": 0.35,
    "wastra_watermark": "delegates/<No>_<Provinsi>_<Nama>/assets/<wastra_watermark>.png",
    "wastra_watermark_opacity": 0.11,
    "wastra_watermark_opacity_single": 0.08,
    "batik_divider": "delegates/<No>_<Provinsi>_<Nama>/assets/<wastra_ribbon>.png",
    "photo_left": "delegates/<No>_<Provinsi>_<Nama>/assets/<female_batik>.png",
    "photo_right": "delegates/<No>_<Provinsi>_<Nama>/assets/<female_adat>.png",
    "photo_single": "delegates/<No>_<Provinsi>_<Nama>/assets/<female_adat>.png",
    "photo_single_alt": "delegates/<No>_<Provinsi>_<Nama>/assets/<female_batik>.png",
    "mirror_right_photo": false,
    "left_height_grid": 1175,
    "left_cx_grid": 540,
    "left_bottom_grid": 1485,
    "right_height_grid": 1235,
    "right_cx_grid": 2700,
    "right_bottom_grid": 1420,
    "single_height": 1095,
    "single_bottom": 1425,
    "single_cx_offset": 0,
    "single_alt_height": 1015,
    "single_alt_bottom": 1415,
    "single_alt_cx_offset": 0,
    "hero_scale_grid": 540,
    "hero_y_grid": 566
  }
```

#### Template 2 — Next **Male** Delegate (`edition: "fauna"`)
```json
  "<prov_id>": {
    "slug": "<No>_<Provinsi>_<Nama_Lengkap>",
    "name": "<NAMA DELEGASI KAPITAL>",
    "province": "<English Province Name>",
    "gender": "male",
    "edition": "fauna",
    "guardian_badge": "WILDLIFE GUARDIAN  •  <NAMA LATIN KAPITAL>",
    "guardian_subtitle": "<Genus species (Nama Latin)>",
    "mist_tone": "warm_fauna",
    "hero_asset": "delegates/<No>_<Provinsi>_<Nama>/assets/<fauna_hero>.png",
    "landscape_left": "delegates/<No>_<Provinsi>_<Nama>/assets/<landmark_batik_bg>.png",
    "landscape_right": "delegates/<No>_<Provinsi>_<Nama>/assets/<culture_adat_bg>.png",
    "landscape_opacity": 0.35,
    "wastra_watermark": "delegates/<No>_<Provinsi>_<Nama>/assets/<wastra_watermark>.png",
    "wastra_watermark_opacity": 0.11,
    "wastra_watermark_opacity_single": 0.08,
    "batik_divider": "delegates/<No>_<Provinsi>_<Nama>/assets/<wastra_ribbon>.png",
    "photo_left": "delegates/<No>_<Provinsi>_<Nama>/assets/<male_batik>.png",
    "photo_right": "delegates/<No>_<Provinsi>_<Nama>/assets/<male_adat>.png",
    "photo_single": "delegates/<No>_<Provinsi>_<Nama>/assets/<male_adat>.png",
    "photo_single_alt": "delegates/<No>_<Provinsi>_<Nama>/assets/<male_batik>.png",
    "mirror_right_photo": false,
    "left_height_grid": 1650,
    "left_cx_grid": 540,
    "left_bottom_grid": 1945,
    "right_height_grid": 1690,
    "right_cx_grid": 2700,
    "right_bottom_grid": 1945,
    "single_height": 1480,
    "single_bottom": 1815,
    "single_cx_offset": 0,
    "single_alt_height": 1445,
    "single_alt_bottom": 1815,
    "single_alt_cx_offset": 0,
    "hero_scale_grid": 520,
    "hero_y_grid": 566,
    "hero_single_centered": true,
    "hero_single_cy": 635,
    "hero_single_cx_offset": 0
  }
```
> *(Calibrate `left_height_grid`/`right_height_grid` and `*_bottom_grid` according to whether the delegate cutout stops at waist vs. mid-thigh, keeping **eye height**, **crown-to-chin ratio**, and **waist/belt visibility** equal between Batik and Adat!)*

---

## 4. Fast Onboarding Workflow per New Delegate (4 Steps)
1. **Cutout & Enhance Photos (`2× Ultra-HD Studio Pipeline`):** Put raw Batik + Adat photos in `delegates/<No>_<Provinsi>_<Nama>/raw/`, cut out cleanly (`delegates/<slug>/assets/`), run `decontaminate_cutout_edges` + `enhance_studio_portrait` via [portrait_quality.py](shared/scripts/portrait_quality.py) (`~3000–3400 px` height), and verify zero halo on dark navy QA.
2. **Build 4 Provincial Assets (`delegates/<slug>/assets/`):**
   - Clean 18th/19th-c. Flora/Fauna PNG (clean ground, cohesive botanical/zoological tint, no collage artifacts) or high-res wildlife/botanical photo,
   - Feathered `2200 px` Landmark (`Batik`) & centered Culture (`Adat`) backdrops (no night shadows/occlusions),
   - Plumb-straightened Wastra ribbon (`1360×164`) + matching diagonal `1560×1280` Deep Navy watermark.
3. **Register in `config/delegates.json`** using **Template 1 (Female)** or **Template 2 (Male)**.
4. **Render to `outputs/01_Delegates/<slug>/` & Inspect `03_Previews/Tile_Guides` + `02_Single_Feed` (`_Adat` & `_Batik`):**
   ```powershell
   python 02_Guardians_of_Nusantara/render_delegate.py --id <prov_id>
   ```
