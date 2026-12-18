# Arcadia RPG — Server

Node.js murni tanpa dependensi eksternal. Jalan dari root repo:

```bash
GM_ID=<id-gm> GM_PASSWORD=<password-gm> node server/server.js   # PORT default 8787
```

## Struktur (file dibedakan agar tidak bentrok)

```
server/
  server.js        entry tipis: HTTP server + routing
  config.js        port, env GM, batas validasi, rate limit
  db/
    store.js       baca/tulis JSON atomik per koleksi + migrasi data lama
    accounts.json  (runtime, gitignore) akun + hash password + sesi
    saves.json     (runtime) save per user + saveSeq
    positions.json (runtime) posisi terakhir per user
    cheatlog.json  (runtime) log pelanggaran + log command GM
  data/            DATABASE RESMI server (sumber kebenaran, ikut repo)
    items.json     94 item bertema 8 slot (Hat/Tshirt/Bottom/Shoes/WeaponR/WeaponL/Acc/Wings): id, nama, slot, jobReq, rarity, formula stat
    monsters.json  monster/boss per map: level, area, kelompok spawn tetap, formula HP/ATK/EXP/gold, drop
    quests.json    9 quest × 4 job: target & zona
    gacha.json     rate transparan, pity, biaya
    zones.json     8 map terpisah (koordinat lokal): level, spawn, warp, NPC, cuaca, musik, batas valid
  lib/
    auth.js        register/login/token, hash scrypt, akun GM dari env
    validate.js    validasi save terhadap database resmi
    anticheat.js   anti-rollback saveSeq, lonjakan progres, rate limit
    routes.js      endpoint API
```

## Endpoint

| Method | Path | Keterangan |
|---|---|---|
| GET | `/api/health` | status server |
| GET | `/api/items` | database item resmi (publik, untuk client/panel GM) |
| POST | `/api/register` | daftar akun pemain |
| POST | `/api/login` | masuk (pemain/GM) |
| GET | `/api/me` | profil token |
| GET/POST | `/api/save` | muat/simpan save (anti-rollback + validasi database) |
| POST | `/api/position` | posisi terakhir (validasi batas zona) |
| POST | `/api/gm/command` | command GM (validasi + log; efek di client) |

## Anti-eksploitasi

- **Database item server-side**: item di inventory/equipment harus ada di
  `data/items.json` (id/nama/slot/rarity sah) dan stat tidak melebihi formula
  database — item/stat ngarang dari client ditolak 422, termasuk dari GM.
- **Anti-rollback**: `saveSeq` harus naik; save lama ditolak 409
  (anti duplikasi item / gacha ulang / hidup lagi dengan state lama).
- **Lonjakan progres**: level/gold/permata/item melonjak tidak masuk akal
  dalam waktu singkat ditolak 422 + dicatat di `db/cheatlog.json`.
  GM bebas lonjakan (testing), item tetap harus sah.
- **Posisi** divalidasi terhadap batas map `data/zones.json` berdasarkan `mapId` (koordinat lokal per map; save lama berkoordinat global dimigrasikan).
- **Rate limit** per IP (auth lebih ketat, anti brute-force password).
- Password scrypt + salt, tidak pernah plaintext, GM dari env.

**Batas jujur:** game client-side tidak bisa anti-cheat penuh tanpa server
otoritatif untuk semua aksi (damage/drop/gacha dihitung di client). Yang
ditutup di sini: item/stat palsu, rollback/duplikasi, lonjakan kasar,
teleport keluar zona, spam/brute-force. Cheat halus yang meniru progres
wajar masih mungkin.

## Migrasi

Bila `data.json` lama (satu file) ada dan `db/*.json` belum ada, server
otomatis memecahnya ke koleksi baru — akun GM & save lama tidak hilang.
File runtime `db/*.json` di-gitignore; di Codespaces file itu tinggal di
filesystem codespace (hilang bila codespace dihapus).
