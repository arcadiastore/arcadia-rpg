# Save Online & Anti-Cheat

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Save seketika anti-rollback dengan database resmi server.

## Rules
1. Save seketika tiap perubahan penting (debounce maks 300 ms), posisi tercatat ~1 dtk saat bergerak dan seketika saat berhenti/ganti zona, sendBeacon saat tutup/minimize.
2. Server menolak rollback (409), lonjakan level/gold/permata/item tidak masuk akal (422 + cheatlog), item/stat palsu termasuk untuk GM.
3. Nonce anti-replay + timestamp (drift maks 2 menit) untuk save/posisi; replay ditolak 409. Validasi damage ratio K=100.
4. Rate limit per IP: auth 30/menit, umum 240/menit. Offline tetap bisa main dengan save lokal.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Debounce save | ≤300 | ms | seketika, bukan interval |
| Posisi bergerak | ~1 | detik | seketika saat berhenti |
| Rate limit | auth 30, umum 240 | req/menit/IP | server |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Auto-save interval 15 detik ditolak Yahana karena rentan eksploitasi disconnect; diganti simpan seketika + anti-rollback (D-003). HMAC secret bersama tidak dipakai karena secret di APK bisa dibaca siapa pun.
