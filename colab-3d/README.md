# Arcadia RPG — Text/Image-to-3D gratis di Google Colab (GPU T4)

Paket ini membuat karakter 3D bertekstur (`.glb`) dari foto referensi kita
atau dari text prompt, memakai GPU **T4 gratis** di Google Colab.
Tidak perlu Meshy/Tripo berbayar — modelnya open-source dan file hasilnya
langsung bisa diunduh.

## Isi paket

| File | Fungsi |
|---|---|
| `Arcadia-Text3D-Colab-T4.ipynb` | Notebook Colab siap **Run All** |
| `idle-cowok.png` | Foto referensi karakter cowok (rambut merah, idle A-pose) |
| `idle-cewek.png` | Foto referensi karakter cewek (rambut cokelat, idle A-pose) |
| `README.md` | Panduan ini |

## Model yang dipakai & alasannya

**Hunyuan3D-2mini-Turbo + FlashVDM** (bentuk) dan **Hunyuan3D-Paint**
(tekstur) dari Tencent.

- Resmi Hunyuan3D-2: bentuk saja ±6 GB VRAM, bentuk+tekstur ±16 GB.
  Varian **mini-Turbo (0,6 miliar parameter, cukup 5 step)** jauh lebih
  ringan, jadi muat nyaman di T4 16 GB asal bentuk dan tekstur dijalankan
  bergantian — notebook ini memang menjalankannya bergantian dan
  membebaskan VRAM di antaranya.
- **TRELLIS** (Microsoft) resmi butuh GPU ≥16 GB yang terverifikasi di
  A100/A6000 dan instalasi ekstensi CUDA-nya rapuh di Colab.
- **InstantMesh** varian large berisiko kehabisan VRAM di 16 GB dan
  dependensinya tua/terkunci versi lama.
- Lisensi Hunyuan3D: Tencent Hunyuan Community License (non-komersial).
  Cocok untuk proyek pribadi Arcadia RPG; cek lisensi sebelum komersial.

## Cara menjalankan

1. Buka [colab.research.google.com](https://colab.research.google.com),
   login akun Google.
2. **File → Upload notebook** → pilih `Arcadia-Text3D-Colab-T4.ipynb`.
3. **Runtime → Change runtime type → T4 GPU** → Save, lalu **Connect**.
   (Kalau T4 tidak tersedia, GPU lain ≥15 GB juga bisa; CPU tidak bisa.)
4. (Opsional) Di sel **Konfigurasi**: `MODE = 'foto'` memakai foto
   referensi (disarankan). Ganti ke `MODE = 'teks'` dan ubah prompt bila
   ingin membuat karakter dari teks.
5. **Runtime → Run all**.
6. Saat sel upload muncul, unggah `idle-cowok.png` dan `idle-cewek.png`
   sekaligus (dua file). Mode teks tidak perlu upload.
7. Tunggu sampai selesai. Di akhir, browser otomatis mengunduh:
   - `hero-cowok.glb`
   - `hero-cewek.glb`
8. **Kirim kedua GLB itu ke Adi** (chat/WA) untuk diintegrasikan ke game:
   dipasang sebagai hero cowok/cewek, equipment mengikuti, lalu rigging
   dan animasi idle/jalan/lari/serang menyusul (jalur gratisnya Mixamo,
   dijelaskan di sel terakhir notebook).

## Estimasi waktu (T4)

| Tahap | Pertama kali | Run berikutnya* |
|---|---|---|
| Install dependensi | 3–6 menit | ±1 menit |
| Unduh model (bentuk+tekstur) | 5–10 menit | 0 (sudah ada) |
| Generate bentuk 2 karakter | 1–3 menit | 1–3 menit |
| Tekstur 2 karakter | 4–10 menit | 4–10 menit |
| **Total** | **±15–25 menit** | **±6–12 menit** |

\* Selama runtime Colab yang sama masih hidup. Runtime gratis bisa putus
setelah idle lama; kalau putus, ulangi Run All dari awal.

## Troubleshooting

- **"GPU tidak terdeteksi" / VRAM terlalu kecil** — runtime belum T4.
  Runtime → Change runtime type → T4 GPU, lalu Run All lagi.
- **Colab tidak memberi GPU / antre** — kuota GPU gratis habis sementara.
  Tunggu beberapa jam atau coba akun Google lain yang sudah ada.
- **CUDA out of memory saat tekstur** — notebook otomatis jatuh ke GLB
  bentuk saja (`hero-*-bentuk.glb` tetap terunduh sebagai
  `hero-cowok.glb`/`hero-cewek.glb`). Kirim saja ke Adi, atau turunkan
  `OCTREE = 192` di sel Konfigurasi lalu Run All lagi.
- **Install ekstensi rasterizer GAGAL** — tekstur mungkin tidak jalan,
  tetapi bentuk tetap dihasilkan. Catat pesan errornya dan kirim ke Adi.
- **Hasil kurang bagus** (wajah/pakaian belakang berantakan — wajar untuk
  satu foto): ganti `SEED`, naikkan `OCTREE = 384`, atau pakai foto
  referensi yang lebih bersih, lalu Run All lagi.
- **Upload tidak muncul / file tidak dikenal** — nama file harus persis
  `idle-cowok.png` dan `idle-cewek.png`.
- **Runtime disconnect di tengah** — file di Colab hilang. Run All ulang;
  unduh GLB segera setelah selesai.

## Catatan jujur

Notebook ini **belum dijalankan Adi di Colab** (Adi tidak punya sesi Colab
Yahana) — sintaks dan alurnya sudah divalidasi lokal dan mengikuti API
resmi Hunyuan3D-2, tetapi hasil pertama di T4 adalah uji sebenarnya.
Kalau ada sel yang error, kirim tangkapan layar/pesan errornya ke Adi
untuk diperbaiki.
