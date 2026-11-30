#!/usr/bin/env python3
"""Generate the music bed with ElevenLabs Music -> audio/music.mp3.

  music.py ad.json [--force]

Costs credits (about 2,000 for 52 s on the first run), so it refuses to overwrite without --force.
"""
import sys
from _el import req, load

cfg, A = load([a for a in sys.argv[1:] if not a.startswith("--")][0])
m = cfg["music"]
out = A / "music.mp3"
if out.exists() and "--force" not in sys.argv:
    sys.exit(f"{out} exists. Reuse it, or pass --force to pay for a new one.")
out.write_bytes(req("POST", "music?output_format=mp3_44100_128",
                    {"prompt": m["prompt"], "music_length_ms": int(m["length_s"] * 1000), "force_instrumental": True}))
print("music ->", out)
