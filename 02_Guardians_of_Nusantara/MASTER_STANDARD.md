# MASTER DESIGN STANDARD — **THE GUARDIANS OF NUSANTARA**
- **Master Female / Flora:** **05 Bengkulu — Suri Aisyah** (*Rafflesia arnoldii*) & **07 Lampung — Afifah Rahmadini** (*Mirabilis jalapa*)
- **Master Male / Fauna:** **16 West Sulawesi — Muhammad Haerul** (*Macrocephalon maleo*) & **08 Jakarta — Bintang Akbar** (*Haliastur indus*)

Standar desain, proporsi, aset, dan alur kerja resmi untuk seluruh **20 Delegasi Garuda 50 CIPY SSEAYP 2027**.
Master Engine: [render_delegate.py](render_delegate.py) · Config Registry: [delegates.json](config/delegates.json) · Cohort Roster: [COHORT_ROSTER.md](COHORT_ROSTER.md) · Male/Female Production Template: [DELEGATE_PRODUCTION_TEMPLATE.md](DELEGATE_PRODUCTION_TEMPLATE.md).

---

## 1. Spesifikasi Kanvas & Output (2× Ultra-HD)
Semua output dirender native pada skala **`S = 2` (2× Ultra-HD)** agar logo, tagline kecil, dan tekstur tetap tajam saat di-zoom:
1. **Grid 3 × 1 Panorama:** `6480 × 2880 px` (`RGB PNG`) — versi berfoto & `_No_Photo` (template).
2. **Grid 3 × 1 Tile Guides:** `6480 × 2880 px` — garis merah bantu di `x = 2160` & `4320`.
3. **3 Tile Instagram Siap Upload:** `tile_1_left`, `tile_2_center`, `tile_3_right` masing-masing **`2160 × 2880 px`**.
4. **Single Feed:** **`2160 × 2880 px`** untuk varian **Baju Adat** (utama), **Batik** (`_Batik`), dan **Template Tanpa Foto** (`_No_Photo`).

---

## 2. Arsitektur Visual Baku

### A. Aturan Sumber Aset (*100% Real-First, No AI Scrapbook*)
- **Logo Header Resmi:** Wajib diambil dari aset HD di [01_Brand_Assets/Official_Assets/1. Assets/](../01_Brand_Assets/Official_Assets/1.%20Assets/) yang terpasang di [shared/layers/](shared/layers/):
  - `logo_kemenpora_horizontal.png` (`1999 × 1010` RGBA)
  - `logo_sseayp_indonesia.png` (`2754 × 1744` RGBA)
  - `logo_garuda50_vertical.png` (`1128 × 1175` RGBA)
- **Flora / Fauna Khas Provinsi:**
  - Prioritas 1: **Plat botani / zoologi historis (Public Domain)** di Wikimedia Commons / BHL beresolusi tinggi, *clean cutout*.
  - Prioritas 2: **Foto alam nyata** (CC0/CC-BY) dengan *clean editorial cutout*.
  - Prioritas 3: AI *fallback* **hanya** jika tidak tersedia sumber asli, dengan warna & gaya naturalis selaras.
- **Latar Belakang Mengikuti Busana (Grid 3×1 & Single Feed):**
  - **Busana Batik / Wastra Modern (Tile 1 & Single Feed `_Batik`):** Foto berwarna asli **Landmark / Lanskap Ikonik Provinsi** (*feathered oval*, `opacity ~0.34–0.35`, kontras cerah & natural).
  - **Baju Adat Tradisional (Tile 3 & Single Feed utama):** Foto berwarna asli **Budaya / Upacara / Tradisi Daerah** (siang hari / terang, bebas latar hitam pekat & bebas kendaraan/keramaian yang mengganggu).
