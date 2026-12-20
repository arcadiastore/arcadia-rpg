# v38.0 — Hero smooth, tidak kotak-kotak (20 Des 2026)

Yahana menilai v37: "Terlalu kotak kotak, buat agar smooth atau cari
skill pendukung". Ditemukan akar masalahnya bukan kurang segitiga
(v37 sudah 51-54 rb tris) melainkan bentuk dasar kotak: superellipsoid
exponent kecil (rounded-box), panel pakaian datar, loft sedikit section
sehingga siluet patah, helai rambut ribbon pipih.

Teknik pendukung (skill baru `mesh_smoothing` di custom-skills):
- Loop subdivision 1 iterasi selektif part organik (boundary rule
  Hoppe, weld vertex duplikat, bobot skin terinterpolasi, kompensasi
  shrink 1,2%). Referensi: trimesh `subdivide_loop` (MIT), Easy3D
  subdivision (GPL-3.0); implementasi sendiri di
  `scripts/gen_hero_v38.py` tanpa dependensi baru.
- Superellipsoid di-remap mendekati ellipsoid membulat.
- Loft di-densify Catmull-Rom antar-section; panel pakaian di-densify
  + dome; helai rambut penampang membulat dome-cos tepi taper.
- Resolusi dasar primitif diturunkan agar total tetap wajar mobile:
  cowok 105.024 tris/3,7 MB, cewek 105.224 tris/3,7 MB (v37:
  54/51 rb tris, 1,9/1,8 MB).
- Smooth normals per-vertex dipertahankan; rig 18 joint + 8 animasi
  sama persis; QC intake LOLOS kedua karakter.

Preview: `docs/hero-v38-sebelum-sesudah.png` (contoh vs v37 vs v38),
`docs/hero-v38-banding-contoh.png`, sheet pose
`docs/hero-sculta-qc-v38.png`. Tetap mesh prosedural warna PBR tanpa
tekstur gambar, belum teruji visual di HP Yahana. Server tidak berubah.
