# PvP Ranked & Musim

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

PvP kompetitif yang tidak merusak ekonomi. Melayani pilar progresi adil.

## Rules
1. Ranked 1v1 (lalu 3v3 bila populasi cukup), MMR Elo/Glicko, musim 1 bulan selaras season pass.
2. Matchmaking rentang MMR melebar bertahap; stat dinormalisasi sebagian agar gear tidak menentukan mutlak.
3. Anti wintrade: lawan sama berulang memberi poin menurun, deteksi pola kalah cepat, sanksi musim.
4. Hadiah title/frame/skin; tidak ada equipment power eksklusif ranked.
5. Duel sukarela lama tetap tanpa ranked.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Musim | 30 | hari | partisipasi ranked |
| Normalisasi gear | 50 | % selisih stat | win rate gear tinggi |
| Wintrade decay | setelah 3 | match lawan sama | anomali |

## Edge cases
- Populasi kecil: bot latih diberi label jelas, tidak memberi poin penuh.
- Disconnect = kalah, kecuali server error terverifikasi.

## Interactions
- [Multiplayer](../multiplayer-party-pvp/design.md)
- [Season Pass](../season-pass/design.md)

## Open questions
- [ASSUMPTION] Ranked unlock Lv20 + tutorial PvP.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
