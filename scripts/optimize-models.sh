#!/usr/bin/env bash
# PERINGATAN (adaptasi patch optimasi): hasil Draco butuh DRACOLoader decoder
# di client. Game saat ini belum meng-embed decoder, jadi JANGAN ganti
# www/models produksi dengan hasil script ini sebelum decoder terpasang dan
# terbukti termuat. Output models_optimized hanya percobaan.
set -euo pipefail

INPUT_DIR="www/models"
OUTPUT_DIR="www/models_optimized"
mkdir -p "$OUTPUT_DIR"

echo "Mengoptimalkan file .glb dari $INPUT_DIR ke $OUTPUT_DIR..."

for file in "$INPUT_DIR"/*.glb; do
  filename=$(basename "$file")
  out="$OUTPUT_DIR/$filename"
  echo "-> Memproses $filename..."
  npx --yes @gltf-transform/cli optimize "$file" "$out" \
    --compress draco \
    --texture-compress webp \
    --texture-size 1024 \
    --simplify false
done

echo "Selesai! Cek perbandingan ukuran:"
du -sh "$INPUT_DIR" "$OUTPUT_DIR"
