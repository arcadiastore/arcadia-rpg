# Dungeon Wave

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Arena gelombang di Kastil Gelap dengan pilihan keluar aman atau lanjut berisiko.

## Rules
1. Gelombang monster bertahap; hadiah bertahap tiap gelombang bersih tersimpan (banked).
2. Setelah gelombang bersih: keluar bawa hadiah tersimpan, atau tunggu 8 detik lanjut dengan hadiah akhir ×2; mati = hadiah hangus.
3. Boss akhir di gelombang 3; arena dibatasi radius 24 dari pusat dungeon.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Boss akhir | gelombang 3 | — | Kastil Gelap |
| Hadiah lanjut | ×2 | hadiah akhir | risiko mati hangus |
| Radius arena | 24 | unit | DUNGEON_CENTER |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Pilihan risiko/hadiah ditambah v30 agar dungeon bukan sekadar farm.
