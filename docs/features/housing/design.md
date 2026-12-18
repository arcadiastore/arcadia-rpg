# Housing

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Plot rumah di Desa Awal dengan furnitur grid 6×6.

## Rules
1. Plot di Desa Awal (72,96) seharga 20.000 gold; papan nama plot sebelum dibeli, rumah + papan nama pemilik sesudahnya.
2. Katalog 10 furnitur (tempat tidur 1000, meja 400, kursi 250, lemari 800, rak buku 700, lampu 350, tanaman 300, karpet 500, perapian 1200, peti 900 gold) persis server/data/social.json.
3. Tata halaman grid 6×6 mode Pasang/Pindah/Hapus; harga dibayar saat pasang, hapus tanpa refund; render 3D di plot map Desa Awal.
4. Tombol kunjungi rumah (teleport/warp ke plot); tersimpan di save, server memvalidasi id furnitur + grid unik; offline bisa.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Harga plot | 20.000 | gold | sink gold |
| Grid | 6×6 | sel | maks 36 furnitur tampil |

## History
- 2026-12-18: diimplementasikan v32 atas perintah Yahana "Buat semua sekaligus" (semua fitur roadmap GDD sekaligus); sebelumnya status idea.
