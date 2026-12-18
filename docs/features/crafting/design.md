# Crafting (Pandai Besi)

**Status:** implemented · **Updated:** 2026-12-18 · [GDD](../../GDD.md) · [Implementation](implementation.md) · [Testing](testing.md)

Racik equipment dan consumable dari material drop monster.

## Rules
1. Material drop: beast → kulit 45%, humanoid/golem → besi 40%, blob → kristal 30%, boss → kristal 2–4.
2. 8 resep di tab Craft panel Sosial: Potion ×3, Elixir, Scroll, Pedang Besi, Plat Baja, Helm Besi, Sepatu Bot Kulit, Cincin Kristal; biaya material+gold persis `server/data/social.json`.
3. Kualitas equipment hasil craft: Common 60%, Rare 30%, Epic 9%, Legendary 1%; level item = level pemain.
4. Offline craft lokal; online server yang roll kualitas dan mengonsumsi material/gold (POST /api/craft) setelah flush save, client mengadopsi save server.

## Numbers
| Name | Value | Unit | What to watch in playtests |
|---|---|---|---|
| Kualitas craft | 60/30/9/1 | % C/R/E/L | rollCraftRarity |
| Resep | 8 | resep | social.json |

## History
- 2026-12-18: diimplementasikan v32 atas perintah Yahana "Buat semua sekaligus" (semua fitur roadmap GDD sekaligus); sebelumnya status idea.
