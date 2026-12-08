#!/bin/bash
# Uso: bash catalogoflash/tools/build.sh <nombre> [preview]
# preview -> proyectos/<nombre>/sheet.jpg ; sin preview -> videos/catalogoflash-<nombre>.mp4
set -e
N="$1"; CF="$(cd "$(dirname "$0")/.." && pwd)"; P="$CF/proyectos/$N"; R="$(cd "$CF/.." && pwd)"
[ -f "$P/durs.json" ] || python3 "$CF/tools/voice.py" "$N"
if [ "$2" = "preview" ]; then python3 "$CF/tools/render.py" "$N" preview; exit 0; fi
rm -rf "$P/frames"; python3 "$CF/tools/render.py" "$N" full
python3 "$CF/tools/mix.py" "$N"
ffmpeg -y -loglevel error -framerate 30 -i "$P/frames/%05d.jpg" -i "$P/audio.wav" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -r 30 -c:a aac -b:a 160k -shortest -movflags +faststart "$R/videos/catalogoflash-$N.mp4"
rm -rf "$P/frames" "$P/_f.png" "$P/audio.wav" "$P"/l*.wav
ffprobe -v error -show_entries format=duration,size -of compact "$R/videos/catalogoflash-$N.mp4"
