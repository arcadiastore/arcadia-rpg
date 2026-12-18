# Equipment 8 Slot + Pet

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Pakaian dan senjata per slot bertema yang bentuknya terlihat dan mengikuti bone.

## Rules
1. 8 slot: Hat, Tshirt, Bottom, Shoes (speed, maks +35%), Weapon 1 Kanan, Weapon 2 Kiri, Acc (crit), Wings/Cape (regen HP), plus kartu Pet di panel.
2. 94 item bertema di database resmi; rarity Common/Rare/Epic/Legendary mult 1/1,7/2,6/4.
3. Visual per slot terikat bone rig hero (helm, pakaian berkerah, celana dua kaki, bot, sayap mengepak) dan mengikuti jalan/serangan/dodge.
4. Syarat job per item; GM bebas equip semua slot. Migrasi save lama: Weapon→WeaponR, Armor→Tshirt, Ring/Relic→Acc.
5. Enchant menaikkan stat item +12% per level plus.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Item database | 94 (WeaponR 20, Acc 14, slot lain 10) | item | server/data/items.json v2 |
| Rarity mult | 1 / 1,7 / 2,6 / 4 | × | Common→Legendary |
| Shoes speed cap | +35% | kecepatan | stats().speedMul |
| Enchant | +12% stat/level plus | — | eqBonus() |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Slot pakaian menggantikan armor membungkus badan atas permintaan Yahana (v24): Hat/Tshirt/Bottom/Shoes/Weapon Kanan-Kiri/Acc/Wings/Pet.
