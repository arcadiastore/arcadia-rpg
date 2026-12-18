# Teman, Whisper, Mail & Trade Langsung

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

Sosial dasar yang diharapkan pemain online. Melayani pilar santai tapi hidup.

## Rules
1. Friend list maks 100, status online/map, blokir + lapor; whisper dengan filter kata + rate limit.
2. Mail sistem/pemain: hadiah klaim sekali, kedaluwarsa 30 hari, lampiran item/gold divalidasi server.
3. Trade langsung: kedua pihak kunci tawaran, konfirmasi akhir 3 detik, eksekusi atomik server, log audit.
4. Anti scam: peringatan item mirip, tidak bisa trade saat combat/raid, item bound tidak bisa ditrade.
5. Notifikasi mail/teman online bisa dimatikan.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Teman maks | 100 | pemain | friend aktif |
| Mail kedaluwarsa | 30 | hari | klaim rate |
| Konfirmasi trade | 3 | detik | laporan scam |

## Edge cases
- Trade saat disconnect: batal, item kembali, tidak duplikasi.
- Mail hadiah ganda: klaim idempoten per mail id.

## Interactions
- [Guild](../guild/design.md)
- [Marketplace](../marketplace-pemain/design.md)
- [Multiplayer](../multiplayer-party-pvp/design.md)

## Open questions
- [ASSUMPTION] Wedding/couple ditunda: nilai sosial ada, risiko moderasi/ekspektasi tinggi untuk populasi awal.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
