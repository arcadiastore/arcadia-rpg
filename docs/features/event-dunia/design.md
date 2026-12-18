# Event Dunia

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Event terjadwal deterministik per map yang memberi alasan kembali.

## Rules
1. Event harian bergilir: Aether Sunday (dust 3×), Gold Rush (gold 2×), Boss Invasion (Jenderal Miasma, hadiah Epic), EXP Surge (+50%).
2. Event procedural seeded (tanggal + slot 30 menit + map): Gerombolan Langka (5 monster EXP/gold ×3 + bonus), Hujan Meteor Aether (gold/dust/3💎), Pedagang Keliling (dialog → Item Mall).
3. Jadwal event procedural: pertama ~70–130 dtk, lalu tiap 150–240 dtk, durasi 120 dtk; pengumuman + bintang minimap + baris questbox.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Durasi event procedural | 120 | detik | seeded RNG |
| Gerombolan langka | 5 monster, EXP/gold ×3 | — | bonus selesai |
| EXP Surge | +50% | EXP | event harian |

## History
- 2026-12-18: dimigrasikan dari GDD ringkas v31 ke layout skill game-docs; angka dibaca dari kode v31. Keputusan: Seeded RNG agar event sama untuk semua pemain pada slot waktu yang sama tanpa server otoritatif.
