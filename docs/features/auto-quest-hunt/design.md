# Auto Quest & Auto Hunt

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Otomatisasi quest dan berburu untuk sesi santai di HP.

## Rules
1. Auto Quest berjalan ke tujuan quest, menyerang, dan memakai warp portal otomatis antar map.
2. Auto Hunt radius 42; kosong kembali ke titik spawn (tidak menyeberang map).
3. Loot magnet radius 8 menarik item ke pemain (mati saat tas penuh agar tidak spam pesan).

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Radius Auto Hunt | 42 | unit | v29, sebelumnya tak terbatas |
| Loot magnet | radius 8 | unit | v26 |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Auto Hunt menyeberang map diperbaiki v29 (nearestMonster tak terbatas).
