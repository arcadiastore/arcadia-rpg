'use strict';
/* Anti-rollback, validasi lonjakan, rate limit, cheat log. */
const config = require('../config');
const store = require('../db/store');

function cheatLog(user, kind, detail) {
  const entries = store.data.cheatlog.entries;
  entries.push({ at: Date.now(), user, kind, detail });
  if (entries.length > 500) store.data.cheatlog.entries = entries.slice(-500);
  store.save('cheatlog');
  console.log('[cheat?]', user, kind, detail);
}

function saveStats(save) {
  const P = (save && save.P) || {};
  const eq = P.equipment || {};
  const items = (Array.isArray(P.inventory) ? P.inventory.length : 0) +
    Object.values(eq).filter(Boolean).length;
  return { level: +P.level || 0, gold: +P.gold || 0, gems: +P.gems || 0, items,
    invLen: Array.isArray(P.inventory) ? P.inventory.length : 0 };
}

/* prev = record saves.byUser[key] | null. Return {status,error} | null */
function checkSave(u, prev, save) {
  const seq = typeof save.saveSeq === 'number' ? save.saveSeq : null;
  if (prev && prev.save) {
    if (seq !== null && typeof prev.saveSeq === 'number' && seq <= prev.saveSeq)
      return { status: 409, error: 'Save rollback ditolak (seq ' + seq +
        ' <= tersimpan ' + prev.saveSeq + ').' };
    if (seq === null && save.savedAt && prev.saveClientSavedAt &&
        save.savedAt < prev.saveClientSavedAt)
      return { status: 409, error: 'Save rollback ditolak (timestamp lebih lama).' };
  }
  const st = saveStats(save);
  if (!isFinite(st.level) || st.level < 1 || st.level > config.LIMITS.levelMax ||
      !isFinite(st.gold) || st.gold < 0 || !isFinite(st.gems) || st.gems < 0 ||
      st.invLen > config.LIMITS.invMax)
    return { status: 422, error: 'Save tidak wajar (nilai di luar batas).' };
  if (u.role === 'gm' || !prev || !prev.save) return null;
  const before = saveStats(prev.save);
  const dtSec = Math.max(1, (Date.now() - (prev.saveUpdatedAt || Date.now())) / 1000);
  const jumps = [];
  if (st.level - before.level > 5 + dtSec / 30)
    jumps.push('level ' + before.level + '->' + st.level);
  if (st.gold - before.gold > 100000 + dtSec * 5000)
    jumps.push('gold ' + before.gold + '->' + st.gold);
  if (st.gems - before.gems > 200 + dtSec * 2)
    jumps.push('gems ' + before.gems + '->' + st.gems);
  if (st.items - before.items > 30 + dtSec)
    jumps.push('items ' + before.items + '->' + st.items);
  if (jumps.length) {
    cheatLog(u.id, 'lonjakan', jumps.join(', ') + ' dalam ' + Math.round(dtSec) + 'dtk');
    return { status: 422, error: 'Lonjakan progres tidak wajar ditolak: ' +
      jumps.join(', ') + '.' };
  }
  return null;
}

/* Rate limit per IP: umum + lebih ketat untuk auth (anti brute-force) */
const hits = new Map();
function rateLimit(req, route) {
  const ip = (req.headers['x-forwarded-for'] || '').split(',')[0].trim() ||
    (req.socket && req.socket.remoteAddress) || 'unknown';
  const isAuth = route === '/api/login' || route === '/api/register';
  const key = ip + (isAuth ? ':auth' : '');
  const max = isAuth ? config.RATE.authMax : config.RATE.max;
  const now = Date.now();
  let rec = hits.get(key);
  if (!rec || now - rec.start > config.RATE.windowMs) {
    rec = { start: now, count: 0 }; hits.set(key, rec);
  }
  rec.count++;
  if (hits.size > 10000) hits.clear();
  return rec.count > max;
}

module.exports = { checkSave, rateLimit, cheatLog, saveStats };
