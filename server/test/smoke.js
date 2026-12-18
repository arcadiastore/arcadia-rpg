'use strict';
/* Smoke test server Arcadia RPG — tanpa dependensi, jalan dengan: npm test
 * Menyalakan server di port acak dengan DB sementara, lalu menguji alur utama. */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const assert = require('assert');

const PORT = 20000 + Math.floor(Math.random() * 20000);
const BASE = 'http://127.0.0.1:' + PORT;
const DB_DIR = fs.mkdtempSync(path.join(os.tmpdir(), 'arcadia-test-'));
const ITEMS = require('../data/items.json');

async function api(method, route, body, token) {
  const res = await fetch(BASE + route, {
    method,
    headers: Object.assign({ 'Content-Type': 'application/json' },
      token ? { Authorization: 'Bearer ' + token } : {}),
    body: body ? JSON.stringify(body) : undefined,
  });
  let json = {};
  try { json = await res.json(); } catch (e) { /* 204 */ }
  return { status: res.status, body: json };
}

function makeItem(def, lv) {
  return { itemId: def.id, name: 'Common ' + def.name + ' Lv' + lv, slot: def.slot,
    rarity: 0, lv, plus: 0, atk: 0, def: 0, hp: 0, crit: 0 };
}

async function waitReady(proc) {
  for (let i = 0; i < 50; i++) {
    try { const r = await api('GET', '/api/health'); if (r.status === 200) return; }
    catch (e) { /* belum siap */ }
    if (proc.exitCode !== null) throw new Error('server berhenti sebelum siap');
    await new Promise(r => setTimeout(r, 100));
  }
  throw new Error('server tidak siap dalam 5 detik');
}

const results = [];
async function check(name, fn) {
  try { await fn(); results.push([true, name]); }
  catch (e) { results.push([false, name + ' — ' + e.message]); }
}

