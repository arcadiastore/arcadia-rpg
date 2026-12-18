# Referensi Profesional Arcadia RPG (18 Des 2026)

Sumber: pelajaran UI mobile RuneScape Mobile (dev.to/oceanviewgames),
panduan HUD/inventory (aslain.dev, strayspark.studio), optimasi Three.js
(glitchless.gg, masterallarts.com, simplified.media), katalog aset CC0
(vibegamer.io, assethoard.com). Skill internal: android_3d_game_apk_gates.

## UI/HUD mobile
- Prioritas, bukan miniaturisasi: tampilkan yang dibutuhkan saat itu saja
  (mode combat vs eksplorasi vs menu), transisi panel ~100ms.
- Target sentuh minimum 44-48dp; area sentuh boleh lebih besar dari visual.
- HUD vital selalu terlihat (HP/MP, minimap/objektif), kontekstual muncul
  saat perlu (prompt interaksi, update quest), sisanya on-demand (tas, map).
- Inventory: grid sel seragam, rarity = warna frame + glow (bukan warna
  saja), sortir/filter 1 ketuk, perbandingan stat vs equip (panah hijau/merah).
- Feedback tiap aksi <50ms visual+audio; reward fanfare 0,5-2 detik.

## Performa Three.js di HP
- Budget draw call mobile <100/frame (idealnya <50); ukur renderer.info.
- InstancedMesh untuk objek berulang (rumput sudah; pohon/batu/pagar menyusul),
  gabung geometri statis, material/geometri dipakai bersama.
- Satu directional light bayangan, shadow map 1024-2048, kamera bayangan rapat.
- Batasi pixel ratio maks 1,5 di HP; kurangi transparansi layar penuh/overdraw.
- dispose() geometri/material/tekstur saat pindah map; hindari alokasi
  Vector3/array baru di loop render (GC hitch).
- Precompile shader saat loading agar tidak hitch saat efek pertama muncul.

## Aset CC0 tambahan (gratis, komersial, tanpa atribusi)
- Quaternius: Ultimate Monsters (50 monster beranimasi, glTF), Cute Animated
  Monsters (21), RPG Character Pack (6 karakter), Universal Animation Library.
- KayKit: Character Animations 161 animasi humanoid CC0, Forest Nature Pack.
- Kenney: 50+ pack 3D CC0 (props, UI, audio).
Catatan: dua pack Quaternius terbaru berlisensi QAL (bukan CC0) — cek per pack.

## Roadmap dampak terbesar untuk Arcadia
1. Monster bervariasi per map (Quaternius) mengganti skeleton seragam.
2. HUD kontekstual + target sentuh 48dp + sortir inventory + banding stat.
3. Audit draw call + instancing pohon/batu/bangunan props + cap pixel ratio.
4. Audio: BGM/SFX CC0 Kenney + variasi pitch serangan.
5. Combat feel: telegraph boss lebih jelas, kamera shake terukur, hit-stop.
6. Onboarding: sorotan tombol quest pertama, skip tutorial untuk akun lama.
7. Ekonomi: sink gold (enchant/repair/fast travel), pity & rate transparan.
8. Retensi: daily quest, achievement, event mingguan, leaderboard lokal.

## Tambahan Gemini CLI (otak kedua, 18 Des 2026)
Urutan dampak: 1) combat juice (hit-stop 40-60ms, hit flash, camera trauma
decay, damage number bezier), 2) zero-allocation + instancing + pooling
(draw call <40-60), 3) crossfade animasi 0,12-0,2 dtk + slerp rotasi,
4) cel-shading toon + hemisphere light + fog senada langit, 5) floating
joystick + radial skill cluster, 6) Web Audio pool + pitch acak +-10%,
7) siluet x-ray saat tertutup bangunan/pohon, 8) target ring + auto-loot
magnet parabola + pathfinding, 9) glow weapon enchant + pilar cahaya loot
per rarity, 10) dispose agresif saat warp + tekstur KTX2, 11) ritual gacha
3D + pity counter jelas, 12) perayaan level-up/quest banner klaim,
13) auto-salvage saat tas 45/50 + stacking material 999, 14) offline AFK
rewards dari timestamp logout server.
