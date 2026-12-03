#!/usr/bin/env python3
"""Place the voiceover lines on the timeline, duck the music under them, master to -14 LUFS.

  mix.py ad.json   -> audio/mix.wav (+ audio/vo-track.wav, audio/mix.json)

Costs no credits and takes seconds, so rerun it after any timing change.
Exits 1 if a line runs into the next line's start or past the end of the film.
Optional "silence_db" in ad.json (default -40) sets the level counted as a pause; soft voices need -35.
"""
import json, re, subprocess, sys
from _el import load, dur

cfg, A = load(sys.argv[1])
lines = cfg["lines"]
SILENCE_DB = float(cfg.get("silence_db", -40))  # pauses quieter than this are where lines are cut
run = lambda *a: subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", *a], check=True)

def silences(p):
    log = subprocess.run(["ffmpeg", "-nostdin", "-i", str(p), "-af", f"silencedetect=noise={SILENCE_DB:g}dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en))  # a silence that runs to the end of the file has no silence_end and is dropped

def voiced_span(p):
    """Start and end of the speech in a file, trimming silence at both ends."""
    d, sil = dur(p), silences(p)
    a = max(0.0, sil[0][1] - 0.06) if sil and sil[0][0] < 0.05 else 0.0
    b = min(d, sil[-1][0] + 0.2) if sil and sil[-1][1] > d - 0.05 else d
    return a, b

# ---- voice: where each line is cut from -------------------------------------------------------
segs = json.load(open(A / "segments.json"))
if [s["id"] for s in segs] != [l["id"] for l in lines]:
    sys.exit("ad.json lines no longer match audio/segments.json (ids or order changed). Run vo.py for a new take.")
take = A / "take.mp3"
SIL, TAKE_LEN = silences(take), dur(take)

def pause(prev_end, next_start):
    # ElevenLabs character timestamps can be ~0.3 s off at line starts. Cutting on them clipped the first
    # sound of a line onto the end of the line before it, so every cut snaps to the real pause instead.
    c = [(s, e) for s, e in SIL if e > prev_end - 0.35 and s < next_start + 0.35]
    if not c:
        sys.exit(f"No pause found in the take between {prev_end:.2f}s and {next_start:.2f}s. "
                 "Redo one of the two lines with vo.py --line, end the earlier line with a full stop, "
                 "or for a soft voice raise \"silence_db\" in ad.json (e.g. -35).")
    return max(c, key=lambda g: g[1] - g[0])

cuts = []  # cuts[n] = (end of line n, start of line n+1) in the take
for n in range(len(segs) - 1):
    s, e = pause(segs[n]["src_end"], segs[n + 1]["src_start"])
    cuts.append((min(s + 0.15, (s + e) / 2), max(e - 0.06, (s + e) / 2)))
take_a0, _ = voiced_span(take)

clips, files = [], [take]
for n, (l, s) in enumerate(zip(lines, segs)):
    rt = A / f"retake-{l['id']}.mp3"
    if rt.exists():
        meta = json.load(open(A / f"retake-{l['id']}.json"))
        if meta["text"] != l["text"]:
            sys.exit(f"Line {l['id']}: text changed since its retake. Run vo.py ad.json --line {l['id']}.")
        a, b = voiced_span(rt); files.append(rt); src = len(files) - 1
    else:
        if s["text"] != l["text"]:
            sys.exit(f"Line {l['id']}: text changed since the take. Run vo.py ad.json --line {l['id']}.")
        a = cuts[n - 1][1] if n else take_a0
        b = cuts[n][0] if n < len(cuts) else TAKE_LEN
        src = 0
    clips.append({"id": l["id"], "at": l["at"], "src": src, "a": a, "b": b, "len": b - a})

# ---- music --------------------------------------------------------------------------------------
m = cfg.get("music") or {}
music = A / m.get("file", "music.mp3")
if music.exists():
    x = m.get("extend")
    if x:  # lengthen by repeating `beats` beats before `at`, crossfaded, so the track keeps its own ending
        rep, xf = x["beats"] * 60 / x["bpm"], x.get("xfade", 1.5)
        run("-i", str(music), "-filter_complex",
            f"[0:a]atrim=0:{x['at']},asetpts=PTS-STARTPTS[a];[0:a]atrim={x['at'] - rep - xf}:,asetpts=PTS-STARTPTS[b];"
            f"[a][b]acrossfade=d={xf}:c1=tri:c2=tri", str(A / "music-long.wav"))
        music = A / "music-long.wav"
    D = cfg.get("duration") or dur(music)
else:
    music = None
    D = cfg.get("duration") or sys.exit("No music file: set \"duration\" in ad.json.")

# ---- fit check ----------------------------------------------------------------------------------
bad = False
print(f"{'id':>4} {'at':>6} {'len':>5} {'room':>6}  source")
for n, c in enumerate(clips):
    limit = clips[n + 1]["at"] if n + 1 < len(clips) else D
    room = limit - (c["at"] + c["len"])
    flag = "" if room >= -0.02 else "  <-- OVERLAPS: move `at`, shorten the line, or redo it"
    bad |= room < -0.02
    print(f"{c['id']:>4} {c['at']:6.2f} {c['len']:5.2f} {room:6.2f}  {files[c['src']].name}{flag}")
if bad:
    sys.exit(1)

# ---- render -------------------------------------------------------------------------------------
parts = [f"[{c['src']}:a]atrim={c['a']:.3f}:{c['b']:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,"
         f"afade=t=out:st={c['len'] - 0.06:.3f}:d=0.06,adelay={int(c['at'] * 1000)}|{int(c['at'] * 1000)}[s{n}]"
         for n, c in enumerate(clips)]
fc = ";".join(parts) + ";" + "".join(f"[s{n}]" for n in range(len(clips))) + f"amix=inputs={len(clips)}:normalize=0,apad"
ins = [x for f in files for x in ("-i", str(f))]
# Output lengths are set with -t. Filter padding alone gave a mix 2.4 s short of the film.
run(*ins, "-filter_complex", fc, "-t", f"{D:.4f}", "-ar", "44100", "-ac", "2", str(A / "vo-track.wav"))
lufs = cfg.get("lufs", -14)
master = f"loudnorm=I={lufs}:TP=-1.5:LRA=11,aresample=48000,apad"
if music:
    run("-i", str(A / "vo-track.wav"), "-i", str(music), "-filter_complex",
        f"[0:a]asplit=2[vo][key];[1:a]volume={m.get('gain_db', -15)}dB,afade=t=in:d=0.6,afade=t=out:st={D - 2.5:.3f}:d=2.5[mus];"
        "[mus][key]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[duck];"
        f"[vo][duck]amix=inputs=2:normalize=0,{master}", "-t", f"{D:.4f}", "-c:a", "pcm_s16le", str(A / "mix.wav"))
else:
    run("-i", str(A / "vo-track.wav"), "-af", master, "-t", f"{D:.4f}", "-c:a", "pcm_s16le", str(A / "mix.wav"))
json.dump({"duration": D, "clips": clips, "files": [f.name for f in files]}, open(A / "mix.json", "w"), indent=1)
print(f"mix -> {A / 'mix.wav'}  ({dur(A / 'mix.wav'):.2f}s, film length {D:.2f}s)")
