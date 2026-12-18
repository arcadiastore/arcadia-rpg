# Arcadia RPG v27 — Mesh Karakter Cowok/Cewek & Monster Baru

## Karakter pemain (baru)
Pilihan **gender (Cowok/Cewek) × gaya (Petualang/Penduduk)** di layar buat
karakter, tersimpan di save (`gender`, `style`; save lama default cowok
gaya 1). Karakter baru tampil dengan pakaian dasar polos **tanpa
equipment** — senjata/perisai/zirah hanya muncul bila slotnya terpasang.

| Model | Isi | Ukuran |
|---|---|---|
| `hero_m1.glb` | Adventurer cowok (ransel bawaan dibuang) | 1,4 MB |
| `hero_f1.glb` | Adventurer cewek | 1,3 MB |
| `hero_m2.glb` | Man kasual | 445 KB |
| `hero_f2.glb` | Woman Casual | 536 KB |

Animasi: Idle, Walk, Run, Sword_Slash/SwordSlash, Punch, Kick (gaya 1),
Roll (dodge gaya 1), Jump (gaya 2), HitRecieve, Death, Wave/Clapping,
Interact. Klip tak terpakai (senjata api dll) dipangkas dengan
gltf-transform agar APK ramping.

Equipment 8 slot kini ditempel **generik ke rig mana pun**: bind pose bone
direkam saat model termuat, holder diberi kompensasi rotasi+skala bone
(rig Quaternius skala bone 100, KayKit 1), nama bone dipetakan
(`handslot.r`→`WristR`/`PalmR`, `chest`→`Chest`/`Torso`, dst), lebar
equipment diskala 0,75 untuk proporsi non-chibi. NPC mentor tetap KayKit.

## Monster (baru/diganti)
| Model | Menggantikan | Animasi |
|---|---|---|
| `mon_bull.glb` (2,0 MB) | Babi Hutan → **Banteng Liar** (dulu hanya Idle/Jump) | Idle, Walk, Gallop, Attack_Headbutt/Kick, HitReact, Death |
| `mon_snake.glb` (202 KB) | Goblin Hutan → **Ular Hutan** | Snake_Idle/Walk/Attack/Jump |
| `mon_cactoro.glb` (385 KB) | Mumi → **Cactoro Gurun** | Idle, Walk, Run, Punch, Weapon, HitReact, Death |
| `mon_crab.glb` (179 KB) | Ratu Lintah → **Ratu Kepiting Vespera** | Idle, Walk, Bite_Front, Dance, Death |
| `mon_bee.glb` (161 KB) | Wind Wisp → **Lebah Angin** | Flying, Bite_Front, HitRecieve, Death |
| `mon_skull.glb` (99 KB) | Stone Gargoyle → **Tengkorak Langit** | Idle, Walk, Bite_Front, Dance, Death |

ID monster tidak berubah (quest/save aman), nama tampilan + modelKey
diperbarui, `server/data/monsters.json` digenerate ulang
(`work/gen_map_db.js`). Resolver animasi diperluas (Sword_Slash, Roll,
Wave, Flying, Attack_Headbutt, Snake_*, dll).

## Lisensi (terverifikasi di halaman resmi)
- **Quaternius — CC0 1.0** (public domain, komersial bebas, tanpa
  kewajiban atribusi; atribusi tetap dicatat di sini & README):
  Ultimate Animated Character Pack, Animated Man/Woman, Ultimate
  Monsters, Cute Animated Monsters, Ultimate Animated Animals.
  Halaman pack resmi quaternius.com menampilkan badge CC0
  (dicek 18 Des 2026); berkas GLB diunduh via Poly Pizza
  (halaman model mencantumkan kreator Quaternius + CC0) dan CDN cermin
  pack hewan. Pack Quaternius baru berlisensi QAL **tidak** dipakai.
- **KayKit (Kay Lousberg) — CC0**: NPC, bangunan, skeleton, weapon.

Total model baru ±6,5 MB. Belum teruji visual di HP/browser: orientasi
senjata di tangan rig baru, pas helm/zirah di badan, dan skala monster
baru perlu dilihat Yahana di APK/web v27.
