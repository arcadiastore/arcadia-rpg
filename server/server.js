'use strict';
/*
 * Arcadia RPG — server online (akun, save, Game Master)
 * Node.js murni tanpa dependensi eksternal (http + crypto bawaan).
 *
 * Akun Game Master dibuat dari environment variable saat server pertama jalan:
 *   GM_ID=<id-gm> GM_PASSWORD=<password-gm> node server.js
 * Password tidak pernah disimpan plaintext (scrypt + salt) dan tidak di-hardcode.
 */
const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const PORT = process.env.PORT || 8787;
const HOST = process.env.HOST || '0.0.0.0';
const DATA_FILE = process.env.DATA_FILE || path.join(__dirname, 'data.json');
const TOKEN_TTL_MS = 30 * 24 * 60 * 60 * 1000; // 30 hari
const MAX_BODY = 2 * 1024 * 1024; // save game maks 2 MB

/* ---------- penyimpanan ---------- */
let db = { users: {}, gmLog: [], cheatLog: [] };
function loadDb() {
  try {
    const raw = fs.readFileSync(DATA_FILE, 'utf8');
    const parsed = JSON.parse(raw);
    if (parsed && typeof parsed === 'object') db = Object.assign(db, parsed);
  } catch (e) { /* file belum ada -> mulai kosong */ }
  if (!db.users) db.users = {};
  if (!Array.isArray(db.gmLog)) db.gmLog = [];
  if (!Array.isArray(db.cheatLog)) db.cheatLog = [];
}
let saveTimer = null;
function saveDb() {
  // tulis atomik (tmp + rename) agar data tidak korup bila server mati di tengah tulis
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => {
    const tmp = DATA_FILE + '.tmp';
    fs.writeFileSync(tmp, JSON.stringify(db, null, 1));
    fs.renameSync(tmp, DATA_FILE);
  }, 50);
}

/* ---------- password & token ---------- */
function hashPassword(password) {
  const salt = crypto.randomBytes(16).toString('hex');
  const hash = crypto.scryptSync(password, salt, 64).toString('hex');
  return { salt, hash };
}
function verifyPassword(password, rec) {
  if (!rec || !rec.salt || !rec.hash) return false;
  const hash = crypto.scryptSync(password, rec.salt, 64);
  const expected = Buffer.from(rec.hash, 'hex');
  return hash.length === expected.length && crypto.timingSafeEqual(hash, expected);
}
function newToken() { return crypto.randomBytes(32).toString('hex'); }

/* ---------- akun Game Master dari env ---------- */
function ensureGmAccount() {
  const gmId = (process.env.GM_ID || '').trim();
  const gmPassword = process.env.GM_PASSWORD || '';
  if (!gmId || !gmPassword) {
    console.log('[server] GM_ID/GM_PASSWORD belum diset — akun Game Master tidak dibuat.');
    return;
  }
  const key = gmId.toLowerCase();
  const existing = db.users[key];
  if (existing && existing.role === 'gm') {
    // Bila env password berubah, perbarui hash agar GM tetap bisa login.
    if (!verifyPassword(gmPassword, existing)) {
      Object.assign(existing, hashPassword(gmPassword));
      existing.tokens = {};
      saveDb();
      console.log('[server] Password akun Game Master diperbarui dari env.');
    }
    return;
  }
  if (existing && existing.role !== 'gm') {
    console.log('[server] PERINGATAN: GM_ID bentrok dengan akun pemain biasa, akun GM tidak dibuat.');
    return;
  }
  db.users[key] = Object.assign(
    { id: gmId, role: 'gm', createdAt: Date.now(), save: null, tokens: {} },
    hashPassword(gmPassword));
  saveDb();
  console.log('[server] Akun Game Master "' + gmId + '" dibuat dari env.');
}

