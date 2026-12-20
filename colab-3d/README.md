# Arcadia RPG — Image-to-3D di Google Colab (checkpoint-resume)

Membuat karakter 3D bertekstur (`.glb`) dari foto referensi memakai GPU
**T4 gratis** di Google Colab, **satu karakter per run**. Setiap tahap yang
selesai langsung disimpan ke Google Drive, jadi kalau runtime terputus,
Run All berikutnya **melanjutkan dari tahap terakhir** — tidak mengulang
dari awal.

## Isi paket

| File | Fungsi |
|---|---|
| `Arcadia-Text3D-Colab-T4.ipynb` | Notebook Colab siap **Run All** (checkpoint-resume) |
| `arcadia3d_resume.py` | Versi script dari notebook yang sama (`%run arcadia3d_resume.py` di Colab) |
| `idle-cowok.png` | Foto referensi karakter cowok (rambut merah, idle A-pose) |
| `idle-cewek.png` | Foto referensi karakter cewek (rambut cokelat, idle A-pose) |
| `README.md` | Panduan ini |

## Checkpoint di Google Drive

```
MyDrive/Arcadia3D/
├── cowok/
│   ├── 01-foto.png       ← foto referensi yang diunggah
│   ├── 02-rembg.png      ← latar belakang sudah dihapus
│   ├── 03-shape.glb      ← bentuk 3D (belum berwarna)
│   ├── 04-textured.glb   ← hasil akhir bertekstur
│   └── state.json        ← penanda tahap + ukuran + sha256 tiap file
├── cewek/                ← sama, terpisah per karakter
```

Aturan resume-nya:

- Tahap dianggap selesai hanya bila file checkpoint-nya ada di Drive,
  ukurannya masuk akal, dan magic bytes-nya benar (PNG/GLB). File kosong
  atau setengah tertulis dari run yang terputus **tidak** dianggap selesai.
- File ditulis atomik: hasil tahap ditulis ke file `*.tmp.*` dulu, baru
  diganti nama jadi file final dan dicatat di `state.json`. Terputus di
  tengah penulisan tidak merusak checkpoint sebelumnya.
- File valid yang belum tercatat di `state.json` (mis. terputus tepat
  sebelum state ditulis) diadopsi otomatis dan dicatat ulang.
- Tekstur yang gagal (mis. OOM) tidak ditandai selesai: Run All berikutnya
  langsung mencoba tekstur lagi dari `03-shape.glb`, tanpa mengulang
  foto/rembg/bentuk.
- Bila semua tahap sudah jadi, Run All tidak butuh GPU sama sekali —
  langsung verifikasi + unduh `04-textured.glb`.

## Cara menjalankan (satu karakter dulu)

