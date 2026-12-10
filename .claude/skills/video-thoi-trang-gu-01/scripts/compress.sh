#!/usr/bin/env bash
# Nén video xuất từ CapCut sang H.264, tạo file <tên>-compressed.mp4 cạnh bản gốc (không ghi đè).
set -euo pipefail
in="$1"
out="${in%.*}-compressed.mp4"
ffmpeg -v error -n -i "$in" -c:v libx264 -preset slow -crf 23 -maxrate 3500k -bufsize 7000k \
  -pix_fmt yuv420p -profile:v high -c:a aac -b:a 128k -movflags +faststart "$out"
ls -lh "$in" "$out"