/* ---------- helper HTTP ---------- */
function send(res, status, obj) {
  const body = JSON.stringify(obj);
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type, Authorization',
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  });
  res.end(body);
}
function readBody(req) {
  return new Promise((resolve, reject) => {
    let size = 0; const chunks = [];
    req.on('data', c => {
      size += c.length;
      if (size > MAX_BODY) { reject(new Error('body terlalu besar')); req.destroy(); return; }
      chunks.push(c);
    });
    req.on('end', () => {
      if (!chunks.length) return resolve({});
      try { resolve(JSON.parse(Buffer.concat(chunks).toString('utf8'))); }
      catch (e) { reject(new Error('JSON tidak valid')); }
    });
    req.on('error', reject);
  });
}
function authUser(req) {
  const h = req.headers.authorization || '';
  let token = h.startsWith('Bearer ') ? h.slice(7) : '';
  // sendBeacon (auto-save saat aplikasi ditutup) tidak bisa set header:
  // izinkan token via query khusus POST /api/save.
  if (!token && req.method === 'POST' &&
      (req.url.startsWith('/api/save') || req.url.startsWith('/api/position'))) {
    try { token = new URL(req.url, 'http://x').searchParams.get('token') || ''; }
    catch (e) { token = ''; }
  }
  if (!token) return null;
  for (const key of Object.keys(db.users)) {
    const u = db.users[key];
    const exp = u.tokens && u.tokens[token];
    if (exp && exp > Date.now()) return u;
    if (exp && exp <= Date.now()) { delete u.tokens[token]; saveDb(); }
  }
  return null;
}
function publicUser(u) { return { id: u.id, role: u.role, isGM: u.role === 'gm' }; }
function validId(id) { return typeof id === 'string' && /^[A-Za-z0-9_.-]{3,24}$/.test(id.trim()); }

/* ---------- command GM yang dikenal server (validasi + log; efek dieksekusi client) ---------- */
const GM_COMMANDS = ['item', 'gold', 'gems', 'dust', 'potion', 'level', 'heal', 'killall',
  'spawnboss', 'tp', 'unlock', 'god', 'speed', 'cooldown'];

/* ---------- anti-rollback & validasi kewajaran save ----------
 * Save client membawa saveSeq (naik terus) + savedAt. Save dengan seq lebih
 * lama dari yang tersimpan ditolak 409 agar state tidak bisa diputar balik
 * (duplikasi item / gacha ulang / hidup lagi dengan item lama).
 * Lonjakan level/gold/permata/item yang tidak masuk akal dalam waktu
 * singkat ditolak 422 dan dicatat. Akun GM bebas validasi lonjakan.
 * Batas jujur: ini menutup celah rollback interval-save, bukan anti-cheat
 * penuh — itu butuh server otoritatif untuk semua aksi game. */
