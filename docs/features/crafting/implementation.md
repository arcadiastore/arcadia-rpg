# Crafting (Pandai Besi): implementation

**Updated:** 2026-12-18 · [Design](design.md) · [Testing](testing.md)

## Approach
`CRAFT_RECIPES`, `craftLocal/craftItem`, drop di `v32OnKill` (client); `POST /api/craft` di `server/lib/social.js`, definisi `server/data/social.json`.

Panel UI: tombol HUD 🌐 Sosial + panel bertab (Mount/Craft/Season/Guild/Pasar/Rumah/Online), target sentuh ≥48px, teks Indonesia, nama/chat di-escape HTML. Mutasi server-save mengembalikan {save,saveSeq} dan client mengadopsinya lewat `applyServerSave()`; semua POST client membawa nonce+timestamp.

Struktur bersama (client satu file, server, save) ada di [ARCHITECTURE](../../ARCHITECTURE.md).

## Deviations from design
Tidak ada yang diketahui per v32; bila kode berubah, perbarui design.md dan catat keputusan di GDD.

## History
- 2026-12-18: implementation.md ditulis bersama implementasi v32.
