# Combat: implementation

**Updated:** 2026-12-18 · [Design](design.md) · [Testing](testing.md)

## Approach
Fungsi combat di `www/index.html` (hurtPlayer, attack, skill); validasi damage server `validateCombatDamage` ratio K=100 di `server/lib/anticheat.js`; audit `work/balance_audit.js`, laporan `docs/BALANCE-AUDIT-v28.md`.

Struktur bersama (client satu file, server, save) ada di [ARCHITECTURE](../../ARCHITECTURE.md).

## Deviations from design
Tidak ada yang diketahui per v31; bila kode berubah, perbarui design.md dan catat keputusan di GDD.

## History
- 2026-12-18: implementation.md ditulis dari kode v31 (mode E migrasi docs).