(async () => {
  const proc = spawn(process.execPath, [path.join(__dirname, '..', 'server.js')], {
    env: Object.assign({}, process.env, { PORT: String(PORT), DB_DIR,
      GM_ID: 'test-gm', GM_PASSWORD: 'gm-password-test' }),
    stdio: 'ignore',
  });
  try {
    await waitReady(proc);
    let token, gmToken;
    const weapon = ITEMS.items.find(i => i.slot === 'WeaponR');

    await check('health OK', async () => {
      const r = await api('GET', '/api/health'); assert.strictEqual(r.body.ok, true);
    });
    await check('database item publik berisi item', async () => {
      const r = await api('GET', '/api/items');
      assert.strictEqual(r.status, 200); assert.ok(r.body.items.length > 0);
    });
    await check('register ID terlalu pendek ditolak', async () => {
      const r = await api('POST', '/api/register', { id: 'ab', password: 'abcdef' });
      assert.strictEqual(r.status, 400);
    });
    await check('register password pendek ditolak', async () => {
      const r = await api('POST', '/api/register', { id: 'pemain1', password: '123' });
      assert.strictEqual(r.status, 400);
    });
    await check('register berhasil + ID kembar ditolak', async () => {
      const r = await api('POST', '/api/register', { id: 'pemain1', password: 'abcdef' });
      assert.strictEqual(r.status, 201); token = r.body.token; assert.ok(token);
      const d = await api('POST', '/api/register', { id: 'PEMAIN1', password: 'abcdef' });
      assert.strictEqual(d.status, 409);
    });
    await check('login salah ditolak, benar diterima', async () => {
      const bad = await api('POST', '/api/login', { id: 'pemain1', password: 'salahsalah' });
      assert.strictEqual(bad.status, 401);
      const ok = await api('POST', '/api/login', { id: 'pemain1', password: 'abcdef' });
      assert.strictEqual(ok.status, 200);
    });
    await check('/api/me tanpa token ditolak', async () => {
      assert.strictEqual((await api('GET', '/api/me')).status, 401);
    });
    await check('save sah diterima (8 slot baru + item legacy)', async () => {
      const equipment = {};
      for (const slot of ITEMS.slots)
        equipment[slot] = makeItem(ITEMS.items.find(i => i.slot === slot), 1);
      const legacy = { itemId: 'weapon-pedang-besi', name: 'Common Pedang Besi Lv1',
        slot: 'Weapon', rarity: 0, lv: 1, plus: 0, atk: 1, def: 0, hp: 0, crit: 0 };
      const save = { saveSeq: 1, savedAt: Date.now(),
        P: { level: 1, gold: 10, gems: 0, inventory: [legacy], equipment } };
      const r = await api('POST', '/api/save', { save }, token);
      assert.strictEqual(r.status, 200, JSON.stringify(r.body));
    });
    await check('save rollback (seq lama) ditolak 409', async () => {
      const save = { saveSeq: 1, savedAt: Date.now(), P: { level: 1, gold: 10, gems: 0, inventory: [], equipment: {} } };
      assert.strictEqual((await api('POST', '/api/save', { save }, token)).status, 409);
    });
    await check('item ngarang ditolak 422', async () => {
      const fake = makeItem(weapon, 1); fake.name = 'Legendary Pedang Dewa Lv99'; fake.rarity = 3; fake.lv = 99;
      const save = { saveSeq: 2, savedAt: Date.now(), P: { level: 1, gold: 10, gems: 0, inventory: [fake], equipment: {} } };
      assert.strictEqual((await api('POST', '/api/save', { save }, token)).status, 422);
    });
    await check('stat melebihi formula ditolak 422', async () => {
      const it = makeItem(weapon, 1); it.atk = 99999;
      const save = { saveSeq: 3, savedAt: Date.now(), P: { level: 1, gold: 10, gems: 0, inventory: [it], equipment: {} } };
      assert.strictEqual((await api('POST', '/api/save', { save }, token)).status, 422);
    });
    await check('speed melebihi formula Shoes ditolak 422', async () => {
      const shoes = makeItem(ITEMS.items.find(i => i.slot === 'Shoes'), 1);
      shoes.speed = 9;
      const save = { saveSeq: 35, savedAt: Date.now(), P: { level: 1, gold: 10, gems: 0, inventory: [shoes], equipment: {} } };
      assert.strictEqual((await api('POST', '/api/save', { save }, token)).status, 422);
    });
    await check('lonjakan gold ditolak 422', async () => {
      const save = { saveSeq: 4, savedAt: Date.now(), P: { level: 1, gold: 99999999, gems: 0, inventory: [], equipment: {} } };
      assert.strictEqual((await api('POST', '/api/save', { save }, token)).status, 422);
    });
    await check('posisi di luar batas map ditolak', async () => {
      const r = await api('POST', '/api/position', { x: 9999, z: 0, mapId: 0 }, token);
      assert.strictEqual(r.status, 422);
    });
    await check('pemain biasa tidak boleh command GM (403)', async () => {
      assert.strictEqual((await api('POST', '/api/gm/command', { command: '/gold 100' }, token)).status, 403);
    });
    await check('GM login dan command valid diterima', async () => {
      const l = await api('POST', '/api/login', { id: 'test-gm', password: 'gm-password-test' });
      assert.strictEqual(l.status, 200); assert.strictEqual(l.body.user.isGM, true);
      gmToken = l.body.token;
      assert.strictEqual((await api('POST', '/api/gm/command', { command: '/gold 100' }, gmToken)).status, 200);
      assert.strictEqual((await api('POST', '/api/gm/command', { command: '/hapusdunia' }, gmToken)).status, 400);
    });

    await check('nonce anti-replay: save pertama lolos, replay ditolak 409', async () => {
      const save = { saveSeq: 50, savedAt: Date.now(), P: { level: 1, gold: 10, gems: 0, inventory: [], equipment: {} } };
      const body = { save, _nonce: 'nonce-uji-1', _ts: Date.now() };
      assert.strictEqual((await api('POST', '/api/save', body, token)).status, 200);
      const save2 = { saveSeq: 51, savedAt: Date.now(), P: { level: 1, gold: 10, gems: 0, inventory: [], equipment: {} } };
      const replay = await api('POST', '/api/save',
        { save: save2, _nonce: 'nonce-uji-1', _ts: Date.now() }, token);
      assert.strictEqual(replay.status, 409);
      const stale = await api('POST', '/api/position',
        { x: 0, z: 40, mapId: 0, _nonce: 'nonce-uji-2', _ts: Date.now() - 3600000 }, token);
      assert.strictEqual(stale.status, 409);
    });
    await check('validasi damage combat: wajar lolos, ngarang ditolak 422', async () => {
      const ok = await api('POST', '/api/combat/validate',
        { playerAtk: 100, weaponBonus: 20, skillMult: 1.5, monsterDef: 10, reportedDamage: 150 }, token);
      assert.strictEqual(ok.status, 200, JSON.stringify(ok.body));
      const bad = await api('POST', '/api/combat/validate',
        { playerAtk: 100, weaponBonus: 20, skillMult: 1.5, monsterDef: 10, reportedDamage: 99999 }, token);
      assert.strictEqual(bad.status, 422);
    });
  } finally {
    proc.kill();
    try { fs.rmSync(DB_DIR, { recursive: true, force: true }); } catch (e) { /* abaikan */ }
  }
  let failed = 0;
  for (const [ok, name] of results) { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) failed++; }
  console.log('\n' + (results.length - failed) + '/' + results.length + ' lulus');
  process.exit(failed ? 1 : 0);
})().catch(e => { console.error('Tes gagal dijalankan:', e.message); process.exit(1); });
