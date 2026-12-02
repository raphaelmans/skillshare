---
name: social-video-ad
description: Turn silent footage into a finished social video ad with a Taglish (or English) ElevenLabs voiceover, a ducked music bed, and branded opening and closing cards rendered in Hyperframes, then file the post as a Notion draft. Use when the user wants a voiceover, narration, background music, an intro or outro card, or a logo added to a video; wants a fly-through, screen recording or B-roll made into an ad, Reel or post; or wants to fix a line, word or timing in an ad made this way.
---

# Silent footage → social video ad

Footage in, one MP4 out: opening card, footage with a voiceover line on every shot, closing card
with the offer and the call to action. Distilled from the Anchorpoint Builders fly-through ad
(62 s, 2026-11-30). `assets/ad.example.json` and `assets/card-template/` are that job.

Everything about one ad lives in **`ad.json`**: the lines, when each starts, the voice, the music.
Three words carry the audio work:

- **take**: one ElevenLabs generation of the whole script. One take keeps the voice consistent.
- **retake**: one line generated again. It replaces that line in the mix and costs only that line.
- **slot**: the time between a line's `at` and the next line's `at`. A line must fit its slot.

## Steps

### 1. Preflight and brief (one turn)

Run `scripts/with-key.sh scripts/preflight.sh <footage>`. It reports tools, ElevenLabs credits left
and the footage's length and size. `with-key.sh` supplies `ELEVENLABS_API_KEY` without printing it.

Gather the brief from what the user gave (project page, brand kit, thread) and ask only for what
is missing, in one batch:

- the message, the offer and the call to action, in the user's own current wording;
- language and voice (default: Taglish, voice "Pinay");
- the shot list of the footage with each shot's start time (from its plan file, or by looking at
  frames);
- where the logo and brand colours live.

Done when you can say what each shot shows and what the ad must make the viewer do.

### 2. Write `ad.json`

Start a Hyperframes project (`references/cards.md`) and copy `assets/ad.example.json` into it as
`ad.json`. Write one line per shot, following `references/voiceover.md`. Set each `at` on the
**final** timeline: footage time plus the opening card's length.

Show the user the script as a table (time, shot, line) and wait for their yes before spending ElevenLabs credits (unless they already authorized generation).
Done when `vo.py --dry-run` shows the cost fits the credits left and generation is authorized.

### 3. Voice

```sh
scripts/with-key.sh python3 scripts/vo.py ad.json            # the take
scripts/with-key.sh python3 scripts/vo.py ad.json --line l2  # a retake of one line
```

To change one line, edit its text in `ad.json` and retake that line. Take again only when the
whole delivery is wrong.

### 4. Music

`scripts/with-key.sh python3 scripts/music.py ad.json` makes `audio/music.mp3` from the prompt in
`ad.json`. It costs about 2,000 credits, so make it once. If the film is longer than the track,
set `music.extend` (it repeats bars with a crossfade and keeps the track's own ending) rather
than paying for a new one.

### 5. Mix

`python3 scripts/mix.py ad.json` writes `audio/mix.wav`: lines placed on their slots, music ducked
under the voice, mastered to -14 LUFS. It is free and takes seconds.

Done when it prints every line with `room` ≥ 0 and exits 0. On an overlap, move that line's `at`,
shorten the line, or retake it.
If it stops with "No pause found" on a soft voice, set `"silence_db": -35` in `ad.json`
(`references/voiceover.md`).

### 6. Cards and render

Follow `references/cards.md`: brand the card template, set its timings from `ad.json`, run
`npm run check`, look at snapshots of both cards and both dissolves, then render.

### 7. Finish and verify

```sh
scripts/finish.sh out/render.mp4 audio/mix.wav out/<name>.mp4
scripts/verify.sh out/<name>.mp4
```

Done when all four hold:

- picture and sound are the same length, within 0.2 s;
- loudness is -14 LUFS ± 1 and peak is at or under -1.5 dBFS;
- the transcript shows every line starting at its `at`, with the brand name and the offer whole;
- you have looked at a frame of each card and each dissolve.

Then tell the user plainly that you have not heard the audio. The transcript model is English-only
and garbles Tagalog, so pronunciation and naturalness are theirs to judge. Name the lines most
worth a listen: any retake, and the line with the brand name.

### 8. File the post in Notion

When the user wants the post tracked, route through their Chief of Staff (`notion-me` skill) and follow the live owner and destination (typically one row in the **Content** database, Status Drafting, under the CMO). Include: the brief, the script table, captions per platform, a storyboard image (`scripts/storyboard.sh`), the master file's path, open decisions and a version log. Captions carry only the offer confirmed in the project's canonical hub for this creative. Posting or boosting needs explicit, version-scoped user approval.

### 9. Log the run

Add one dated line to `references/runlog.md`: what was made, credits spent, what went wrong and
the fix. When a fix changes how the job should be done, change the script or reference too, so the
lesson is applied next time and not only recorded.

## Rules that came from real mistakes

- **Cut on pauses, never on timestamps.** ElevenLabs character timestamps were up to 0.3 s off and
  clipped the "A" of "Anchorpoint" onto the previous line. `mix.py` snaps every cut to a real pause.
- **Set output length with `-t`.** Filter padding alone left the mix 2.4 s short of the picture.
- **Give ffmpeg `-nostdin`** (the scripts do). Without it a mix hung for five minutes waiting on input.
- **Replace Hyperframes' audio after rendering.** Its audio pass came out about 2.5 dB hotter than the mix.
- **Use the brand's vector logo** from its design file. Generate nothing that already exists.
- **Check the offer against the user's latest decision** before writing captions or card text.
  Offers change between threads; on the first run "50% off" had to be removed afterwards.

## Not proven yet

These were planned on the first run but never done. Treat each as new work, and move it into the
steps above once it has worked once: a 9:16 cut for Reels and Stories, a 15 to 20 s cut, burned-in
captions, voices other than "Pinay", Cebuano lines.
