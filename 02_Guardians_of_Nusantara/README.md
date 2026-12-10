# The Guardians of Nusantara — Production Workspace (Garuda 50 CIPY SSEAYP 2027)

Workspace produksi native **2× Ultra-HD** untuk seri pengenalan 20 delegasi Indonesia (**10 Wildlife Guardians** & **10 Botanical Guardians**) — **Master Standard v2**.

---

## Navigasi Cepat

| Dokumen / Folder | Fungsi |
| :--- | :--- |
| [COHORT_ROSTER.md](COHORT_ROSTER.md) | Tracker resmi 20 delegasi (urut jadwal posting `01–20`, spesies Latin, & status) |
| [outputs/README.md](outputs/README.md) | ⭐ **Hub file siap upload Instagram** (Grid 3×1, Single Feed, & Cover Reels 9:16) |
| [docs/MASTER_STANDARD.md](docs/MASTER_STANDARD.md) | Spesifikasi visual baku, grid, warna, tipografi, & rasio pixel 2× |
| [docs/DELEGATE_PRODUCTION_TEMPLATE.md](docs/DELEGATE_PRODUCTION_TEMPLATE.md) | SOP & checklist produksi delegasi baru (Male & Female) |
| [config/delegates.json](config/delegates.json) | Registry konfigurasi seluruh delegasi (aset, crop landmark, posisi foto) |

---

## Struktur Folder

```text
02_Guardians_of_Nusantara/
├── README.md                          # Panduan workspace ini
├── COHORT_ROSTER.md                   # Tracker jadwal post & status 20 delegasi
├── render_delegate.py                 # Engine renderer 2× Ultra-HD utama
├── config/
│   └── delegates.json                 # Registry semua delegasi aktif
├── docs/
│   ├── MASTER_STANDARD.md             # Spesifikasi desain Master Standard v2
│   └── DELEGATE_PRODUCTION_TEMPLATE.md# SOP onboarding delegasi baru
├── shared/
│   ├── fonts/                         # BebasNeue, Cinzel, Montserrat, PlayfairDisplay
│   ├── layers/                        # Logo resmi, vector waves, Garuda wings, Nippon Maru
│   └── scripts/                       # Util kualitas potret & generator wave vector
├── tour_poster/                       # Engine & peta Virtual Tour Poster (Feed 3:4 & Story 9:16)
├── delegates/                         # Workspace produksi per delegasi (01–20)
│   └── <PostNo>_<Province>_<Name>/
│       ├── raw/                       # Foto mentah studio/DSLR asli delegasi
│       ├── references/                # Foto landmark/budaya & plate ilmiah sumber
│       ├── assets/                    # Cutout transparan 2×, hero plate, & Wastra ribbon
│       └── scripts/                   # Script cutout & pembangun aset delegasi
├── incoming_raw/                      # Antrean foto mentah delegasi yang siap diproduksi
├── outputs/                           # ⭐ Seluruh hasil akhir siap publikasi
│   ├── 00_Campaign_Posters/           # Virtual Tour Poster (Feed & Story)
│   └── 01_Delegates/<slug>/           # 10 PNG/delegasi (Grid, Single, Previews, No-Photo, Reels Cover)
└── _archive/                          # Arsip prototipe lama & referensi cadangan yang tidak dipakai
```

---

## Perintah CLI Utama

```powershell
# Render 1 delegasi penuh (10 file 2x Ultra-HD termasuk Reels Cover 9:16)
python 02_Guardians_of_Nusantara/render_delegate.py --id papua

# Render ulang seluruh delegasi terdaftar di config/delegates.json
python 02_Guardians_of_Nusantara/render_delegate.py --id all

# Render ulang khusus Cover Reels 9:16 saja (super cepat)
python 02_Guardians_of_Nusantara/render_delegate.py --id all --reels-only

# Render Virtual Tour Campaign Poster (Feed 3:4 & Story 9:16)
python 02_Guardians_of_Nusantara/tour_poster/render_tour_poster.py
```
