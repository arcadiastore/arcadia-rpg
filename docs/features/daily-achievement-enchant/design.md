# Daily, Achievement & Enchant

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Alasan harian kembali dan progresi item jangka panjang.

## Rules
1. Daily login beruntun (streak) dengan hadiah; achievement per statistik (kill, boss, gold, quest, enchant, level, dungeon, salvage) dengan klaim hadiah.
2. Enchant item: stat +12% per level plus, biaya gold naik per level item; Aether Dust dari salvage/duplikat.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Enchant | +12% stat/level plus | — | eqBonus() |
| Achievement contoh | Lv30 Veteran: 4000 gold + 10💎 | — | daftar di kode |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Daily/achievement/enchant memberi loop harian tanpa konten baru tiap hari.
