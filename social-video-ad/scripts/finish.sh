#!/bin/sh
# Put the mastered mix back on a Hyperframes render and check the result.
#   finish.sh <render.mp4> <audio/mix.wav> <out.mp4>
# Hyperframes' own audio pass came out ~2.5 dB louder than the mix (-11.9 vs -14 LUFS), so the
# picture is kept and the audio replaced. Fails if picture and sound differ by more than 0.2 s.
set -e
[ $# -eq 3 ] || { echo "usage: finish.sh <render.mp4> <mix.wav> <out.mp4>" >&2; exit 2; }
ffmpeg -nostdin -y -v error -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$3"
V=$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 "$3")
A=$(ffprobe -v error -select_streams a:0 -show_entries stream=duration -of csv=p=0 "$3")
echo "picture ${V}s, sound ${A}s"
ffmpeg -nostdin -i "$3" -af ebur128=peak=true -f null - 2>&1 | grep -A14 Summary | grep -E " I:| Peak:"
awk -v v="$V" -v a="$A" 'BEGIN{d=v-a; if(d<0)d=-d; if(d>0.2){print "FAIL: picture and sound lengths differ by " d "s"; exit 1}}'
