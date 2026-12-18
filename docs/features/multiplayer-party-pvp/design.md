# Multiplayer: Presence, Party & PvP

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Pemain lain terlihat di map sama, party EXP share, duel PvP sukarela.

## Rules
1. Presence polling 1,5 detik saat online: pemain lain di map sama tampil model hero sesuai gender/style + label nama/Lv/guild, interpolasi posisi, hilang bila basi >6 detik atau ganti map.
2. Party maks 4: undang/terima/tolak (undangan kedaluwarsa 60 detik), keluar; EXP share rekan menerima 30% EXP kill anggota lain di map sama (server cap amount 500, event dedupe di client).
3. PvP arena duel sukarela: tantang/terima/tolak, HP duel terpisah 300+level×45, serangan cooldown 800 ms damage server roll cap 30+level×6, overlay HP kedua pihak, menyerah; menang/kalah tanpa kehilangan item.
4. Server endpoint presence/party/pvp dengan validasi posisi/level/job, level/job dari save server anti-spoof, rate limit, nonce anti-replay. Offline degradasi berpesan.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Polling presence | 1,5 | detik | TTL server 6 dtk |
| Party maks | 4 | pemain | EXP share 30% |
| HP duel | 300+level×45 | HP | terpisah dari HP dunia |

## History
- 2026-12-18: diimplementasikan v32 atas perintah Yahana "Buat semua sekaligus" (semua fitur roadmap GDD sekaligus); sebelumnya status idea.
