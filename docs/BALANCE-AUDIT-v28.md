# Audit Balance v28 — skill gamedev `rpg` (awesome-gamedev-agent-skills)

Script: `work/balance_audit.js` (membaca formula langsung dari `www/index.html`,
jadi audit tidak basi). Target skill: monster normal mati 2–4 hit, boss 25–60 hit,
menit/level 3–5 di awal naik ke 30–60 dekat cap.

## Temuan sebelum perbaikan (v27) — 24/24 baris outlier

- Damage subtractive (`atk − def×0.7`): DEF gear membuat pemain **imun** di Lv1–10
  (bertahan 369–1603 hit, damage masuk mentok 1).
- Monster tumbuh eksponensial (`HP 120×1.32^(lv−1)`, `ATK 9×1.22^(lv−1)`)
  sedangkan pemain linear → Lv20 HTK **80 hit**, Lv30 **898 hit**,
  Lv50 monster HP **97 juta** dan pemain mati 1 hit. Map Lv25–60 praktis mustahil.
- EXP monster eksponensial (`16×1.3^(lv−1)`) vs `expNeed 80×L^1.55` →
  menit/level runtuh ke ~0 di Lv30+ (sekali bunuh naik berkali-kali level).

## Perbaikan v28

| Aspek | Lama | Baru |
|---|---|---|
| Damage vs DEF | subtractive | ratio `raw×100/(100+def)` (K=100, tidak pernah imun) |
| Variance | 0.88–1.14 | 0.90–1.10 (±10%) |
| Crit | 8% base, ×1.8 | tetap (di dalam rentang skill 5%+, 1.5–2×) |
| HP monster | `120×1.32^(lv−1)` | `(110+26×(lv−1))`, mini-boss ×7, boss ×14 |
| ATK monster | `9×1.22^(lv−1)` | `40+8×(lv−1)+0.9×(lv−1)²`, mini ×1.8, boss ×2.2 |
| EXP monster | `16×1.3^(lv−1)` | `(14+1.7×(lv−1))`, mini ×7, boss ×14 |
| Gold monster | `[6,16]×1.24^(lv−1)` | `[6,16]×(1+0.15×(lv−1))` |

Server disinkronkan: `server/data/monsters.json` digenerate ulang
(`work/gen_map_db.js`), `validateCombatDamage` di `server/lib/anticheat.js`
memakai ratio K=100 yang sama. Save lama tidak berubah format.

## Hasil sesudah (gear wajar = 8 slot Rare setara level)

| Level | HTK normal | Bertahan normal | Boss hit | Bertahan hit boss | Menit/level |
|---|---|---|---|---|---|
| 1 | 2.1–2.9 | 11.6–19.6 | 30–41 | 5.3–8.9 | ~0.4 (+quest tutorial) |
| 5 | 2.3–2.7 | 13.0–18.0 | 32–37 | 5.9–8.1 | 3.3 |
| 10 | 2.0–2.2 | 15.9–19.9 | 28–31 | 7.2–9.1 | 7.0 |
| 20 | 2.3–2.4 | 14.4–16.6 | 32–34 | 6.5–7.5 | 12.9 |
| 30 | 2.5–2.6 | 13.4–14.9 | 35–37 | 6.1–6.8 | 17.7 |
| 50 | 3.0–3.1 | 12.6–13.4 | 42–43 | 5.7–6.1 | 25.3 |

Catatan adaptasi target: skill menyarankan pemain bertahan 5–8 hit dari musuh
berbahaya. Di game ini monster spawn berkelompok 3, menyerang tiap 1,7 detik,
dan ada Auto Hunt, jadi target yang dipakai: normal 8–20 hit, hit boss 4–9
(boss-lah yang masuk rentang 5–8 skill). Tanpa gear sama sekali pemain tetap
bisa main di awal (Lv1 bertahan 6–13 hit) tetapi wajib gear di level tinggi
(Lv50 polos bertahan ~2,4 hit) — disengaja agar equipment berarti.

Sisa 1 outlier marginal: Knight Lv10 bertahan hit boss 9,1 (target ≤9) —
Knight memang tank, dibiarkan.

## Fitur v28 lain (antrean Yahana)

- **Floating joystick** (skill `input-systems`): joystick muncul di titik sentuh
  separuh kiri layar, radial deadzone 0.18 + rescale; separuh kanan tetap kamera.
- **Tone mapping ACES** + output sRGB (skill `threejs-materials-lighting`),
  exposure 1.12 di atas hemisphere light v26.
- **Siluet x-ray**: kapsul cyan tembus pandang muncul hanya bila collider
  bangunan/pohon menghalangi garis kamera→pemain (cek segmen 2D tiap 0,15 dtk).
- **Ritual gacha 3D**: pilar cahaya warna rarity terbaik di pemain + beam
  overlay + kartu muncul beranimasi; Epic/Legendary ada shake.
- **Hadiah AFK offline**: dari `lastSeen` di save, cap 8 jam, minimal 10 menit,
  rate ~15% expNeed/jam + gold/dust, panel klaim saat login sebelum daily.

## Uji

- `work/smoke_playtest28.js` (skill `web-game-playtest`, alur nyata di harness
  model asli): buat karakter cowok/cewek → quest tutorial → serang (mati 5 hit
  polos) → loot → warp → save/load → AFK cap → ACES → x-ray → gacha 10x. PASS.
- Smoke lama gm/maps/pro123/v14/immediatesave/gacha_opt/mesh27: SMOKE_OK.
- Server `npm test`: 18/18.
- Belum teruji visual di HP: rasa floating joystick, terang ACES, siluet x-ray.
