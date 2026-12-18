'use strict';
/* Validasi save terhadap DATABASE RESMI server (data/*.json).
 * Item ngarang (nama/stat/rarity di luar database) ditolak 422 —
 * termasuk untuk GM: GM bebas lonjakan & job, tapi item harus sah. */
const ITEMS_DB = require('../data/items.json');
const ZONES_DB = require('../data/zones.json');
const QUESTS_DB = require('../data/quests.json');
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
  ITEMS_DB, byId };
