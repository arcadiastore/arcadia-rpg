# Skill Tree & Awakening Job Ketiga

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

Build karakter terasa milik pemain. Melayani pilar progresi adil.

## Rules
1. Poin skill per level; 2 cabang per job (mis. Warrior: Pedang/Berserk), node pasif+aktif, prasyarat jelas.
2. Awakening job ketiga Lv40 lewat quest khusus per job; skill ultimate baru + efek visual.
3. Respec gratis pertama, berikutnya gold naik bertahap dengan cap; preset build tersimpan.
4. Semua node divalidasi server (poin, prasyarat, level); modifier stack dihitung ulang dari base.
5. Tidak ada node wajib untuk konten normal; boss raid boleh mendorong variasi.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Awakening | Lv40 | level | % pemain mencapai |
| Cabang | 2 | /job | distribusi build |
| Respec cap | 50.000 | gold | frekuensi respec |

## Edge cases
- Balance node berubah: respec gratis massal saat patch besar.
- Save lama tanpa poin: diberi poin sesuai level.

## Interactions
- [Karakter & Job](../karakter-gender-job/design.md)
- [Combat](../combat/design.md)

## Open questions
- [ASSUMPTION] Nama job ketiga per job perlu keputusan Yahana/lore.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
