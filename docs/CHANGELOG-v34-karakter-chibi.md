# Arcadia RPG v34 — Karakter Chibi Asli (KayKit)

Keluhan Yahana setelah v33: "Aneh, karakter tidak bagus 3Dnya."

## Akar masalah
v33 memaksa model Quaternius proporsi realistis jadi chibi dengan skala
bone (kepala ×1,55, kaki ×0,82) + rambut tempelan. Hasilnya distorsi:
kepala membesar tapi wajah/rambut asli ikut tertarik, proporsi tidak
seimbang. Model yang memang didesain chibi tidak bisa digantikan skala.

## Pencarian aset (lisensi terverifikasi)
- **KayKit Adventurers (Kay Lousberg) — CC0**, chibi asli: kepala besar,
  mata besar, badan mungil, rig + 70+ klip (idle/walk/run/attack/dodge/
  jump/block/spellcast/death). Sudah ada lokal dari awal proyek.
- Quaternius/Kenney/Poly Pizza CC0: karakter beranimasi proporsi
  realistis/blocky, bukan chibi anime. Model chibi anime CC0 lain
  (mis. Mint) statis tanpa rig/animasi — tidak bisa dipakai gameplay.
- Kesimpulan jujur: KayKit adalah chibi CC0 beranimasi terbaik yang
  tersedia gratis; wajahnya low-poly imut, bukan anime detail Seal.

## Perubahan
- Hero: Cowok Petualang = Knight, Cewek Petualang = Rogue (rambut
  panjang), Cowok Penyihir = Mage, Cewek Penyihir = Rogue_Hooded.
  Label gaya 2: "Penduduk" -> "Penyihir".
- Skala paksa chibi hero/job dan rambut tempelan v33 **dihapus**.
  Monster imut v33 tetap.
- Prop bawaan KayKit (senjata/perisai/helm/cape) disembunyikan:
  karakter baru tanpa equipment, slot terpasang yang terlihat.
- NPC semua map + pedagang event memakai KayKit selaras hero;
  mentor sesuai job (Warrior=Barbarian, Knight, Mage, Cleric=Hooded).
- File hero_m1/f1/m2/f2.glb (Quaternius) dihapus, APK lebih ramping.
- Equipment 8 slot tetap mengikuti bone (chest/head/hips/hand).

## Uji
- `work/smoke_v34.js` 79 PASS model asli: 4 kombinasi gender/gaya
  tanpa equipment awal, 8 slot di bone KayKit, helm/senjata
  proporsional, equipment bergerak jalan/serang/dodge, monster tetap.
- Smoke lama v32/v31/v30/maps/gm/playtest28/gacha_opt/immediatesave OK.
- Server `npm test` 27/27. Bukti visual: `work/char-preview.png`
  (depan + 3/4, render software dari GLB asli).
- Belum teruji visual di HP POCO F7: rasa proporsi di layar asli,
  pas equipment oversized di badan chibi.
