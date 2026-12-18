# Raid & World Boss Terjadwal

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

Endgame kooperatif terjadwal memberi alasan online bersama. Melayani pilar santai tapi hidup.

## Rules
1. World boss muncul terjadwal 3x/hari per zona level; pengumuman 10 menit sebelum + penanda map.
2. Raid 4-8 pemain (party/guild) 3 fase pola boss yang sudah ada diperluas; peran tank/healer/DPS lunak, bukan wajib kaku.
3. Loot berdasarkan kontribusi + partisipasi; lockout hadiah utama mingguan, run ulang hanya material kecil.
4. Scaling HP boss per jumlah pemain agar grup kecil tetap bisa; AFK di raid tidak dapat loot.
5. Jadwal ditampilkan WIB/WITA/WIT jelas.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| World boss | 3 | kali/hari | partisipasi per jadwal |
| Raid | 4-8 | pemain | clear rate |
| Lockout utama | 7 | hari | loot per minggu |

## Edge cases
- Server restart saat raid: progres fase tersimpan per 30 detik, loot tidak ganda.
- Pemain level jauh di bawah: kontribusi minimum agar tidak leech.

## Interactions
- [Monster AI & Boss](../monster-ai-boss/design.md)
- [Multiplayer](../multiplayer-party-pvp/design.md)
- [Guild](../guild/design.md)

## Open questions
- [ASSUMPTION] Jadwal 12.00/19.00/21.00 WIB; sesuaikan data analytics.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
