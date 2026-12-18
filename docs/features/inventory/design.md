# Inventory & Auto-Salvage

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Tas 50 slot yang bisa diperluas, sortir/filter, banding stat, stacking consumable.

## Rules
1. Kapasitas awal 50 slot; perluasan dibeli di Item Mall seharga `800 × 2^n` gold (n = jumlah perluasan).
2. Sortir/filter per slot dan banding stat ▲/▼ terhadap item terpasang.
3. Auto-salvage (toggle, default nyala): tas penuh → loot Common/Rare jadi Aether Dust; loot bagus menukar item terlemah.
4. Consumable potion/elixir/scroll stacking cap 999; migrasi save lama.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Kapasitas awal | 50 | slot | invCap |
| Harga perluasan | 800 × 2^n | gold | slotPrice() |
| Stack consumable | 999 | item | potion/elixir/scroll |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Harga slot dibuat sink gold eksponensial di audit ekonomi v31.
