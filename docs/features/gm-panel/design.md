# Panel Game Master

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Akun GM untuk testing: cari item, command, statistik performa.

## Rules
1. Akun GM `gm-01` (password pilihan Yahana, tidak ditulis di docs/repo).
2. Panel GM: cari item semua slot × rarity, ketuk masuk inventory; command cepat + teks (/item, /gold, /gems, /level, /tp, /killall, /spawnboss, /god, /heal, /speed, /cooldown).
3. GM bebas equip segala item tanpa perbedaan job dan bebas lonjakan stat, tetapi item tetap harus sah di database.
4. Statistik render live (FPS/draw call/pool) di panel GM.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Akun GM | gm-01 | — | sejak 18 Des 2026 sore |
| Command | ≥10 | perintah | cepat + teks |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: GM untuk testing Yahana sendiri; password lemah pilihan Yahana sudah diingatkan risikonya di server publik.
