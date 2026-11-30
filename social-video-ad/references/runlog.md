# Run log

One line per ad, newest first: date · what · credits · what went wrong and the fix.

- 2026-11-30 · Anchorpoint Builders, furnished fly-through → 62 s landscape ad, Taglish VO ("Pinay"), music, opening and closing cards · about 2,850 credits (2 full takes, 1 retake, 1 music track of about 2,080) · First cut was plain ffmpeg with no cards; rebuilt in Hyperframes. Fixes now in the scripts: ffmpeg hang without `-nostdin`, mix 2.4 s short, "A" of "Anchorpoint" clipped by timestamp cuts, Hyperframes audio 2.5 dB hot. Fixes now in the references: "sala" → "living room", stability 0.5 for a natural voice, 192 kbps refused on Starter. Still open: 9:16 cut, short cut, burned-in captions.
