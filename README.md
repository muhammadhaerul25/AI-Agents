# SSEAYP 2027 — Garuda 50 CIPY Production & Cultural Profile Assets

Repositori aset produksi **SSEAYP 2027 (Garuda 50 CIPY)**, mencakup **2× Ultra-HD Design System ("The Guardians of Nusantara")** untuk pengenalan delegasi provinsi, aset brand resmi, foto mentah delegasi, serta paket produksi video & audio profil budaya **Kabupaten Polewali Mandar**.

---

## Struktur Proyek

```text
AI-Agents-Pressmed/
├── 01_Brand_and_Source_Assets/        # Pedoman brand, template referensi & arsip sumber
│   ├── Brand Guideline Garuda 50 CIPY SSEAYP 2027.pdf
│   ├── Coming Soon (2).png
│   ├── Official_Assets/               # Logo resmi HD, aset Garuda 50 & elemen Nusantara
│   ├── Reference_Templates/           # Referensi layout grid 3x1 & template feed
│   └── Source_Archives_ZIP/           # Arsip ZIP sumber asli
├── 02_Delegate_Raw_Photos/            # Foto studio mentah masing-masing delegasi
│   ├── 05_Bengkulu_Suri_Aisyah/       # Foto Batik & Baju Adat Suri Aisyah (Bengkulu)
│   └── 16_Sulawesi_Barat_Muhammad_Haerul/
├── Design_Guardians/                  # Pipeline render 2× Ultra-HD "The Guardians of Nusantara"
│   ├── MASTER_STANDARD.md             # Standar baku final (Grid 3x1 6480×2880 & Single Feed 2160×2880)
│   ├── render_delegate.py             # Engine renderer 2× Ultra-HD per delegasi
│   ├── config/delegates.json          # Konfigurasi delegasi, flora/fauna, backdrop & posisi foto
│   ├── fonts/                         # Font standar (Cinzel, Montserrat, Playfair Display, Lobster Two)
│   ├── layers/                        # Logo HD header, bottom wave, burung Garuda & ornament
│   ├── assets_provinces/              # Aset flora/fauna, wastra & backdrop budaya per provinsi
│   ├── photos_delegates/              # Cutout PNG transparan + script cutout per delegasi
│   ├── references/                    # Foto referensi landmark & satwa per provinsi
│   └── outputs/                       # Hasil render Grid 3x1, Tiles & Single Feeds (2× Ultra-HD)
├── Footage/                           # Video proyek utama (lokal, gitignored)
│   ├── Raw/                           # Footage mentah (IMG_3894_Raw.MOV)
│   └── Exports/                       # Hasil render dengan audio (IMG_3895_With_Audio.MOV)
├── Reference_Videos/                  # 11 video referensi & B-roll Polman (lokal / GitHub Releases)
│   ├── 01_Profil_Daerah/              # Profil & potensi Polewali Mandar (01–02)
│   ├── 02_Sayyang_Pattudu/            # Dokumenter & festival Sayyang Pattu'du (03, 07)
│   ├── 03_Festival_Sandeq/            # Dokumentasi Festival Sandeq (04–06)
│   └── 04_Musik_dan_Tari_Mandar/      # Lagu daerah & tari tradisional Mandar (08–11)
└── SSEAYP_2027_Audio_Assets/          # Paket audio scoring & dokumentasi (tracked di Git)
    ├── 01_Cinematic_Music/            # Musik latar sinematik utama
    ├── 02_Mandar_Traditional_Music/   # Stem WAV asli Mandar (Rebana, Kacapi, Pakkalinda'daq)
    ├── 03_Sound_Effects/              # Ambience laut/angin, whoosh, riser, impact
    ├── 04_Original_Footage_Audio/     # Audio asli footage (Garuda 50, Pakkalinda'daq, dialog)
    ├── 05_Alternatives/               # Opsi musik latar alternatif
    └── 06_Documentation/              # Cue sheet PDF, manifest Excel, lisensi & panduan edit
```

---

## Design System — The Guardians of Nusantara

