#!/bin/bash
# Muxes the 9:00 episode and cuts the 5 TikTok parts (2:00 ×4 + 1:00).
set -e; cd "$(dirname "$0")/../diff"
ffmpeg -hide_banner -loglevel error -y -i ep1full_silent.mp4 -i ../video/audio/ep1full_mix.wav -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-14:TP=-1.0:LRA=11" -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart ep1full_youtube.mp4
i=1; for r in "0 120" "120 120" "240 120" "360 120" "480 60"; do set -- $r
  ffmpeg -hide_banner -loglevel error -y -ss $1 -t $2 -i ep1full_youtube.mp4 -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p \
    -c:a aac -b:a 192k -af "afade=t=in:d=0.15,afade=t=out:st=$(($2-1)):d=1" -movflags +faststart ep1full_tiktok_part$i.mp4; i=$((i+1)); done
ls -la ep1full_youtube.mp4 ep1full_tiktok_part*.mp4
