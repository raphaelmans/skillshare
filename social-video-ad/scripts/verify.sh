#!/bin/sh
# Check a finished ad: lengths, loudness, and a timed transcript of the voiceover.
#   verify.sh <video.mp4> [whisper ggml model]
# The transcript proves WHEN each line starts and that English words (brand name, offer) are whole.
# The default model is English-only: it garbles Tagalog, so a human still has to listen.
set -e
F="$1"; M="${2:-$HOME/.cache/hyperframes/whisper/models/ggml-small.en.bin}"
ffprobe -v error -show_entries stream=codec_type,duration,width,height -of compact "$F"
ffmpeg -nostdin -i "$F" -af ebur128=peak=true -f null - 2>&1 | grep -A14 Summary | grep -E " I:| Peak:"
if command -v whisper-cli >/dev/null && [ -f "$M" ]; then
  T=$(mktemp -d); ffmpeg -nostdin -v error -y -i "$F" -ar 16000 -ac 1 "$T/a.wav"
  whisper-cli -m "$M" -f "$T/a.wav" -np 2>/dev/null | grep -v '^$'; rm -rf "$T"
else
  echo "no whisper-cli or model at $M: transcript check skipped"
fi
