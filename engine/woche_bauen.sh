#!/bin/bash
# woche_bauen.sh 15 16 ... : baut die Filme (zwei gleichzeitig) und je einen Kontrollbogen
cd "$(dirname "$0")/.."
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'd=woche/{}; python3 engine/pixabay_film.py $d/spec.json > $d/log 2>&1; r=$?; [ $r = 0 ] && ffmpeg -y -loglevel error -i $d/*_film.mp4 -vf "fps=0.5,scale=200:-1,tile=14x1" -frames:v 1 $d/sheet.png; echo "{} rc=$r"'
echo ALLE FERTIG
