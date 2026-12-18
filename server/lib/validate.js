'use strict';
/* Validasi save terhadap DATABASE RESMI server (data/*.json).
 * Item ngarang (nama/stat/rarity di luar database) ditolak 422 —
 * termasuk untuk GM: GM bebas lonjakan & job, tapi item harus sah. */
const ITEMS_DB = require('../data/items.json');
const ZONES_DB = require('../data/zones.json');
const QUESTS_DB = require('../data/quests.json');
const SOCIAL_DB = require('../data/social.json');
const config = require('../config');

const byId = {}; const bySlotName = {};
for (const it of ITEMS_DB.items) {
  byId[it.id] = it;
  bySlotName[it.slot + '|' + it.name] = it;
}
const RARITY_NAMES = ITEMS_DB.rarityNames;
const MULT = ITEMS_DB.rarityMult;
const SLOT_FACTORS = (ITEMS_DB.statFormula && ITEMS_DB.statFormula.slotFactors) || {};
const LEGACY_SLOT = ITEMS_DB.legacySlots ||
  { Weapon: 'WeaponR', Armor: 'Tshirt', Ring: 'Acc', Relic: 'Acc' };
const normSlot = slot => LEGACY_SLOT[slot] || slot;

function parseItemName(name) {
  // "Legendary Pedang Naga Lv25" -> {rarity:3, base:'Pedang Naga', lv:25}
  if (typeof name !== 'string') return null;
  const m = name.match(/^(Common|Rare|Epic|Legendary) (.+) Lv(\d+)$/);
  if (!m) return null;
  return { rarity: RARITY_NAMES.indexOf(m[1]), base: m[2], lv: +m[3] };
}

function validateItem(it) {
  if (!it || typeof it !== 'object') return 'item bukan objek';
  const parsed = parseItemName(it.name);
  if (!parsed) return 'nama item tidak sah: ' + it.name;
  const slot = normSlot(it.slot); // slot lama (Weapon/Armor/Ring/Relic) tetap sah
  let def = it.itemId ? byId[it.itemId] : null;
  if (!def && it.itemId) // itemId lama: weapon-…/armor-…/ring-…/relic-…
    def = byId[slot.toLowerCase() + it.itemId.slice(it.itemId.indexOf('-'))];
  if (!def) def = bySlotName[slot + '|' + parsed.base];
  if (!def) return 'item tidak ada di database: ' + it.name;
  if (def.slot !== slot) return 'slot item salah: ' + it.name;
  if (def.name !== parsed.base) return 'itemId tidak cocok nama: ' + it.name;
  if (it.rarity !== parsed.rarity || !def.rarities.includes(it.rarity))
    return 'rarity item tidak sah: ' + it.name;
  if (it.lv !== parsed.lv || it.lv < 1 || it.lv > 99)
    return 'level item tidak sah: ' + it.name;
  const plus = it.plus || 0;
  if (plus < 0 || plus > config.LIMITS.plusMax) return 'enchant item tidak sah: ' + it.name;
  // Stat tidak boleh melebihi formula database (+12% per enchant, toleransi 2)
  const base = 2 + it.lv * 0.9, mult = MULT[it.rarity] * (1 + 0.12 * plus);
  const f = SLOT_FACTORS[slot] || [0.55, 0.3, 3, 0, 0];
  const cap = {
    atk: Math.round(base * f[0] * mult) + 2,
    def: Math.round(base * f[1] * mult) + 2,
    hp: Math.round(base * f[2] * mult) + 2,
    speed: f[3] * mult + 0.005,
    regen: base * f[4] * mult + 0.5,
  };
  for (const k of ['atk', 'def', 'hp', 'speed', 'regen']) {
    const v = +it[k] || 0;
    if (!isFinite(v) || v < 0 || v > cap[k])
      return 'stat ' + k + ' melebihi database: ' + it.name + ' (' + it[k] + '>' + cap[k] + ')';
  }
  if (!isFinite(+it.crit || 0) || (+it.crit || 0) > 0.06)
    return 'crit melebihi database: ' + it.name;
  return null;
}

function validateSaveContent(save) {
  const P = (save && save.P) || null;
  if (!P || typeof P !== 'object') return 'save tanpa data pemain (P)';
  const inv = Array.isArray(P.inventory) ? P.inventory : [];
  if (inv.length > config.LIMITS.invMax) return 'inventory melebihi batas';
  for (const it of inv) { const e = validateItem(it); if (e) return e; }
  const eq = P.equipment || {};
  for (const slot of Object.keys(eq)) {
    if (!eq[slot]) continue;
    if (normSlot(eq[slot].slot) !== normSlot(slot))
      return 'equipment slot ' + slot + ' berisi item slot lain';
    const e = validateItem(eq[slot]); if (e) return e;
  }
  // Posisi harus dalam batas map resmi (koordinat lokal per map).
  // Save lama tanpa mapId: x global lama dimigrasikan client; server
  // menerima x global lama dengan menguranginya per indeks map.
  const mapId = Math.max(0, Math.min(ZONES_DB.zones.length - 1,
    (P.mapId != null ? P.mapId : P.zone) | 0));
  const zone = ZONES_DB.zones[mapId];
  if (zone && isFinite(+P.x) && isFinite(+P.z)) {
    const b = zone.bounds;
    let x = +P.x;
    if (P.mapId == null && Math.abs(x) > b.xMax) x -= mapId * 220;
    if (x < b.xMin - 6 || x > b.xMax + 6 || P.z < b.zMin - 6 || P.z > b.zMax + 6)
      return 'posisi di luar batas map ' + zone.name;
  }
  // Gender/gaya karakter (save lama tanpa field ini tetap sah)
  if (P.gender != null && P.gender !== 'male' && P.gender !== 'female')
    return 'gender karakter tidak sah';
  if (P.style != null && P.style !== 1 && P.style !== 2)
    return 'gaya karakter tidak sah';
  // Level pet v30: cap 20, exp wajar (save lama tanpa field tetap sah)
  if (P.petLevels != null) {
    if (typeof P.petLevels !== 'object' || Array.isArray(P.petLevels))
      return 'level pet tidak sah';
    for (const id of Object.keys(P.petLevels)) {
      const st = P.petLevels[id] || {};
      if (!(st.lv >= 1 && st.lv <= 20) || !(st.exp >= 0 && st.exp < 100000))
        return 'level pet tidak sah';
    }
  }
  if (P.tutQuestIdx != null &&
      (P.tutQuestIdx < 0 || P.tutQuestIdx > (QUESTS_DB.tutorialQuests || []).length))
    return 'progres quest tutorial tidak sah';
  // Progres quest sah
  if (P.questIdx != null && (P.questIdx < 0 || P.questIdx > QUESTS_DB.questsPerJob))
    return 'progres quest tidak sah';
  // ---- Field v32 (save lama tanpa field ini tetap sah) ----
  const v32 = validateV32(P);
  if (v32) return v32;
  return null;
}

