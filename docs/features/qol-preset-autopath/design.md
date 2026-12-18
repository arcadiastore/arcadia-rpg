# QoL: Preset, Auto-Path & Notifikasi

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

Sesi pendek terasa ringan. Melayani pilar santai tapi hidup.

## Rules
1. Preset equipment+skill 3 slot, ganti di luar combat, validasi item masih dimiliki.
2. Auto-path ke tujuan quest/NPC memakai waypoint map; berhenti saat combat, tidak menembus collider.
3. Skip cutscene/dialog yang sudah dilihat; kecepatan teks dialog.
4. Push notification opt-in: world boss, mail, guild war, AFK penuh; maks 3/hari, jam tenang.
5. Tombol klaim semua hadiah harian/season/mail sistem.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Preset | 3 | slot | pemakaian preset |
| Push maks | 3 | /hari | opt-out rate |
| Auto-path gagal | <2 | % tujuan | stuck report |

## Edge cases
- Preset item terjual: slot kosong ditandai, tidak error.
- Auto-path saat mount: turun bila jalur sempit.

## Interactions
- [HUD Mobile](../hud-mobile/design.md)
- [Auto Quest & Hunt](../auto-quest-hunt/design.md)
- [Equipment](../equipment-slot/design.md)

## Open questions
- [ASSUMPTION] Push perlu izin Android + layanan; mulai dari pengingat dalam game.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
