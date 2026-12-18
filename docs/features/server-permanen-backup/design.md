# Server Permanen, Backup & Otoritatif Bertahap

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

Game online tidak bergantung codespace yang tidur dan data pemain bisa dipulihkan. Melayani pilar save aman dan progresi adil.

## Rules
1. Server produksi di hosting permanen (bukan Codespaces) dengan health check + restart otomatis; Codespaces hanya staging.
2. Backup database harian terenkripsi retensi 14 hari + mingguan 8 minggu; restore diuji bulanan ke staging dan dicatat.
3. Otoritatif bertahap: fase 1 validasi damage/EXP/loot server (sudah sebagian), fase 2 server menghitung loot & EXP kill, fase 3 posisi/kecepatan sanity; client tetap prediktif agar responsif.
4. Maintenance mode: banner H-1 jam, save dibekukan rapi, kompensasi bila >2 jam.
5. Cheatlog ditinjau: sanksi bertingkat peringatan -> rollback item -> ban; banding via GM dengan bukti log.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Uptime target | 99 | %/bulan | health check |
| Backup | 1 | kali/hari | restore test sukses |
| Retensi backup | 14 hari + 8 minggu | salinan | ukuran db |
| Sanity kecepatan | 1,3x | speed sah maks | false positive |

## Edge cases
- Restore menimpa data baru: hanya dengan jendela maintenance + snapshot pra-restore.
- GM bebas lonjakan tetap tercatat cheatlog audit.

## Interactions
- [Save Online & Anti-Cheat](../save-online-anticheat/design.md)
- [Multiplayer](../multiplayer-party-pvp/design.md)
- [Marketplace](../marketplace-pemain/design.md)

## Open questions
- [ASSUMPTION] Hosting permanen berbayar kecil vs gratis terbatas; keputusan Yahana soal biaya bulanan.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
