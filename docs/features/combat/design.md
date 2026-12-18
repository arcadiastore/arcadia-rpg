# Combat

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Serangan manual/auto dengan combo, dodge i-frame, block, skill, dan damage ratio yang tidak membuat imun.

## Rules
1. Damage ratio: `raw × 100/(100+DEF)`; variance ±10%; crit ×1,8 (basis crit 8% + equipment/pet/job2).
2. Combo serangan, dodge dengan i-frame, block Knight mengurangi damage ke ×0,35, hit-stop dan damage number.
3. Target ring di kaki musuh; siluet x-ray saat pemain tertutup collider.
4. Mati: kehilangan 5% gold, jeda bangkit 2,4 detik, pesan menyebut gold yang hilang.
5. Target balance gear wajar: monster normal mati 2–3 hit, boss 28–43 hit, menit/level 3–25.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Konstanta ratio K | 100 | DEF | DEF 100 = damage separuh |
| Crit | ×1,8, basis 8% | — | Acc menambah crit, cap server 6% dari item |
| Block | damage ×0,35 | — | Knight |
| Kematian | −5% gold, bangkit 2,4 dtk | — | umpan balik jelas |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Damage subtractive diganti ratio di v28 setelah audit balance menemukan pemain bergear imun Lv1–10 dan monster Lv50 HP 97 juta (D-004).
