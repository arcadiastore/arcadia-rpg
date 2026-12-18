# Guild: implementation

**Updated:** 2026-12-18 · [Design](design.md) · [Testing](testing.md)

## Approach
`guildAction`, tab Guild (client); `POST /api/guild` di `server/lib/social.js`, koleksi `guilds` di `server/db/store.js`.

Panel UI: tombol HUD 🌐 Sosial + panel bertab (Mount/Craft/Season/Guild/Pasar/Rumah/Online), target sentuh ≥48px, teks Indonesia, nama/chat di-escape HTML. Mutasi server-save mengembalikan {save,saveSeq} dan client mengadopsinya lewat `applyServerSave()`; semua POST client membawa nonce+timestamp.

Struktur bersama (client satu file, server, save) ada di [ARCHITECTURE](../../ARCHITECTURE.md).

## Deviations from design
Tidak ada yang diketahui per v32; bila kode berubah, perbarui design.md dan catat keputusan di GDD.

## History
- 2026-12-18: implementation.md ditulis bersama implementasi v32.
