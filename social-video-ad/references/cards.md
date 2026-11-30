# Opening and closing cards in Hyperframes

A Hyperframes project is a folder with an `index.html` that the CLI renders to MP4.

## Set up

```sh
npx -y hyperframes@0.10.2 init <name>-ad --example blank --non-interactive --skip-skills --skip-transcribe --resolution landscape
cd <name>-ad && mkdir -p assets audio out
cp <skill>/assets/card-template/index.html index.html
cp <footage> assets/footage.mp4
```

`ad.json` and `audio/` live in the same folder, so the composition reads `audio/mix.wav` directly.

For anything beyond these two cards (captions, new scenes, transitions), install the Hyperframes
skills in the project first (`npx hyperframes skills update`) and follow them; the project's
`AGENTS.md` says the same.

## Brand it

Take everything from the brand's design file. In Paper, `get_jsx` on the logo frame returns the
exact SVG paths, colours, font and weight.

- `:root` colours and the Google Fonts link;
- both `<svg>` marks (use the reversed, dark-background version of the logo on a dark card);
- opening card: wordmark and a short kicker saying what and where;
- closing card: the positioning line as the headline, one line for the offer, one button with the
  call to action. Add a handle or website only when the user confirms it is live.

## Timings

The comment at the top of the template lists every number. They must agree with `ad.json`:

| Name | Meaning | Rule |
| --- | --- | --- |
| IN | footage start | = `footage_at`; the opening card runs IN + 0.6 s and fades over that 0.6 s |
| FOOTAGE | footage length | from `preflight.sh` |
| CLOSE | closing card start | 1 to 2 s before the footage ends, so it dissolves over the last shot; the last voiceover line starts about 0.6 s after it |
| D | film length | long enough for the last line plus about 2 s; equals the mix length |

The closing card's animation times in the script are written as absolute seconds, so shift all of
them when CLOSE moves. Stagger the offer and the button so each appears as the voice says it.

## Check, look, render

```sh
npm run check
npx --yes hyperframes@0.10.2 snapshot --at <opening>,<mid-fade>,<footage>,<closing fade>,<end>
npx --yes hyperframes@0.10.2 render -q delivery -o out/render.mp4 < /dev/null
```

- Read the snapshot images; a passing check does not show how a card looks.
- Contrast warnings at a moment when a card is mid-fade are expected.
- Keep reading text at 28 px or larger so it is legible on a phone.
- A 62 s film rendered in about 2 min 20 s at delivery quality (90 MB) and 1 min 20 s at draft.
- Then run `scripts/finish.sh`, which puts the mastered mix back on the render.
