'use strict';
const crypto = require('crypto');
const config = require('../config');
const store = require('../db/store');

function hashPassword(password) {
  const salt = crypto.randomBytes(16).toString('hex');
  return { salt, hash: crypto.scryptSync(password, salt, 64).toString('hex') };
}
function verifyPassword(password, rec) {
  if (!rec || !rec.salt || !rec.hash) return false;
  const hash = crypto.scryptSync(password, rec.salt, 64);
  const expected = Buffer.from(rec.hash, 'hex');
  return hash.length === expected.length && crypto.timingSafeEqual(hash, expected);
}
function newToken() { return crypto.randomBytes(32).toString('hex'); }
function users() { return store.data.accounts.users; }
function validId(id) {
  return typeof id === 'string' && /^[A-Za-z0-9_.-]{3,24}$/.test(id.trim());
}
function publicUser(u) { return { id: u.id, role: u.role, isGM: u.role === 'gm' }; }

function issueToken(u) {
  const token = newToken();
  u.tokens = u.tokens || {};
  u.tokens[token] = Date.now() + config.TOKEN_TTL_MS;
  store.save('accounts');
  return token;
}

function authUser(req) {
  const h = req.headers.authorization || '';
  let token = h.startsWith('Bearer ') ? h.slice(7) : '';
  if (!token && req.method === 'POST' &&
      (req.url.startsWith('/api/save') || req.url.startsWith('/api/position'))) {
    try { token = new URL(req.url, 'http://x').searchParams.get('token') || ''; }
    catch (e) { token = ''; }
  }
  if (!token) return null;
  for (const key of Object.keys(users())) {
    const u = users()[key];
    const exp = u.tokens && u.tokens[token];
    if (exp && exp > Date.now()) return Object.assign({ key }, u);
    if (exp && exp <= Date.now()) { delete u.tokens[token]; store.save('accounts'); }
  }
  return null;
}

function ensureGmAccount() {
  if (!config.GM_ID || !config.GM_PASSWORD) {
    console.log('[server] GM_ID/GM_PASSWORD belum diset — akun Game Master tidak dibuat.');
    return;
  }
  const key = config.GM_ID.toLowerCase();
  const existing = users()[key];
  if (existing && existing.role === 'gm') {
    if (!verifyPassword(config.GM_PASSWORD, existing)) {
      Object.assign(existing, hashPassword(config.GM_PASSWORD));
      existing.tokens = {};
      store.save('accounts');
      console.log('[server] Password akun Game Master diperbarui dari env.');
    }
    return;
  }
  if (existing) {
    console.log('[server] PERINGATAN: GM_ID bentrok akun pemain, akun GM tidak dibuat.');
    return;
  }
  users()[key] = Object.assign(
    { id: config.GM_ID, role: 'gm', createdAt: Date.now(), tokens: {} },
    hashPassword(config.GM_PASSWORD));
  store.save('accounts');
  console.log('[server] Akun Game Master "' + config.GM_ID + '" dibuat dari env.');
}

module.exports = { hashPassword, verifyPassword, validId, publicUser,
  issueToken, authUser, ensureGmAccount, users };
