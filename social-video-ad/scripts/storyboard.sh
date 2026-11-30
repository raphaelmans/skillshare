#!/bin/sh
# Four stills in a 2x2 grid, for the Notion post page (the video itself is usually too big to attach).
#   storyboard.sh <video.mp4> <out.jpg> <t1> <t2> <t3> <t4>
set -e
[ $# -eq 6 ] || { echo "usage: storyboard.sh <video> <out.jpg> t1 t2 t3 t4" >&2; exit 2; }
T=$(mktemp -d); i=0
for t in "$3" "$4" "$5" "$6"; do i=$((i+1)); ffmpeg -nostdin -v error -y -ss "$t" -i "$1" -frames:v 1 -vf scale=960:-2 "$T/$i.png"; done
ffmpeg -nostdin -v error -y -i "$T/1.png" -i "$T/2.png" -i "$T/3.png" -i "$T/4.png" \
  -filter_complex "[0][1]hstack[t];[2][3]hstack[b];[t][b]vstack" -q:v 3 "$2"
rm -rf "$T"; echo "storyboard -> $2"
