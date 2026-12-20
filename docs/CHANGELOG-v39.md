# v39.0 — Hero cowok dari foto Yahana (20 Des 2026)

Yahana menyetujui rigging hero cowok ("Setuju coba jalankan").

- `www/models/hero_cowok.glb` diganti model hasil pipeline foto:
  shape Colab (checkpoint cowok) + tekstur bake 4 arah v4
  (depan foto asli, belakang/samping referensi Gemini, UV xatlas
  2048) + desimasi per-chart 208.968 -> 41.843 face + rig 19 joint
  + 8 animasi (Idle/Walk/Run/Attack/Jump/Hit/Death/Cheer).
  QC intake LOLOS sebelum integrasi.
- Tinggi model 1,97 ~ hero lama 1,99, skala HERO_MODELS 0,95
  dipertahankan. Cewek tetap model v38, gaya Penyihir tetap KayKit.
- Equip per slot mengikuti bone: alias baru forearm/thigh/shin
  untuk lowerarm/upperleg/lowerleg, handslot jatuh ke hand.r/l,
  Hat->head, Wings/Acc->chest/hand.r seperti sebelumnya.
- Animasi dipetakan state machine lewat SYN playAnim
  (Walking_A->Walk, Running_A->Run, chop->Attack,
  Jump_Full_Short->Jump, Hit_A->Hit, Death_A->Death, Cheer langsung).
- Smoke `work/smoke_v39.js`, server tidak berubah.
- Belum teruji visual di HP Yahana; sarung tangan besar terlihat
  memanjang saat lengan terangkat penuh (bentuk bind pose).
