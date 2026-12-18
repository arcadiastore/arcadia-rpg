# Save Online & Anti-Cheat: implementation

**Updated:** 2026-12-18 · [Design](design.md) · [Testing](testing.md)

## Approach
Client save di `www/index.html`; server `server/lib/auth.js` (scrypt), `validate.js`, `anticheat.js`, `routes.js`; database `server/data/*.json`, runtime `server/db/` terpisah.

Struktur bersama (client satu file, server, save) ada di [ARCHITECTURE](../../ARCHITECTURE.md).

## Deviations from design
Tidak ada yang diketahui per v31; bila kode berubah, perbarui design.md dan catat keputusan di GDD.

## History
- 2026-12-18: implementation.md ditulis dari kode v31 (mode E migrasi docs).
