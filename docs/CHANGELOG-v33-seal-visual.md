# Changelog v33 — Redesign Visual ala Seal Online

Perintah Yahana (19 Des 2026): "Saya pentingkan dulu lebih ke design, Map,
karakter, monster, tampilan equip. Saya ingin game ini seperti seal online".
Inspirasi gaya saja — tidak menyalin aset/IP Seal Online. Skill gamedev yang
dipakai: game-visuals, create-game-assets, level-design, game-ui-ux,
threejs-materials-lighting, threejs-gltf-loading.

## Karakter
- Proporsi chibi pada hero cowok/cewek 2 gaya + NPC + pemain remote:
  kepala ×1,55, torso/pinggul lebih lebar, kaki ×0,82–0,85, tangan ×1,3,
  badan keseluruhan lebih pendek (root Y ×0,93). Diterapkan sebelum bind
  pose direkam, jadi equipment tetap mengikuti bone (teruji animasi serang:
  weapon bergerak 1,08, mahkota 0,39, sayap 0,36).
- Rambut anime di bone Head: ahoge + twin-tail berpita pink (cewek),
  spike biru (cowok). Warna pakaian pastel per gender (pink/lavender cewek,
  biru/mint cowok); kulit/rambut dilembutkan, mata tetap tegas.
- Karakter baru tetap tanpa equipment.

## Map 8 zona
- Palet pastel cerah per map (Desa mint-krem, Hutan mint, Gurun krem,
  Es biru muda, Kastil lavender tidak lagi gelap, Rawa hijau pastel,
  Langit krem-biru, Kawah koral). Jalan batu cerah, plaza pink-krem,
  sungai biru pastel, rumput pastel, malam lavender, senja pink.
- Dekorasi Seal ter-batch/instanced: pohon sakura pink, jamur raksasa
  berbintik, pelangi + awan (Desa di atas sungai, Gurun, Langit),
  bunting bendera warna-warni, petak bunga, air mancur plaza Desa Awal
  (kota ceria ala Lime), manusia salju imut (Es), kaktus berbunga (Gurun),
  kristal permen (Es/Langit/Kawah), awan rendah (Langit).
- Bangunan tint pastel per map, lampu kota imut pink, label nama pill pastel.

## Monster
- Chibi: kepala ×1,42, badan bulat mungil, material dipastelkan
  (saturasi naik, lightness menuju pastel), mata putih ditegaskan.
- Hati pink melayang berdenyut di atas monster; boss hati emas besar +
  aura cincin pink pastel (tetap gagah tapi lucu). Nama/ID/stat tidak berubah.
- Fallback primitif: mata besar putih+pupil+highlight, pipi pink.

## Equipment fashion
- Senjata oversized: skala rarity 1,30/1,45/1,62/1,85 (×0,92), WeaponL
  1,25–1,70; eqXZFac rig Quaternius 0,75 → 0,92.
- Sayap jauh lebih besar berlapis (5 bulu + covert + kilau permata),
  bentang terukur ±3,75; cape tetap bersegmen.
- Kostum pastel cerah per tema (dragon mint, flame koral, frost biru muda,
  lightning kuning, shadow lavender, crystal pink, plate biru muda) dan
  per rarity; glow rarity lebih terlihat; partikel aura Legendary 26 → 44.
- Hat membesar mengikuti kepala chibi (faktor chibi per bone di splitToBones).

## UI/HUD + gaya
- Tema pastel: panel krem-pink membulat, bingkai putih lembut, tombol ikon
  radial pink, bar HP pink/MP biru/EXP kuning, font ramah
  (Comic Sans/Chalkboard/rounded fallback), loading pink pastel.
- Mode Toon jadi default "Gaya Seal 🌸" untuk pengguna baru dan migrasi
  sekali untuk settings/save lama (`sealStyleV33`); memilih Realistis
  sesudahnya bertahan. Realistis tetap pilihan penuh.

## Tidak berubah
ID monster/item/map, nama monster, stat/balance (audit tetap 1 outlier lama),
format save (selain penanda migrasi gaya di settings), server/database.

## Uji
- `work/smoke_v33_seal.js` ALL PASS: CSS pastel, Toon default + migrasi,
  palet 8 map, chibi bind 1,55, rambut anime, senjata h1,71, sayap w3,75,
  mahkota w1,77, partikel 44, equipment mengikuti animasi, 8 map termuat
  (monster semua berhati, props ter-batch), monster chibi 1,42.
- Smoke lama lulus: mesh27, v32, v31, v30, maps, gm, pro123, v14,
  immediatesave, gacha_opt, playtest28.
- Server `npm test` 27/27; balance audit 1 outlier lama; economy OK.
- Patch reproducible: `work/patch_v33_seal.py` (dari `work/index-v32-backup.html`)
  + `work/seal_v33_section.js`.

## Belum teruji visual di HP POCO F7
Proporsi chibi & pas equipment di layar asli, rambut anime vs helm,
senjata/sayap oversized menutupi pandangan atau tidak, palet map siang/malam,
hati monster, keterbacaan UI pastel di bawah matahari, rasa Toon default.
