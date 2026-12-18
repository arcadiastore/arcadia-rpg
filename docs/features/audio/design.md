# Audio

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

BGM progresi akor per suasana dan SFX pooling.

## Rules
1. BGM calm Cmaj7–Am7–Fmaj7–G7 dan tense Am7–Fmaj7–Dm7–E7: pad/bass/melodi prosedural per map/suasana.
2. SFX pooling buffer noise bersama dengan variasi pitch; master gain + slider volume tersimpan di Pengaturan.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Progresi calm | Cmaj7–Am7–Fmaj7–G7 | akor | pad/bass/melodi |
| Volume default | 0,8 | gain | tersimpan |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: BGM synth 1 osilator diganti progresi akor v30; aset musik rekaman belum dipakai agar APK ringan.
