# Gap Analysis Arcadia RPG v33 — apa lagi yang perlu ditambahkan ke GDD

**Tanggal:** 2026-12-19 · **Metode:** skill gamedev (game-docs mode B/F, rpg, game-loop,
game-feel, game-ui-ux, level-design, game-ai, audio-design, performance-optimization,
save-systems, input-systems, camera-systems, dialogue-systems, procedural-gen,
shader-programming, create-game-assets, roguelike, survival-crafting,
ai-behavior-trees-utility-ai, physics-tuning) dibandingkan dengan GDD v32
(28 fitur implemented), ARCHITECTURE, dan audit v28–v31.
**Status:** dokumen desain saja — belum ada fitur di bawah yang diimplementasikan.

## Kesimpulan
Konten dan sistem inti sudah sangat lengkap untuk ukuran proyek ini (8 map, 8 slot
equipment, guild/market/housing/multiplayer). Celah terbesar bukan konten baru,
melainkan **fondasi rilis dan retensi**: akun bisa hilang, server bisa tidur,
tidak ada data pemain untuk tuning, dan pemain baru belum dipandu 7 hari pertama.
Endgame (raid, tower, ranked) penting sesudah fondasi itu, karena endgame tanpa
pemain yang bertahan dan server yang stabil tidak ada yang memainkan.

## Tabel prioritas
Skor: Dampak pemain / Usaha / Risiko (T=tinggi, S=sedang, R=rendah).
Urutan = rekomendasi pengerjaan.

| # | Celah | Dampak | Usaha | Risiko | Alasan singkat | Skill sumber |
|---|---|---|---|---|---|---|
| 1 | [Onboarding & retensi 7 hari](features/onboarding-retensi/design.md) | T | S | R | Sesi ke-2/ke-7 menentukan hidup game; tutorial ada tapi belum ada checklist/mingguan/comeback | game-loop, game-ui-ux |
| 2 | [Akun, cloud save & pemulihan](features/akun-cloud-save/design.md) | T | S | S | Ganti HP/lupa sandi = kehilangan karakter; belum ada Google link/reset | save-systems |
| 3 | [Server permanen, backup & otoritatif](features/server-permanen-backup/design.md) | T | S | T bila ditunda | Codespaces tidur ±1,5 jam; belum ada backup/restore teruji; combat belum otoritatif penuh | save-systems, performance |
| 4 | [Live ops, analytics & crash](features/liveops-analytics-crash/design.md) | T | S | R | Tuning sekarang dari audit internal, belum funnel/retention pemain nyata | game-loop, game-docs |
| 5 | [Aksesibilitas & lokalisasi](features/aksesibilitas-lokalisasi/design.md) | S | S | R | Rarity hanya warna, font tetap, string belum ber-ID; murah dikerjakan awal, mahal belakangan | game-ui-ux, dialogue |
| 6 | [Raid & world boss terjadwal](features/raid-world-boss/design.md) | T | T | S | Endgame kooperatif utama RPG online; pola boss v30 jadi fondasi | game-ai, rpg |
| 7 | [Menara endless roguelike](features/tower-endless/design.md) | T | S | R | Endgame solo berulang tanpa konten baru terus; seed harian adil | roguelike, procedural-gen |
| 8 | [Skill tree & awakening](features/skill-tree-awakening/design.md) | T | T | S | Job berhenti berkembang setelah job kedua Lv10; build belum terasa milik pemain | rpg |
| 9 | [Teman, whisper, mail & trade](features/teman-mail-trade/design.md) | T | S | S | Sosial dasar belum ada; trade harus escrow atomik anti-scam | save-systems, rpg |
| 10 | [Story chapter & cutscene](features/story-chapter-cutscene/design.md) | S | T | R | Cerita berhenti di Malakor; chapter+map baru = alasan kembali berkala | dialogue, level-design |
| 11 | [PvP ranked](features/pvp-ranked/design.md) | S | S | S | Duel ada, belum musim/MMR; butuh populasi + anti-wintrade | rpg, game-ai |
| 12 | [Guild war & raid guild](features/guild-war-raid/design.md) | S | T | S | Guild baru bonus EXP; war butuh populasi guild cukup dulu | game-ai, level-design |
| 13 | [Transmog, fashion & title](features/transmog-fashion-title/design.md) | S | S | R | Ekspresi + fondasi monetisasi kosmetik tanpa pay-to-win | create-game-assets, game-visuals |
| 14 | [Auction house & ekonomi](features/auction-house/design.md) | S | S | S | Market ada, belum bid/riwayat harga/pajak anti-inflasi | rpg (ekonomi) |
| 15 | [QoL preset, auto-path, notifikasi](features/qol-preset-autopath/design.md) | S | S | R | Sesi pendek makin ringan; push harus opt-in dan dibatasi | input-systems, camera, game-ui-ux |
| 16 | [Monetisasi etis kosmetik](features/monetisasi-kosmetik/design.md) | S | S | S | Pendapatan tanpa power; hanya setelah akun/server/store siap | rpg, game-docs (pilar adil) |

## Celah yang sengaja TIDAK diprioritaskan
- **Wedding/couple:** nilai sosial ada, tetapi moderasi, ekspektasi, dan risiko
  penyalahgunaan tinggi untuk populasi awal. Tinjau lagi setelah friend/mail stabil.
- **Voice acting penuh:** mahal dan memperlambat chapter; subtitle + cutscene
  in-engine dulu, voice hanya bila chapter terbukti dimainkan.
- **Map baru tanpa chapter:** map tanpa cerita/quest cepat kosong; map baru
  dibundel story chapter.
- **Physics ragdoll/CCD penuh:** combat sekarang hitbox sederhana yang adil;
  physics-tuning relevan hanya bila knockback/proyektil jadi mekanik inti.
- **Behavior tree/utility AI penuh:** FSM monster + pola boss cukup; BT baru
  bernilai untuk NPC/raid kompleks (fase raid).
- **Survival (lapar, spoilage, carry weight):** bertabrakan pilar santai;
  crafting yang ada sudah cukup dalam.
- **Play Store langsung:** sebelum server permanen, akun Google, signing key
  resmi, kebijakan privasi, dan monetisasi diputuskan, rilis store berisiko
  ulasan buruk karena server tidur.

## Milestone usulan
- **M6 Fondasi rilis & retensi:** onboarding 7 hari, akun/cloud, server permanen
  + backup, analytics/crash, aksesibilitas/lokalisasi.
- **M7 Endgame & sosial:** raid/world boss, tower endless, skill tree/awakening,
  teman/mail/trade, story chapter 2.
- **M8 Kompetisi & ekspresi:** PvP ranked, guild war/raid, transmog/title,
  auction house, QoL lanjutan, monetisasi kosmetik (bila store siap).

## Risiko utama bila urutan dibalik
Menambah endgame/monetisasi sebelum M6 memperbesar permukaan eksploitasi dan
kehilangan pemain (akun hilang, server tidur, tidak ada data) — fitur baru
tidak memperbaiki churn hari pertama.
