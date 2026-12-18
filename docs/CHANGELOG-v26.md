# Arcadia RPG v26 — Paket Peningkatan Visual, Gameplay & Performa

## Visual
- **Hemisphere light**: gradien cahaya langit/tanah mengikuti siang-malam dan warna tiap map, sehingga model tidak lagi tampak datar. Ambient diturunkan sedikit agar tidak terlalu terang.
- **Vignette** halus di tepi layar + **peringatan HP rendah** (tepi layar berdenyut merah saat HP < 30%).
- **Cincin target** di kaki musuh yang dibidik (kuning; oranye untuk boss; merah berkedip saat musuh menyiapkan serangan).

## Gameplay feel
- **Kamera mulus** di tanjakan/turunan (tinggi tanah kamera dihaluskan).
- **Loot magnet**: item dalam radius 8 tertarik ke pemain dan otomatis terambil (tidak aktif saat tas penuh, agar tidak spam pesan).

## Performa (HP Android)
- **Resolusi adaptif**: bila rata-rata frame > 24 ms, pixel ratio turun bertahap (min 0.7); naik lagi bila stabil. Batas atas mengikuti preset grafis. Matikan dengan `SETTINGS.adaptive=false`.
- Hilang alokasi per frame di siklus siang-malam (warna langit/kabut/matahari/lentera dipakai ulang, bukan `new THREE.Color` tiap frame).
- Efek partikel/cincin/pilar: **geometri & material kini di-dispose** (sebelumnya bocor memori GPU), batas 48 semburan aktif, tanpa salinan array tiap frame.
- `powerPreference:'high-performance'` pada renderer.
- Android: mode imersif penuh, WebView di-pause saat aplikasi di latar belakang.

## Perbaikan
- `server/test/smoke.js`: tes memakai slot lama `Weapon`; kini `WeaponR` → **15/15 lulus**.

## Belum dikerjakan (saran berikutnya)
Toon shading/tone mapping (perlu uji visual di perangkat), pooling partikel penuh, floating joystick, siluet x-ray, ritual gacha 3D, AFK reward offline.
