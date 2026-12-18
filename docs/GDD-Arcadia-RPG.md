# GDD — Arcadia RPG: Retakan Segel Arcadia

Dokumen hidup (skill game-docs): satu halaman, angka mengikuti kode
`www/index.html` v31. Perbarui tiap versi mengubah sistem.

## Pitch
RPG open-world 3D mobile (Three.js WebView Android + web), Bahasa Indonesia.
Pemain adalah Penjaga Segel: retakan segel Arcadia melepas Miasma,
boss tiap map adalah penjaga segel yang dirasuki. Dalang: Malakor,
Sang Arsitek Miasma (Kawah Abadi, Lv60).

## Loop inti
Quest/job quest → berburu monster (manual/Auto Quest/Auto Hunt) →
loot equipment 8 slot → enchant/salvage/gacha → warp map berikutnya →
boss berpola (AoE telegraf, charge, summon 50%, enrage 25%) →
dungeon wave risiko/hadiah, event dunia, daily/achievement/AFK offline.

## Karakter & job
- Cowok/cewek × gaya Petualang/Penduduk (Quaternius CC0), tanpa
  equipment awal; equipment visual mengikuti bone.
- 4 job: Warrior, Knight, Mage, Cleric; job kedua Lv10 (2 pilihan/job,
  skill signature + pasif).
- Slot: Hat, Tshirt, Bottom, Shoes (speed), Weapon Kanan, Weapon Kiri,
  Acc (crit), Wings/Cape (regen), Pet (level cap 20 + pasif khas).
- Rarity Common/Rare/Epic/Legendary (mult 1/1.7/2.6/4), enchant +5.

## Map (8, terpisah, warp portal bersyarat level)
| Map | Level | Boss |
|---|---|---|
| Desa Awal Arcadia (tutorial) | 1–10 | Kapten Bandit Rurik (mini) |
| Hutan Rimbun | 4–8 | — |
| Gurun Pasir | 8–13 | — |
| Gunung Es | 13–19 | — |
| Kastil Gelap (+Dungeon Wave) | 19–25 | Raja Iblis |
| Rawa Terkutuk | 25–35 | Ratu Kepiting Vespera |
| Reruntuhan Langit | 35–45 | Archon Vaelor |
| Kawah Abadi | 45–60 | Malakor |

Terrain heightmap terencana, cuaca + siklus siang-malam, NPC dialog
bercabang (lore Retakan Segel per map, tips mentor), event dunia
seeded (gerombolan langka ×3, meteor Aether, pedagang keliling).

## Combat & balance (audit v28)
Damage ratio `raw×100/(100+DEF)`, variance ±10%, crit 1.8×.
Target gear wajar: monster normal mati 2–3 hit, boss 28–43 hit,
menit/level 3–25. Floating joystick, dodge i-frame, block Knight,
combo, hit-stop, target ring, siluet x-ray.

## Ekonomi (audit v31)
Mata uang: gold, permata 💎, Aether Dust ✨. Gacha 10/90💎,
rate 55/30/12/3%, soft pity pull 35, hard pity 50, duplikat
Epic/Legendary → dust+gold. Sink: slot inventory 800×2ⁿ gold,
enchant naik per level item, potion/elixir/scroll (stacking),
pet, tukar 3000 gold = 5💎. Auto-salvage saat tas penuh.
Detail: `docs/ECONOMY-AUDIT-v31.md`.

## Online & save
Server Node tanpa dependensi (Codespaces), database item/monster/
quest/gacha/zona resmi, validasi anti-cheat (anti-rollback,
nonce anti-replay, cap stat, validasi damage), akun GM `gm-01`.
Save seketika tiap perubahan penting + posisi terakhir disconnect.
Offline tetap bisa main; hadiah AFK cap 8 jam.

## Presentasi
Gaya Realistis (ACES + hemisphere) atau Toon (cel shading +
outline ringan) di Pengaturan; shader animasi portal/sungai;
BGM progresi akor per suasana; resolusi adaptif + pooling.

## Roadmap
- Uji visual/rasa di POCO F7 tiap versi (joystick, toon, event).
- Multiplayer co-op ringan (butuh server otoritatif — belum).
- Map/job baru hanya bila loop 8 map terasa tamat bagi pemain.
- Play Store: signing key resmi + ikon/screenshot (belum diputuskan).
