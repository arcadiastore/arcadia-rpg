'use strict';
/*
 * Arcadia RPG — server online (entry tipis).
 * Struktur terpisah agar tidak bentrok:
 *   config.js        konfigurasi & batas
 *   db/store.js      penyimpanan per koleksi (accounts/saves/positions/cheatlog)
 *   data/*.json      DATABASE resmi: items, monsters, quests, gacha, zones
 *   lib/auth.js      akun, password scrypt, token, GM dari env
 *   lib/validate.js  validasi save terhadap database resmi
 *   lib/anticheat.js anti-rollback, lonjakan, rate limit, cheat log
 *   lib/routes.js    endpoint API
 * Jalan: GM_ID=<id> GM_PASSWORD=<password> node server/server.js
 */
const http = require('http');
const config = require('./config');
const store = require('./db/store');
const auth = require('./lib/auth');
const routes = require('./lib/routes');

store.init();
auth.ensureGmAccount();
http.createServer(routes.handle).listen(config.PORT, config.HOST, () => {
  console.log('[server] Arcadia RPG server jalan di http://' +
    config.HOST + ':' + config.PORT);
  console.log('[server] Health: GET /api/health | Database item: GET /api/items');
});