function saveStats(save) {
  const P = (save && save.P) || {};
  const eq = P.equipment || {};
  const items = (Array.isArray(P.inventory) ? P.inventory.length : 0) +
    Object.values(eq).filter(Boolean).length;
  return { level: +P.level || 0, gold: +P.gold || 0, gems: +P.gems || 0, items,
    invLen: Array.isArray(P.inventory) ? P.inventory.length : 0 };
}
function validateSave(u, save) {
  const now = Date.now();
  const seq = typeof save.saveSeq === 'number' ? save.saveSeq : null;
  if (u.save) {
    if (seq !== null && typeof u.saveSeq === 'number' && seq <= u.saveSeq)
      return { status: 409, error: 'Save rollback ditolak (seq ' + seq +
        ' <= tersimpan ' + u.saveSeq + ').' };
    if (seq === null && save.savedAt && u.saveClientSavedAt &&
        save.savedAt < u.saveClientSavedAt)
      return { status: 409, error: 'Save rollback ditolak (timestamp lebih lama).' };
  }
  const st = saveStats(save);
  if (!isFinite(st.level) || st.level < 1 || st.level > 99 ||
      !isFinite(st.gold) || st.gold < 0 || !isFinite(st.gems) || st.gems < 0 ||
      st.invLen > 500)
    return { status: 422, error: 'Save tidak wajar (nilai di luar batas).' };
  if (u.role === 'gm' || !u.save) return null; // GM bebas; save pertama bebas
  const prev = saveStats(u.save);
  const dtSec = Math.max(1, (now - (u.saveUpdatedAt || now)) / 1000);
  const jumps = [];
  if (st.level - prev.level > 5 + dtSec / 30)
    jumps.push('level ' + prev.level + '->' + st.level);
  if (st.gold - prev.gold > 100000 + dtSec * 5000)
    jumps.push('gold ' + prev.gold + '->' + st.gold);
  if (st.gems - prev.gems > 200 + dtSec * 2)
    jumps.push('gems ' + prev.gems + '->' + st.gems);
  if (st.items - prev.items > 30 + dtSec)
    jumps.push('items ' + prev.items + '->' + st.items);
  if (jumps.length) {
    db.cheatLog.push({ at: now, user: u.id, jumps, dtSec: Math.round(dtSec) });
    if (db.cheatLog.length > 500) db.cheatLog = db.cheatLog.slice(-500);
    saveDb();
    console.log('[cheat?] save ditolak', u.id, jumps.join(', '),
      'dalam', Math.round(dtSec) + 'dtk');
    return { status: 422, error: 'Lonjakan progres tidak wajar ditolak: ' +
      jumps.join(', ') + '.' };
  }
  return null;
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  const route = url.pathname;
  if (req.method === 'OPTIONS') return send(res, 204, {});
  try {
    if (route === '/api/health' && req.method === 'GET') {
      return send(res, 200, { ok: true, service: 'arcadia-rpg-server', time: Date.now(),
        users: Object.keys(db.users).length });
    }

    if (route === '/api/register' && req.method === 'POST') {
      const { id, password } = await readBody(req);
      if (!validId(id)) return send(res, 400, { error: 'ID harus 3-24 karakter (huruf/angka/_.-)' });
      if (typeof password !== 'string' || password.length < 6)
        return send(res, 400, { error: 'Password minimal 6 karakter' });
      const key = id.trim().toLowerCase();
      if (db.users[key]) return send(res, 409, { error: 'ID sudah dipakai' });
      const u = Object.assign(
        { id: id.trim(), role: 'player', createdAt: Date.now(), save: null, tokens: {} },
        hashPassword(password));
      db.users[key] = u; saveDb();
      const token = newToken(); u.tokens[token] = Date.now() + TOKEN_TTL_MS; saveDb();
      return send(res, 201, { ok: true, token, user: publicUser(u) });
    }

    if (route === '/api/login' && req.method === 'POST') {
      const { id, password } = await readBody(req);
      const u = typeof id === 'string' ? db.users[id.trim().toLowerCase()] : null;
      if (!u || typeof password !== 'string' || !verifyPassword(password, u))
        return send(res, 401, { error: 'ID atau password salah' });
      const token = newToken(); u.tokens[token] = Date.now() + TOKEN_TTL_MS; saveDb();
      return send(res, 200, { ok: true, token, user: publicUser(u), hasSave: !!u.save });
    }

    if (route === '/api/me' && req.method === 'GET') {
      const u = authUser(req);
      if (!u) return send(res, 401, { error: 'Token tidak valid / kedaluwarsa' });
      return send(res, 200, { ok: true, user: publicUser(u), hasSave: !!u.save });
    }

    if (route === '/api/save' && req.method === 'GET') {
      const u = authUser(req);
      if (!u) return send(res, 401, { error: 'Token tidak valid / kedaluwarsa' });
      let save = u.save || null;
      // Posisi ringan terakhir (lebih baru dari save penuh) digabung:
      // disconnect di tengah jalan tetap kembali di posisi terakhir.
      if (save && save.P && u.position && u.position.at > (u.saveUpdatedAt || 0)) {
        save = JSON.parse(JSON.stringify(save));
        save.P.x = u.position.x; save.P.z = u.position.z;
        save.P.face = u.position.face; save.P.zone = u.position.zone;
      }
      return send(res, 200, { ok: true, save, savedAt: u.saveUpdatedAt || null,
        saveSeq: typeof u.saveSeq === 'number' ? u.saveSeq : null });
    }
    if (route === '/api/save' && req.method === 'POST') {
      const u = authUser(req);
      if (!u) return send(res, 401, { error: 'Token tidak valid / kedaluwarsa' });
      const body = await readBody(req);
      if (!body || typeof body.save !== 'object' || body.save === null)
        return send(res, 400, { error: 'Field save (objek) wajib ada' });
      const bad = validateSave(u, body.save);
      if (bad) return send(res, bad.status, { error: bad.error,
        serverSaveSeq: typeof u.saveSeq === 'number' ? u.saveSeq : null,
        savedAt: u.saveUpdatedAt || null });
      u.save = body.save; u.saveUpdatedAt = Date.now();
      if (typeof body.save.saveSeq === 'number') u.saveSeq = body.save.saveSeq;
      if (body.save.savedAt) u.saveClientSavedAt = body.save.savedAt;
      if (u.position && u.position.at <= u.saveUpdatedAt) u.position = null;
      saveDb();
      return send(res, 200, { ok: true, savedAt: u.saveUpdatedAt,
        saveSeq: typeof u.saveSeq === 'number' ? u.saveSeq : null });
    }
    if (route === '/api/position' && req.method === 'POST') {
      const u = authUser(req);
      if (!u) return send(res, 401, { error: 'Token tidak valid / kedaluwarsa' });
      const body = await readBody(req);
      const x = +body.x, z = +body.z, face = +body.face || 0;
      const zone = Math.max(0, Math.min(7, body.zone | 0));
      if (!isFinite(x) || !isFinite(z) || Math.abs(x) > 10000 || Math.abs(z) > 10000)
        return send(res, 400, { error: 'Posisi tidak valid' });
      const posSeq = typeof body.posSeq === 'number' ? body.posSeq : null;
      if (posSeq !== null && u.position && typeof u.position.posSeq === 'number' &&
          posSeq <= u.position.posSeq)
        return send(res, 409, { error: 'Update posisi lama ditolak' });
      u.position = { x, z, face, zone, posSeq, at: Date.now() };
      saveDb();
      return send(res, 200, { ok: true, at: u.position.at });
    }

    if (route === '/api/gm/command' && req.method === 'POST') {
      const u = authUser(req);
      if (!u) return send(res, 401, { error: 'Token tidak valid / kedaluwarsa' });
      if (u.role !== 'gm') return send(res, 403, { error: 'Hanya Game Master' });
      const body = await readBody(req);
      const command = typeof body.command === 'string' ? body.command.trim() : '';
      const name = command.replace(/^\//, '').split(/\s+/)[0].toLowerCase();
      if (!GM_COMMANDS.includes(name))
        return send(res, 400, { error: 'Command tidak dikenal: ' + name, known: GM_COMMANDS });
      db.gmLog.push({ at: Date.now(), gm: u.id, command });
      if (db.gmLog.length > 500) db.gmLog = db.gmLog.slice(-500);
      saveDb();
      console.log('[gm]', u.id, command);
      return send(res, 200, { ok: true, command, execute: 'client' });
    }

    return send(res, 404, { error: 'Endpoint tidak ditemukan' });
  } catch (e) {
    return send(res, 400, { error: String(e && e.message || e) });
  }
});

loadDb();
ensureGmAccount();
server.listen(PORT, HOST, () => {
  console.log('[server] Arcadia RPG server jalan di http://' + HOST + ':' + PORT);
  console.log('[server] Health: GET /api/health');
});
