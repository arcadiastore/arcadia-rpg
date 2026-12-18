# Arcadia RPG — Paket Optimasi Siap Upload ke GitHub

Paket ini berisi file optimasi yang bisa langsung kamu salin/timpa ke dalam repositori `arcadia-rpg-main`.

## Isi Paket
1. `server/lib/anticheat.js` — Hardening anti-cheat (rate limit, verifikasi HMAC signature + nonce anti-replay, dan validasi batas damage).
2. `server/data/gacha.json` — Konfigurasi gacha v2.0.0 dengan sistem *soft pity*, *hard pity*, garansi epic, dan konversi duplikat.
3. `scripts/optimize-models.sh` — Script kompresi otomatis semua file `.glb` di `www/models/` menggunakan Draco + WebP.
4. `www/js/assetLoader.js` — Modul *lazy loading*, *caching*, *prefetch*, dan *dispose* aset 3D antar zona.

## Cara Pakai
1. Ekstrak seluruh isi ZIP ini ke folder root repositori `arcadia-rpg-main` (pilih **Replace/Timpa** jika diminta).
2. Untuk mengompres aset 3D, jalankan:
   ```bash
   chmod +x scripts/optimize-models.sh
   ./scripts/optimize-models.sh
   ```
3. Commit dan push perubahan ke GitHub:
   ```bash
   git add .
   git commit -m "feat: add anti-cheat hardening, gacha pity v2, glb optimizer, and lazy asset loader"
   git push origin main
   ```
