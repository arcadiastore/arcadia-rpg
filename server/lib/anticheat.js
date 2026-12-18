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


/* ---- Patch optimasi (diadaptasi): nonce anti-replay + timestamp drift ----
   HMAC secret bersama TIDAK dipakai: secret di client/APK bisa dibaca siapa
   pun, jadi signature-nya tidak membuktikan apa-apa. Yang dipakai nonce
   sekali pakai + timestamp + token sesi yang sudah ada. Request lama tanpa
   nonce (APK lama) tetap diterima agar tidak memutus pemain; request yang
   membawa nonce wajib segar dan tidak boleh replay. */
const NONCE_TTL_MS = 10 * 60 * 1000;
const MAX_CLOCK_DRIFT_MS = 120 * 1000;
const usedNonces = new Map();
function checkNonce(u, route, body) {
  const nonce = body && (body._nonce || body.nonce);
  const ts = body && (body._ts || body.timestamp);
  if (!nonce && !ts) return null; // client lama: kompatibilitas
  if (!nonce || !ts)
    return { status: 400, error: 'Nonce/timestamp tidak lengkap.' };
  const now = Date.now();
  if (!isFinite(+ts) || Math.abs(now - +ts) > MAX_CLOCK_DRIFT_MS)
    return { status: 409, error: 'Timestamp kedaluwarsa, coba lagi.' };
  const key = (u && u.key || u && u.id || '?') + ':' + route + ':' + nonce;
  if (usedNonces.has(key)) {
    cheatLog(u && u.id, 'replay', route + ' nonce dipakai ulang');
    return { status: 409, error: 'Request replay ditolak.' };
  }
  usedNonces.set(key, now + NONCE_TTL_MS);
  if (usedNonces.size > 20000) {
    for (const [k, exp] of usedNonces) if (exp < now) usedNonces.delete(k);
  }
  return null;
}
/* Rate limit per user (patch), melengkapi rate limit per IP di atas. */
const userBuckets = new Map();
function checkRateLimit(userId, maxReq, windowMs) {
  const max = maxReq || 40, win = windowMs || 10000, now = Date.now();
  let b = userBuckets.get(userId);
  if (!b || now - b.start > win) { b = { start: now, count: 0 }; userBuckets.set(userId, b); }
  b.count++;
  if (userBuckets.size > 10000) userBuckets.clear();
  return b.count <= max;
}
/* Batas damage masuk akal (patch): dipakai endpoint /api/combat/validate. */
function validateCombatDamage(o) {
  o = o || {};
  const playerAtk = +o.playerAtk || 0, weaponBonus = +o.weaponBonus || 0;
  const skillMult = Math.min(10, Math.max(0, +o.skillMult || 1));
  const monsterDef = +o.monsterDef || 0, reported = +o.reportedDamage;
  const rawMax = Math.max(1, (playerAtk + weaponBonus) * skillMult * 100 / (100 + Math.max(0, monsterDef))); // ratio K=100, sama dengan client
  const maxAllowed = Math.ceil(rawMax * 1.35); // toleransi crit/buff
  if (!isFinite(reported) || reported < 0 || reported > maxAllowed)
    return { ok: false, reason: 'damage_out_of_bounds', maxAllowed };
  return { ok: true, maxAllowed };
}
module.exports = { checkSave, rateLimit, cheatLog, saveStats,
  checkNonce, checkRateLimit, validateCombatDamage };

