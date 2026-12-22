# Mechanic-shop pitch film

A 64-second film for shop owners, in English and Spanish, shown on `warrant.tools/demo`.
Generated live-action scenes, no words on screen until the end card, a narrator, music and
quiet shop sounds. The story: a wheel rolls past Rosa's garage, then one red pickup goes
through her shop the Warrant way and comes back six months later.

Finished films: `web/public/demo/warrant-shops-en.mp4` and `-es.mp4`, with `.jpg` posters.
The plan they came from is `STORYBOARD.md`.

## How it is built

Everything is made with Google models on the Warrant cloud project, then cut with ffmpeg.

| Step | Command | Model | Cost when made (22 Dec 2026) |
|---|---|---|---|
| Cast and place stills (6) | `python3 gen_film.py refs` | gemini-3-pro-image | $0.13 each |
| First frame of each shot (11) | `python3 gen_film.py frames` | gemini-3-pro-image | $0.13 each |
| Clips (11, 68 s) | `python3 gen_film.py clips` | veo-3.1-fast, 1080p with sound | $0.12 per second |
| Voice (11 lines per language) | `python3 gen_voice.py` | gemini-3.8-flash-tts, voice Sulafat | under a cent per line |
| Music (one 65 s instrumental) | see below | lyria-3-pro-preview | $0.08 per track |
| End card frames | `node endcard.mjs en` and `es` | none: drawn from `endcard.html` | free |
| The cut | `python3 cut.py en` and `es` | none: ffmpeg | free |

The whole film cost about $12 to make: about $3 of stills, $8.16 of video, and under $1 of
voice and music including the tests.

Generated pieces land in `generated/`, which is not in git. A piece that exists is never
made again unless you pass `--force`, so a rerun costs nothing.

## Why the cast stays the same

Every first frame is drawn from the same six reference stills (Rosa, Nico, the customer,
the dog, the pickup in the bay, the shop front), and every clip starts on its first frame.
To change a shot, change its entry in `SHOTS` in `gen_film.py`, then run `frames` and
`clips` with `--only <shot> --force`.

## Changing the voice

The lines and the second each one starts are in `gen_voice.py` (`LINES`) and `cut.py`
(`VOICE_AT`). `gen_voice.py` transcribes every line back after making it and prints what it
heard: read that list, because the first pass spoke its own stage directions on three lines.

To use a recorded voice instead, save one WAV per line as `en-01.wav` to `en-11.wav` (and
`es-…`) in a folder and run `python3 cut.py en --voice-dir <folder>`. The cut refuses a
line that runs into the next one.

## Music

Lyria 3 is called through the Interactions endpoint, and only the `v1beta1` path returns the
audio (`v1` answers "completed" with nothing attached):

    POST https://aiplatform.googleapis.com/v1beta1/projects/<project>/locations/global/interactions
    {"model": "lyria-3-pro-preview",
     "input": [{"type": "user_input", "content": [{"type": "text", "text": "<prompt>"}]}]}

The MP3 comes back base64-encoded in `outputs[]` where `type` is `audio`. Ask for the length
and "instrumental only, no vocals" in the prompt; there is no setting for either. Save it as
`generated/audio/music-pro-a.mp3`, or pass another file with `--music`. The cut plays it a
touch faster or slower so it ends with the picture, and lowers it under the voice.

## What the edit does

`cut.py` holds the edit as a table (`CUT`): which seconds of each clip are used and how
long they fill, so a clip can be played slightly fast or slow to fit its line. It checks the
voice lines fit, measures the voice, sets it to about -17 LUFS, and writes a 1080p, 24 fps
MP4 small enough for the page (about 26 MB).

`endcard.mjs` needs playwright-core and Chrome:
`PLAYWRIGHT_CORE=/path/to/node_modules/playwright-core node endcard.mjs en`.
