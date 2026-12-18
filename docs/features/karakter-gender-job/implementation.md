# Karakter, Gender & Job: implementation

**Updated:** 2026-12-18 · [Design](design.md) · [Testing](testing.md)

## Approach
`newPlayer()`, `JOBS`, `JOB2`, `stats()`, `expNeed()` di `www/index.html`; model `www/models/hero_m1|f1|m2|f2.glb`; server memvalidasi gender/style di `server/lib/validate.js`.

Struktur bersama (client satu file, server, save) ada di [ARCHITECTURE](../../ARCHITECTURE.md).

## Deviations from design
Tidak ada yang diketahui per v31; bila kode berubah, perbarui design.md dan catat keputusan di GDD.

## History
- 2026-12-18: implementation.md ditulis dari kode v31 (mode E migrasi docs).
