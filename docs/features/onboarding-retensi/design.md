# Onboarding & Retensi 7 Hari

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

Pemain baru dipandu checklist yang jelas, pemain lama punya alasan mingguan, pemain yang pergi disambut kembali tanpa dihukum. Melayani pilar santai tapi hidup.

## Rules
1. Checklist 7 hari: hari 1 buat karakter+quest pertama, hari 2 equip 3 slot, hari 3 warp pertama, hari 4 dungeon, hari 5 gabung guild/party, hari 6 gacha/craft, hari 7 boss map; hadiah diklaim manual, tidak kedaluwarsa dalam 14 hari.
2. Tutorial kontekstual muncul saat fitur pertama relevan (bukan ceramah di awal), bisa dilewati, bisa diulang dari Pengaturan.
3. Misi mingguan 5 dari pool (kill, dungeon, event, guild, market) reset Senin 04.00 WIB; progres server-side anti jam client.
4. Comeback: absen >=7 hari memberi paket kembali (potion, dust, EXP boost 1 jam) sekali per 30 hari; tidak menumpuk dengan AFK cap.
5. Semua hadiah kosmetik/konsumabel; tidak ada power eksklusif onboarding.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Checklist | 7 | hari | % pemain menyelesaikan hari 1/3/7 |
| Misi mingguan | 5 | misi | completion rate |
| Comeback absen | 7 | hari | return rate 7 hari |
| Boost comeback | 60 | menit | tidak menggantikan main aktif |

## Edge cases
- Ganti perangkat di tengah checklist: progres ikut akun, bukan lokal.
- Reset mingguan saat online: misi lama ditutup, hadiah selesai tetap bisa diklaim 24 jam.

## Interactions
- [Quest & Tutorial](../quest-tutorial/design.md)
- [Daily & Achievement](../daily-achievement-enchant/design.md)
- [Season Pass](../season-pass/design.md)

## Open questions
- [ASSUMPTION] Hadiah hari 7 mount kosmetik sementara atau permanen? Rekomendasi: skin mount, bukan stat.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
