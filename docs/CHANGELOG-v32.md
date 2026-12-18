# Changelog v32 — Semua Fitur Roadmap Sekaligus

Perintah Yahana 18 Des 2026 23.50 WITA: "Buat semua sekaligus".
7 fitur roadmap GDD (status idea) menjadi implemented dalam satu versi.

## Fitur baru (panel HUD 🌐 Sosial, 7 tab)
1. **Mount** — Serigala 8.000 gold, Banteng 15.000 gold, Naga 60 permata
   (model CC0 lokal mon_wolf/mon_bull/mon_dragon). Naik/turun tombol 🐎,
   kecepatan ×1,6, turun otomatis saat attack/skill/dodge/warp/dungeon/mati.
2. **Crafting Pandai Besi** — material drop kulit/besi/kristal dari monster,
   8 resep (potion ×3, elixir, scroll, pedang besi, plat baja, helm besi,
   sepatu bot kulit, cincin kristal), kualitas 60/30/9/1.
   Online server yang roll + konsumsi material; offline lokal.
3. **Season Pass** — 30 tier, 100 poin/tier (kill 2, quest 40, dungeon 60,
   event 30, daily 50), hadiah gold/dust/permata/potion, reset bulanan,
   cap server harian 300 / total 3000.
4. **Guild** — buat 5.000 gold, nama unik, emblem emoji+warna, maks 30
   anggota, chat, donasi, level guild, bonus EXP maks +20%.
5. **Marketplace Pemain** — pasang/beli/batalkan item antar pemain,
   server atomik anti-duplikasi, fee 5%, maks 10 listing, kedaluwarsa 7 hari.
6. **Housing** — plot Desa Awal (72,96) 20.000 gold, rumah + papan nama,
   katalog 10 furnitur, tata grid 6×6 Pasang/Pindah/Hapus, kunjungi rumah.
7. **Multiplayer** — presence pemain map sama polling 1,5 dtk (model+nama+
   Lv+guild), party maks 4 EXP share 30%, PvP duel sukarela HP terpisah
   tanpa kehilangan item.

## Server
- Baru `server/lib/social.js` + `server/data/social.json` (definisi resmi
  mount/material/resep/furnitur); koleksi persisten guilds/market/social.
- Endpoint (Bearer auth, nonce anti-replay, rate limit per user):
  GET /api/social/state; POST /api/presence, /api/guild, /api/market,
  /api/craft, /api/season, /api/party, /api/pvp.
- Mutasi ekonomi sosial otoritatif di server dan mengembalikan
  {save,saveSeq}; client mengadopsi lewat applyServerSave().
- Validasi save v32: materials/mounts/housing/season ngarang ditolak 422;
  save lama tanpa field baru tetap sah (migrasi client).

## Client
- State baru materials/mounts/housing/season/guildCache + item uid unik.
- Semua POST membawa nonce+timestamp; flush save sebelum operasi pasar/
  craft/guild; event market-sold/guild-chat/party-exp/pvp ditangani.
- Offline degradasi anggun: mount/craft/season/housing bisa lokal;
  guild/market/multiplayer berpesan fitur online. GM tetap jalan.

## Uji
- Server `npm test`: 27/27 (18 lama + 9 baru v32).
- Client `work/smoke_v32.js`: 13 PASS integrasi (migrasi, resep/furnitur
  client == server persis, mount, craft, season, housing, merge bentuk
  respons server, render+anti-XSS, event dedupe, applyServerSave, 7 tab).
- Smoke lama v31/v30/immediatesave/gacha_opt/mesh27/playtest28/pro123/v14
  tetap OK; balance audit 1 outlier lama, economy audit OK.
- GDD: 7 fitur idea → implemented + folder features design/implementation/
  testing; checker game-docs exit 0.

## Belum teruji visual di HP (POCO F7)
Posisi duduk di mount, orientasi model mount/pemain lain, ukuran rumah/
furnitur di plot terhadap terrain, panel Sosial di layar kecil, duel PvP
dua akun. Server v32 harus dideploy (git pull + restart Codespaces)
sebelum fitur online v32 bisa dipakai.