- **Kain Wastra Asli (Tile 2 Divider & Watermark Tile 1/3):**
  - **Pita Pembatas (`batik_divider`, `1360 × 164 px`):** Potongan kain wastra khas daerah yang diluruskan presisi secara geometris dan disambung **searah (*translational crossfade*, DILARANG *mirror pinch*)**.
  - ***Watermark* Samping (`wastra_watermark`):** Motif kain wastra diolah 2× (`~1520×1240` s.d. `1560×1280`) menjadi *Deep Navy* (`#123B5D`) pudar diagonal menyatu selaras dengan motif kapsul tengah (`wastra_watermark_opacity`: `0.11` / `0.08` untuk batik rapat; `0.16–0.17` / `0.13` untuk tenun garis halus).
- **Standar Kualitas Foto Delegasi 2× ([portrait_quality.py](shared/scripts/portrait_quality.py)):** Seluruh cutout Batik & Adat diproses pada resolusi target `~3000–3400 px` menggunakan *YCbCr chroma denoise*, *thresholded luminance clarity*, serta `decontaminate_cutout_edges()` agar tepi rambut/hijab/mahkota/songkok bebas halo putih, abu-abu, atau cyan.
- **Tanpa Stiker Budaya Melayang:** Tidak menaruh potongan/medali benda budaya terpisah di ruang kosong Tile 1, Tile 3, maupun Single Feed agar fokus visual tetap bersih dan *scalable*.

### B. Tipografi Resmi (`shared/fonts/`)
- **Headline Utama:** `BebasNeue-Regular.ttf` (`THE GUARDIANS OF NUSANTARA`, Deep Navy `#123B5D`, garis emas kanan-atas & kiri-bawah).
- **Subjudul Program:** `Montserrat-500.ttf` (`The 50th Ship for Southeast Asian and Japanese Youth Program 2027`).
- **Nama Delegasi (Grid Tile 2 & Single Feed Plaque):** `Cinzel-700.ttf` (Kapital *tracked*, Deep Navy; pada Single Feed dibingkai plakat putih-emas `240/255` agar tetap kontras di atas busana).
- **Provinsi:** `Montserrat-700.ttf` (Kapital *wide-tracking* di dalam pita crimson `#B01A22` berbingkai garis tipis Gold `#D9A441`). **Seluruh nama provinsi wajib dalam Proper English resmi** (contoh: `West Sulawesi`, `Jakarta`, `West Java`, `North Sumatra`).
- **Nama Spesies Flora/Fauna:** Seluruh **Flora maupun Fauna** wajib memakai **nama Latin binomial resmi** (`Genus species`, contoh: `Rafflesia arnoldii`, `Mirabilis jalapa`, `Macrocephalon maleo`, `Haliastur indus`):
  - Grid Tile 2: `PlayfairDisplay-Italic-700.ttf` (Deep Navy, diapit garis emas & permata merah).
  - Single Feed Top Badge: `Montserrat-700.ttf` (`BOTANICAL GUARDIAN` untuk Flora / `WILDLIFE GUARDIAN` untuk Fauna) + berlian merah + `LobsterTwo-700Italic.ttf` (merah marun — *playful & editorial*).
- **Social Media Pill:** 100% vektor + `Montserrat-600.ttf` (tidak memakai aset raster lama).

### C. Aturan Simetri, Centering & Rasio Foto Delegasi
1. **Centering per Tile:**
   - Wajah & sumbu badan delegasi wajib berada di pusat masing-masing tile (`x ≈ 540` / `1080` 2× pada Tile 1, `x ≈ 2700` / `5400` 2× pada Tile 3) serta sejajar sumbu tengah di Single Feed (memakai `single_cx_offset` bila pose asimetris atau bermahkota miring).
2. **Keseimbangan Rasio 1:1 (Batik vs Baju Adat):**
   - Ukuran **kepala/wajah & bahu** antara foto Batik dan Baju Adat wajib disetarakan (mengkompensasi tinggi sunting/mahkota/tanjak via `left_height_grid` vs `right_height_grid` dan `single_height` vs `single_alt_height`).
