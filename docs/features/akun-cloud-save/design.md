# Akun, Cloud Save & Pemulihan

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

Pemain tidak kehilangan Penjaga Segel karena ganti HP atau lupa kata sandi. Melayani pilar save tidak bisa dieksploitasi.

## Rules
1. Akun tamu bisa ditautkan ke Google Sign-In; penautan tidak mengubah saveSeq dan tidak menggandakan hadiah klaim sekali.
2. Pemulihan kata sandi via email/Google; token reset sekali pakai kedaluwarsa 30 menit, sesi lama dicabut.
3. Konflik dua perangkat: server menang berdasarkan saveSeq; client kalah menampilkan ringkasan dan memuat save server, tidak merge diam-diam.
4. Ekspor save lokal terenkripsi untuk cadangan manual; impor hanya ke akun kosong atau dengan konfirmasi + validasi server penuh.
5. Hapus akun: masa tenggang 14 hari, guild leadership dipindah, listing market dibatalkan.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Token reset | 30 | menit | percobaan reset gagal |
| Masa tenggang hapus | 14 | hari | pemulihan akun |
| Perangkat aktif | 3 | sesi | konflik saveSeq |

## Edge cases
- Google dan akun tamu sama-sama punya progres: pilih satu, yang lain jadi arsip baca-saja 30 hari.
- Offline lama lalu online: saveSeq lama ditolak 409 seperti sekarang.

## Interactions
- [Save Online & Anti-Cheat](../save-online-anticheat/design.md)
- [Panel GM](../gm-panel/design.md)

## Open questions
- [ASSUMPTION] Google Sign-In di WebView perlu OAuth custom tab; uji di POCO F7 sebelum janji rilis.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
