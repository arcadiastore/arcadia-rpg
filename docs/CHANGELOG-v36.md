# v36.0 — Karakter hero Sculta dari foto Yahana (20 Des 2026)

Perintah Yahana: "Buatkan karakternya" + dua foto chibi (cewek bob cokelat
mata merah atasan biru-ungu rok krem; cowok rambut merah spiky rompi
biru-ungu celana krem sarung tangan+sepatu cokelat besar).

## Hasil
- Mesh dibangun Sculta per bagian bernama (kepala, rambut/poni/spike, mata
  anime berlapis, torso, lengan atas/bawah, tangan, rok/celana, kaki,
  sepatu besar), warna sesuai foto. Resep `sculta-recipes/hero-{cowok,cewek}.sculta`,
  generator `scripts/gen_sculta_heroes.py`, eval `--strict --scene` watertight.
- Catatan teknis: rotasi Sculta dalam derajat; export GLB Sculta mendedup
  mesh bertopologi sama (bagian kanan hilang) — diatasi variasi segmen/rings/
  subsurf + perturbasi ukuran berbasis nama, terverifikasi 0 mesh berbagi.
- Rig + animasi Python (`scripts/rig_sculta_heroes.py`): skeleton
  hips/spine/chest/head/upperarm/lowerarm/hand/handslot/upperleg/lowerleg/foot,
  skinning rigid per bagian, animasi Idle/Walking_A/Running_A/
  1H_Melee_Attack_Chop/Jump_Full_Short/Death_A/Hit_A/Cheer.
- QC intake hero (`cek-hero-glb.py`) LOLOS kedua karakter: semua slot equip
  + animasi wajib. QC visual pose `docs/hero-sculta-qc-v36.png`
  (rasterizer software `work/render_hero_qc.py`): jalan/lari/serang/lompat
  terbukti bergerak.
- Integrasi: Gaya Petualang cowok=`hero_cowok`, cewek=`hero_cewek` skala 0,95;
  Gaya Penyihir tetap KayKit mage/cleric. Equip menempel bone
  head/chest/hips/handslot/foot seperti sebelumnya.

## Batas jujur
- Ini mesh prosedural Sculta (material warna PBR, tanpa tekstur gambar),
  bukan hasil image-to-3D sekelas Tripo/TRELLIS; detail wajah/pakaian
  disederhanakan. Menunggu penilaian visual Yahana.
- Belum teruji visual di HP Yahana; orientasi equip di bone hero baru
  perlu dinilai di perangkat.
- Server tidak berubah (client saja).

## Uji
- `work/smoke_v36.js`, smoke v35, server test.
