# Equipment 8 Slot + Pet: implementation

**Updated:** 2026-12-18 · [Design](design.md) · [Testing](testing.md)

## Approach
`SLOTS`, `ITEM_NAMES`, `eqBonus()` di `www/index.html`; database `server/data/items.json` digenerate dari client (`work/gen_items_db.js`); cap stat per slot divalidasi `server/lib/validate.js`.

Struktur bersama (client satu file, server, save) ada di [ARCHITECTURE](../../ARCHITECTURE.md).

## Deviations from design
Tidak ada yang diketahui per v31; bila kode berubah, perbarui design.md dan catat keputusan di GDD.

## History
- 2026-12-18: implementation.md ditulis dari kode v31 (mode E migrasi docs).
