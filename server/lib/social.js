'use strict';
/* Server v32: guild, marketplace atomik, crafting, season pass,
 * multiplayer presence/party/PvP.
 * Persisten (store): guilds.byId, market.listings, social.byUser (season).
 * In-memory saja: presence (expiry 6 dtk), party + invite, PvP duel,
 * antrean events per user (diambil/dikosongkan lewat /api/presence).
 * Semua mutasi gold/item bekerja pada SAVE SERVER (bukan klaim client),
 * menaikkan saveSeq record terkait, dan berjalan sinkron dalam satu proses
 * setelah body terbaca — tidak ada await di tengah mutasi, jadi operasi
 * marketplace/guild atomik terhadap request lain (anti duplikasi). */
const crypto = require('crypto');
const store = require('../db/store');
const auth = require('./auth');
const validate = require('./validate');
const anticheat = require('./anticheat');

const SOCIAL_DB = validate.SOCIAL_DB;
const RECIPES = {};
for (const r of SOCIAL_DB.recipes) RECIPES[r.id] = r;
const JOBS = ['warrior', 'knight', 'mage', 'cleric'];
const EMBLEM_EMOJI = ['⚔️', '🛡️', '🐉', '🔥', '❄️', '⭐', '🌙', '🦁', '🐺', '👑', '💎', '🌿'];
const GUILD_CREATE_COST = 5000;
const GUILD_MAX_MEMBERS = 30;
const MARKET_FEE = 0.05;
const MARKET_MAX_PER_SELLER = 10;
const MARKET_TTL_MS = 7 * 24 * 60 * 60 * 1000;
const PRESENCE_TTL_MS = 6000;
const INVITE_TTL_MS = 60000;
const SEASON_DAILY_CAP = 300;
const SEASON_TOTAL_CAP = 3000;
const SEASON_TYPE_CAP = { kill: 20, quest: 40, dungeon: 60, event: 30, daily: 50 };

const presence = new Map();      // key -> {key,id,x,z,face,mapId,level,job,gender,style,at}
const parties = new Map();       // partyId -> {id,leaderKey,members:[key]}
const partyOf = new Map();       // key -> partyId
const partyInvites = new Map();  // targetKey -> [{id,fromKey,from,expiresAt}]
const pvpChallenges = new Map(); // targetKey -> [{id,fromKey,from,expiresAt}]
const duels = new Map();         // duelId -> duel
const duelOf = new Map();        // key -> duelId (termasuk yang baru selesai)
const eventQueue = new Map();    // key -> [event]

const now = () => Date.now();
const isInt = v => typeof v === 'number' && Number.isInteger(v);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const clone = o => JSON.parse(JSON.stringify(o));
function pushEvent(key, ev) {
  if (!eventQueue.has(key)) eventQueue.set(key, []);
  const q = eventQueue.get(key);
  q.push(Object.assign({ at: now() }, ev));
  if (q.length > 50) q.splice(0, q.length - 50);
}
function drainEvents(key) {
  const q = eventQueue.get(key) || [];
  eventQueue.delete(key);
  return q;
}
function displayId(key) {
  const u = auth.users()[key];
  return u ? u.id : key;
}
function resolveTarget(target) {
  if (typeof target !== 'string' || !target.trim()) return null;
  const key = target.trim().toLowerCase();
  return auth.users()[key] ? key : null;
}

/* ---------- save server: baca + mutasi + bump saveSeq ---------- */
function saveRec(key) {
  const rec = store.data.saves.byUser[key];
  if (!rec || !rec.save || !rec.save.P || typeof rec.save.P !== 'object') return null;
  const P = rec.save.P;
  if (!Array.isArray(P.inventory)) P.inventory = [];
  if (!isFinite(+P.gold) || +P.gold < 0) P.gold = 0;
  P.gold = Math.floor(+P.gold);
  return rec;
}
function invCapOf(P) {
  const c = Math.floor(+P.invCap);
  return isFinite(c) && c > 0 ? clamp(c, 1, 500) : 50;
}
function bumpSave(key) {
  const rec = store.data.saves.byUser[key];
  if (!rec || !rec.save) return null;
  const prev = typeof rec.saveSeq === 'number' ? rec.saveSeq
    : (typeof rec.save.saveSeq === 'number' ? rec.save.saveSeq : 0);
  rec.saveSeq = prev + 1;
  rec.save.saveSeq = rec.saveSeq;
  if (rec.save.P) rec.save.P.saveSeq = rec.saveSeq;
  rec.save.savedAt = now();
  rec.saveUpdatedAt = now();
  rec.saveClientSavedAt = rec.save.savedAt;
  store.save('saves');
  return rec;
}
function savePayload(key) {
  const rec = store.data.saves.byUser[key];
  if (!rec || !rec.save) return { save: null, saveSeq: null };
  return { save: clone(rec.save),
    saveSeq: typeof rec.saveSeq === 'number' ? rec.saveSeq : null };
}
function levelOf(key) {
  const p = presence.get(key);
  if (p && now() - p.at <= PRESENCE_TTL_MS) return p.level;
  const rec = saveRec(key);
  const lv = rec ? Math.floor(+rec.save.P.level) : 1;
  return isFinite(lv) ? clamp(lv, 1, 99) : 1;
}

