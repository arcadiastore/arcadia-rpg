# Pet

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Pendamping yang naik level dan memberi pasif khas.

## Rules
1. Pet naik level dari EXP kill, cap Lv20, bonus +12%/level.
2. Pasif khas: Kristal = Crit, Roh Api = Regen HP, Emas = Speed.
3. Ganti pet aktif dari Item Mall/Inventory; level tampil di panel; migrasi save lama; server memvalidasi cap pet.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Cap level pet | 20 | level | petLevels |
| Bonus per level | +12% | — | petBonus() |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Pet diperdalam v30 dari sekadar kosmetik menjadi progresi.
