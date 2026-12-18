# Arcadia RPG v31 — Putaran Skill Gamedev Berikutnya

Skill: dialogue-systems, shader-programming, game-visuals,
procedural-gen, level-design, rpg (ekonomi), game-ui-ux,
save-systems, camera-systems, game-docs.

## 1. Dialogue bercabang (dialogue-systems)
- Graph data + runner kecil: tiap NPC punya node start/lore/quest/end,
  mentor menambah node tips job, pedagang event node toko.
- Lore Retakan Segel unik per 8 map, tips per job, quest tracker
  tetap tampil di node quest. Pilihan tombol besar (min 48px).
- `validateDialogueGraph`: target hilang/node tak terjangkau = error;
  22 NPC valid. Flag dialog tersimpan (`dialogueFlags`).

## 2. Mode Toon + shader (shader-programming/game-visuals)
- Pengaturan → Gaya: **Realistis / Toon**. Toon = MeshToonMaterial
  gradient 4 langkah (cache per warna/tekstur) + outline BackSide
  ringan (mesh non-skinned, cap 220). Kembali Realistis bersih.
- ShaderMaterial animasi (uniform waktu, pola ring+swirl) untuk
  disc portal warp dan sungai, di kedua gaya.

## 3. Event dunia procedural (procedural-gen/level-design)
- Seeded RNG (tanggal + slot 30 menit + map): deterministik.
- Jadwal: event pertama ~70–130 dtk, berikutnya 150–240 dtk,
  durasi 120 dtk, pengumuman + bintang minimap + baris questbox.
- **Gerombolan Langka**: 5 monster EXP/gold ×3 + bonus bersih.
- **Hujan Meteor Aether**: kristal berpilar shader, klaim sentuh
  gold/dust/3💎 seimbang level.
- **Pedagang Keliling**: NPC event, dialog bercabang, buka Item Mall.

## 4. Ekonomi (rpg) — lihat docs/ECONOMY-AUDIT-v31.md
- Auto-salvage tas penuh (toggle), consumable stacking
  (potion/elixir/scroll di Inventory, cap 999).
- Harga sink: slot 800×2ⁿ, tukar permata 3000g=5💎,
  enchant +12%/level item, potion 200, elixir 500, scroll 300.

## 5. Game docs
- `docs/GDD-Arcadia-RPG.md`: pitch, loop, job, 8 map, balance,
  ekonomi, online/save, roadmap — mengikuti kondisi nyata v31.

## Uji
- `work/smoke_v31.js` 17 PASS; smoke lama; balance + economy audit;
  server `npm test`. Patch `work/patch_v31.py`, backup v30.
- Belum teruji visual HP: rasa Toon/outline, event dunia, dialog.
