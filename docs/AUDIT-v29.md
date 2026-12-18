# Audit Arcadia RPG v28 → perbaikan v29

Metode: skill awesome-gamedev-agent-skills (game-loop, web-game-playtest, game-visuals,
game-ui-ux, performance-optimization, game-ai, level-design, audio-design, camera-systems,
save-systems, threejs-scene-setup, threejs-gltf-loading), baca kode `www/index.html`
(9.310 baris, game code mulai ±baris 3.600), jalankan smoke + balance_audit, ukur aset
(APK 19 MB, models 54 MB/66 file sebelum audit).

## Temuan kritis/tinggi — DIPERBAIKI di v29

1. **AI monster kaku & agresif berlebihan** (game-ai): aggro radius 26 untuk semua monster,
   semua monster selalu menatap pemain walau jauh, tidak ada perilaku idle. Akibatnya monster
   sekampung mengejar pemain baru dan dunia terasa "menatap". Perbaikan: aggro 13,5
   (boss 19), monster wander santai di sekitar titik spawn, menghadap arah gerak, leash
   di jarak 30 + pulih 25% HP saat lepas aggro.
2. **Pemain baru tidak tahu harus ke mana** (game-ui-ux/level-design): quest tracker hanya
   teks, tanpa arah/jarak; pemain manual mudah tersesat di map besar. Perbaikan: baris
   penunjuk di quest tracker "⬆️ Tujuan quest 42m" dengan panah 8 arah relatif kamera,
   diperbarui berkala, bekerja tanpa Auto Quest.
3. **Auto Hunt menyeberang map** (game-ai): target `nearestMonster(1e9)` membuat karakter
   berlari jauh lalu monster leash, berputar-putar. Perbaikan: radius 42, bila kosong
   kembali ke titik spawn map.
4. **Kematian tanpa umpan balik** (game-feel): respawn seketika, potongan gold 5% tidak
   disebut angkanya. Perbaikan: pesan menyebut gold hilang + jeda bangkit 2,4 detik.
5. **HUD sulit dibaca** (game-ui-ux): label ikon 8,5px; pesan tengah `white-space:nowrap`
   bisa meluber keluar layar HP. Perbaikan: label 10px, pesan wrap maks 88vw.
6. **Model tak terpakai di APK** (performance): 10 GLB (±1,4 MB) tidak dirujuk kode
   (axe_1handed, dagger, mon_boar, mon_glub, mon_golelingevolved, mon_squidle,
   mon_tribal, shield_round, shield_spikes, spellbook_open) dihapus dari repo + assets.
   `shield_badge` dipertahankan sebagai fixture smoke test.

## Temuan sedang — ditunda, alasan

- **Konsistensi gaya visual**: hero Quaternius vs NPC KayKit vs monster campuran pack;
  menyatukan butuh ganti NPC ke Quaternius atau palette pass menyeluruh — perlu uji
  visual Yahana dulu mana yang paling mengganggu.
- **Draw calls**: props sudah InstancedMesh (Desa 109), tetapi equipment prosedural
  banyak mesh kecil per slot; pooling partikel penuh belum. Ukur FPS nyata di POCO F7
  sebelum optimasi buta (skill performance: ukur dulu).
- **Audio**: BGM synth satu osilator per nada, tanpa lapisan harmoni/pooling SFX;
  cukup untuk sekarang, peningkatan musik butuh komposisi/aset.
- **Ekonomi**: pet gems 25–40 vs pendapatan gems quest 2/quest + daily; enchant +5
  peluang kumulatif rendah tetapi item tidak hancur (ramah). Pantau setelah balance v28
  dimainkan; jangan ubah dua variabel sekaligus.
- **Boss mechanics**: baru Malakor fase 2 + AoE telegraph; boss lain pola sama.
  Tambah pola per boss di versi konten berikutnya.
- **Dungeon/pet/enchant**: berfungsi, kedalaman konten tipis (pet pasif stat saja).

## Temuan rendah / sudah baik

- Balance v28: HTK 2,0–3,1, boss 28–43 hit, 1 outlier marginal (Knight Lv10).
- Save/server: anti-rollback, nonce anti-replay, validasi item/stat, migrasi slot/gender;
  celah tersisa inherent client-side (damage dihitung client, server memvalidasi batas).
- Target sentuh tombol aksi 54–92px, ikon 48px — memenuhi 44–48dp.
- Loading map: prefetch warp + dispose zona lama sudah ada (v25).

## Uji v29

Smoke gm/maps/pro123/v14/immediatesave/gacha_opt/mesh27/playtest28 SMOKE_OK,
server `npm test` 18/18. Belum teruji visual di HP: wander monster, panah quest.
