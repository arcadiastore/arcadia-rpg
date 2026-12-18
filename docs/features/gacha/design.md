# Gacha

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Gacha permata dalam game dengan rate transparan dan pity yang tidak merugikan pemain.

## Rules
1. Biaya 10 permata (1×) / 90 permata (10×); permata hanya dari gameplay, bukan uang asli.
2. Rate Common 55% / Rare 30% / Epic 12% / Legendary 3%; 10× dijamin ≥1 Epic.
3. Soft pity mulai pull 35: rate Legendary +4%/pull; hard pity pull 50 dijamin Legendary.
4. Duplikat Epic/Legendary → Aether Dust + gold (Epic 40 dust + 1000 gold; Legendary 100 dust + 3000 gold).
5. Ritual gacha 3D: pilar cahaya rarity terbaik + kartu beranimasi + shake Epic/Legendary.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Biaya | 10 / 90 | permata | cost1/cost10 |
| Rate | 55/30/12/3 | % | transparan di panel |
| Soft/hard pity | pull 35 / 50 | pull | +4%/pull |
| Duplikat Legendary | 100 dust + 3000 gold | — | duplicateConversion |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Biaya 100 permata dan hard pity 70 dari patch zip ditolak karena lebih buruk untuk pemain; yang diambil soft pity + konversi duplikat (D-005).
