# Audit Ekonomi v31 (skill rpg)

Script: `work/economy_audit.js` (asumsi farming aktif 8 kill/menit,
drop loot 24%). Hasil: **ECONOMY_OK**.

| Level | Gold/jam | Dust/jam | Enchant Epic +1 | Enchant Epic ke +5 |
|---|---|---|---|---|
| 1 | 5.280 | ~255 | 296g | 4.435g (0,8 jam) |
| 10 | 12.408 | ~255 | 581g | 8.712g (0,7 jam) |
| 20 | 20.328 | ~255 | 898g | 13.464g (0,7 jam) |
| 50 | 44.088 | ~255 | 1.848g | 27.720g (0,6 jam) |

Set penuh 8 slot enchant +5 ≈ 5–6 jam farming di semua level —
sink utama yang sehat.

## Temuan & perbaikan
1. **Tukar permata terlalu murah**: 1000 gold = 5💎 membuat gacha
   (90💎/10×) bisa difarming gold dalam ~2 jam di Lv10.
   → **3000 gold = 5💎**.
2. **Enchant datar**: biaya tidak naik per level item, sink hilang
   di late game. → base 120, **+12%/level item**.
3. **Slot inventory murah**: 500 gold pertama < 6 menit farming.
   → **800×2ⁿ gold** (alternatif 10💎 tetap).
4. Potion 150→**200 gold/5**, elixir 300→**500**, scroll 200→**300**
   (kini stacking consumable, bukan pakai-seketika).
5. **Auto-salvage tas penuh** (toggle Pengaturan, default nyala):
   loot Common/Rare jadi dust; loot lebih bagus menukar item
   terlemah di tas. Menghentikan loot hilang diam-diam.
6. Gems source sehat: boss 3–7, quest +2, daily, meteor event +3;
   sink gacha/pet/slot. Dust source ~255/jam vs enchant
   maks ~25 dust/item — dust bukan bottleneck, gold yang mengatur.

Pet: Kristal 1500 gold, Roh Api 25💎, Kristal Emas 40💎 — tetap.
