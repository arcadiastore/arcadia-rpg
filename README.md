# Arcadia RPG — Open World 3D

Game RPG open world 3D untuk Android (APK), dibangun Adi untuk Yahana dengan
bantuan desain Gemini (akun Arcadia Store). Versi terakhir: **v5.0**
(17 Des 2026).

Cerita: **“Retakan Segel Arcadia”** — 5 Pilar Cahaya, serpihan Aether,
Miasma, dan Raja Iblis penjaga pintu.

## Fitur
- Open world **8 zona** terhubung: Desa Awal, Hutan Rimbun, Gurun Pasir,
  Gunung Es, Kastil Gelap, Rawa Terkutuk (Lv25–35), Reruntuhan Langit
  (Lv35–45), Kawah Abadi (Lv45–60), masing-masing dengan boss
  (termasuk Vespera, Vaelor, dan Malakor 2 fase)
- 4 job awal: **Warrior, Knight, Mage, Cleric** (stat & skill berbeda)
- **Job kedua di level 10**: Berserker/Gladiator, Paladin/Dark Knight,
  Archmage/Necromancer, High Priest/Exorcist — lengkap dengan skill
  signature dan pasif
- Quest chain berbeda untuk tiap job (9 quest/job) + penunjuk arah
- **Auto Quest** dan **Auto Hunt** (otomatis jalan, bertarung, skill, potion)
- **3D penuh** (Three.js): kamera perspektif bisa diputar dengan drag,
  mode Dekat/Jauh/Top-Down 3D, fog dan langit per zona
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
- Progres tersimpan otomatis (localStorage); install APK baru menimpa
  versi lama tanpa menghapus save

## Cara main di browser
Buka `www/index.html` lewat server lokal (model 3D di `www/models/`
perlu dimuat lewat http, bukan `file://`), atau aktifkan GitHub Pages
dari folder `www`.

## Cara dapat APK
Setiap push ke `main` memicu GitHub Actions **Build APK**. Unduh hasilnya
di tab **Actions → run terakhir → Artifacts → arcadia-rpg-apk**, lalu
install `app-debug.apk` di Android (izinkan install dari sumber tidak
dikenal).

## Struktur
- `www/index.html` — game (Three.js) + `www/models/*.glb` — mesh 3D
- `android/` — proyek Android WebView pembungkus game
  (`id.arcadia.rpg`, landscape fullscreen)
- `.github/workflows/build-apk.yml` — build APK otomatis

## Aset 3D
Mesh karakter, monster, weapon, NPC, dan bangunan memakai **KayKit**
(Kay Lousberg) — Adventurers, Skeletons, dan Medieval Hexagon Pack —
berlisensi **CC0** (gratis untuk komersial, tanpa kewajiban atribusi).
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
