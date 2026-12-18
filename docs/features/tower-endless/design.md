# Menara Endless (Roguelike Run)

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

Endgame solo yang selalu beda tiap run. Melayani pilar progresi adil.

## Rules
1. Run 1 pemain, lantai naik, tiap 5 lantai pilih 1 dari 3 buff run (hilang saat run selesai).
2. Seed harian sama untuk semua pemain di leaderboard harian; seed bebas untuk latihan.
3. Mati = run selesai, hadiah per lantai tertinggi; tidak kehilangan item/gold.
4. Modifier lantai: musuh cepat, heal berkurang, loot naik; ditampilkan sebelum masuk lantai.
5. Leaderboard musim reset bersama season pass; hadiah kosmetik/title.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Buff pilihan | tiap 5 | lantai | distribusi pilihan |
| Run target | 10-20 | menit | lantai median |
| Seed harian | 1 | /hari | skor sebaran |

## Edge cases
- Disconnect di tengah run: lanjut dari lantai terakhir sekali, seed sama.
- Buff menumpuk tidak membuat imun: cap resistensi total.

## Interactions
- [Dungeon](../dungeon/design.md)
- [Combat](../combat/design.md)
- [Season Pass](../season-pass/design.md)

## Open questions
- [ASSUMPTION] Unlock Lv30 agar tidak membingungkan pemain baru.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
