# Ekonomi & Item Mall

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Gold, permata, dan Aether Dust dengan sumber dan sink yang seimbang.

## Rules
1. Mata uang: gold, permata 💎 (gameplay saja), Aether Dust ✨.
2. Sink: perluasan slot 800×2ⁿ gold, enchant naik per level item (+12% biaya/level item), potion 200, elixir 500, scroll 300 gold, pet, tukar 3000 gold = 5 permata.
3. Sumber: loot, quest, dungeon, event, daily/achievement, AFK offline, salvage/duplikat jadi dust.
4. Auto-salvage menjaga tas penuh tidak menghentikan farming.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Tukar permata | 3000 gold = 5💎 | — | naik dari 1000 di v31 agar gacha tidak difarming gold |
| Potion/elixir/scroll | 200/500/300 | gold | stacking cap 999 |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Audit ekonomi v31 menyeimbangkan sink-source; detail di docs/ECONOMY-AUDIT-v31.md.
