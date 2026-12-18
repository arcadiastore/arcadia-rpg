# Arcadia RPG v30 — Putaran Skill Gamedev Lanjutan

Skill: awesome-gamedev-agent-skills (game-loop, game-ai, audio-design,
game-visuals, performance-optimization, rpg, level-design).
Item tertunda dari `docs/AUDIT-v29.md` dikerjakan semua.

## 1. Pola boss (game-ai)
Semua boss/mini-boss (bukan cuma Malakor):
- **AoE telegraf**: lingkaran merah di posisi pemain 1,15 dtk sebelum
  ledakan (damage 1,5× ATK, diturunkan dari 1,7× agar adil balance v28).
- **Charge**: telegraf cincin merah + peringatan 0,85 dtk, lalu dash
  26 u/dtk ke arah pemain (1,4× ATK bila kena, sekali per charge).
- **Summon minion** di HP ≤50%: 2 monster map setempat (HP 70%, ATK 80%),
  ikut hitungan dungeon bila boss dungeon.
- **Enrage** di HP ≤25%: ATK +30%, speed +30%, AoE lebih sering.

## 2. Dungeon + Pet lebih dalam (rpg/level-design)
- Dungeon: hadiah bertahap tiap gelombang (gold/dust/gems/potion).
  Gelombang bersih → **pilihan**: tekan tombol Dungeon untuk keluar
  membawa hadiah tersimpan, atau tunggu 8 detik lanjut gelombang
  berikutnya dengan hadiah akhir **×2** (mati = hadiah hangus).
  Boss akhir gelombang 3 tetap, hadiah akhir termasuk hadiah tersimpan.
- Pet: **naik level** dari EXP kill (20% EXP monster, cap Lv20),
  bonus tumbuh +12%/level, **pasif khas**: Kristal Aether = Crit,
  Roh Api = Regen HP/dtk, Kristal Emas = Speed. Ganti pet aktif dari
  Mall/Inventory, level+EXP tampil di panel. Save lama dimigrasi
  (`petLevels`), server memvalidasi cap level pet.

## 3. Audio (audio-design)
- BGM prosedural musikal: progresi akor (calm Cmaj7–Am7–Fmaj7–G7,
  tense Am7–Fmaj7–Dm7–E7), pad akor + bass root/kelima + melodi
  pentatonik, tempo/root per map tetap.
- Master gain + **volume slider** di Pengaturan, tersimpan di settings.
- SFX: buffer noise bersama (pool), variasi pitch tetap.

## 4. Konsistensi gaya NPC (game-visuals)
- Semua NPC manusia (mentor, pedagang, penjaga warp, dll di 8 map)
  memakai model hero Quaternius CC0 yang sama gaya dengan karakter
  pemain (cowok/cewek, gaya petualang/penduduk sesuai peran),
  menggantikan KayKit chibi. Quest/dialog tidak berubah.

## 5. Pooling performa (performance-optimization)
- Partikel: geometri/material/velocity pool (maks 96 titik/burst),
  tanpa alokasi BufferGeometry/Material baru tiap burst.
- Damage number: DOM floater pool, digerakkan updateFx
  (tanpa setInterval per floater).
- Loot: geometri + material bersama per rarity.
- Statistik pool tampil di panel GM (perfStats).

## Uji
- `work/smoke_v30.js` 16 PASS: NPC Quaternius, summon/enrage/charge
  boss, pet level+pasif, dungeon pilihan keluar bawa hadiah,
  volume tersimpan, BGM berjalan, pool partikel/floater/loot.
- Smoke lama gm/maps/pro123/v14/immediatesave/gacha_opt/mesh27/
  playtest28 bersih (tanpa FAIL), balance audit tetap 1 outlier
  marginal lama, server `npm test` 18/18.
- Patch reproducible `work/patch_v30.py`, backup `work/index-v29-backup.html`.
- Belum teruji visual/rasa di HP: charge boss, pilihan dungeon,
  tampilan NPC baru, bunyi BGM akor — perlu dilihat Yahana di APK v30.
