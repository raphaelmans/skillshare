"""Shared helpers for the ElevenLabs scripts. Standard library only."""
import json, os, pathlib, subprocess, sys, urllib.error, urllib.request

API = "https://api.elevenlabs.io/v1/"

def key():
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k:
        sys.exit("ELEVENLABS_API_KEY is not set. Run this through scripts/with-key.sh.")
    return k

def req(method, path, payload=None, timeout=400):
    r = urllib.request.Request(API + path, method=method,
                               data=json.dumps(payload).encode() if payload is not None else None,
                               headers={"xi-api-key": key(), "Content-Type": "application/json"})
    try:
        return urllib.request.urlopen(r, timeout=timeout).read()
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs {e.code} on {path}: {e.read()[:400].decode(errors='replace')}")

def credits_left():
    s = json.loads(req("GET", "user/subscription"))
    return s["character_limit"] - s["character_count"], s["tier"]

def load(cfg_path):
    p = pathlib.Path(cfg_path).resolve()
    cfg = json.load(open(p))
    audio = p.parent / "audio"
    audio.mkdir(exist_ok=True)
    ids = [l["id"] for l in cfg["lines"]]
    if len(set(ids)) != len(ids):
        sys.exit("ad.json: line ids must be unique")
    return cfg, audio

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]))
