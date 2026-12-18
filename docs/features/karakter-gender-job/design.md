# Karakter, Gender & Job

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Pemain membuat Penjaga Segel cowok/cewek dua gaya, memilih 1 dari 4 job, lalu job kedua di Lv10.

## Rules
1. Pilihan gender ♂/♀ × gaya Petualang/Penduduk tersimpan di save (`gender`/`style`); save lama default cowok gaya 1.
2. Karakter baru tampil tanpa equipment (pakaian dasar polos); senjata/zirah hanya muncul bila slot terpasang.
3. 4 job: Warrior, Knight, Mage, Cleric, masing-masing 2 skill; job kedua dipilih di Lv10 (2 pilihan/job, skill signature + pasif, ATK ×1,35, DEF ×1,2, HP ×1,2).
4. Stat naik per level: ATK +4, DEF +1,6, HP +45, MP +14 (di luar bonus equipment/pet).
5. EXP naik level: `80 × level^1,55` dibulatkan.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Warrior Lv1 | HP 340, MP 80, ATK 26, DEF 10, range 3,2 | — | jarak serang melee |
| Knight Lv1 | HP 440, MP 90, ATK 20, DEF 18, range 3,2 | — | paling tebal |
| Mage Lv1 | HP 240, MP 220, ATK 34, DEF 6, range 15 | — | jarak jauh |
| Cleric Lv1 | HP 280, MP 200, ATK 22, DEF 9, range 13 | — | penyembuh |
| Job kedua | Lv10 | level | 2 pilihan per job |
| Modal awal | 200 gold, 5 permata, 5 potion | — | newPlayer() |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Mesh Quaternius CC0 menggantikan KayKit untuk hero agar ada cowok/cewek dan tidak kaku (v27, keluhan Yahana).
