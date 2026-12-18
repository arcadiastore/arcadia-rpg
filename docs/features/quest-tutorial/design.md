# Quest & Tutorial

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Quest tutorial berantai Desa Awal dan quest per job yang memandu loop.

## Rules
1. Desa Awal Lv1–10: 9 tahap quest tutorial berantai dengan 9 NPC (pemandu, 4 mentor job, pedagang, pandai besi, penyembuh, penjaga warp).
2. Quest per job: 9 quest/job di database server.
3. Quest tracker menampilkan panah 8 arah relatif kamera + jarak tujuan (mis. "⬆️ Tujuan quest 42m").
4. Hadiah tutorial memakai slot equipment baru.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Quest tutorial | 9 | tahap | tutorialQuests |
| Quest per job | 9 | quest/job | questsPerJob |
| NPC Desa Awal | 9 | NPC | zones.json |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Panah quest ditambah v29 karena pemain baru tersesat tanpa Auto Quest.
