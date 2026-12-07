#!/bin/bash
# Uso: tools/build.sh <nombre> [preview]
# preview: solo hoja de prueba (proyectos/<nombre>/sheet.jpg). Sin preview: render completo -> videos/<nombre>.mp4
set -e
N="$1"; R="$(cd "$(dirname "$0")/.." && pwd)"; P="$R/proyectos/$N"; E="$R/engine"
[ -f "$P/durs.json" ] || python3 "$R/tools/voice.py" "$N"
python3 "$E/viral.py" "$N" preview
[ "$2" = "preview" ] && { echo "preview: $P/sheet.jpg"; exit 0; }
cd "$P"; rm -f scene*.mp4
(python3 "$E/viral.py" "$N" 0 3 6 & python3 "$E/viral.py" "$N" 1 4 & python3 "$E/viral.py" "$N" 2 5 & wait)
for i in 0 1 2 3 4 5 6; do [ -s "scene$i.mp4" ] || { echo "falta scene$i"; exit 1; }; done
python3 "$E/mix_v.py" "$N"
for i in 0 1 2 3 4 5 6; do echo "file 'scene$i.mp4'"; done > list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy raw.mp4
ffmpeg -y -loglevel error -i raw.mp4 -i audio.wav -filter_complex "[0:v]format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0.04 1/0.85',gblur=sigma=22[g];[a][g]blend=all_mode=screen:all_opacity=0.4,eq=contrast=1.05:saturation=1.08,vignette=angle=PI/5.5,noise=alls=4:allf=t+u,format=yuv420p[v]" -map "[v]" -map 1:a -c:v libx264 -crf 21 -preset veryfast -r 30 -c:a aac -b:a 160k -shortest -movflags +faststart "$R/videos/$N.mp4.tmp.mp4"
mv "$R/videos/$N.mp4.tmp.mp4" "$R/videos/$N.mp4"
rm -f scene*.mp4 raw.mp4 audio.wav list.txt l*.wav
ffprobe -v error -show_entries format=duration,size -of compact "$R/videos/$N.mp4"