Pipeline desain pengenalan delegasi provinsi menggunakan standar **2× Ultra-HD** yang dikunci pada [Design_Guardians/MASTER_STANDARD.md](Design_Guardians/MASTER_STANDARD.md):

- **Grid 3×1 Panorama:** `6480×2880 px` + 3 potongan tile `2160×2880 px`
- **Single Feed (Batik & Adat):** `2160×2880 px`
- **Render delegasi:**
  ```powershell
  python Design_Guardians\render_delegate.py --id bengkulu
  ```

---

## Panduan Audio Scoring (SSEAYP 2027)

Seluruh panduan pemasangan audio di CapCut / Premiere / DaVinci tersedia di `SSEAYP_2027_Audio_Assets/06_Documentation/`:

- [Panduan Simpel Per Scene](SSEAYP_2027_Audio_Assets/06_Documentation/Panduan_Simpel_Per_Scene.md) — panduan cepat tinggal tarik ke timeline per scene.
- [Panduan Urutan Edit Audio Per Row](SSEAYP_2027_Audio_Assets/06_Documentation/Panduan_Urutan_Edit_Audio_Per_Row.md) — detail 4-track mixing, timecode, dan gain staging (24 row).
- [Audio Scoring Cue Sheet (PDF)](SSEAYP_2027_Audio_Assets/06_Documentation/Audio_Scoring_Cue_Sheet.pdf) & [Audio Asset Manifest (XLSX)](SSEAYP_2027_Audio_Assets/06_Documentation/Audio_Asset_Manifest.xlsx).
- [License References](SSEAYP_2027_Audio_Assets/06_Documentation/License_References.txt) — daftar lisensi dan atribusi seluruh aset audio.

---

## Koleksi Video Referensi & B-Roll (iPad & CapCut Ready)

Semua video referensi telah dioptimalkan dalam kualitas tertinggi (**4K / 2K / 1080p Full HD**) menggunakan codec **H.264 (`avc1`) + Audio AAC (`mp4a`)** dengan container **Apple MP4 (`mp42` + `faststart`)**, sehingga **100% kompatibel untuk diputar langsung di iPad dan diedit di CapCut iPad**.

