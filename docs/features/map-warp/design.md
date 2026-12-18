# Map & Warp

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

8 map terpisah bertema dengan terrain terencana, cuaca, siang-malam, dan warp portal bersyarat level.

## Rules
1. Hanya map aktif dimuat; tiap map data monster/NPC/cuaca/musik sendiri, koordinat lokal, save menyimpan mapId + posisi.
2. Warp portal 3D dua arah bersyarat level: Hutan Lv4, Gurun Lv8, Gunung Es Lv13, Kastil Lv19, Rawa Lv25, Reruntuhan Lv35, Kawah Lv45.
3. Terrain heightmap terencana (dataran desa, lembah sungai + jembatan, bukit, plateau), bangunan tertata + collision.
4. Cuaca per map + siklus siang-malam; prefetch model map tujuan, dispose aset zona lama.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Map | 8 | map | Lv1–60 |
| Desa Awal | 240×280, Lv1–10 | unit | zones.json |
| Syarat warp | Lv4/8/13/19/25/35/45 | level | portal label + minimap |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Map dipisah total (bukan satu dunia) atas perintah Yahana agar data monster/texture tiap map berbeda (v18).
