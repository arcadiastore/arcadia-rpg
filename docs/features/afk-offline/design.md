# Hadiah AFK Offline

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Hadiah kembali bermain yang tidak menggantikan main aktif.

## Rules
1. Dihitung dari `lastSeen` save; cap 8 jam, minimum offline 10 menit.
2. Rate ~15% expNeed/jam + gold `(60+14×level)/jam` + dust `(2+level/4)/jam`, sengaja di bawah farming aktif.
3. Panel klaim saat login sebelum daily.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Cap AFK | 8 | jam | minimum 10 menit |
| Rate EXP | ~15% expNeed | per jam | di bawah farming aktif |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: AFK ringan agar kembali bermain terasa dihargai tanpa membuat farming tidak perlu.
