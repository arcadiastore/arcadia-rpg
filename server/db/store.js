'use strict';
/* Penyimpanan JSON per koleksi: accounts / saves / positions / cheatlog /
 * guilds / market / social (v32). guilds & market persisten terpisah agar
 * mutasi atomik marketplace/guild tidak menimpa koleksi save.
 * Tiap koleksi file sendiri agar tidak bentrok & mudah diaudit.
 * Tulis atomik (tmp + rename), debounce, lock sederhana per koleksi. */
const fs = require('fs');
const path = require('path');
const config = require('../config');

const COLLECTIONS = {
  accounts: { users: {} },
  saves: { byUser: {} },
  positions: { byUser: {} },
  cheatlog: { entries: [], gmLog: [] },
  guilds: { byId: {} },
  market: { listings: {} },
  social: { byUser: {} },
};
const data = {};
const timers = {};
const writing = {};

function fileOf(name) { return path.join(config.DB_DIR, name + '.json'); }

function loadCollection(name) {
  try {
    const parsed = JSON.parse(fs.readFileSync(fileOf(name), 'utf8'));
    data[name] = Object.assign(JSON.parse(JSON.stringify(COLLECTIONS[name])), parsed);
  } catch (e) { data[name] = JSON.parse(JSON.stringify(COLLECTIONS[name])); }
}

function save(name) {
  clearTimeout(timers[name]);
  timers[name] = setTimeout(() => {
    if (writing[name]) { save(name); return; } // lock: antre, jangan tulis bersamaan
    writing[name] = true;
    try {
      fs.mkdirSync(config.DB_DIR, { recursive: true });
      const tmp = fileOf(name) + '.tmp';
      fs.writeFileSync(tmp, JSON.stringify(data[name], null, 1));
      fs.renameSync(tmp, fileOf(name));
    } catch (e) { console.log('[store] gagal tulis', name, e.message); }
    writing[name] = false;
  }, 50);
}

/* Migrasi data.json lama (satu file) -> koleksi terpisah.
 * Akun, save, posisi, dan log lama tidak hilang. */
function migrateLegacy() {
  const hasNew = Object.keys(COLLECTIONS).some(n => fs.existsSync(fileOf(n)));
  if (hasNew) return false;
  let legacy;
  try { legacy = JSON.parse(fs.readFileSync(config.LEGACY_DATA_FILE, 'utf8')); }
  catch (e) { return false; }
  if (!legacy || !legacy.users) return false;
  for (const key of Object.keys(legacy.users)) {
    const u = legacy.users[key];
    data.accounts.users[key] = { id: u.id, role: u.role, createdAt: u.createdAt,
      salt: u.salt, hash: u.hash, tokens: u.tokens || {} };
    if (u.save) data.saves.byUser[key] = { save: u.save, saveSeq: u.saveSeq,
      saveUpdatedAt: u.saveUpdatedAt, saveClientSavedAt: u.saveClientSavedAt };
    if (u.position) data.positions.byUser[key] = u.position;
  }
  data.cheatlog.entries = legacy.cheatLog || [];
  data.cheatlog.gmLog = legacy.gmLog || [];
  Object.keys(COLLECTIONS).forEach(save);
  console.log('[store] migrasi data.json lama -> db/*.json selesai (' +
    Object.keys(data.accounts.users).length + ' akun)');
  return true;
}

function init() {
  Object.keys(COLLECTIONS).forEach(loadCollection);
  migrateLegacy();
}

module.exports = { init, save, data };
