# Arcadia RPG: Retakan Segel Arcadia — Game Design Document

**Version:** 31.0 · **Updated:** 2026-12-18 · [Features](#feature-index) · [Decisions](#decisions) · [Change log](#change-log) · [Architecture](ARCHITECTURE.md)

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
| References | RPG mobile auto-quest; equipment slot pakaian; gacha pity transparan |

## Pillars
1. **Terlihat seperti game 3D sungguhan.** Mesh beranimasi, equipment berbentuk dan mengikuti gerakan; bukan tempelan warna. Menolak primitif dan silinder membungkus badan.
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
| Multiplayer Party/PvP | idea | later | Party co-op dan PvP; butuh server otoritatif, belum ada. | — |
| Guild | idea | later | Guild pemain dengan chat dan donasi; menunggu multiplayer. | — |
| Marketplace Pemain | idea | later | Jual-beli item antar pemain; butuh ekonomi server otoritatif anti-duplikasi. | — |
| Housing | idea | later | Rumah pemain yang bisa didekorasi. | — |
| Mount | idea | later | Tunggangan untuk perjalanan antar map lebih cepat. | — |
| Crafting | idea | later | Racik equipment dari material monster. | — |
| Season Pass | idea | later | Trek hadiah musiman dari misi harian/mingguan. | — |

## Milestones
1. **M1, core loop 3D:** karakter, combat, equipment, map tutorial · done v20–v24.
2. **M2, online adil:** save seketika, anti-cheat, GM, database resmi · done v16–v25.
3. **M3, hidup dan seimbang:** mesh cowok/cewek, balance audit, boss berpola, event, toon · done v27–v31.
4. **M4, uji rasa di HP:** joystick, toon, event, NPC dinilai Yahana di POCO F7 · done when: keluhan visual berikutnya tertutup satu versi.

## Decisions
| ID | Date | Decision | Alternatives considered | Why | Affects |
|---|---|---|---|---|---|
| D-001 | 2026-12-17 | Game 3D penuh, bukan 2D; inventory awal 50 + Item Mall | kamera 2D/3D pilihan | perintah Yahana | [hud-mobile](features/hud-mobile/design.md) |
| D-002 | 2026-12-18 | Map terpisah + warp portal, tutorial Desa Awal Lv1–10 | satu dunia menyatu | data map/monster harus berbeda per map | [map-warp](features/map-warp/design.md) |
| D-003 | 2026-12-18 | Save seketika + anti-rollback server | auto-save interval 15 detik | interval rentan eksploitasi disconnect (koreksi Yahana) | [save-online-anticheat](features/save-online-anticheat/design.md) |
| D-004 | 2026-12-18 | Damage ratio K=100, HP monster linear | damage subtractive, HP eksponensial | audit: imun Lv1–10, monster Lv50 HP 97 juta | [combat](features/combat/design.md) |
| D-005 | 2026-12-18 | Gacha tetap 10/90💎 hard pity 50 + soft pity | patch 100💎 pity 70 | patch lebih buruk untuk pemain | [gacha](features/gacha/design.md) |
| D-006 | 2026-12-18 | Update repo git pull/push saja | upload file per folder via browser | lebih cepat (perintah Yahana) | [save-online-anticheat](features/save-online-anticheat/design.md) |

## Open questions
- **Assumptions to confirm:** rasa floating joystick, mode Toon, event dunia, dan NPC baru di HP belum dinilai Yahana.
- **Risks:** server Codespaces tidur saat idle ±1,5 jam (bangunkan + verifikasi health); anti-cheat client tidak penuh tanpa server otoritatif; Play Store belum diputuskan (signing key resmi).

## Change log
**31.0 (2026-12-18):** dialog bercabang, mode Toon, event dunia, ekonomi seimbang, GDD ringkas.
**Docs (2026-12-18):** GDD lengkap dimigrasikan ke layout skill game-docs (GDD + features/ + ARCHITECTURE), angka dari kode v31.
