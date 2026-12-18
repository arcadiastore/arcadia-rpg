# Arcadia RPG — Open World 3D

Game RPG open world 3D untuk Android (APK), dibangun Adi untuk Yahana dengan
bantuan desain Gemini (akun Arcadia Store). Versi terakhir: **v33.0** — redesign visual ala Seal Online: karakter chibi kepala besar, map pastel ceria (sakura, jamur raksasa, pelangi), monster imut, equipment fashion oversized, UI pastel, mode Toon default; lihat `docs/CHANGELOG-v33-seal-visual.md`.

Cerita: **“Retakan Segel Arcadia”** — 5 Pilar Cahaya, serpihan Aether,
Miasma, dan Raja Iblis penjaga pintu.

## Fitur
- **8 map terpisah** dihubungkan **Warp portal** dua arah bersyarat level:
  Desa Awal (tutorial Lv1–10), Hutan Rimbun, Gurun Pasir,
  Gunung Es, Kastil Gelap, Rawa Terkutuk (Lv25–35), Reruntuhan Langit
  (Lv35–45), Kawah Abadi (Lv45–60), masing-masing dengan boss
  (termasuk Vespera, Vaelor, dan Malakor 2 fase)
- 4 job awal: **Warrior, Knight, Mage, Cleric** (stat & skill berbeda)
- **Job kedua di level 10**: Berserker/Gladiator, Paladin/Dark Knight,
  Archmage/Necromancer, High Priest/Exorcist — lengkap dengan skill
  signature dan pasif
- **Desa Awal tutorial lengkap Lv1–10**: plaza dan bangunan tertata
  (balai desa, toko, pandai besi, penginapan, kuil, menara mage, barak),
  terrain berbukit terencana dengan sungai + jembatan, 9 NPC, quest
  tutorial berantai 9 tahap, monster bertahap sampai mini-boss Lv10
- Quest chain berbeda untuk tiap job (9 quest/job) + penunjuk arah
- **Auto Quest** dan **Auto Hunt** (otomatis jalan, bertarung, skill, potion)
- **3D penuh** (Three.js): kamera perspektif bisa diputar dengan drag,
  pinch zoom, fog, rumput instanced, cuaca per map, siklus siang-malam
- **Inventory awal 50 slot**, bisa diperluas permanen lewat **Item Mall**
  (+10 slot: 500 → 1.000 → 2.000 → 4.000 gold… atau 10 permata);
  mall juga menjual potion, elixir EXP, scroll teleport, kantong permata
- Equipment 4 slot (Weapon/Armor/Ring/Relic) rarity
  Common/Rare/Epic/Legendary, auto-equip, auto-salvage, Aether Dust;
  bentuk mesh prosedural berbeda per tema item (Pedang Naga berkepala
  naga vs Pedang Besi lurus, Pedang Api/Es/Petir/Bayangan/Suci, kapak/
  tongkat/busur/tombak bertema, armor kulit/plat/sisik naga/jubah/suci/
  bayangan/es, ring & relic bertema) — rarity/enchant menambah glow
- Event harian rotasi hari (Gold Rush, Boss Invasion, EXP Surge,
  Aether Dungeon)
- Animasi state machine dengan crossfade: combo serangan per job,
  Dodge (i-frames), Jump, Block khusus Knight, Hit/Mati/PickUp/
  Interact/Cheer level-up; monster idle → kejar → telegraph → serang →
  kena → mati
- Game feel: damage di titik impact ayunan, hit-stop crit, knockback,
  hit flash, damage number, trail senjata, screen shake, suara synth
- HUD mobile RPG: avatar + HP/MP/EXP, joystick analog, quest tracker,
  target frame, minimap, tombol serang besar + skill melengkung dengan
  cooldown radial, safe area notch
- **Gacha permata dalam game** (rate transparan, soft pity mulai pull
  ke-35, hard pity Legendary pull ke-50, duplikat Epic/Legendary jadi
  Aether Dust + gold, permata dari gameplay — bukan uang asli)
- **Auto-save seperti game online**: perubahan penting tersimpan seketika,
  posisi tercatat terus saat bergerak dan saat disconnect; server menolak
  rollback, item/stat palsu, dan lonjakan tidak masuk akal
- Install APK baru menimpa versi lama tanpa menghapus save
- **v32 Sosial & roadmap tuntas** (panel 🌐 Sosial): mount serigala/banteng/naga (kecepatan ×1,6), crafting material monster, season pass 30 tier, guild + chat + bonus EXP, marketplace pemain fee 5% anti-duplikasi, housing plot Desa Awal grid 6×6, multiplayer presence/party EXP share/PvP duel sukarela

