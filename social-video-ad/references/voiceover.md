# Voiceover: script, voice and credits

## Writing the lines

- **One line per shot**, said while that shot is on screen. The line names what the viewer is
  looking at (the kitchen, the bed, the whole building).
- **Shape:** hook on the opening card (a question about the viewer's situation), then what they
  are seeing, why it helps them, the offer, and last the brand name, the positioning line and one
  ask on the closing card.
- **Length:** about 2.3 words per second of slot, leaving at least 0.5 s of room. On the first
  run an 8.5 s slot held 17 words (7.9 s).
- **Taglish that sounds spoken:** write how people talk, with 'yung, o, na, lang, pa, and English
  for the nouns a Cebu or Manila speaker would say in English. "Living room" was right; "sala"
  sounded unnatural in this voice and had to be retaken.
- **Pauses:** an ellipsis gives a natural breath. End every line with a full stop, question mark
  or exclamation mark so the take has a real pause to cut on.
- **Audio tags** such as `[warm]` at the start of a line steer delivery on `eleven_v3`. Use one
  or two in a script. The transcript check confirms the tag was not read aloud.
- **Claims:** say only what the offer includes. If a line mentions something that is a paid
  add-on next to the free offer, flag it to the user.

## Voice settings

| Setting | Value | Why |
| --- | --- | --- |
| Voice | "Pinay", `au7LhxsXo88gJ2TuF2wp` | Filipina, Taglish; already in the account's library |
| Model | `eleven_v3` | Handles Taglish and audio tags |
| Stability | 0.5 ("natural") | 0.3 was more expressive but less even; the user asked for natural, not robotic |
| Format | `mp3_44100_128` | The Starter plan rejects 192 kbps with a 403 |

To try another voice, find it in the shared library, add it to the account, and set `voice.id`
in `ad.json`. Generate one short line with `--line` to hear it before a full take.

## Credits

- Voice: 1 credit per character. A 60 s script is about 600.
- Music: about 2,000 credits for a 52 s track.
- The plan on the first run was Starter, 90,000 a month. `preflight.sh` shows what is left.
- Free and unlimited: `mix.py`, rendering, `finish.sh`, `verify.sh`.

## The key

`scripts/with-key.sh` uses `ELEVENLABS_API_KEY` from the environment, else runs the command through
`fnox exec --only ELEVENLABS_API_KEY`. The key lives in global fnox (`~/.config/fnox/config.toml`),
like every key used across repositories; see the `cross-repo-secrets` skill. Keep the key out of chat, files and command lines.

## Music prompt

Say the mood, the instruments, the tempo in BPM, that it must leave room for a voiceover, that it
has no vocals, and that it resolves to a clean ending at the very end. Knowing the BPM is what
makes `music.extend` possible: 16 beats at 95 BPM is four bars, 10.1 s.

## Cutting the take: `silence_db`

`mix.py` cuts the take into lines at its pauses. A pause is any stretch quieter than `silence_db`
(dBFS) for at least 0.12 s. Set it at the top level of `ad.json`; it defaults to `-40`.

```json
"silence_db": -35
```

A soft, breathy voice (Kuya Jerry on `eleven_multilingual_v2`, CravingsPH films, 2026-12-01) keeps
room tone above -40 dB between lines, so `mix.py` stops with "No pause found". Raise it to `-35`.
Go no higher than about `-30`, or quiet syllables inside a line start to count as pauses.
