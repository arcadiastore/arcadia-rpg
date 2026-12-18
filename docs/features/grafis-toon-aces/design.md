# Grafis: ACES & Toon

**Status:** implemented · **Updated:** 2026-12-19 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Dua gaya visual, pencahayaan siang-malam, dan performa adaptif.

## Rules
1. Gaya Realistis: tone mapping ACES + sRGB exposure 1,12, hemisphere light mengikuti siang-malam dan warna map, vignette + peringatan HP rendah.
2. Gaya Toon: MeshToonMaterial gradient 4 langkah + outline BackSide ringan (cap 220), kembali Realistis bersih.
3. ShaderMaterial animasi untuk portal warp dan sungai di kedua gaya.
4. v33 gaya Seal (default): chibi kepala ×1,55 badan mungil + rambut anime, palet pastel 8 map, monster imut berhati, equipment fashion oversized, UI pastel membulat; Toon default dengan migrasi sekali (`sealStyleV33`), Realistis tetap pilihan dan bertahan.
5. Resolusi adaptif: frame >24 ms pixel ratio turun bertahap (min 0,7); props InstancedMesh; pooling partikel/damage number/loot.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Exposure ACES | 1,12 | — | v28 |
| Outline toon cap | 220 | objek | non-skinned |
| Pixel ratio adaptif | min 0,7, batas preset | — | frame >24 ms |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Toon sebagai pilihan, bukan pengganti, karena rasa visualnya perlu dinilai Yahana di HP.