1. Buka [colab.research.google.com](https://colab.research.google.com),
   login akun Google.
2. **File → Upload notebook** → pilih `Arcadia-Text3D-Colab-T4.ipynb`.
3. **Runtime → Change runtime type → T4 GPU** → Save, lalu **Connect**.
   (Kalau T4 tidak tersedia, GPU lain ≥15 GB juga bisa; CPU tidak bisa.)
4. Di sel **Konfigurasi**: `NAMA = 'cowok'` (atau `'cewek'`).
5. **Runtime → Run all**. Setujui akses Google Drive saat diminta
   (untuk checkpoint). Run pertama, unggah foto karakter itu saat sel
   upload muncul — run berikutnya tidak perlu upload lagi.
6. Selesai: `04-textured.glb` ada di Drive dan otomatis terunduh.
   **Kirim GLB itu ke Adi** untuk rigging/animasi + integrasi ke game.
7. Karakter berikutnya: ganti `NAMA`, Run All lagi. Checkpoint karakter
   pertama tidak terganggu.

### Kalau terputus di tengah

Tidak usah panik dan jangan hapus apa pun: buka notebook yang sama
(atau upload ulang), pastikan `NAMA` sama, **Run All** lagi. Sel checkpoint
menampilkan ✅/⬜ per tahap dan hanya tahap ⬜ yang dikerjakan. Ini berlaku
juga bila kuota GPU habis lalu lanjut di akun Google lain — **asal akun
Drive-nya sama** (checkpoint-nya di Drive akun itu).

### Mengulang tahap tertentu

Hasil kurang bagus? Di Konfigurasi set misalnya
`MULAI_ULANG_DARI = 'shape'` (boleh `'foto'`/`'rembg'`/`'shape'`/`'texture'`),
ganti `SEED`/`OCTREE` bila perlu, lalu Run All. File lama tahap itu dan
sesudahnya di-rename jadi `*.bak-<tanggal>` (di-backup, bukan dihapus),
tahap sebelumnya tetap dipakai. Kembalikan `MULAI_ULANG_DARI = ''` sesudahnya.

## Model yang dipakai & alasannya

**Hunyuan3D-2mini-Turbo + FlashVDM** (bentuk) dan **Hunyuan3D-Paint**
(tekstur) dari Tencent.

- Varian **mini-Turbo (0,6 miliar parameter, cukup 5 step)** muat nyaman di
  T4 16 GB asal bentuk dan tekstur dijalankan bergantian — notebook ini
  memang begitu dan membebaskan VRAM di antaranya.
- **TRELLIS** (Microsoft) resmi butuh GPU ≥16 GB terverifikasi A100/A6000
  dan instalasi ekstensi CUDA-nya rapuh di Colab; **InstantMesh** large
  berisiko OOM di 16 GB.
- Lisensi Hunyuan3D: Tencent Hunyuan Community License (non-komersial).
  Cocok untuk proyek pribadi Arcadia RPG; cek lisensi sebelum komersial.

## Estimasi waktu (T4, per karakter)

| Tahap | Pertama kali | Resume (tahap sudah jadi) |
|---|---|---|
| Install dependensi | 3–6 menit | 0 bila versi sudah cocok di runtime yang sama |
| Unduh model | 5–10 menit | diunduh lagi per runtime baru (cache HF sengaja bukan di Drive) |
| Rembg | <1 menit | dilewati |
| Generate bentuk | 1–2 menit | dilewati |
| Tekstur | 2–5 menit | dilewati |

## Troubleshooting

- **"GPU tidak terdeteksi" / VRAM terlalu kecil** — runtime belum T4.
  Runtime → Change runtime type → T4 GPU, lalu Run All lagi. Checkpoint
  yang sudah jadi aman.
- **Colab tidak memberi GPU / kuota habis** — tunggu kuota pulih atau coba
  akun Google lain yang sudah ada. Ingat checkpoint ada di Drive akun
  pertama; akun lain mulai dari folder kosong kecuali folder `Arcadia3D`
  dibagikan/disalin.
- **CUDA out of memory saat tekstur** — `03-shape.glb` tetap aman.
  Turunkan `OCTREE = 160`, Run All lagi: hanya tekstur yang dicoba ulang.
  Atau kirim `03-shape.glb` (bentuk saja) ke Adi.
- **Install ekstensi rasterizer GAGAL** — tekstur mungkin tidak jalan,
  bentuk tetap dihasilkan dan tersimpan. Catat errornya, kirim ke Adi.
- **Hasil kurang bagus** (wajah/pakaian belakang berantakan — wajar untuk
  satu foto): `MULAI_ULANG_DARI = 'shape'`, ganti `SEED`, naikkan
  `OCTREE = 256`, Run All lagi.
- **Drive tidak ter-mount** — checkpoint jatuh ke `/content` dan hilang
  saat runtime putus. Setujui izin Drive lalu Run All lagi.
- **Peringatan versi lama masih termuat setelah install** —
  **Runtime → Restart session**, lalu Run All lagi (checkpoint tetap ada).

## Versi terpin (jangan diubah)

Run nyata di Colab T4 (19 Des 2026) menemukan kegagalan berurutan soal
versi: transformers/diffusers terbaru gagal memuat checkpoint
(`Unexpected key main_image_encoder...`), pin sebagian membuat
`huggingface_hub` turun lalu paket `kernels` bawaan Colab gagal impor.
Sel install mem-pin **semua** paket sekaligus ke era rilis Hunyuan3D-2 —
`transformers==4.46.3`, `diffusers==0.31.0`, `accelerate==1.2.1`,
`huggingface_hub==0.26.2`, `tokenizers==0.20.3`, `safetensors==0.4.5`,
`numpy==2.1.3`, `pillow==11.0.0`, `rembg==2.0.65`,
`onnxruntime==1.20.1` (CPU), `xatlas==0.0.11`, `pymeshlab==2025.7.post1`,
dll — menghapus `kernels`, memasang shim `IncompleteSnapshotError`, dan
melewati pip bila versi terpasang sudah cocok. RAM diringankan: gambar
maks 512px, `OCTREE` default 192, `num_chunks=100000`, `MAX_JOBS=2`.

## Catatan jujur

Logika checkpoint (resume melewati tahap jadi, file setengah tertulis/
korup ditolak, mulai-ulang membackup) sudah diuji lokal dengan Drive
palsu. Run penuh di Colab sampai `04-textured.glb` jadi belum terverifikasi
— kuota GPU gratis akun sempat habis. Kalau ada sel yang error, kirim
tangkapan layar/pesan errornya ke Adi; checkpoint yang sudah ✅ tidak
perlu dibuat ulang.

## Status run 20 Des 2026 + patch error tekstur (tersimpan)

Checkpoint Drive karakter **cowok**: `01-foto.png` ✅, `02-rembg.png` ✅,
`03-shape.glb` ✅, `04-textured.glb` ⬜ (belum). Kuota GPU gratis akun
`arcadiaastore.id@gmail.com` habis, jadi run berikutnya — setelah kuota
pulih, akun Drive yang sama — cukup **Run All**: foto/rembg/shape dilewati
dan langsung lanjut tekstur. Jangan hapus folder `Arcadia3D/cowok`.

Perbaikan error tekstur T4 kini tersimpan permanen di notebook/script
(sel patch sebelum tahap tekstur, idempotent), tidak perlu diulang manual:

- `PAKAI_CACHE_DRIVE = False` — cache model Hugging Face tidak lagi di
  Drive (checkpoint karakter tetap di Drive).
- Tekstur memakai `enable_sequential_cpu_offload()`.
- Patch `hy3dgen/texgen/hunyuanpaint/unet/modules.py`: UNet dimuat
  `float16`, dibangun di perangkat `meta`, checkpoint dibaca
  `torch.load(..., mmap=True)`, lalu `load_state_dict(..., assign=True)`
  agar loading tidak membuat salinan float32 besar di RAM.
- Patch `hy3dgen/texgen/pipelines.py`: model **Delight dibuat no-op**
  (gambar referensi diteruskan apa adanya) supaya tidak ikut dimuat;
  trade-off bayangan/highlight foto tidak dibersihkan otomatis.
- **Restart session setelah numpy berubah**: bila sel install memasang/
  mengubah numpy, lakukan **Runtime → Restart session**, lalu Run All
  lagi. Checkpoint Drive membuat tahap yang sudah jadi dilewati, jadi
  restart tidak mengulang pekerjaan.
