#!/usr/bin/env bash
# Rendert den Imagefilm vollständig: bash tools/film/film.sh
# Ergebnis in tools/film/abgabe/: Film ohne Ton und Film mit Ton-Skizze. Dauer auf vier Kernen rund zehn Minuten.
# Zum Testen nur den Anfang: FILM_BIS=45 bash tools/film/film.sh
set -euo pipefail
cd "$(dirname "$0")"
PORT="${FILM_PORT:-8963}"; export FILM_URL="http://localhost:$PORT/film.html"; export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
node build.mjs
python3 -m http.server "$PORT" --directory www >/dev/null 2>&1 & SERVER=$!
trap 'kill $SERVER 2>/dev/null || true' EXIT
sleep 1
mkdir -p voll abgabe ton
node dreh.js voll 1 0 3 0 "${FILM_BIS:-}" & A=$!
node dreh.js voll 1 1 3 0 "${FILM_BIS:-}" & B=$!
node dreh.js voll 1 2 3 0 "${FILM_BIS:-}" & C=$!
wait $A $B $C
# Leichtes Korn gegen Stufen in dunklen Verläufen; Farben nach BT.709, damit das Violett stimmt
ffmpeg -hide_banner -loglevel error -y -framerate 30 -i voll/%05d.png \
  -vf "noise=alls=2:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset slow -crf 17 -aq-mode 3 -profile:v high -level 4.1 -g 60 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -an -movflags +faststart abgabe/the-gap-lab-imagefilm.mp4
python3 ton.py ton/skizze.wav
ffmpeg -hide_banner -loglevel error -y -i abgabe/the-gap-lab-imagefilm.mp4 -i ton/skizze.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart abgabe/the-gap-lab-imagefilm-mit-ton-skizze.mp4
ls -la abgabe
