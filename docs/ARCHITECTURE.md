# Arcadia RPG — Architecture

**Updated:** 2026-12-18 · [GDD](GDD.md)

## 1. Stack
| | |
|---|---|
| Engine / framework | Three.js (ter-embed di client satu file) |
| Language | JavaScript (client + server Node), Java tipis (Android WebView) |
| Build / bundler | Tanpa bundler; APK manual aapt2/d8/zipalign/apksigner |
| Target runtime | Android minSdk 24 targetSdk 34 (landscape fullscreen) + browser web |
| Key libraries | Three.js, GLTFLoader, SkeletonUtils; server tanpa dependensi |
| Hosting / distribution | GitHub repo arcadiastore/arcadia-rpg; server GitHub Codespaces port 8787 publik; APK tautan unduhan berlabel |

## 2. Structure
```
Login/buat karakter → Desa Awal ⇄ warp 8 map → combat/quest/dungeon/event → save seketika (lokal + server)
Client satu file www/index.html (render, HUD DOM, input, audio prosedural)
Server Node: auth → validasi database resmi → anti-cheat → simpan atomik
```
State pemain dimiliki client; server adalah wasit database resmi dan anti-rollback, dan otoritatif untuk mutasi ekonomi sosial v32 (guild/market/craft/season) yang mengembalikan {save,saveSeq} untuk diadopsi client. Presence/party/PvP in-memory di server.

## 3. Module map
| Module / folder | Responsibility | Used by features |
|---|---|---|
| `www/index.html` | Seluruh client: Three.js, HUD, combat, quest, gacha, dialog, audio | semua fitur client |
| `www/models/*.glb` | Mesh CC0 Quaternius/KayKit (hero, NPC, monster, bangunan) | [karakter](features/karakter-gender-job/implementation.md), [monster](features/monster-ai-boss/implementation.md) |
| `server/server.js` + `config.js` | Entry tipis, port 8787, env GM | [save-online](features/save-online-anticheat/implementation.md) |
| `server/lib/auth.js` | Akun, hash scrypt, token sesi, GM | [gm-panel](features/gm-panel/implementation.md) |
| `server/lib/validate.js` | Validasi item/stat/slot/pet terhadap database resmi | [equipment](features/equipment-slot/implementation.md) |
| `server/lib/anticheat.js` | Anti-rollback, nonce anti-replay, validasi damage, rate limit, cheatlog | [save-online](features/save-online-anticheat/implementation.md) |
| `server/lib/routes.js` | Route API (health, items, auth, save, position, combat validate) + delegasi social | client online |
| `server/lib/social.js` | Endpoint v32: social/state, presence, guild, market, craft, season, party, pvp (auth, nonce, rate limit, mutasi atomik) | [guild](features/guild/implementation.md), [marketplace](features/marketplace-pemain/implementation.md), [multiplayer](features/multiplayer-party-pvp/implementation.md) |
| `server/data/social.json` | Database resmi mount/material/resep craft/furnitur housing | [mount](features/mount/implementation.md), [crafting](features/crafting/implementation.md), [housing](features/housing/implementation.md) |
| `server/data/*.json` | Database resmi item/monster/quest/gacha/zona/social | semua fitur data |
| `server/db/` | Runtime terpisah (accounts/saves/positions/cheatlog/guilds/market/social), gitignore, tulis atomik + lock | save online + sosial persisten |
| `android/` | WebView `id.arcadia.rpg`, aset www tersalin, ikon Aether | distribusi APK |
| `work/` | Patch reproducible + smoke test (gitignore lokal) | pengujian |

## 4. Cross-cutting conventions
- **Data / content:** database resmi di `server/data/` digenerate dari client (`work/gen_items_db.js`, `work/gen_map_db.js`) agar tidak bentrok; item/stat palsu ditolak termasuk GM.
- **Persistence:** save lokal + server; simpan seketika (debounce ≤300 ms), posisi ~1 dtk saat bergerak, sendBeacon saat tutup; saveSeq naik, rollback ditolak 409; migrasi slot/gender/pet/consumable untuk save lama.
- **Randomness:** event dunia seeded (tanggal + slot 30 menit + map) deterministik; gacha rate transparan di `server/data/gacha.json`.
- **Rendering / UI layering:** canvas Three.js + HUD DOM overlay; gaya Realistis ACES atau Toon; resolusi adaptif, InstancedMesh props, pooling.
- **Input:** floating joystick kiri, kamera/pinch kanan, target sentuh 48–92px.
- **Assets:** GLB CC0 terverifikasi lisensi per pack; Draco belum dipakai (decoder belum terembed).

## 5. File layout
```
www/            client satu file + models/ + js/assetLoader.js
server/         server.js, config.js, lib/, data/ (resmi), db/ (runtime), test/
android/        source WebView + res ikon (assets tersalin dari www saat build)
docs/           GDD.md, ARCHITECTURE.md, features/, audit/changelog per versi
scripts/        optimize-models.sh (percobaan Draco, belum produksi)
.github/        workflow build APK, server test, pages
```

## 6. Performance budget
Target mulus di POCO F7: draw call props ter-instanced (Desa 679→109), pixel ratio maks 1,5 dan adaptif turun ke 0,7, satu lampu bayangan, dispose aset pindah map, pooling partikel/damage number/loot. APK v31 ±18 MB; v32 tanpa model baru (mount memakai model monster CC0 yang sudah ada).

## 7. Testing and tooling
Smoke test Node di `work/smoke_*.js` (stub + model asli, termasuk smoke_v32 integrasi client-server) dan `server/test/smoke.js` 27/27 (`npm test` di server/); audit `work/balance_audit.js` dan `work/economy_audit.js`. Visual akhir tetap uji Yahana di HP.

## 8. Build and release
Build APK manual: salin `www/index.html` + model baru ke `android/app/src/main/assets/`, aapt2 compile/link (versionCode naik), zip classes.dex, zipalign, apksigner keystore yang sama (install menimpa), verifikasi md5 aset, upload tautan berlabel. Update repo git pull/push saja; server Codespaces git pull + restart + verifikasi `/api/health` sebelum bilang online.

## 9. Open questions and tech risks
- Codespaces tidur saat idle ±1,5 jam; login gagal kemungkinan server tidur.
- Presence/party/PvP in-memory: hilang saat server restart (guild/market/season persisten).
- GitHub Pages belum diaktifkan; versi web raw.githack bekerja.
- Signing key resmi Play Store belum diputuskan.
