# Map & Warp: implementation

**Updated:** 2026-12-18 · [Design](design.md) · [Testing](testing.md)

## Approach
`MAPS` di `www/index.html`; database `server/data/zones.json` + `monsters.json` digenerate (`work/gen_map_db.js`); asset loader cache/prefetch/dispose.

Struktur bersama (client satu file, server, save) ada di [ARCHITECTURE](../../ARCHITECTURE.md).

## Deviations from design
Tidak ada yang diketahui per v31; bila kode berubah, perbarui design.md dan catat keputusan di GDD.

## History
- 2026-12-18: implementation.md ditulis dari kode v31 (mode E migrasi docs).
