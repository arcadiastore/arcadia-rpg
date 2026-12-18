# Season Pass

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Trek hadiah 30 tier dari poin aktivitas, reset bulanan.

## Rules
1. 30 tier, 100 poin/tier. Poin: kill +2, quest +40, dungeon +60, event dunia +30, daily login +50.
2. Hadiah gratis per tier: gold 200×tier, Aether Dust 5×tier, permata 5 bila tier kelipatan 5, potion 2 bila kelipatan 3.
3. Reset tiap bulan; tersimpan di save dan server. Online poin diakumulasi per tipe lalu dikirim (debounce 8 dtk), server cap per tipe (kill 20, quest 40, dungeon 60, event 30, daily 50), cap harian 300, total 3000; klaim sekali per tier.
4. Offline poin dan klaim lokal.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Tier | 30 | tier | 100 poin/tier |
| Cap harian/total online | 300 / 3000 | poin | server |

## History
- 2026-12-18: diimplementasikan v32 atas perintah Yahana "Buat semua sekaligus" (semua fitur roadmap GDD sekaligus); sebelumnya status idea.
