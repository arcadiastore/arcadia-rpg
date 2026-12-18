# HUD Mobile

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

HUD landscape kontekstual dengan target sentuh besar dan floating joystick.

## Rules
1. Floating joystick muncul di titik sentuh separuh kiri (deadzone radial 0,18 + rescale); kanan kamera/pinch zoom 6–26.
2. HUD kontekstual combat vs eksplorasi; target sentuh 48–92px; label ikon 10px; pesan tengah wrap maks 88vw.
3. Minimap dengan marker warp/event, quest tracker + panah arah, indikator save 💾, mode imersif Android.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Target sentuh | 48–92 | px | tombol utama |
| Pinch zoom kamera | 6–26 | unit | jarak kamera |
| Deadzone joystick | 0,18 | radial | floating |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Floating joystick menggantikan joystick tetap (antrean referensi profesional, v28).
