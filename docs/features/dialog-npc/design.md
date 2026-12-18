# Dialog NPC

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Dialog bercabang dengan lore Retakan Segel dan tips mentor.

## Rules
1. Graph dialog data + runner: node start/lore/quest/end; mentor + node tips job; pedagang event + node toko.
2. Lore Retakan Segel unik per 8 map; quest tracker tetap jelas di node quest; tombol pilihan min 48px; flag tersimpan.
3. 22 NPC valid, 0 masalah graph (validateDialogueGraph).

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| NPC berdialog | 22 | NPC | 8 map |
| Tombol pilihan | ≥48 | px | target sentuh |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Dialog bercabang ringan (bukan pohon besar) agar lore masuk tanpa menghentikan loop.
