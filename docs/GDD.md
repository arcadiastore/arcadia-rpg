# Arcadia RPG: Retakan Segel Arcadia — Game Design Document

**Version:** 33.0-seal-visual · **Updated:** 2026-12-19 · [Features](#feature-index) · [Decisions](#decisions) · [Change log](#change-log) · [Architecture](ARCHITECTURE.md)

## Summary
RPG open-world 3D mobile Bahasa Indonesia. Pemain adalah Penjaga Segel:
retakan segel Arcadia melepas Miasma, boss tiap map adalah penjaga segel
yang dirasuki, dalangnya Malakor, Sang Arsitek Miasma (Kawah Abadi, Lv60).
Berburu, loot equipment, warp antar 8 map, dan kalahkan boss berpola —
manual atau dibantu Auto Quest/Hunt, online dengan save anti-rollback
atau offline tetap bisa main.

| | |
|---|---|
| Genre and camera | RPG open-world 3D, kamera orbit pinch zoom 6–26, landscape |
| Audience | Pemain mobile Indonesia, casual–core, sesi pendek berulang |
| Platforms and input | Android WebView (APK) + web; floating joystick, sentuh |
| Session | 5–30 menit; progresi Lv1–60 lintas sesi |
| Engine | Three.js satu file `www/index.html` + server Node tanpa dependensi |
| Scope | Game hidup diiterasi per versi dari uji HP Yahana (POCO F7) |
| References | Seal Online (gaya chibi pastel, inspirasi saja); RPG mobile auto-quest; equipment slot pakaian; gacha pity transparan |

## Pillars
1. **Terlihat seperti game 3D sungguhan, imut ala Seal Online.** Chibi kepala besar badan mungil, pastel cerah jenuh, dunia ceria, monster lucu, equipment fashion oversized yang berbentuk dan mengikuti gerakan; bukan tempelan warna, bukan seram/kusam. Inspirasi gaya Seal Online, bukan menyalin aset/IP-nya (keputusan D-011, v33).
2. **Progresi adil dan transparan.** Rate gacha terbuka, pity tidak merugikan, balance terukur audit; menolak pay-to-win dan angka ngarang.
3. **Save tidak bisa dieksploitasi.** Simpan seketika, server menolak rollback/duplikasi; menolak auto-save interval yang bisa diakali disconnect.
4. **Santai tapi hidup.** Auto Quest/Hunt, AFK, event dunia; menolak grind yang memaksa online terus.

## Core loop
```
Quest → berburu (manual/Auto) → loot 8 slot → enchant/salvage/gacha → warp map → boss berpola → dungeon/event/daily → ulangi lebih kuat
```
- **Seconds:** [combat](features/combat/design.md), [monster-ai-boss](features/monster-ai-boss/design.md), [hud-mobile](features/hud-mobile/design.md)
- **Minutes:** [quest-tutorial](features/quest-tutorial/design.md), [event-dunia](features/event-dunia/design.md), [dungeon](features/dungeon/design.md)
- **Session and between sessions:** [daily-achievement-enchant](features/daily-achievement-enchant/design.md), [afk-offline](features/afk-offline/design.md), [gacha](features/gacha/design.md)

## Feature index
| Feature | Status | Scope | Summary | Docs |
|---|---|---|---|---|
| Karakter, Gender & Job | implemented | MVP | Pemain membuat Penjaga Segel cowok/cewek dua gaya, memilih 1 dari 4 job, lalu job kedua di Lv10. | [design](features/karakter-gender-job/design.md) |
| Combat | implemented | MVP | Serangan manual/auto dengan combo, dodge i-frame, block, skill, dan damage ratio yang tidak membuat imun. | [design](features/combat/design.md) |
| Equipment 8 Slot + Pet | implemented | MVP | Pakaian dan senjata per slot bertema yang bentuknya terlihat dan mengikuti bone. | [design](features/equipment-slot/design.md) |
| Inventory & Auto-Salvage | implemented | MVP | Tas 50 slot yang bisa diperluas, sortir/filter, banding stat, stacking consumable. | [design](features/inventory/design.md) |
| Quest & Tutorial | implemented | MVP | Quest tutorial berantai Desa Awal dan quest per job yang memandu loop. | [design](features/quest-tutorial/design.md) |
| Map & Warp | implemented | MVP | 8 map terpisah bertema dengan terrain terencana, cuaca, siang-malam, dan warp portal bersyarat level. | [design](features/map-warp/design.md) |
| Monster AI & Boss | implemented | MVP | Monster wander/aggro/leash dan boss berpola telegraf yang adil. | [design](features/monster-ai-boss/design.md) |
| Dungeon Wave | implemented | later | Arena gelombang di Kastil Gelap dengan pilihan keluar aman atau lanjut berisiko. | [design](features/dungeon/design.md) |
| Pet | implemented | later | Pendamping yang naik level dan memberi pasif khas. | [design](features/pet/design.md) |
| Gacha | implemented | later | Gacha permata dalam game dengan rate transparan dan pity yang tidak merugikan pemain. | [design](features/gacha/design.md) |
| Ekonomi & Item Mall | implemented | later | Gold, permata, dan Aether Dust dengan sumber dan sink yang seimbang. | [design](features/ekonomi-item-mall/design.md) |
| Event Dunia | implemented | later | Event terjadwal deterministik per map yang memberi alasan kembali. | [design](features/event-dunia/design.md) |
| Dialog NPC | implemented | later | Dialog bercabang dengan lore Retakan Segel dan tips mentor. | [design](features/dialog-npc/design.md) |
| Auto Quest & Auto Hunt | implemented | MVP | Otomatisasi quest dan berburu untuk sesi santai di HP. | [design](features/auto-quest-hunt/design.md) |
| Save Online & Anti-Cheat | implemented | MVP | Save seketika anti-rollback dengan database resmi server. | [design](features/save-online-anticheat/design.md) |
| Panel Game Master | implemented | later | Akun GM untuk testing: cari item, command, statistik performa. | [design](features/gm-panel/design.md) |
| Grafis: ACES & Toon | implemented | later | Dua gaya visual, pencahayaan siang-malam, dan performa adaptif. | [design](features/grafis-toon-aces/design.md) |
| Audio | implemented | later | BGM progresi akor per suasana dan SFX pooling. | [design](features/audio/design.md) |
| HUD Mobile | implemented | MVP | HUD landscape kontekstual dengan target sentuh besar dan floating joystick. | [design](features/hud-mobile/design.md) |
| Hadiah AFK Offline | implemented | later | Hadiah kembali bermain yang tidak menggantikan main aktif. | [design](features/afk-offline/design.md) |
| Daily, Achievement & Enchant | implemented | later | Alasan harian kembali dan progresi item jangka panjang. | [design](features/daily-achievement-enchant/design.md) |
| Multiplayer: Presence, Party & PvP | implemented | later | Pemain lain di map sama (polling 1,5 dtk), party maks 4 EXP share 30%, duel PvP sukarela HP terpisah tanpa kehilangan item. | [design](features/multiplayer-party-pvp/design.md) |
| Guild | implemented | later | Buat/gabung guild emblem emoji+warna, anggota, chat, donasi, bonus EXP level guild. | [design](features/guild/design.md) |
| Marketplace Pemain | implemented | later | Pasang/beli item antar pemain, server atomik anti-duplikasi, fee 5%. | [design](features/marketplace-pemain/design.md) |
| Housing | implemented | later | Plot rumah Desa Awal 20.000 gold, furnitur grid 6×6, kunjungi rumah. | [design](features/housing/design.md) |
| Mount | implemented | later | Serigala/banteng/naga, naik-turun, kecepatan ×1,6. | [design](features/mount/design.md) |
| Crafting (Pandai Besi) | implemented | later | Material kulit/besi/kristal, 8 resep, kualitas 60/30/9/1, server validasi. | [design](features/crafting/design.md) |
| Season Pass | implemented | later | Trek 30 tier poin aktivitas, klaim gratis, reset bulanan, cap server. | [design](features/season-pass/design.md) |
| Onboarding & Retensi 7 Hari | designed | later | Checklist pemain baru, misi mingguan, hadiah comeback. | [design](features/onboarding-retensi/design.md) |
| Akun, Cloud Save & Pemulihan | designed | later | Tautkan Google, reset kata sandi, konflik save antar perangkat. | [design](features/akun-cloud-save/design.md) |
| Server Permanen, Backup & Otoritatif | designed | later | Hosting tidak tidur, backup teruji restore, validasi combat bertahap. | [design](features/server-permanen-backup/design.md) |
| Live Ops, Analytics & Crash | designed | later | Funnel, crash opt-in, remote config, banner rotasi pity terbawa. | [design](features/liveops-analytics-crash/design.md) |
| Aksesibilitas & Lokalisasi | designed | later | Skala font, rarity ikon+label, kurangi gerak/kilatan, string ber-ID. | [design](features/aksesibilitas-lokalisasi/design.md) |
| Raid & World Boss Terjadwal | designed | later | Boss terjadwal 3x/hari, raid 4-8, lockout mingguan. | [design](features/raid-world-boss/design.md) |
| Menara Endless | designed | later | Run roguelike seeded, buff tiap 5 lantai, leaderboard musim. | [design](features/tower-endless/design.md) |
| Skill Tree & Awakening | designed | later | 2 cabang/job, awakening Lv40, respec adil. | [design](features/skill-tree-awakening/design.md) |
| Teman, Mail & Trade | designed | later | Friend list, whisper, mail hadiah, trade escrow atomik. | [design](features/teman-mail-trade/design.md) |
| Story Chapter & Cutscene | designed | later | Chapter lanjutan, cutscene skip-able, map baru per chapter. | [design](features/story-chapter-cutscene/design.md) |
| PvP Ranked | designed | later | MMR musim, normalisasi gear, anti-wintrade, hadiah kosmetik. | [design](features/pvp-ranked/design.md) |
| Guild War & Raid Guild | designed | later | Raid guild mingguan, war wilayah terjadwal. | [design](features/guild-war-raid/design.md) |
| Transmog, Fashion & Title | designed | later | Tampilan bebas stat, dye, title, emote, photo mode. | [design](features/transmog-fashion-title/design.md) |
| Auction House | designed | later | Bid/buyout, riwayat harga, pajak progresif anti-inflasi. | [design](features/auction-house/design.md) |
| QoL Preset & Auto-Path | designed | later | Preset equipment, auto-path, notifikasi opt-in maks 3/hari. | [design](features/qol-preset-autopath/design.md) |
| Monetisasi Etis Kosmetik | designed | later | Hanya kosmetik, tanpa power berbayar. | [design](features/monetisasi-kosmetik/design.md) |

## Milestones
1. **M1, core loop 3D:** karakter, combat, equipment, map tutorial · done v20–v24.
2. **M2, online adil:** save seketika, anti-cheat, GM, database resmi · done v16–v25.
3. **M3, hidup dan seimbang:** mesh cowok/cewek, balance audit, boss berpola, event, toon · done v27–v31.
4. **M4, uji rasa di HP:** joystick, toon, event, NPC dinilai Yahana di POCO F7 · done when: keluhan visual berikutnya tertutup satu versi.
5. **M5, sosial & roadmap tuntas:** mount, crafting, season pass, guild, marketplace, housing, multiplayer party/PvP · done v32 (menunggu uji HP + deploy server).
6. **M6, fondasi rilis & retensi:** onboarding 7 hari, akun/cloud save, server permanen + backup, live ops/analytics, aksesibilitas/lokalisasi · designed v33-docs, belum diimplementasikan.
7. **M7, endgame & sosial:** raid/world boss, tower endless, skill tree/awakening, teman/mail/trade, story chapter 2 · designed v33-docs.
8. **M8, kompetisi & ekspresi:** PvP ranked, guild war/raid, transmog/title, auction house, QoL lanjutan, monetisasi kosmetik · designed v33-docs.

## Decisions
| ID | Date | Decision | Alternatives considered | Why | Affects |
|---|---|---|---|---|---|
| D-001 | 2026-12-17 | Game 3D penuh, bukan 2D; inventory awal 50 + Item Mall | kamera 2D/3D pilihan | perintah Yahana | [hud-mobile](features/hud-mobile/design.md) |
| D-002 | 2026-12-18 | Map terpisah + warp portal, tutorial Desa Awal Lv1–10 | satu dunia menyatu | data map/monster harus berbeda per map | [map-warp](features/map-warp/design.md) |
| D-003 | 2026-12-18 | Save seketika + anti-rollback server | auto-save interval 15 detik | interval rentan eksploitasi disconnect (koreksi Yahana) | [save-online-anticheat](features/save-online-anticheat/design.md) |
| D-004 | 2026-12-18 | Damage ratio K=100, HP monster linear | damage subtractive, HP eksponensial | audit: imun Lv1–10, monster Lv50 HP 97 juta | [combat](features/combat/design.md) |
| D-005 | 2026-12-18 | Gacha tetap 10/90💎 hard pity 50 + soft pity | patch 100💎 pity 70 | patch lebih buruk untuk pemain | [gacha](features/gacha/design.md) |
| D-006 | 2026-12-18 | Update repo git pull/push saja | upload file per folder via browser | lebih cepat (perintah Yahana) | [save-online-anticheat](features/save-online-anticheat/design.md) |
| D-007 | 2026-12-18 | Semua 7 fitur roadmap sekaligus v32; mutasi ekonomi sosial otoritatif di server, offline degradasi anggun | rilis satu-satu | perintah Yahana "Buat semua sekaligus" | [multiplayer](features/multiplayer-party-pvp/design.md) |
| D-008 | 2026-12-19 | Fondasi rilis/retensi (M6) sebelum endgame baru (M7/M8) | tambah konten/endgame dulu | gap analysis v33: akun hilang, server tidur, tanpa analytics adalah risiko terbesar | [onboarding](features/onboarding-retensi/design.md) |
| D-009 | 2026-12-19 | Monetisasi hanya kosmetik, tanpa power berbayar | jual stat/equipment/permata power | pilar progresi adil dan transparan | [monetisasi](features/monetisasi-kosmetik/design.md) |
| D-011 | 2026-12-19 | Redesign visual v33 ala Seal Online didahulukan dari M6–M8: chibi, pastel, monster imut, equip fashion oversized, UI pastel, Toon default | kerjakan M6 fondasi rilis dulu | perintah Yahana: "Saya pentingkan dulu lebih ke design, Map, karakter, monster, tampilan equip. Saya ingin game ini seperti seal online" | [grafis](features/grafis-toon-aces/design.md) |
| D-010 | 2026-12-19 | Play Store hanya setelah server permanen + akun Google + signing resmi | rilis store sekarang | server tidur berisiko ulasan buruk dan kehilangan pemain | [server permanen](features/server-permanen-backup/design.md) |

## Open questions
- **Assumptions to confirm:** rasa floating joystick, mode Toon, event dunia, NPC baru, posisi duduk mount, ukuran housing, dan panel Sosial di HP belum dinilai Yahana.
- **Risks:** server Codespaces tidur saat idle ±1,5 jam (bangunkan + verifikasi health); presence/party/PvP in-memory hilang saat server restart; anti-cheat client tidak penuh tanpa server otoritatif penuh; Play Store belum diputuskan (signing key resmi).
- **Gap analysis v33:** 16 fitur designed ditambah (lihat [GAP-ANALYSIS-v33](GAP-ANALYSIS-v33.md)); belum ada yang diimplementasikan. Keputusan Yahana yang dibutuhkan: biaya hosting permanen, jadwal world boss, nama awakening job ketiga, dan apakah monetisasi kosmetik diinginkan.

## Change log
**34.0 (2026-12-19):** karakter diganti KayKit Adventurers CC0 chibi asli (Knight/Rogue/Mage/Rogue_Hooded) — skala paksa kepala ×1,55 + rambut tempelan v33 dihapus karena terlihat aneh (keluhan Yahana); prop bawaan disembunyikan, NPC selaras, hero Quaternius dihapus. Detail [CHANGELOG-v34](CHANGELOG-v34-karakter-chibi.md).
**33.0-seal (2026-12-19):** redesign visual ala Seal Online — karakter/NPC/remote chibi (kepala ×1,55) + rambut anime, palet pastel 8 map + sakura/jamur raksasa/pelangi/bunting/air mancur, monster chibi imut berhati melayang, equipment fashion oversized (senjata Legendary, sayap bentang ±3,75, partikel 44), UI/HUD pastel membulat, Toon jadi default gaya Seal (migrasi sekali, Realistis tetap pilihan). ID/stat/balance/save/server tidak berubah. Detail [CHANGELOG-v33-seal-visual](CHANGELOG-v33-seal-visual.md).
**33.0-docs (2026-12-19):** gap analysis skill gamedev — 16 fitur designed baru (M6 fondasi rilis/retensi, M7 endgame/sosial, M8 kompetisi/ekspresi), keputusan D-008 s.d. D-010, [GAP-ANALYSIS-v33](GAP-ANALYSIS-v33.md). Belum implementasi gameplay.
**32.0 (2026-12-18):** semua fitur roadmap sekaligus — mount, crafting, season pass, guild, marketplace pemain, housing, multiplayer presence/party/PvP; panel 🌐 Sosial; server endpoint social + database social.json; GDD 7 fitur idea → implemented. Detail [CHANGELOG-v32](CHANGELOG-v32.md).
**31.0 (2026-12-18):** dialog bercabang, mode Toon, event dunia, ekonomi seimbang, GDD ringkas.
**Docs (2026-12-18):** GDD lengkap dimigrasikan ke layout skill game-docs (GDD + features/ + ARCHITECTURE), angka dari kode v31.
