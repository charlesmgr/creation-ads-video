#!/bin/bash
# scripts/master.sh <entrée.mp4> <sortie.mp4> [cible en LUFS, −16,5 par défaut]
# Mastering du son, repris de kit/master.sh des lots d'ads ; l'image est copiée telle quelle :
#  1. le son est extrait tel quel : plus de loudnorm en mode dynamique (il faisait varier le gain dans le temps,
#     9 à 24 LU d'écart entre les phrases d'une voix régulière) ;
#  2. un gain fixe, mesuré, ramène l'intensité intégrée à la cible ;
#  3. limiteur, silence ajouté jusqu'à la dernière image (jamais -shortest, qui rogne la fin), AAC 192k 48 kHz ;
#     la crête vraie est remesurée sur le MP4 final et le limiteur abaissé tant qu'elle dépasse −1,5 dBTP.
# Sans piste son : simple copie avec faststart.
I=$1; O=$2; TGT=${3:--16.5}
if [ -z "$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$I")" ]; then
  ffmpeg -v error -y -i "$I" -c copy -movflags +faststart "$O" && echo "sans son : copié tel quel"; exit $?
fi
TMP="${O%.mp4}.master.wav"
meas() { ffmpeg -hide_banner -nostats -i "$1" -vn -af loudnorm=I=-16:TP=-2:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p'; }
field() { python3 -c 'import json,sys; print(json.loads(sys.stdin.read())[sys.argv[1]])' "$1"; }
J=$(meas "$I")
M="measured_I=$(field input_i <<< "$J"):measured_TP=$(field input_tp <<< "$J"):measured_LRA=$(field input_lra <<< "$J"):measured_thresh=$(field input_thresh <<< "$J"):offset=$(field target_offset <<< "$J")" || { echo "ÉCHEC mesure $I"; exit 1; }
ffmpeg -v error -y -i "$I" -vn -af "aresample=48000" -c:a pcm_s24le "$TMP" || { echo "ÉCHEC extraction du son $I"; exit 1; }
G=$(python3 -c "print(round($TGT - ($(field input_i <<< "$(meas "$TMP")")), 2))")
LIM=0.708
VD=$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 "$I")
for try in 1 2 3 4; do
  ffmpeg -v error -y -i "$I" -i "$TMP" -map 0:v:0 -map 1:a:0 -c:v copy \
    -af "volume=${G}dB,alimiter=limit=$LIM:attack=2:release=40:level=disabled,apad=whole_dur=$VD" \
    -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$O" || { echo "ÉCHEC encodage $O"; rm -f "$TMP"; exit 1; }
  TP=$(field input_tp <<< "$(meas "$O")")
  python3 -c "import sys; sys.exit(0 if float('$TP') <= -1.5 else 1)" && break
  LIM=$(python3 -c "print(round($LIM * 10 ** ((-1.7 - ($TP)) / 20), 4))")
done
rm -f "$TMP"