/* ---------- guild ---------- */
function guildLevel(totalDonation) {
  return Math.min(10, 1 + Math.floor(Math.sqrt(Math.max(0, totalDonation) / 5000)));
}
function guildOf(key) {
  for (const g of Object.values(store.data.guilds.byId))
    if (g.members.some(m => m.key === key)) return g;
  return null;
}
function publicGuild(g, withChat) {
  if (!g) return null;
  const level = guildLevel(g.totalDonation || 0);
  const out = { id: g.id, guildId: g.id, name: g.name, emblem: g.emblem,
    leader: displayId(g.leaderKey), leaderId: displayId(g.leaderKey),
    members: g.members.map(m => ({ id: displayId(m.key), role: m.role,
      donated: m.donated || 0, joinedAt: m.joinedAt })),
    memberIds: g.members.map(m => displayId(m.key)),
    memberCount: g.members.length, maxMembers: GUILD_MAX_MEMBERS,
    level, expBonusPct: Math.min(20, level * 2),
    donations: g.totalDonation || 0, totalDonation: g.totalDonation || 0,
    createdAt: g.createdAt };
  if (withChat) out.chat = clone(g.chat || []);
  return out;
}
function guildState(key) {
  const mine = guildOf(key);
  return { mine: publicGuild(mine, true),
    list: Object.values(store.data.guilds.byId)
      .map(g => publicGuild(g, false))
      .sort((a, b) => b.level - a.level || b.memberCount - a.memberCount) };
}
function canonEmoji(e) {
  if (typeof e !== 'string') return null;
  const bare = e.replace(/\uFE0F/g, '');
  return EMBLEM_EMOJI.find(x => x.replace(/\uFE0F/g, '') === bare) || null;
}
function validEmblem(emblem) {
  if (emblem == null || emblem === '') return '⚔️';
  if (typeof emblem === 'string') {
    if (/^#[0-9a-fA-F]{6}$/.test(emblem)) return emblem.toLowerCase();
    return canonEmoji(emblem);
  }
  if (typeof emblem === 'object') {
    const color = emblem.color;
    const emoji = canonEmoji(emblem.emoji || emblem.icon);
    if (color != null && !/^#[0-9a-fA-F]{6}$/.test(color)) return null;
    if ((emblem.emoji || emblem.icon) != null && !emoji) return null;
    if (color == null && !emoji) return null;
    return { color: color ? color.toLowerCase() : null, emoji };
  }
  return null;
}

/* ---------- marketplace ---------- */
function publicListing(l) {
  return { id: l.id, listingId: l.id, seller: displayId(l.sellerKey),
    sellerId: displayId(l.sellerKey), price: l.price, item: clone(l.item),
    createdAt: l.createdAt, expiresAt: l.expiresAt };
}
/* Listing kedaluwarsa: item kembali ke seller bila muat (bump save seller);
 * bila tas penuh listing ditahan (tidak tampil/tidak bisa dibeli) sampai
 * seller cancel setelah mengosongkan tas. */
function cleanupMarket() {
  const t = now();
  let changed = false;
  for (const l of Object.values(store.data.market.listings)) {
    if (l.expiresAt > t) continue;
    const rec = saveRec(l.sellerKey);
    if (rec && rec.save.P.inventory.length < invCapOf(rec.save.P)) {
      rec.save.P.inventory.push(l.item);
      delete store.data.market.listings[l.id];
      bumpSave(l.sellerKey);
      pushEvent(l.sellerKey, { type: 'market-expired', listingId: l.id,
        itemName: l.item && l.item.name });
      changed = true;
    }
  }
  if (changed) store.save('market');
}
function activeListings() {
  cleanupMarket();
  const t = now();
  return Object.values(store.data.market.listings)
    .filter(l => l.expiresAt > t)
    .sort((a, b) => b.createdAt - a.createdAt)
    .map(publicListing);
}

/* ---------- season ---------- */
function monthNow() { return new Date().toISOString().slice(0, 7); }
function dateNow() { return new Date().toISOString().slice(0, 10); }
function seasonOf(key) {
  const byUser = store.data.social.byUser;
  let s = byUser[key];
  if (!s || s.month !== monthNow()) {
    s = { month: monthNow(), points: 0, claimed: [],
      daily: { date: dateNow(), points: 0 } };
    byUser[key] = s; store.save('social');
  }
  if (!s.daily || s.daily.date !== dateNow()) {
    s.daily = { date: dateNow(), points: 0 }; store.save('social');
  }
  if (!Array.isArray(s.claimed)) s.claimed = [];
  return s;
}
function publicSeason(s) {
  return { month: s.month, points: s.points, claimed: s.claimed.slice(),
    dailyPoints: s.daily.points, daily: { date: s.daily.date, points: s.daily.points },
    dailyCap: SEASON_DAILY_CAP, totalCap: SEASON_TOTAL_CAP };
}
function syncSeasonToSave(key, s) {
  const rec = saveRec(key);
  if (rec) rec.save.P.season = { month: s.month, points: s.points,
    claimed: s.claimed.slice() };
}

/* ---------- presence / party / pvp (in-memory) ---------- */
function cleanupPresence() {
  const t = now();
  for (const [key, p] of presence) if (t - p.at > PRESENCE_TTL_MS) presence.delete(key);
}
function cleanupInvites(map) {
  const t = now();
  for (const [key, list] of map) {
    const alive = list.filter(i => i.expiresAt > t);
    if (alive.length) map.set(key, alive); else map.delete(key);
  }
}
function publicParty(partyId) {
  const party = parties.get(partyId);
  if (!party) return null;
  return { id: party.id, partyId: party.id, leader: displayId(party.leaderKey),
    members: party.members.map(k => {
      const p = presence.get(k);
      return { id: displayId(k), level: p ? p.level : levelOf(k),
        mapId: p && now() - p.at <= PRESENCE_TTL_MS ? p.mapId : null,
        online: !!(p && now() - p.at <= PRESENCE_TTL_MS) };
    }),
    memberIds: party.members.map(displayId), maxMembers: 4 };
}
function myParty(key) {
  const pid = partyOf.get(key);
  return pid ? publicParty(pid) : null;
}
function myInvites(key) {
  cleanupInvites(partyInvites);
  return (partyInvites.get(key) || []).map(i => ({ id: i.id, inviteId: i.id,
    from: i.from, expiresAt: i.expiresAt }));
}
function leaveParty(key) {
  const pid = partyOf.get(key);
  if (!pid) return null;
  const party = parties.get(pid);
  partyOf.delete(key);
  if (!party) return null;
  party.members = party.members.filter(k => k !== key);
  for (const k of party.members)
    pushEvent(k, { type: 'party-leave', from: displayId(key) });
  if (party.members.length <= 1) {
    for (const k of party.members) partyOf.delete(k);
    parties.delete(pid);
    return null;
  }
  if (party.leaderKey === key) party.leaderKey = party.members[0];
  return publicParty(pid);
}
function activeDuel(key) {
  const d = duels.get(duelOf.get(key));
  return d && d.status === 'active' ? d : null;
}
function publicPvp(key) {
  cleanupInvites(pvpChallenges);
  const d = duels.get(duelOf.get(key));
  if (d && (d.status === 'active' || d.status === 'finished')) {
    const oppKey = d.aKey === key ? d.bKey : d.aKey;
    return { id: d.id, duelId: d.id, status: d.status,
      opponent: displayId(oppKey),
      myHp: Math.max(0, d.hp[key]), oppHp: Math.max(0, d.hp[oppKey]),
      maxHp: d.maxHp[key], oppMaxHp: d.maxHp[oppKey],
      myLevel: d.level[key], oppLevel: d.level[oppKey],
      winner: d.winner ? displayId(d.winner) : null,
      loser: d.loser ? displayId(d.loser) : null,
      lastDamage: d.lastDamage || null,
      cooldownUntil: (d.lastAttack[key] || 0) + 800 };
  }
  const incoming = (pvpChallenges.get(key) || [])[0];
  if (incoming) return { status: 'challenge', incoming: true,
    from: incoming.from, opponent: incoming.from, expiresAt: incoming.expiresAt };
  for (const [targetKey, list] of pvpChallenges)
    for (const c of list)
      if (c.fromKey === key)
        return { status: 'challenge', incoming: false, to: displayId(targetKey),
          opponent: displayId(targetKey), expiresAt: c.expiresAt };
  return null;
}
function finishDuel(d, winnerKey, reason) {
  d.status = 'finished'; d.winner = winnerKey;
  d.loser = d.aKey === winnerKey ? d.bKey : d.aKey;
  d.finishedAt = now(); d.reason = reason;
  for (const k of [d.aKey, d.bKey])
    pushEvent(k, { type: 'pvp-finished', winner: displayId(winnerKey),
      loser: displayId(d.loser), reason });
}

/* ---------- handler endpoint ---------- */
const ROUTES = ['/api/social/state', '/api/presence', '/api/guild',
  '/api/market', '/api/craft', '/api/season', '/api/party', '/api/pvp'];
const RATE = { '/api/presence': [120, 10000], '/api/party': [120, 10000],
  '/api/pvp': [120, 10000] };

async function handle(req, res, route, send, readBody) {
  if (!ROUTES.includes(route)) return false;
  const u = auth.authUser(req);
  if (!u) { send(res, 401, { error: 'Token tidak valid / kedaluwarsa' }); return true; }
  const [maxReq, win] = RATE[route] || [60, 10000];
  if (!anticheat.checkRateLimit(u.key + ':' + route, maxReq, win)) {
    send(res, 429, { error: 'Terlalu banyak permintaan, coba lagi sebentar.' });
    return true;
  }
  if (route === '/api/social/state') {
    if (req.method !== 'GET') { send(res, 405, { error: 'Method tidak didukung' }); return true; }
    send(res, 200, { ok: true, guild: guildState(u.key),
      market: { listings: activeListings() },
      season: publicSeason(seasonOf(u.key)), definitions: SOCIAL_DB });
    return true;
  }
  if (req.method !== 'POST') { send(res, 405, { error: 'Method tidak didukung' }); return true; }
  const body = await readBody(req);
  const replay = anticheat.checkNonce(u, route, body);
  if (replay) { send(res, replay.status, { error: replay.error }); return true; }
  /* Setelah titik ini TIDAK ada await: mutasi sinkron = atomik satu proses. */
  if (route === '/api/presence') return presenceRoute(u, body, res, send);
  if (route === '/api/guild') return guildRoute(u, body, res, send);
  if (route === '/api/market') return marketRoute(u, body, res, send);
  if (route === '/api/craft') return craftRoute(u, body, res, send);
  if (route === '/api/season') return seasonRoute(u, body, res, send);
  if (route === '/api/party') return partyRoute(u, body, res, send);
  if (route === '/api/pvp') return pvpRoute(u, body, res, send);
  return false;
}

function presenceRoute(u, body, res, send) {
  const mapId = body.mapId != null ? body.mapId : body.zone;
  if (!isInt(mapId) || mapId < 0 || mapId > 7)
    return send(res, 400, { error: 'mapId tidak sah (0..7)' }), true;
  const posErr = validate.validatePosition({ x: body.x, z: body.z, mapId });
  if (posErr) return send(res, 422, { error: posErr }), true;
  if (!isFinite(+body.face)) return send(res, 400, { error: 'face tidak sah' }), true;
  if (!isInt(body.level) || body.level < 1 || body.level > 99)
    return send(res, 400, { error: 'level tidak sah (1..99)' }), true;
  if (!JOBS.includes(body.job))
    return send(res, 400, { error: 'job tidak sah' }), true;
  if (body.gender != null && body.gender !== 'male' && body.gender !== 'female')
    return send(res, 400, { error: 'gender tidak sah' }), true;
  if (body.style != null && body.style !== 1 && body.style !== 2)
    return send(res, 400, { error: 'style tidak sah' }), true;
  /* Level/job dari save server bila ada (anti spoof presence). */
  let level = body.level, job = body.job;
  const rec = saveRec(u.key);
  if (rec) {
    const sl = Math.floor(+rec.save.P.level);
    if (isFinite(sl) && sl >= 1) level = clamp(sl, 1, 99);
    if (JOBS.includes(rec.save.P.job)) job = rec.save.P.job;
  }
  cleanupPresence();
  presence.set(u.key, { key: u.key, id: u.id, x: +body.x, z: +body.z,
    face: +body.face, mapId, level, job,
    gender: body.gender || 'male', style: body.style || 1, at: now() });
  const players = [];
  for (const p of presence.values()) {
    if (p.key === u.key || p.mapId !== mapId) continue;
    const g = guildOf(p.key);
    players.push({ id: p.id, level: p.level, job: p.job, gender: p.gender,
      style: p.style, x: p.x, z: p.z, face: p.face, mapId: p.mapId,
      guild: g ? g.name : null, guildId: g ? g.id : null,
      partyId: partyOf.get(p.key) || null });
  }
  const mine = guildOf(u.key);
  send(res, 200, { ok: true, players, party: myParty(u.key),
    invites: myInvites(u.key), pvp: publicPvp(u.key),
    events: drainEvents(u.key), guild: publicGuild(mine, true) });
  return true;
}

function guildRoute(u, body, res, send) {
  const action = body.action;
  const done = (extra) => {
    send(res, 200, Object.assign({ ok: true, guild: guildState(u.key).mine,
      mine: guildState(u.key).mine, list: guildState(u.key).list }, extra || {}));
    return true;
  };
  if (action === 'create') {
    if (guildOf(u.key))
      return send(res, 409, { error: 'Sudah tergabung guild, keluar dulu.' }), true;
    const name = typeof body.name === 'string' ? body.name.trim() : '';
    if (name.length < 3 || name.length > 24 ||
        !/^[\p{L}\p{N} _.\-]+$/u.test(name))
      return send(res, 400, { error: 'Nama guild 3-24 karakter (huruf/angka/spasi/_.-)' }), true;
    if (Object.values(store.data.guilds.byId)
        .some(g => g.name.toLowerCase() === name.toLowerCase()))
      return send(res, 409, { error: 'Nama guild sudah dipakai' }), true;
    const emblem = validEmblem(body.emblem);
    if (emblem === null)
      return send(res, 400, { error: 'Emblem harus warna hex #rrggbb atau emoji guild' }), true;
    const rec = saveRec(u.key);
    if (!rec) return send(res, 409, { error: 'Save server belum ada, main & simpan dulu.' }), true;
    if (rec.save.P.gold < GUILD_CREATE_COST)
      return send(res, 400, { error: 'Gold kurang: buat guild butuh ' + GUILD_CREATE_COST }), true;
    rec.save.P.gold -= GUILD_CREATE_COST;
    const g = { id: crypto.randomUUID(), name, emblem, leaderKey: u.key,
      members: [{ key: u.key, role: 'leader', donated: 0, joinedAt: now() }],
      totalDonation: 0, chat: [], createdAt: now() };
    store.data.guilds.byId[g.id] = g;
    store.save('guilds'); bumpSave(u.key);
    return done(savePayload(u.key));
  }
  if (action === 'join') {
    if (guildOf(u.key))
      return send(res, 409, { error: 'Sudah tergabung guild, keluar dulu.' }), true;
    const gid = body.guildId || body.id;
    let g = gid ? store.data.guilds.byId[gid] : null;
    if (!g && typeof body.name === 'string')
      g = Object.values(store.data.guilds.byId)
        .find(x => x.name.toLowerCase() === body.name.trim().toLowerCase()) || null;
    if (!g) return send(res, 404, { error: 'Guild tidak ditemukan' }), true;
    if (g.members.length >= GUILD_MAX_MEMBERS)
      return send(res, 409, { error: 'Guild penuh (maks ' + GUILD_MAX_MEMBERS + ')' }), true;
    g.members.push({ key: u.key, role: 'member', donated: 0, joinedAt: now() });
    store.save('guilds');
    for (const m of g.members) if (m.key !== u.key)
      pushEvent(m.key, { type: 'guild-join', from: u.id, guild: g.name });
    return done();
  }
  const mine = guildOf(u.key);
  if (action === 'leave') {
    if (!mine) return send(res, 409, { error: 'Belum tergabung guild' }), true;
    mine.members = mine.members.filter(m => m.key !== u.key);
    if (!mine.members.length) delete store.data.guilds.byId[mine.id];
    else if (mine.leaderKey === u.key) {
      mine.leaderKey = mine.members[0].key;
      mine.members[0].role = 'leader';
    }
    store.save('guilds');
    return done();
  }
  if (!mine) return send(res, 409, { error: 'Belum tergabung guild' }), true;
  if (action === 'chat') {
    const text = typeof body.text === 'string'
      ? body.text.replace(/[\u0000-\u001f\u007f]/g, '').trim() : '';
    if (!text || text.length > 120)
      return send(res, 400, { error: 'Chat guild 1-120 karakter' }), true;
    mine.chat = mine.chat || [];
    mine.chat.push({ from: u.id, text, at: now() });
    if (mine.chat.length > 50) mine.chat = mine.chat.slice(-50);
    store.save('guilds');
    for (const m of mine.members) if (m.key !== u.key)
      pushEvent(m.key, { type: 'guild-chat', from: u.id, text, guild: mine.name });
    return done();
  }
  if (action === 'donate') {
    const amount = body.amount;
    if (!isInt(amount) || amount < 1 || amount > 100000000)
      return send(res, 400, { error: 'Donasi harus bilangan bulat >= 1' }), true;
    const rec = saveRec(u.key);
    if (!rec) return send(res, 409, { error: 'Save server belum ada' }), true;
    if (rec.save.P.gold < amount)
      return send(res, 400, { error: 'Gold kurang untuk donasi' }), true;
    rec.save.P.gold -= amount;
    const member = mine.members.find(m => m.key === u.key);
    member.donated = (member.donated || 0) + amount;
    mine.totalDonation = (mine.totalDonation || 0) + amount;
    store.save('guilds'); bumpSave(u.key);
    return done(savePayload(u.key));
  }
  return send(res, 400, { error: 'Action guild tidak dikenal: ' + action }), true;
}

function marketRoute(u, body, res, send) {
  const action = body.action;
  cleanupMarket();
  if (action === 'list') {
    if (!isInt(body.price) || body.price < 10 || body.price > 10000000)
      return send(res, 400, { error: 'Harga 10..10000000 gold' }), true;
    if (body.itemUid == null)
      return send(res, 400, { error: 'itemUid wajib ada' }), true;
    const mine = Object.values(store.data.market.listings)
      .filter(l => l.sellerKey === u.key && l.expiresAt > now());
    if (mine.length >= MARKET_MAX_PER_SELLER)
      return send(res, 409, { error: 'Maks ' + MARKET_MAX_PER_SELLER + ' listing per penjual' }), true;
    const rec = saveRec(u.key);
    if (!rec) return send(res, 409, { error: 'Save server belum ada' }), true;
    const inv = rec.save.P.inventory;
    const idx = inv.findIndex(it => it &&
      String(it.uid != null ? it.uid : it.id) === String(body.itemUid));
    if (idx < 0)
      return send(res, 404, { error: 'Item tidak ada di inventory server' }), true;
    const itemErr = validate.validateItem(inv[idx]);
    if (itemErr) return send(res, 422, { error: 'Item tidak sah: ' + itemErr }), true;
    const [item] = inv.splice(idx, 1);
    const listing = { id: crypto.randomUUID(), sellerKey: u.key,
      price: body.price, item, createdAt: now(), expiresAt: now() + MARKET_TTL_MS };
    store.data.market.listings[listing.id] = listing;
    store.save('market'); bumpSave(u.key);
    send(res, 200, Object.assign({ ok: true, listing: publicListing(listing),
      listings: activeListings() }, savePayload(u.key)));
    return true;
  }
  if (action === 'buy' || action === 'cancel') {
    const lid = body.listingId || body.id;
    const listing = lid ? store.data.market.listings[lid] : null;
    if (!listing) return send(res, 404, { error: 'Listing tidak ditemukan / sudah terjual' }), true;
    if (action === 'cancel') {
      if (listing.sellerKey !== u.key)
        return send(res, 403, { error: 'Hanya penjual yang bisa membatalkan' }), true;
      const rec = saveRec(u.key);
      if (!rec) return send(res, 409, { error: 'Save server belum ada' }), true;
      if (rec.save.P.inventory.length >= invCapOf(rec.save.P))
        return send(res, 409, { error: 'Inventory penuh, item belum bisa kembali' }), true;
      delete store.data.market.listings[listing.id];
      rec.save.P.inventory.push(listing.item);
      store.save('market'); bumpSave(u.key);
      send(res, 200, Object.assign({ ok: true, item: clone(listing.item),
        listings: activeListings() }, savePayload(u.key)));
      return true;
    }
    /* buy: semua cek dulu, baru mutasi sinkron — listing dihapus sebelum
     * respons, pembelian kedua atas listing sama pasti 404. */
    if (listing.expiresAt <= now())
      return send(res, 409, { error: 'Listing sudah kedaluwarsa' }), true;
    if (listing.sellerKey === u.key)
      return send(res, 400, { error: 'Tidak boleh membeli listing sendiri' }), true;
    const buyer = saveRec(u.key);
    const seller = saveRec(listing.sellerKey);
    if (!buyer) return send(res, 409, { error: 'Save server belum ada' }), true;
    if (!seller) return send(res, 409, { error: 'Save penjual tidak ditemukan' }), true;
    if (buyer.save.P.gold < listing.price)
      return send(res, 400, { error: 'Gold kurang' }), true;
    if (buyer.save.P.inventory.length >= invCapOf(buyer.save.P))
      return send(res, 409, { error: 'Inventory penuh' }), true;
    const proceeds = Math.floor(listing.price * (1 - MARKET_FEE));
    const item = listing.item;
    item.uid = crypto.randomUUID(); item.id = item.uid; // uid baru milik pembeli
    delete store.data.market.listings[listing.id];
    buyer.save.P.gold -= listing.price;
    buyer.save.P.inventory.push(item);
    seller.save.P.gold += proceeds;
    store.save('market');
    bumpSave(u.key); bumpSave(listing.sellerKey);
    pushEvent(listing.sellerKey, { type: 'market-sold', itemName: item.name,
      price: listing.price, proceeds, buyer: u.id });
    send(res, 200, Object.assign({ ok: true, item: clone(item),
      price: listing.price, fee: listing.price - proceeds, proceeds,
      listings: activeListings() }, savePayload(u.key)));
    return true;
  }
  return send(res, 400, { error: 'Action market tidak dikenal: ' + action }), true;
}

function rollQuality() {
  const r = Math.random();
  return r < 0.60 ? 0 : r < 0.90 ? 1 : r < 0.99 ? 2 : 3;
}
function craftItem(recipe, lv, rarity) {
  const def = validate.byId[recipe.result.itemId];
  const slot = recipe.result.slot;
  const mult = validate.ITEMS_DB.rarityMult[rarity];
  const base = 2 + lv * 0.9;
  const f = validate.ITEMS_DB.statFormula.slotFactors[slot] || [0.55, 0.3, 3, 0, 0];
  const rndF = () => 0.55 + Math.random() * 0.45; // sama itemStatsFor client
  const uid = crypto.randomUUID();
  const it = { id: uid, uid, itemId: def.id, slot, rarity, lv, plus: 0,
    jobReq: def.jobReq || null,
    name: validate.ITEMS_DB.rarityNames[rarity] + ' ' + def.name + ' Lv' + lv,
    atk: Math.round(base * f[0] * mult * rndF()),
    def: Math.round(base * f[1] * mult * rndF()),
    hp: Math.round(base * f[2] * mult * rndF()),
    speed: +(f[3] * mult * rndF()).toFixed(4),
    regen: +(base * f[4] * mult * rndF()).toFixed(2),
    crit: slot === 'Acc' ? (rarity >= 1 ? +(0.015 * rarity).toFixed(3) : 0)
      : (rarity >= 2 ? +(0.012 * rarity).toFixed(3) : 0) };
  it.price = Math.round((8 + lv * 3) * mult);
  it.power = it.atk * 2 + it.def * 1.6 + it.hp * 0.15 + it.crit * 300 +
    it.speed * 400 + it.regen * 4;
  return it;
}
function craftRoute(u, body, res, send) {
  const recipe = RECIPES[body.recipeId];
  if (!recipe) return send(res, 404, { error: 'Resep tidak ditemukan' }), true;
  const rec = saveRec(u.key);
  if (!rec) return send(res, 409, { error: 'Save server belum ada' }), true;
  const P = rec.save.P;
  if (!P.materials || typeof P.materials !== 'object') P.materials = {};
  for (const m of SOCIAL_DB.materials)
    if (!isInt(P.materials[m.id]) || P.materials[m.id] < 0) P.materials[m.id] = 0;
  const isItem = recipe.result.type === 'item';
  if (isItem && P.inventory.length >= invCapOf(P))
    return send(res, 409, { error: 'Inventory penuh, crafting dibatalkan' }), true;
  if (P.gold < recipe.gold)
    return send(res, 400, { error: 'Gold kurang: butuh ' + recipe.gold }), true;
  for (const [mat, n] of Object.entries(recipe.materials))
    if (P.materials[mat] < n)
      return send(res, 400, { error: 'Material kurang: ' + mat + ' butuh ' + n }), true;
  /* Semua cek lolos -> konsumsi + hasil, sinkron. */
  P.gold -= recipe.gold;
  for (const [mat, n] of Object.entries(recipe.materials)) P.materials[mat] -= n;
  const quality = rollQuality();
  let item = null, reward = null;
  if (isItem) {
    const lv = clamp(Math.floor(+P.level) || 1, 1, 99);
    item = craftItem(recipe, lv, quality);
    P.inventory.push(item);
  } else if (recipe.result.key === 'potions') {
    P.potions = (Math.floor(+P.potions) || 0) + recipe.result.amount;
    reward = { potions: recipe.result.amount };
  } else {
    if (!P.consumables || typeof P.consumables !== 'object') P.consumables = {};
    P.consumables[recipe.result.key] =
      (Math.floor(+P.consumables[recipe.result.key]) || 0) + recipe.result.amount;
    reward = { [recipe.result.key]: recipe.result.amount };
  }
  bumpSave(u.key);
  send(res, 200, Object.assign({ ok: true, recipeId: recipe.id, quality,
    rarity: quality, item: item ? clone(item) : null, reward,
    result: clone(recipe.result), materials: clone(P.materials) },
    savePayload(u.key)));
  return true;
}

function seasonRoute(u, body, res, send) {
  const s = seasonOf(u.key);
  if (body.action === 'activity') {
    const cap = SEASON_TYPE_CAP[body.type];
    if (cap == null)
      return send(res, 400, { error: 'Tipe aktivitas tidak dikenal: ' + body.type }), true;
    if (!isFinite(+body.points) || +body.points <= 0)
      return send(res, 400, { error: 'points harus > 0' }), true;
    const granted = Math.max(0, Math.min(Math.floor(+body.points), cap,
      SEASON_DAILY_CAP - s.daily.points, SEASON_TOTAL_CAP - s.points));
    s.points += granted; s.daily.points += granted;
    store.save('social');
    syncSeasonToSave(u.key, s); store.save('saves'); // cermin, tanpa bump seq
    send(res, 200, Object.assign({ ok: true, granted,
      season: publicSeason(s) }, savePayload(u.key)));
    return true;
  }
  if (body.action === 'claim') {
    const tier = body.tier;
    if (!isInt(tier) || tier < 1 || tier > 30)
      return send(res, 400, { error: 'Tier 1..30' }), true;
    if (s.claimed.includes(tier))
      return send(res, 409, { error: 'Tier ' + tier + ' sudah diklaim' }), true;
    if (s.points < tier * 100)
      return send(res, 400, { error: 'Poin kurang: tier ' + tier +
        ' butuh ' + (tier * 100) + ' poin' }), true;
    const rec = saveRec(u.key);
    if (!rec) return send(res, 409, { error: 'Save server belum ada' }), true;
    const reward = { gold: 200 * tier, dust: 5 * tier,
      gems: tier % 5 === 0 ? 5 : 0, potions: tier % 3 === 0 ? 2 : 0 };
    const P = rec.save.P;
    P.gold += reward.gold;
    P.dust = (Math.floor(+P.dust) || 0) + reward.dust;
    P.gems = (Math.floor(+P.gems) || 0) + reward.gems;
    P.potions = (Math.floor(+P.potions) || 0) + reward.potions;
    s.claimed.push(tier); s.claimed.sort((a, b) => a - b);
    syncSeasonToSave(u.key, s);
    store.save('social'); bumpSave(u.key);
    send(res, 200, Object.assign({ ok: true, tier, reward,
      season: publicSeason(s) }, savePayload(u.key)));
    return true;
  }
  return send(res, 400, { error: 'Action season tidak dikenal: ' + body.action }), true;
}

function partyRoute(u, body, res, send) {
  const action = body.action;
  cleanupInvites(partyInvites); cleanupPresence();
  const done = (extra) => {
    send(res, 200, Object.assign({ ok: true, party: myParty(u.key),
      invites: myInvites(u.key) }, extra || {}));
    return true;
  };
  if (action === 'invite') {
    const targetKey = resolveTarget(body.target);
    if (!targetKey) return send(res, 404, { error: 'Pemain tujuan tidak ditemukan' }), true;
    if (targetKey === u.key) return send(res, 400, { error: 'Tidak bisa mengundang diri sendiri' }), true;
    if (partyOf.has(targetKey))
      return send(res, 409, { error: 'Pemain tujuan sudah di party lain' }), true;
    const pid = partyOf.get(u.key);
    if (pid && parties.get(pid).members.length >= 4)
      return send(res, 409, { error: 'Party penuh (maks 4)' }), true;
    const list = (partyInvites.get(targetKey) || [])
      .filter(i => i.fromKey !== u.key);
    list.push({ id: crypto.randomUUID(), fromKey: u.key, from: u.id,
      expiresAt: now() + INVITE_TTL_MS });
    partyInvites.set(targetKey, list);
    pushEvent(targetKey, { type: 'party-invite', from: u.id });
    return done();
  }
  if (action === 'accept' || action === 'decline') {
    const list = partyInvites.get(u.key) || [];
    const idx = list.findIndex(i =>
      (body.inviteId && i.id === body.inviteId) ||
      (body.target && i.fromKey === String(body.target).trim().toLowerCase()));
    if (idx < 0) return send(res, 404, { error: 'Undangan party tidak ditemukan / kedaluwarsa' }), true;
    const [invite] = list.splice(idx, 1);
    if (list.length) partyInvites.set(u.key, list); else partyInvites.delete(u.key);
    if (action === 'decline') {
      pushEvent(invite.fromKey, { type: 'party-decline', from: u.id });
      return done();
    }
    if (partyOf.has(u.key))
      return send(res, 409, { error: 'Sudah tergabung party, keluar dulu.' }), true;
    let pid = partyOf.get(invite.fromKey);
    if (pid) {
      const party = parties.get(pid);
      if (!party || party.members.length >= 4)
        return send(res, 409, { error: 'Party pengundang sudah penuh' }), true;
      party.members.push(u.key); partyOf.set(u.key, pid);
    } else {
      pid = crypto.randomUUID();
      parties.set(pid, { id: pid, leaderKey: invite.fromKey,
        members: [invite.fromKey, u.key] });
      partyOf.set(invite.fromKey, pid); partyOf.set(u.key, pid);
    }
    for (const k of parties.get(pid).members) if (k !== u.key)
      pushEvent(k, { type: 'party-join', from: u.id });
    return done();
  }
  if (action === 'leave') { leaveParty(u.key); return done(); }
  if (action === 'exp') {
    const pid = partyOf.get(u.key);
    if (!pid) return send(res, 409, { error: 'Belum tergabung party' }), true;
    if (!isFinite(+body.amount) || +body.amount <= 0)
      return send(res, 400, { error: 'amount harus > 0' }), true;
    const amount = Math.min(500, Math.floor(+body.amount));
    const me = presence.get(u.key);
    let delivered = 0;
    if (me) for (const k of parties.get(pid).members) {
      if (k === u.key) continue;
      const p = presence.get(k);
      if (!p || p.mapId !== me.mapId) continue; // hanya anggota map sama
      pushEvent(k, { type: 'party-exp', from: u.id, amount });
      delivered++;
    }
    return done({ amount, delivered });
  }
  return send(res, 400, { error: 'Action party tidak dikenal: ' + action }), true;
}

function pvpRoute(u, body, res, send) {
  const action = body.action;
  cleanupInvites(pvpChallenges); cleanupPresence();
  const done = (extra) => {
    send(res, 200, Object.assign({ ok: true, pvp: publicPvp(u.key) },
      extra || {}));
    return true;
  };
  if (action === 'challenge') {
    const targetKey = resolveTarget(body.target);
    if (!targetKey) return send(res, 404, { error: 'Pemain tujuan tidak ditemukan' }), true;
    if (targetKey === u.key) return send(res, 400, { error: 'Tidak bisa menantang diri sendiri' }), true;
    if (activeDuel(u.key) || activeDuel(targetKey))
      return send(res, 409, { error: 'Salah satu pemain sedang duel' }), true;
    const list = (pvpChallenges.get(targetKey) || [])
      .filter(c => c.fromKey !== u.key);
    list.push({ id: crypto.randomUUID(), fromKey: u.key, from: u.id,
      expiresAt: now() + INVITE_TTL_MS });
    pvpChallenges.set(targetKey, list);
    pushEvent(targetKey, { type: 'pvp-challenge', from: u.id });
    return done();
  }
  if (action === 'accept' || action === 'decline') {
    const list = pvpChallenges.get(u.key) || [];
    const idx = list.findIndex(c =>
      (body.challengeId && c.id === body.challengeId) ||
      (body.target && c.fromKey === String(body.target).trim().toLowerCase()));
    if (idx < 0) return send(res, 404, { error: 'Tantangan PvP tidak ditemukan / kedaluwarsa' }), true;
    const [challenge] = list.splice(idx, 1);
    if (list.length) pvpChallenges.set(u.key, list); else pvpChallenges.delete(u.key);
    if (action === 'decline') {
      pushEvent(challenge.fromKey, { type: 'pvp-decline', from: u.id });
      return done();
    }
    if (activeDuel(u.key) || activeDuel(challenge.fromKey))
      return send(res, 409, { error: 'Salah satu pemain sedang duel' }), true;
    const aKey = challenge.fromKey, bKey = u.key;
    const level = { [aKey]: levelOf(aKey), [bKey]: levelOf(bKey) };
    const maxHp = { [aKey]: 300 + level[aKey] * 45,
      [bKey]: 300 + level[bKey] * 45 };
    const duel = { id: crypto.randomUUID(), aKey, bKey, level, maxHp,
      hp: { [aKey]: maxHp[aKey], [bKey]: maxHp[bKey] },
      lastAttack: {}, lastDamage: null, status: 'active',
      winner: null, loser: null, createdAt: now() };
    duels.set(duel.id, duel);
    duelOf.set(aKey, duel.id); duelOf.set(bKey, duel.id);
    pushEvent(aKey, { type: 'pvp-start', opponent: u.id });
    return done();
  }
  const duel = activeDuel(u.key);
  if (action === 'attack') {
    if (!duel) return send(res, 409, { error: 'Tidak sedang duel' }), true;
    const t = now();
    if (t - (duel.lastAttack[u.key] || 0) < 800)
      return send(res, 429, { error: 'Cooldown serangan PvP 800ms',
        cooldownUntil: (duel.lastAttack[u.key] || 0) + 800 }), true;
    duel.lastAttack[u.key] = t;
    const oppKey = duel.aKey === u.key ? duel.bKey : duel.aKey;
    const lv = duel.level[u.key];
    const cap = 30 + lv * 6;
    const damage = Math.max(1, Math.min(cap,
      Math.round((18 + lv * 4) * (0.8 + Math.random() * 0.5))));
    duel.hp[oppKey] = Math.max(0, duel.hp[oppKey] - damage);
    duel.lastDamage = { from: u.id, damage, at: t };
    pushEvent(oppKey, { type: 'pvp-attack', from: u.id, damage,
      myHp: duel.hp[oppKey] });
    if (duel.hp[oppKey] <= 0) finishDuel(duel, u.key, 'ko');
    return done({ damage });
  }
  if (action === 'surrender') {
    if (!duel) return send(res, 409, { error: 'Tidak sedang duel' }), true;
    const oppKey = duel.aKey === u.key ? duel.bKey : duel.aKey;
    finishDuel(duel, oppKey, 'surrender');
    return done();
  }
  return send(res, 400, { error: 'Action pvp tidak dikenal: ' + action }), true;
}

module.exports = { handle, ROUTES };
