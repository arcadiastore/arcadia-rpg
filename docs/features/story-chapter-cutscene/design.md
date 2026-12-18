# Story Chapter & Cutscene

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

Cerita Malakor berlanjut, bukan berhenti di boss. Melayani pilar terlihat sungguhan.

## Rules
1. Chapter per update: 8-12 quest cerita, 2-3 cutscene in-engine (kamera+dialog), semua bisa skip dan ditonton ulang di jurnal.
2. Map baru per chapter besar dengan monster/NPC/lore sendiri mengikuti pola map terpisah + warp.
3. Jurnal cerita: ringkasan chapter, galeri cutscene, lore yang terkumpul.
4. Voice acting opsional fase akhir; subtitle selalu ada (lihat aksesibilitas).
5. Hadiah chapter kosmetik/material; power dari loop biasa.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Quest chapter | 8-12 | quest | completion chapter |
| Cutscene | 2-3 | /chapter | skip rate |
| Map baru | 1 | /chapter besar | waktu produksi |

## Edge cases
- Skip cutscene tidak melewatkan hadiah/flag quest.
- Pemain level tinggi: scaling cerita agar tidak one-hit boss cerita.

## Interactions
- [Dialog NPC](../dialog-npc/design.md)
- [Map & Warp](../map-warp/design.md)
- [Quest & Tutorial](../quest-tutorial/design.md)

## Open questions
- [ASSUMPTION] Chapter 2: asal Miasma di bawah Kastil Gelap.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
