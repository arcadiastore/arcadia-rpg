'use strict';
/* Endpoint API. Kompatibel endpoint lama + GET /api/items (database publik). */
const config = require('../config');
const store = require('../db/store');
const auth = require('./auth');
const validate = require('./validate');
const anticheat = require('./anticheat');
const social = require('./social');

const GM_COMMANDS = ['item', 'gold', 'gems', 'dust', 'potion', 'level', 'heal',
  'killall', 'spawnboss', 'tp', 'unlock', 'god', 'speed', 'cooldown'];

function send(res, status, obj) {
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type, Authorization',
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  });
  res.end(JSON.stringify(obj));
}
function readBody(req) {
  return new Promise((resolve, reject) => {
    let size = 0; const chunks = [];
    req.on('data', c => {
      size += c.length;
      if (size > config.MAX_BODY) { reject(new Error('body terlalu besar')); req.destroy(); return; }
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

async function handle(req, res) {
  const route = new URL(req.url, 'http://localhost').pathname;
  if (req.method === 'OPTIONS') return send(res, 204, {});
  if (anticheat.rateLimit(req, route))
    return send(res, 429, { error: 'Terlalu banyak permintaan, coba lagi sebentar.' });
  const saves = store.data.saves.byUser;
  const positions = store.data.positions.byUser;
  try {
    if (route === '/api/health' && req.method === 'GET')
      return send(res, 200, { ok: true, service: 'arcadia-rpg-server',
        time: Date.now(), users: Object.keys(auth.users()).length });

    if (route === '/api/items' && req.method === 'GET')
      return send(res, 200, { ok: true, version: validate.ITEMS_DB.version,
        rarityNames: validate.ITEMS_DB.rarityNames,
        rarityMult: validate.ITEMS_DB.rarityMult,
        items: validate.ITEMS_DB.items });

    if (route === '/api/register' && req.method === 'POST') {
      const { id, password } = await readBody(req);
      if (!auth.validId(id))
        return send(res, 400, { error: 'ID harus 3-24 karakter (huruf/angka/_.-)' });
      if (typeof password !== 'string' || password.length < 6)
        return send(res, 400, { error: 'Password minimal 6 karakter' });
      const key = id.trim().toLowerCase();
      if (auth.users()[key]) return send(res, 409, { error: 'ID sudah dipakai' });
      const u = Object.assign(
        { id: id.trim(), role: 'player', createdAt: Date.now(), tokens: {} },
        auth.hashPassword(password));
      auth.users()[key] = u; store.save('accounts');
      return send(res, 201, { ok: true, token: auth.issueToken(u),
        user: auth.publicUser(u) });
    }

    if (route === '/api/login' && req.method === 'POST') {
      const { id, password } = await readBody(req);
      const key = typeof id === 'string' ? id.trim().toLowerCase() : '';
      const u = auth.users()[key];
      if (!u || typeof password !== 'string' || !auth.verifyPassword(password, u))
        return send(res, 401, { error: 'ID atau password salah' });
      return send(res, 200, { ok: true, token: auth.issueToken(u),
        user: auth.publicUser(u), hasSave: !!(saves[key] && saves[key].save) });
    }

    if (route === '/api/me' && req.method === 'GET') {
      const u = auth.authUser(req);
      if (!u) return send(res, 401, { error: 'Token tidak valid / kedaluwarsa' });
      return send(res, 200, { ok: true, user: auth.publicUser(u),
        hasSave: !!(saves[u.key] && saves[u.key].save) });
    }

    if (route === '/api/save' && req.method === 'GET') {
      const u = auth.authUser(req);
      if (!u) return send(res, 401, { error: 'Token tidak valid / kedaluwarsa' });
      const rec = saves[u.key] || null;
      let save = rec ? rec.save : null;
      const pos = positions[u.key];
      if (save && save.P && pos && pos.at > (rec.saveUpdatedAt || 0)) {
        save = JSON.parse(JSON.stringify(save));
        save.P.x = pos.x; save.P.z = pos.z; save.P.face = pos.face;
        save.P.zone = pos.zone; save.P.mapId = pos.mapId != null ? pos.mapId : pos.zone;
      }
      return send(res, 200, { ok: true, save,
        savedAt: rec ? rec.saveUpdatedAt || null : null,
        saveSeq: rec && typeof rec.saveSeq === 'number' ? rec.saveSeq : null });
    }
    if (route === '/api/save' && req.method === 'POST') {
      const u = auth.authUser(req);
      if (!u) return send(res, 401, { error: 'Token tidak valid / kedaluwarsa' });
      const body = await readBody(req);
      const replay = anticheat.checkNonce(u, route, body);
      if (replay) return send(res, replay.status, { error: replay.error });
      if (!body || typeof body.save !== 'object' || body.save === null)
        return send(res, 400, { error: 'Field save (objek) wajib ada' });
      const prev = saves[u.key] || null;
      const bad = anticheat.checkSave(u, prev, body.save);
      if (bad) return send(res, bad.status, { error: bad.error,
        serverSaveSeq: prev && typeof prev.saveSeq === 'number' ? prev.saveSeq : null,
        savedAt: prev ? prev.saveUpdatedAt || null : null });
      const invalid = validate.validateSaveContent(body.save);
      if (invalid) {
        anticheat.cheatLog(u.id, 'item-tidak-sah', invalid);
        return send(res, 422, { error: 'Save ditolak database server: ' + invalid,
          serverSaveSeq: prev && typeof prev.saveSeq === 'number' ? prev.saveSeq : null,
          savedAt: prev ? prev.saveUpdatedAt || null : null });
      }
      const rec = { save: body.save, saveUpdatedAt: Date.now(),
        saveSeq: typeof body.save.saveSeq === 'number' ? body.save.saveSeq
          : (prev ? prev.saveSeq : null),
        saveClientSavedAt: body.save.savedAt || (prev ? prev.saveClientSavedAt : null) };
      saves[u.key] = rec; store.save('saves');
      const pos = positions[u.key];
      if (pos && pos.at <= rec.saveUpdatedAt) {
        delete positions[u.key]; store.save('positions');
      }
      return send(res, 200, { ok: true, savedAt: rec.saveUpdatedAt,
        saveSeq: typeof rec.saveSeq === 'number' ? rec.saveSeq : null });
    }
    if (route === '/api/position' && req.method === 'POST') {
      const u = auth.authUser(req);
      if (!u) return send(res, 401, { error: 'Token tidak valid / kedaluwarsa' });
      const body = await readBody(req);
      const replay = anticheat.checkNonce(u, route, body);
      if (replay) return send(res, replay.status, { error: replay.error });
      const invalid = validate.validatePosition(body);
      if (invalid) return send(res, 422, { error: invalid });
      const posSeq = typeof body.posSeq === 'number' ? body.posSeq : null;
      const prev = positions[u.key];
      if (posSeq !== null && prev && typeof prev.posSeq === 'number' &&
          posSeq <= prev.posSeq)
        return send(res, 409, { error: 'Update posisi lama ditolak' });
      const mapId = Math.max(0, Math.min(7,
        (body.mapId != null ? body.mapId : body.zone) | 0));
      positions[u.key] = { x: +body.x, z: +body.z, face: +body.face || 0,
        zone: mapId, mapId, posSeq, at: Date.now() };
      store.save('positions');
      return send(res, 200, { ok: true, at: positions[u.key].at });
    }

    if (route === '/api/combat/validate' && req.method === 'POST') {
      const u = auth.authUser(req);
      if (!u) return send(res, 401, { error: 'Token tidak valid / kedaluwarsa' });
      if (!anticheat.checkRateLimit(u.key, 120, 10000))
        return send(res, 429, { error: 'Terlalu banyak permintaan combat.' });
      const body = await readBody(req);
      const replay = anticheat.checkNonce(u, route, body);
      if (replay) return send(res, replay.status, { error: replay.error });
      const v = anticheat.validateCombatDamage(body);
      if (!v.ok) anticheat.cheatLog(u.id, 'damage', 'reported ' +
        body.reportedDamage + ' > max ' + v.maxAllowed);
      return send(res, v.ok ? 200 : 422, v);
    }

    if (route === '/api/gm/command' && req.method === 'POST') {
      const u = auth.authUser(req);
      if (!u) return send(res, 401, { error: 'Token tidak valid / kedaluwarsa' });
      if (u.role !== 'gm') return send(res, 403, { error: 'Hanya Game Master' });
      const body = await readBody(req);
      const command = typeof body.command === 'string' ? body.command.trim() : '';
      const name = command.replace(/^\//, '').split(/\s+/)[0].toLowerCase();
      if (!GM_COMMANDS.includes(name))
        return send(res, 400, { error: 'Command tidak dikenal: ' + name, known: GM_COMMANDS });
      const gmLog = store.data.cheatlog.gmLog;
      gmLog.push({ at: Date.now(), gm: u.id, command });
      if (gmLog.length > 500) store.data.cheatlog.gmLog = gmLog.slice(-500);
      store.save('cheatlog');
      console.log('[gm]', u.id, command);
      return send(res, 200, { ok: true, command, execute: 'client' });
    }

    /* v32: guild/market/craft/season/presence/party/pvp (lib/social.js) */
    if (await social.handle(req, res, route, send, readBody)) return;

    return send(res, 404, { error: 'Endpoint tidak ditemukan' });
  } catch (e) {
    return send(res, 400, { error: String(e && e.message || e) });
  }
}

module.exports = { handle };