const MATERIAL_IDS = SOCIAL_DB.materials.map(m => m.id);
const MOUNT_IDS = SOCIAL_DB.mounts.map(m => m.id);
const FURNITURE_IDS = new Set(SOCIAL_DB.furniture.map(f => f.id));
const isInt = v => typeof v === 'number' && Number.isInteger(v);

function validateV32(P) {
  if (P.materials != null) {
    if (typeof P.materials !== 'object' || Array.isArray(P.materials))
      return 'materials tidak sah';
    for (const k of Object.keys(P.materials)) {
      if (!MATERIAL_IDS.includes(k)) return 'material tidak dikenal: ' + k;
      if (!isInt(P.materials[k]) || P.materials[k] < 0 || P.materials[k] > 9999)
        return 'jumlah material ' + k + ' tidak sah (0..9999)';
    }
  }
  if (P.mounts != null) {
    // Bentuk resmi {owned:[...], active:id|null}; array polos = owned saja.
    const owned = Array.isArray(P.mounts) ? P.mounts : P.mounts.owned;
    const active = Array.isArray(P.mounts) ? null : P.mounts.active;
    if (!Array.isArray(owned)) return 'mounts.owned tidak sah';
    if (new Set(owned).size !== owned.length) return 'mount kembar tidak sah';
    for (const id of owned)
      if (!MOUNT_IDS.includes(id)) return 'mount tidak dikenal: ' + id;
    if (active != null && !owned.includes(active))
      return 'mount aktif tidak dimiliki';
  }
  if (P.housing != null) {
    const h = P.housing;
    if (typeof h !== 'object' || Array.isArray(h)) return 'housing tidak sah';
    if (h.owned != null && typeof h.owned !== 'boolean')
      return 'housing.owned tidak sah';
    if (h.furniture != null) {
      if (!Array.isArray(h.furniture) || h.furniture.length > 40)
        return 'furniture melebihi batas (maks 40)';
      const cells = new Set();
      for (const f of h.furniture) {
        if (!f || typeof f !== 'object') return 'furniture tidak sah';
        const fid = f.id || f.type || f.furnitureId;
        if (!FURNITURE_IDS.has(fid)) return 'furniture tidak dikenal: ' + fid;
        const gx = f.x != null ? f.x : f.gx;
        const gz = f.z != null ? f.z : (f.gz != null ? f.gz : f.y);
        if (!isInt(gx) || !isInt(gz) || gx < 0 || gx > 5 || gz < 0 || gz > 5)
          return 'posisi furniture di luar grid 0..5';
        const cell = gx + ',' + gz;
        if (cells.has(cell)) return 'grid furniture kembar: ' + cell;
        cells.add(cell);
      }
    }
  }
  if (P.season != null) {
    const s = P.season;
    if (typeof s !== 'object' || Array.isArray(s)) return 'season tidak sah';
    if (s.month != null && !/^\d{4}-(0[1-9]|1[0-2])$/.test(s.month))
      return 'season.month tidak sah (YYYY-MM)';
    if (s.points != null && (!isInt(s.points) || s.points < 0 || s.points > 3000))
      return 'season.points tidak sah (0..3000)';
    if (s.claimed != null) {
      if (!Array.isArray(s.claimed)) return 'season.claimed tidak sah';
      if (new Set(s.claimed).size !== s.claimed.length)
        return 'season.claimed kembar tidak sah';
      for (const t of s.claimed)
        if (!isInt(t) || t < 1 || t > 30) return 'tier season tidak sah: ' + t;
    }
  }
  return null;
}

function validatePosition(body) {
  const x = +body.x, z = +body.z;
  const mapId = Math.max(0, Math.min(ZONES_DB.zones.length - 1,
    (body.mapId != null ? body.mapId : body.zone) | 0));
  const zone = ZONES_DB.zones[mapId];
  if (!isFinite(x) || !isFinite(z)) return 'posisi tidak valid';
  const b = zone.bounds;
  if (x < b.xMin - 6 || x > b.xMax + 6 || z < b.zMin - 6 || z > b.zMax + 6)
    return 'posisi di luar batas map ' + zone.name;
  return null;
}

module.exports = { validateItem, validateSaveContent, validatePosition,
  validateV32, ITEMS_DB, SOCIAL_DB, byId };
