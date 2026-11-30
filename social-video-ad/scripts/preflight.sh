#!/bin/sh
# What this machine has for the job. Run first:  with-key.sh preflight.sh [footage.mp4]
ok() { printf '  ok    %s\n' "$1"; }; no() { printf '  MISS  %s\n' "$1"; }
for c in ffmpeg ffprobe python3 npx; do command -v $c >/dev/null && ok "$c" || no "$c"; done
command -v whisper-cli >/dev/null && ok "whisper-cli" || no "whisper-cli (transcript check will be skipped)"
M="$HOME/.cache/hyperframes/whisper/models/ggml-small.en.bin"; [ -f "$M" ] && ok "whisper model (English only)" || no "whisper model at $M"
if [ -n "$ELEVENLABS_API_KEY" ]; then
  python3 -c "
import sys; sys.path.insert(0, '$(dirname "$0")')
from _el import credits_left
left, tier = credits_left(); print(f'  ok    ElevenLabs key works: {left} credits left ({tier} plan)')
print('        rough costs: 1 credit per voiceover character (a 60 s script is ~600); music ~2,000 per track')"
else no "ELEVENLABS_API_KEY (run this through with-key.sh)"; fi
[ -n "$1" ] && { echo "  footage:"; ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of compact "$1" | sed 's/^/        /'; }
exit 0
