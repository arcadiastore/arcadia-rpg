# Live Ops, Analytics & Crash Report

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

Keputusan tuning berdasarkan data pemain nyata, bukan tebakan. Melayani pilar progresi adil dan transparan.

## Rules
1. Event analytics anonim: buat karakter, quest pertama selesai, level naik, warp, dungeon, gacha, error; tanpa isi chat/nama bebas.
2. Crash report opt-in: versi, perangkat, map, stack ringkas; tampilkan persetujuan pertama kali.
3. Remote config untuk rate event, jadwal world boss, banner pengumuman; perubahan tercatat + bisa rollback.
4. Banner gacha rotasi 2 minggu: rate/pity sama, pity terbawa antar banner, riwayat pull bisa diekspor pemain.
5. Dashboard mingguan: D1/D7 retention, funnel tutorial, gold source/sink, harga market median.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Rotasi banner | 14 | hari | pull per banner |
| Retensi analytics | 90 | hari | privasi |
| Remote config rollback | <5 | menit | insiden config |

## Edge cases
- Analytics mati: game tetap jalan, event dibuang bukan menumpuk.
- Remote config rusak: client pakai default tertanam.

## Interactions
- [Gacha](../gacha/design.md)
- [Event Dunia](../event-dunia/design.md)
- [Ekonomi](../ekonomi-item-mall/design.md)

## Open questions
- [ASSUMPTION] Layanan analytics gratis cukup; jangan kirim data pribadi.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
