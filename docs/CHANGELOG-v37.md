# v37.0 — Perbaikan karakter hero mendekati contoh (20 Des 2026)

Yahana menilai v36: "Aneeh, tidak seperti contoh". Karakter cowok+cewek
dibangun ulang dan diiterasi dengan render banding sisi-ke-sisi terhadap dua
foto contoh (`docs/hero-v37-banding-contoh.png`):

- Proporsi lebih ramping (skala XZ 0,84), kepala/wajah lebih kecil dan
  membulat lembut, dagu tidak lebar, mata anime rata di wajah (putih almond,
  iris besar, pupil, kilau, garis mata atas) tanpa mata menonjol/pipi bola.
- Rambut helai ribbon pipih berlapis: bob cokelat + poni 7 helai + helai
  samping runcing (cewek); spike merah lebar menyapu, tidak lagi cone tajam
  atau gumpalan afro (cowok).
- Pakaian mengikuti contoh: atasan/rompi biru-ungu crop + ritsleting, ban
  lengan trim merah, rok krem panel terbuka ujung tengah runcing, celana
  pendek krem lipatan, sarung tangan cokelat berjari, sepatu besar membulat
  berstrap dan manset.
- Permukaan smooth (normal per-vertex, segmen tinggi), warna sRGB->linear
  benar sehingga tidak gelap/kusam seperti render v36; mesh digabung per
  material (~20 draw call/karakter), skinning campuran di sendi.
- Rig 18 joint + 8 animasi v36 dipertahankan; QC intake LOLOS kedua
  karakter; sheet pose `docs/hero-sculta-qc-v37.png`.

Catatan proses: eval Sculta dari clone lokal tidak dijalankan pada putaran
ini karena hasil baca repo memicu peringatan keamanan eksekusi sistem;
mesh v37 dibangun prosedural langsung ke glTF skinned
(`scripts/gen_hero_v37.py`, render `scripts/render_hero_v37.py`).
Ini tetap mesh prosedural warna PBR tanpa tekstur gambar, bukan
image-to-3D sekelas Tripo/TRELLIS. Belum teruji visual di HP Yahana.
Server tidak berubah (client saja).
