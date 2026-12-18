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

    /* ================= v32: guild/market/craft/season/presence/party/pvp == */
    let token2, listingId, lastSave1;
    let nonceN = 0;
    const nz = body => Object.assign({}, body,
      { _nonce: 'v32-' + (++nonceN), _ts: Date.now() });
    const month = new Date().toISOString().slice(0, 7);
    const sellItem = makeItem(weapon, 5);
    sellItem.id = 9001; sellItem.uid = 'item-jual-1';

    await check('v32 setup: pemain2 + save awal gold/item/material kedua pemain', async () => {
      const r2 = await api('POST', '/api/register', { id: 'pemain2', password: 'abcdef' });
      assert.strictEqual(r2.status, 201); token2 = r2.body.token;
      const save1 = { saveSeq: 60, savedAt: Date.now(), P: { level: 5, gold: 50000,
        gems: 0, dust: 0, potions: 5, job: 'warrior', gender: 'male', style: 1,
        mapId: 0, x: 0, z: 40, invCap: 50, inventory: [sellItem], equipment: {},
        materials: { kulit: 10, besi: 10, kristal: 10 },
        mounts: { owned: ['serigala'], active: 'serigala' },
        housing: { owned: true, furniture: [{ id: 'meja', x: 0, z: 0 }] },
        season: { month, points: 0, claimed: [] } } };
      const a = await api('POST', '/api/save', { save: save1 }, token);
      assert.strictEqual(a.status, 200, JSON.stringify(a.body));
      const save2 = { saveSeq: 1, savedAt: Date.now(), P: { level: 5, gold: 50000,
        gems: 0, dust: 0, potions: 5, job: 'mage', gender: 'female', style: 2,
        mapId: 0, x: 2, z: 42, invCap: 50, inventory: [], equipment: {},
        materials: { kulit: 0, besi: 0, kristal: 0 } } };
      const b = await api('POST', '/api/save', { save: save2 }, token2);
      assert.strictEqual(b.status, 200, JSON.stringify(b.body));
      const st = await api('GET', '/api/social/state', null, token);
      assert.strictEqual(st.status, 200);
      assert.strictEqual(st.body.guild.mine, null);
      assert.ok(Array.isArray(st.body.guild.list));
      assert.ok(Array.isArray(st.body.market.listings));
      assert.strictEqual(st.body.season.month, month);
      assert.strictEqual(st.body.season.points, 0);
    });
    await check('v32 guild: create 5000g, join, chat, donate naik level', async () => {
      const c = await api('POST', '/api/guild',
        nz({ action: 'create', name: 'Ksatria Arcadia', emblem: '#FFCC00' }), token);
      assert.strictEqual(c.status, 200, JSON.stringify(c.body));
      assert.strictEqual(c.body.save.P.gold, 45000);
      assert.strictEqual(c.body.guild.level, 1);
      assert.strictEqual(c.body.guild.expBonusPct, 2);
      const gid = c.body.guild.id;
      const dup = await api('POST', '/api/guild',
        nz({ action: 'create', name: 'ksatria arcadia', emblem: '🐉' }), token2);
      assert.strictEqual(dup.status, 409);
      const j = await api('POST', '/api/guild', nz({ action: 'join', guildId: gid }), token2);
      assert.strictEqual(j.status, 200, JSON.stringify(j.body));
      assert.strictEqual(j.body.guild.memberCount, 2);
      const chatBody = nz({ action: 'chat', text: 'Halo guild!' });
      const chat = await api('POST', '/api/guild', chatBody, token2);
      assert.strictEqual(chat.status, 200);
      assert.ok(chat.body.guild.chat.some(m => m.text === 'Halo guild!'));
      const replay = await api('POST', '/api/guild', chatBody, token2);
      assert.strictEqual(replay.status, 409); // nonce anti-replay
      const d = await api('POST', '/api/guild', nz({ action: 'donate', amount: 5000 }), token2);
      assert.strictEqual(d.status, 200, JSON.stringify(d.body));
      assert.strictEqual(d.body.save.P.gold, 45000);
      assert.strictEqual(d.body.guild.level, 2); // 1+sqrt(5000/5000)
      assert.strictEqual(d.body.guild.expBonusPct, 4);
    });
    await check('v32 market: list, beli sendiri ditolak, buy atomik + fee 5%, beli kedua gagal', async () => {
      const l = await api('POST', '/api/market',
        nz({ action: 'list', itemUid: 'item-jual-1', price: 1000 }), token);
      assert.strictEqual(l.status, 200, JSON.stringify(l.body));
      listingId = l.body.listing.id;
      assert.strictEqual(l.body.save.P.inventory.length, 0);
      const self = await api('POST', '/api/market',
        nz({ action: 'buy', listingId }), token);
      assert.strictEqual(self.status, 400);
      const buy = await api('POST', '/api/market',
        nz({ action: 'buy', listingId }), token2);
      assert.strictEqual(buy.status, 200, JSON.stringify(buy.body));
      assert.strictEqual(buy.body.save.P.gold, 44000);
      assert.strictEqual(buy.body.save.P.inventory.length, 1);
      assert.strictEqual(buy.body.fee, 50);
      assert.strictEqual(buy.body.proceeds, 950);
      const again = await api('POST', '/api/market',
        nz({ action: 'buy', listingId }), token2);
      assert.strictEqual(again.status, 404); // anti duplikasi
      const sellerSave = await api('GET', '/api/save', null, token);
      assert.strictEqual(sellerSave.body.save.P.gold, 45950); // 45000+950
    });
    await check('v32 craft: potion + weapon sukses, material kurang gagal tanpa konsumsi', async () => {
      const p = await api('POST', '/api/craft', nz({ recipeId: 'potion' }), token);
      assert.strictEqual(p.status, 200, JSON.stringify(p.body));
      assert.strictEqual(p.body.save.P.potions, 8);
      assert.strictEqual(p.body.save.P.materials.kulit, 8);
      assert.strictEqual(p.body.save.P.materials.besi, 9);
      assert.strictEqual(p.body.save.P.gold, 45900);
      const w = await api('POST', '/api/craft', nz({ recipeId: 'weapon-besi' }), token);
      assert.strictEqual(w.status, 200, JSON.stringify(w.body));
      assert.strictEqual(w.body.item.slot, 'WeaponR');
      assert.ok(w.body.item.name.includes('Pedang Besi'));
      assert.ok(w.body.item.uid);
      assert.strictEqual(w.body.save.P.materials.besi, 3);
      // cancel market: item hasil craft di-list lalu dibatalkan, kembali ke tas
      const l2 = await api('POST', '/api/market',
        nz({ action: 'list', itemUid: w.body.item.uid, price: 500 }), token);
      assert.strictEqual(l2.status, 200, JSON.stringify(l2.body));
      const cancel = await api('POST', '/api/market',
        nz({ action: 'cancel', listingId: l2.body.listing.id }), token);
      assert.strictEqual(cancel.status, 200, JSON.stringify(cancel.body));
      assert.strictEqual(cancel.body.save.P.inventory.length, 1);
      const fail = await api('POST', '/api/craft', nz({ recipeId: 'potion' }), token2);
      assert.strictEqual(fail.status, 400);
      const st2 = await api('GET', '/api/save', null, token2);
      assert.strictEqual(st2.body.save.P.gold, 44000); // tidak terpotong
    });
    await check('v32 season: cap per aktivitas + harian 300, claim sekali saja', async () => {
      const a1 = await api('POST', '/api/season',
        nz({ action: 'activity', type: 'dungeon', points: 999 }), token);
      assert.strictEqual(a1.status, 200, JSON.stringify(a1.body));
      assert.strictEqual(a1.body.granted, 60); // cap dungeon
      for (let i = 0; i < 4; i++)
        await api('POST', '/api/season',
          nz({ action: 'activity', type: 'dungeon', points: 60 }), token);
      const capped = await api('POST', '/api/season',
        nz({ action: 'activity', type: 'quest', points: 40 }), token);
      assert.strictEqual(capped.body.granted, 0); // cap harian 300 tercapai
      assert.strictEqual(capped.body.season.points, 300);
      assert.strictEqual(capped.body.season.dailyPoints, 300);
      const goldBefore = (await api('GET', '/api/save', null, token)).body.save.P.gold;
      const claim = await api('POST', '/api/season',
        nz({ action: 'claim', tier: 1 }), token);
      assert.strictEqual(claim.status, 200, JSON.stringify(claim.body));
      assert.strictEqual(claim.body.reward.gold, 200);
      assert.strictEqual(claim.body.reward.dust, 5);
      assert.strictEqual(claim.body.save.P.gold, goldBefore + 200);
      lastSave1 = claim.body.save;
      const again = await api('POST', '/api/season',
        nz({ action: 'claim', tier: 1 }), token);
      assert.strictEqual(again.status, 409); // klaim dobel gagal
      const tooFar = await api('POST', '/api/season',
        nz({ action: 'claim', tier: 4 }), token);
      assert.strictEqual(tooFar.status, 400); // poin kurang
    });
    await check('v32 presence: dua pemain map sama saling terlihat, job ngarang ditolak', async () => {
      const bad = await api('POST', '/api/presence',
        nz({ x: 0, z: 40, face: 0, mapId: 0, level: 5, job: 'ninja' }), token);
      assert.strictEqual(bad.status, 400);
      await api('POST', '/api/presence',
        nz({ x: 0, z: 40, face: 0, mapId: 0, level: 5, job: 'warrior', gender: 'male', style: 1 }), token);
      const p2 = await api('POST', '/api/presence',
        nz({ x: 2, z: 42, face: 1, mapId: 0, level: 5, job: 'mage', gender: 'female', style: 2 }), token2);
      assert.strictEqual(p2.status, 200, JSON.stringify(p2.body));
      const other = p2.body.players.find(p => p.id === 'pemain1');
      assert.ok(other, 'pemain1 harus terlihat');
      assert.strictEqual(other.guild, 'Ksatria Arcadia');
      const p1 = await api('POST', '/api/presence',
        nz({ x: 0, z: 40, face: 0, mapId: 0, level: 5, job: 'warrior', gender: 'male', style: 1 }), token);
      assert.ok(p1.body.players.some(p => p.id === 'pemain2'));
    });
    await check('v32 party: invite/accept/exp share cap 500 via events presence', async () => {
      const inv = await api('POST', '/api/party',
        nz({ action: 'invite', target: 'pemain2' }), token);
      assert.strictEqual(inv.status, 200, JSON.stringify(inv.body));
      const seen = await api('POST', '/api/presence',
        nz({ x: 2, z: 42, face: 1, mapId: 0, level: 5, job: 'mage', gender: 'female', style: 2 }), token2);
      assert.ok(seen.body.invites.some(i => i.from === 'pemain1'));
      const acc = await api('POST', '/api/party',
        nz({ action: 'accept', target: 'pemain1' }), token2);
      assert.strictEqual(acc.status, 200, JSON.stringify(acc.body));
      assert.strictEqual(acc.body.party.members.length, 2);
      const exp = await api('POST', '/api/party',
        nz({ action: 'exp', amount: 999 }), token);
      assert.strictEqual(exp.body.amount, 500);
      assert.strictEqual(exp.body.delivered, 1);
      const got = await api('POST', '/api/presence',
        nz({ x: 2, z: 42, face: 1, mapId: 0, level: 5, job: 'mage', gender: 'female', style: 2 }), token2);
      assert.ok(got.body.events.some(e => e.type === 'party-exp' && e.amount === 500));
    });
    await check('v32 pvp: challenge/accept/attack cooldown/surrender', async () => {
      const ch = await api('POST', '/api/pvp',
        nz({ action: 'challenge', target: 'pemain2' }), token);
      assert.strictEqual(ch.status, 200, JSON.stringify(ch.body));
      const seen = await api('POST', '/api/presence',
        nz({ x: 2, z: 42, face: 1, mapId: 0, level: 5, job: 'mage', gender: 'female', style: 2 }), token2);
      assert.strictEqual(seen.body.pvp.status, 'challenge');
      assert.strictEqual(seen.body.pvp.from, 'pemain1');
      const acc = await api('POST', '/api/pvp',
        nz({ action: 'accept', target: 'pemain1' }), token2);
      assert.strictEqual(acc.status, 200, JSON.stringify(acc.body));
      assert.strictEqual(acc.body.pvp.status, 'active');
      assert.strictEqual(acc.body.pvp.maxHp, 300 + 5 * 45);
      const atk = await api('POST', '/api/pvp', nz({ action: 'attack' }), token);
      assert.strictEqual(atk.status, 200, JSON.stringify(atk.body));
      assert.ok(atk.body.damage > 0);
      assert.ok(atk.body.pvp.oppHp < atk.body.pvp.oppMaxHp);
      const cd = await api('POST', '/api/pvp', nz({ action: 'attack' }), token);
      assert.strictEqual(cd.status, 429); // cooldown 800ms
      const sur = await api('POST', '/api/pvp', nz({ action: 'surrender' }), token2);
      assert.strictEqual(sur.body.pvp.status, 'finished');
      assert.strictEqual(sur.body.pvp.winner, 'pemain1');
      const fin = await api('POST', '/api/presence',
        nz({ x: 0, z: 40, face: 0, mapId: 0, level: 5, job: 'warrior', gender: 'male', style: 1 }), token);
      assert.strictEqual(fin.body.pvp.status, 'finished');
      assert.strictEqual(fin.body.pvp.winner, 'pemain1');
    });
    await check('v32 validasi save: materials/mounts/housing/season ngarang ditolak 422', async () => {
      const base = JSON.parse(JSON.stringify(lastSave1));
      const trySave = async (mutate, seq) => {
        const s = JSON.parse(JSON.stringify(base));
        s.saveSeq = seq; s.savedAt = Date.now(); mutate(s.P);
        return (await api('POST', '/api/save', { save: s }, token)).status;
      };
      assert.strictEqual(await trySave(P => { P.materials.kulit = 10000; }, 900), 422);
      assert.strictEqual(await trySave(P => { P.mounts.active = 'naga'; }, 901), 422);
      assert.strictEqual(await trySave(P => {
        P.housing.furniture = [{ id: 'meja', x: 0, z: 0 }, { id: 'kursi', x: 0, z: 0 }];
      }, 902), 422);
      assert.strictEqual(await trySave(P => { P.season.points = 3001; }, 903), 422);
      assert.strictEqual(await trySave(P => { P.season.claimed = [1, 1]; }, 904), 422);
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
