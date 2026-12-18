'use strict';
const path = require('path');
module.exports = {
  PORT: process.env.PORT || 8787,
  HOST: process.env.HOST || '0.0.0.0',
  GM_ID: (process.env.GM_ID || '').trim(),
  GM_PASSWORD: process.env.GM_PASSWORD || '',
  TOKEN_TTL_MS: 30 * 24 * 60 * 60 * 1000,
  MAX_BODY: 2 * 1024 * 1024,
  DB_DIR: process.env.DB_DIR || path.join(__dirname, 'db'),
  LEGACY_DATA_FILE: process.env.DATA_FILE || path.join(__dirname, 'data.json'),
  // Rate limit sederhana per IP (anti spam/brute-force)
  RATE: { windowMs: 60000, max: 240, authMax: 30 },
  // Batas validasi save
  LIMITS: { levelMax: 99, invMax: 500, plusMax: 5 },
};
