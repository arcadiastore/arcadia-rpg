# Guild

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Guild pemain: buat/gabung, emblem, anggota, chat, donasi, bonus EXP.

## Rules
1. Buat guild 5.000 gold dari save server; nama unik 3–24 karakter; emblem emoji + warna hex; maks 30 anggota.
2. Daftar guild, gabung/keluar (leader pindah saat leader keluar), daftar anggota, chat guild maks 120 karakter tersimpan 50 pesan.
3. Donasi gold menaikkan level guild: min(10, 1+floor(sqrt(totalDonasi/5000))); bonus EXP anggota min(20, level×2)% diterapkan di gainExp.
4. Fitur online; offline menampilkan pesan + guild terakhir dari cache. Guild persisten di koleksi server terpisah (guilds).

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Biaya buat | 5.000 | gold | server |
| Maks anggota | 30 | pemain | server |
| Bonus EXP | level×2 maks 20 | % | guildExpBonus() |

## History
- 2026-12-18: diimplementasikan v32 atas perintah Yahana "Buat semua sekaligus" (semua fitur roadmap GDD sekaligus); sebelumnya status idea.
