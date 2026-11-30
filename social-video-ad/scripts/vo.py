#!/usr/bin/env python3
"""Generate the voiceover with ElevenLabs.

  vo.py ad.json              one take of every line  -> audio/take.mp3 + audio/segments.json
  vo.py ad.json --line ID    redo one line           -> audio/retake-ID.mp3 + .json
  add --dry-run to see the character cost and credits left without spending any.

One take for the whole script keeps the voice consistent between lines; a retake fixes one line cheaply.
A new full take moves the previous take and its retakes to audio/old-N/.
"""
import base64, json, sys
from _el import req, credits_left, load

args = [a for a in sys.argv[1:] if not a.startswith("--")]
dry = "--dry-run" in sys.argv
line_id = sys.argv[sys.argv.index("--line") + 1] if "--line" in sys.argv else None
if line_id: args.remove(line_id)
cfg, A = load(args[0])
voice = cfg["voice"]

def tts(text):
    body = {"text": text, "model_id": voice.get("model", "eleven_v3"),
            "voice_settings": {"stability": voice.get("stability", 0.5),
                               "similarity_boost": voice.get("similarity", 0.8), "use_speaker_boost": True}}
    # Starter plan: mp3_44100_128 is the best allowed format (192 returns 403).
    d = json.loads(req("POST", f"text-to-speech/{voice['id']}/with-timestamps?output_format=mp3_44100_128", body))
    return base64.b64decode(d["audio_base64"]), d["alignment"]

def voiced_start(text):
    """Index of the first spoken character (skips a leading [audio tag] and spaces)."""
    k = text.index("]") + 1 if text.startswith("[") else 0
    while text[k] == " ":
        k += 1
    return k

lines = cfg["lines"]
if line_id:
    todo = [l for l in lines if l["id"] == line_id]
    if not todo: sys.exit(f"no line with id {line_id}")
    text = todo[0]["text"]
else:
    text = " ".join(l["text"] for l in lines)

left, tier = credits_left()
print(f"{len(text)} characters to generate; {left} credits left ({tier} plan)")
if dry: sys.exit(0)
if len(text) > left: sys.exit("Not enough credits. Shorten the script or redo single lines.")

audio, al = tts(text)
starts, ends = al["character_start_times_seconds"], al["character_end_times_seconds"]
if line_id:
    (A / f"retake-{line_id}.mp3").write_bytes(audio)
    json.dump({"id": line_id, "text": text, "length": ends[len(text) - 1]}, open(A / f"retake-{line_id}.json", "w"), indent=1)
    print(f"retake {line_id}: {ends[len(text) - 1]:.2f}s  -> run mix.py")
else:
    old = [p for p in A.iterdir() if p.name.startswith(("take", "segments", "retake-"))]
    if old:
        n = 1
        while (A / f"old-{n}").exists(): n += 1
        (A / f"old-{n}").mkdir()
        for p in old: p.rename(A / f"old-{n}" / p.name)
        print(f"previous take moved to audio/old-{n}/")
    (A / "take.mp3").write_bytes(audio)
    segs, pos = [], 0
    for l in lines:
        i = text.index(l["text"], pos); j = i + len(l["text"]); pos = j
        segs.append({"id": l["id"], "src_start": starts[i + voiced_start(l["text"])], "src_end": ends[j - 1], "text": l["text"]})
    json.dump(segs, open(A / "segments.json", "w"), indent=1, ensure_ascii=False)
    for s in segs:
        print(f'  {s["id"]:>4}  {s["src_end"] - s["src_start"]:5.2f}s  {s["text"]}')
    print("-> run mix.py (it checks that every line fits its slot)")
