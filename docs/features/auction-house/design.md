# Auction House & Kesehatan Ekonomi

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

Marketplace matang dengan harga transparan. Melayani pilar progresi adil.

## Rules
1. Listing lelang: bid minimum, buyout opsional, durasi 12/24/48 jam, deposit kembali bila terjual.
2. Riwayat harga median 7/30 hari per item ditampilkan sebelum pasang/beli.
3. Pajak progresif: fee dasar 5% naik untuk harga sangat tinggi; gold pajak dibakar (sink).
4. Dashboard ekonomi mingguan: gold beredar, source/sink, harga median item kunci; alarm inflasi.
5. Anti manipulasi: bid sendiri dilarang, pola wash trading ditandai.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Durasi lelang | 12-48 | jam | sell-through |
| Fee dasar | 5 | % | gold terbakar |
| Riwayat harga | 30 | hari | harga median stabil |

## Edge cases
- Bid kalah: gold kembali via mail idempoten.
- Item kedaluwarsa kembali ke penjual via mail.

## Interactions
- [Marketplace](../marketplace-pemain/design.md)
- [Ekonomi](../ekonomi-item-mall/design.md)
- [Teman & Mail](../teman-mail-trade/design.md)

## Open questions
- [ASSUMPTION] Auction menggantikan listing tetap bertahap, bukan dua sistem selamanya.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
