# Marketplace Pemain

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Jual-beli item antar pemain dengan server otoritatif anti-duplikasi.

## Rules
1. Pasang item dari tas (ber-uid) harga 10–10.000.000 gold, maks 10 listing per penjual, kedaluwarsa 7 hari (item kembali bila tas muat).
2. Beli listing pemain lain: gold dan item berpindah atomik di server (mutasi sinkron, listing dihapus sebelum respons), fee pasar 5% — penjual menerima floor(harga×0,95), item pembeli ber-uid baru.
3. Tidak boleh beli listing sendiri; pembeli wajib gold cukup dan tas tidak penuh; batalkan listing mengembalikan item.
4. Fitur online; client flush save sebelum operasi dan mengadopsi save/saveSeq server sesudahnya; penjual online menerima event market-sold.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Fee pasar | 5 | % | penjual terima 95% |
| Maks listing | 10 | per penjual | server |
| Kedaluwarsa | 7 | hari | server |

## History
- 2026-12-18: diimplementasikan v32 atas perintah Yahana "Buat semua sekaligus" (semua fitur roadmap GDD sekaligus); sebelumnya status idea.
