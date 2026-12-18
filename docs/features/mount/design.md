# Mount

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Tunggangan serigala/banteng/naga untuk perjalanan lebih cepat.

## Rules
1. Beli mount: Serigala Arcadia 8.000 gold (model mon_wolf), Banteng Perkasa 15.000 gold (mon_bull), Naga Langit 60 permata (mon_dragon); model CC0 lokal.
2. Naik/turun tombol HUD 🐎 atau tab Mount di panel 🌐 Sosial; kecepatan gerak ×1,6 saat ditunggangi, animasi locomotion mount, pemain terangkat di atas mount.
3. Turun otomatis saat menyerang, skill, dodge, warp/pindah map, masuk dungeon, atau gugur.
4. Kepemilikan + mount aktif tersimpan di save (mounts.owned/active/riding), migrasi save lama, server memvalidasi daftar mount.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Kecepatan naik mount | ×1,6 | — | mountSpeedMul() |
| Harga serigala/banteng | 8.000 / 15.000 | gold | sink gold |
| Harga naga | 60 | permata | sink permata |

## History
- 2026-12-18: diimplementasikan v32 atas perintah Yahana "Buat semua sekaligus" (semua fitur roadmap GDD sekaligus); sebelumnya status idea.