3. **Batas Aman Tile Instagram (`2160` & `4320` di 2×) & Sayap Berdasarkan Gender:**
   - Bulu/Sayap Garuda diletakkan simetris mengapit headline di dalam Tile 2 dengan jarak aman **~80px** dari garis potong dan **~34px** dari huruf judul: **`shared/layers/garuda_feather_1.png`** khusus untuk **Female Delegate** (`"gender": "female"`), dan **`shared/layers/garuda_wing_cluster.png`** khusus untuk **Male Delegate** (`"gender": "male"`).
4. **Potongan Bawah Single Feed:**
   - Ujung bawah foto Single Feed dimasking mengikuti **kurva atas alami `garuda_bottom_wave_tall.png`** kolom demi kolom agar tidak pernah muncul potongan garis datar atau kebocoran di bawah bar media sosial.

---

## 3. Skema Konfigurasi Delegasi Baru (`config/delegates.json`)
Setiap delegasi baru tinggal ditambahkan satu blok JSON:
```json
"<id_provinsi>": {
  "slug": "<No>_<Provinsi>_<Nama_Lengkap>",
  "name": "<NAMA KAPITAL>",
  "province": "<English Province Name>",
  "gender": "female | male",
  "edition": "flora | fauna",
  "guardian_badge": "BOTANICAL/WILDLIFE GUARDIAN  •  <SPESIES KAPITAL>",
  "guardian_subtitle": "<Nama Spesies Title Case>",
  "mist_tone": "warm_flora | warm_fauna | cool_flora",
  "hero_asset": "delegates/<No>_<Provinsi>_<Nama>/assets/<hero_cutout>.png",
  "landscape_left": "delegates/<No>_<Provinsi>_<Nama>/assets/<landmark_batik_bg>.png",
  "landscape_right": "delegates/<No>_<Provinsi>_<Nama>/assets/<culture_adat_bg>.png",
  "landscape_opacity": 0.35,
  "wastra_watermark": "delegates/<No>_<Provinsi>_<Nama>/assets/<wastra_watermark>.png",
  "wastra_watermark_opacity": 0.11,
  "wastra_watermark_opacity_single": 0.08,
  "batik_divider": "delegates/<No>_<Provinsi>_<Nama>/assets/<wastra_ribbon_2x>.png",
  "photo_left": "delegates/<No>_<Provinsi>_<Nama>/assets/<foto_batik>.png",
  "photo_right": "delegates/<No>_<Provinsi>_<Nama>/assets/<foto_adat>.png",
  "photo_single": "delegates/<No>_<Provinsi>_<Nama>/assets/<foto_adat>.png",
  "photo_single_alt": "delegates/<No>_<Provinsi>_<Nama>/assets/<foto_batik>.png",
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
  "hero_y_grid": 566,
  "hero_single_centered": true,
  "hero_single_cy": 685,
  "hero_single_cx_offset": 0
}
```
Render seluruh format otomatis lewat satu perintah:
```powershell
python 02_Guardians_of_Nusantara/render_delegate.py --id <id_provinsi>
```

---

## 4. Checklist QC Wajib Sebelum Delegasi Dinyatakan Final
1. **Logo & Teks 2× Ultra-HD:** Semua teks header, pil nama/provinsi, dan bar media sosial tajam saat di-zoom 200%.
2. **Garis Potong Tile (`Grid_3x1_Tile_Guides`):** Bulu/sayap Garuda, ornamen seragam Kawung & Kawung Curve, *wave line*, dan tubuh delegasi tidak ada yang terpotong di `x = 2160` & `4320`.
3. **Keseimbangan Rasio & Centering:** Wajah delegasi di Tile 1 & Tile 3 berada di tengah masing-masing tile dengan tinggi kepala/bahu setara (`1:1`), baik di Grid 3×1 maupun Single Feed.
4. **Kesesuaian Latar & Wastra:** Latar Batik menampilkan landmark/lanskap daerah; latar Baju Adat menampilkan foto budaya daerah; pita wastra lurus tanpa sambungan *mirror* yang terjepit.
5. **Tepi Bawah Ombak:** Tidak ada sisa rok/baju yang menyembul di bawah bar media sosial atau di balik celah putih ombak.