> Karena GitHub membatasi ukuran file di dalam commit Git standar maksimal 100 MB, seluruh file video berukuran penuh (total ~4.92 GB) disimpan di **[GitHub Releases (v1.0)](https://github.com/muhammadhaerul25/AI-Agents/releases/tag/v1.0)** agar dapat diunduh langsung dengan kecepatan penuh tanpa batas kuota.

| No | Kategori | Judul Video | Resolusi & FPS | Ukuran | Download (MP4) | YouTube |
| :- | :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | `01_Profil_Daerah` | **Selayang Pandang Kabupaten Polewali Mandar 2024 (Perbaikan)** | 2560×1440 (2K QHD, 30fps) | 1,505.1 MB | [Download](https://github.com/muhammadhaerul25/AI-Agents/releases/download/v1.0/01-Selayang-Pandang-Kabupaten-Polewali-Mandar-2024-TfnoKThwCuA.mp4) | [YouTube](https://youtu.be/TfnoKThwCuA) |
| **02** | `01_Profil_Daerah` | **Potensi Kabupaten Polewali Mandar Tahun 2025** | 1920×1080 (1080p, 30fps) | 180.5 MB | [Download](https://github.com/muhammadhaerul25/AI-Agents/releases/download/v1.0/02-Potensi-Kabupaten-Polewali-Mandar-2025-5xXD60KYYNE.mp4) | [YouTube](https://youtu.be/5xXD60KYYNE) |
| **03** | `02_Sayyang_Pattudu` | **Dokumenter Saiyang Pattuqduq - Tradisi Budaya Mandar** | 1920×1080 (1080p, 60fps) | 325.4 MB | [Download](https://github.com/muhammadhaerul25/AI-Agents/releases/download/v1.0/03-Dokumenter-Saiyang-Pattuqduq-Ccn0-YZyUmI.mp4) | [YouTube](https://youtu.be/Ccn0-YZyUmI) |
| **04** | `03_Festival_Sandeq` | **Festival Sandeq 2022 - Indonesia Mendukung IKN (Chapter 2)** | 1920×1080 (1080p, 60fps) | 379.7 MB | [Download](https://github.com/muhammadhaerul25/AI-Agents/releases/download/v1.0/04-Festival-Sandeq-2022-Chapter-2-HEEV0pXAYDQ.mp4) | [YouTube](https://youtu.be/HEEV0pXAYDQ) |
| **05** | `03_Festival_Sandeq` | **Festival Sandeq 2022 - Indonesia Mendukung IKN (Reportase)** | 1920×1080 (1080p, 30fps) | 369.4 MB | [Download](https://github.com/muhammadhaerul25/AI-Agents/releases/download/v1.0/05-Festival-Sandeq-2022-Reportase-xfTdpsQ6K8k.mp4) | [YouTube](https://youtu.be/xfTdpsQ6K8k) |
| **06** | `03_Festival_Sandeq` | **Festival Sandeq 2022, Indonesia Mendukung IKN (Chapter 2 - Alt)** | 1920×1080 (1080p, 60fps) | 322.4 MB | [Download](https://github.com/muhammadhaerul25/AI-Agents/releases/download/v1.0/06-Festival-Sandeq-2022-Chapter-2-09jebfYd0QY.mp4) | [YouTube](https://youtu.be/09jebfYd0QY) |
| **07** | `02_Sayyang_Pattudu` | **175 Kuda 1.832 Pessawe, Parrawana & Pakkalindaqdaq - Festival Saiyang Pattuqduq** | 1920×1080 (1080p, 30fps) | 213.9 MB | [Download](https://github.com/muhammadhaerul25/AI-Agents/releases/download/v1.0/07-Festival-Saiyang-Pattuqduq-175-Kuda-V9pzmfBbqUg.mp4) | [YouTube](https://youtu.be/V9pzmfBbqUg) |
| **08** | `04_Musik_dan_Tari_Mandar` | **Tenggang Tenggang Lopi (Lagu Daerah Mandar) - Ifan Suady Feat Putri Resky** | 1920×1080 (1080p, 60fps) | 127.2 MB | [Download](https://github.com/muhammadhaerul25/AI-Agents/releases/download/v1.0/08-Tenggang-Tenggang-Lopi-Cover-b4QfReE1PAI.mp4) | [YouTube](https://youtu.be/b4QfReE1PAI) |
| **09** | `04_Musik_dan_Tari_Mandar` | **Lita Mandar - Kilal Ista ft. Nilam Sari X Masher Films (Cover)** | 1920×1080 (1080p, 24fps) | 129.5 MB | [Download](https://github.com/muhammadhaerul25/AI-Agents/releases/download/v1.0/09-Lita-Mandar-Kilal-Ista-Nilam-Sari-un-EpFMtbH0.mp4) | [YouTube](https://youtu.be/un-EpFMtbH0) |
| **10** | `04_Musik_dan_Tari_Mandar` | **Lita Mandar - Ifan Suady X Putri Resky & Ahmad Maulana** | 3840×2160 (4K UHD, 30fps) | 1,251.2 MB | [Download](https://github.com/muhammadhaerul25/AI-Agents/releases/download/v1.0/10-Lita-Mandar-Ifan-Suady-Putri-Resky-4K-JM6A26A4J0s.mp4) | [YouTube](https://youtu.be/JM6A26A4J0s) |
| **11** | `04_Musik_dan_Tari_Mandar` | **Tari Kecapi Mandar - Ujian Praktikum Seni Budaya XII D2** | 1920×1080 (1080p, 30fps) | 62.4 MB | [Download](https://github.com/muhammadhaerul25/AI-Agents/releases/download/v1.0/11-Tari-Kecapi-Mandar-XII-D2-etA0JhsZBDc.mp4) | [YouTube](https://youtu.be/etA0JhsZBDc) |
