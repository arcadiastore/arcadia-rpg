# Monster AI & Boss

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Monster wander/aggro/leash dan boss berpola telegraf yang adil.

## Rules
1. Aggro radius 13,5 (boss 19); di luar itu wander santai di sekitar spawn, menghadap arah gerak.
2. Leash 30: monster pulang dan pulih 25% HP.
3. Boss: AoE telegraf lingkaran merah 1,15 dtk (damage 1,5× ATK), charge telegraf 0,85 dtk lalu dash 26 u/dtk (1,4× ATK, sekali kena), summon 2 minion di HP ≤50%, enrage HP ≤25% (ATK/speed +30%).
4. 27 monster di database, 5 boss/mini-boss: Rurik, Raja Iblis, Vespera, Vaelor, Malakor (Lv60).

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Aggro | 13,5 / boss 19 | unit | v29 |
| Leash | 30, pulih 25% HP | unit | v29 |
| Charge boss | dash 26 u/dtk, 1,4× ATK | — | telegraf 0,85 dtk |
| Summon/enrage | HP 50% / 25% | HP | semua boss v30 |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Aggro 26 semua monster dan selalu menatap pemain dinilai kaku/agresif di audit v29, diperbaiki wander/leash.
