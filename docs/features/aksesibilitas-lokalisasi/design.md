# Aksesibilitas & Lokalisasi

**Status:** designed · **Updated:** 2026-12-19 · [GDD](../../GDD.md)

Lebih banyak pemain bisa membaca dan bermain nyaman. Melayani pilar terlihat sungguhan dan santai.

## Rules
1. Skala UI/font 90/100/115/130% tanpa panel meluber; target sentuh tetap >=48px.
2. Rarity dibedakan warna + bentuk ikon + label teks (bukan warna saja); mode buta warna deuteranopia/protanopia.
3. Kurangi gerak: matikan shake, vignette denyut, kilatan gacha; kurangi partikel terpisah dari preset grafis.
4. Subtitle dialog + nama pembicara; volume BGM/SFX/dialog terpisah.
5. Semua string UI ber-ID lokalisasi; Bahasa Indonesia default, Inggris menyusul tanpa ubah layout.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Skala font maks | 130 | % | panel meluber |
| Target sentuh min | 48 | px | uji HP |
| String ber-ID | 100 | % UI | string hardcoded tersisa |

## Edge cases
- Font besar + landscape kecil: panel scroll, bukan terpotong.
- Mode kurangi kilatan tetap menampilkan rarity lewat ikon.

## Interactions
- [HUD Mobile](../hud-mobile/design.md)
- [Audio](../audio/design.md)
- [Dialog NPC](../dialog-npc/design.md)

## Open questions
- [ASSUMPTION] Inggris prioritas kedua setelah retensi Indonesia terbukti.

## History
- 2026-12-19: designed dari gap analysis v33 (belum diimplementasikan).