## Cara main di browser
Buka `www/index.html` lewat server lokal (model 3D di `www/models/`
perlu dimuat lewat http, bukan `file://`):

```bash
cd www && python3 -m http.server 8000   # lalu buka http://localhost:8000
```

Atau tayangkan lewat GitHub Pages: di **Settings → Pages**, pilih
**Source: GitHub Actions**. Workflow `Deploy Pages` akan menayangkan folder
`www/` setiap ada perubahan di sana.

## Cara dapat APK
Setiap push ke `main` memicu GitHub Actions **Build APK**. Unduh hasilnya
di tab **Actions → run terakhir → Artifacts → arcadia-rpg-apk**, lalu
install `app-debug.apk` di Android (izinkan install dari sumber tidak
dikenal). Workflow menyalin isi `www/` ke `android/app/src/main/assets/`
saat build, jadi folder assets itu tidak perlu (dan tidak boleh) di-commit.

Build lokal (butuh JDK 17, Android SDK, dan Gradle 8.9):

```bash
mkdir -p android/app/src/main/assets && cp -r www/. android/app/src/main/assets/
cd android && gradle assembleDebug
```

## Struktur
```
www/                     game (Three.js, satu file index.html) + models/*.glb
android/                 proyek Android WebView pembungkus game (id.arcadia.rpg)
server/                  server online Node.js tanpa dependensi (lihat server/README.md)
render.yaml              blueprint deploy server ke Render
.github/workflows/
  build-apk.yml          build APK debug otomatis (artifact: arcadia-rpg-apk)
  pages.yml              tayang game web ke GitHub Pages
  server-test.yml        jalankan tes server di setiap perubahan server/
```

## Aset 3D
Karakter pemain cowok/cewek 2 gaya (`hero_m1/f1/m2/f2.glb`, pakaian dasar
polos tanpa equipment bawaan) dan monster khas tiap map
(`www/models/mon_*.glb`) memakai **Quaternius** — Ultimate Animated
Character Pack, Animated Man/Woman, Ultimate Monsters, Cute Animated
Monsters, Ultimate Animated Animals — berlisensi **CC0 1.0**
(quaternius.com, badge CC0 terverifikasi di halaman pack resmi;
berkas diunduh melalui Poly Pizza). NPC, weapon, bangunan, dan skeleton
memakai **KayKit** (Kay Lousberg) — Adventurers, Skeletons, dan Medieval
Hexagon Pack — berlisensi **CC0**. Rincian model v27:
`docs/CHANGELOG-v27-mesh.md`.
Model di `www/models/*.glb`, dimuat Three.js GLTFLoader dengan fallback
primitif bila gagal.

## Server Online + Game Master

Folder `server/` berisi server online Node.js tanpa dependensi (akun pemain,
save online, akun Game Master dari env `GM_ID`/`GM_PASSWORD`). Game punya layar
login online opsional di menu awal (atau Main Offline), dan akun GM mendapat
badge 👑 + panel GM: cari/tambah item apa pun ke inventory, command cepat &
teks (`/item`, `/gold`, `/level`, `/tp`, `/killall`, `/god`, `/heal`, dll),
serta bebas memakai segala jenis item tanpa perbedaan job.
Cara menjalankan & deploy: lihat `server/README.md`.

### Deploy server ke Render
1. Di Render pilih **New → Blueprint** dan arahkan ke repo ini (`render.yaml`).
2. Isi env `GM_PASSWORD` saat diminta (`GM_ID` sudah ada di `render.yaml`).
3. Salin URL layanan (mis. `https://<nama-layanan>.onrender.com`) ke kolom
   **Server URL** di menu Main Online pada game.

Penting: paket gratis Render memakai disk sementara, jadi akun dan save di
`server/db/*.json` hilang saat layanan di-deploy ulang. Untuk data permanen
pasang Persistent Disk (paket berbayar) dan set env `DB_DIR` ke path disk itu.

## Tes
```bash
cd server && npm test      # butuh Node 18+
```
Tes smoke menyalakan server sementara lalu memeriksa register/login, save sah,
penolakan rollback, item/stat palsu, lonjakan progres, batas posisi, dan hak
akses command GM.

## Lisensi
Kode game dan server: MIT (lihat `LICENSE`). Model 3D KayKit & Quaternius: CC0.
