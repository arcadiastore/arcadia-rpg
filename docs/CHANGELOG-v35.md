# v35.0 — Semua item 3D Sculta (20 Des 2026)

Perintah Yahana: "Buat semua item 3D untuk game arcadia, Mesh dan lain2 yang dibutuhkan",
setelah uji pedang naga Sculta v2 (pelindung sayap naga melengkung) disetujui.

## Hasil: 60 GLB parametrik Sculta (1,97 MB total)
- WeaponR 13: pedang besi/naga/api/es, kapak perang/naga, tongkat kristal/tengkorak/bintang,
  busur kayu/naga, tombak besi, trisula.
- WeaponL 6: belati bayangan, perisai besi/naga/suci, buku sihir, orb aether.
- Hat 8: helm besi/naga/api, topi penyihir, mahkota suci/naga, tudung bayangan, diadem kristal.
- Wings 4: sayap naga melengkung bermembran, sayap suci, sayap kristal, cape penyihir.
- Acc 4: liontin giok, amulet petir, cincin naga/kristal.
- Shoes 2, Bottom 2, Tshirt 2 (GLB props; visual terpasang tetap prosedural bone-split
  agar mengikuti gerakan kaki/lengan).
- Props 19: gerbang warp, air mancur, peti harta, potion merah/biru, permata gacha,
  kursi/meja/tempat tidur/rak buku housing, sadel mount, pohon sakura, jamur raksasa,
  lentera desa, papan quest, tong kayu, peti kayu, kluster kristal, bendera guild.

Resep: `sculta-recipes/*.sculta` (60), generator `scripts/gen_sculta_items.py`,
GLB `www/models/sculta/*.glb` + `manifest.json`, preview `docs/sculta-contact-sheet-v35.png`.
Semua lolos eval `--strict --scene` (watertight), ukuran per file 6–104 KB.

## Integrasi game
- Equip rigid (WeaponR/WeaponL/Hat/Wings/Acc) memakai GLB Sculta mengikuti bone
  (skala rarity), mesh prosedural lama jadi fallback bila GLB gagal dimuat.
- Props Sculta terpasang di Desa Awal (gerbang warp, air mancur plaza, papan quest,
  sakura, jamur raksasa, lentera, bendera guild, dll) + collider.
- Karakter hero TIDAK diubah (tetap KayKit v34, menunggu chibi anime final).
- Belum teruji visual di HP Yahana — orientasi/skala equip perlu dinilai di perangkat.

## Uji
- `work/smoke_v35.js` 23 PASS, smoke v34 lulus, server test 27/27.
