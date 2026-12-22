# Mechanic-shop pitch film

A 64-second film for shop owners, in English and Spanish, shown on `warrant.tools/demo`.
Generated live-action scenes with animated app screens laid over them, a narrator, music
and quiet shop sounds. The story: a wheel rolls past Rosa's garage, then one red pickup goes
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
| App screens over the picture | made by `cut.py` through `overlay.mjs` | none: drawn from `overlay.html` | free |
| The cut | `python3 cut.py en` and `es` | none: ffmpeg | free |

The film cost about $23 over two passes: about $12 for the first cut, then about $11 to redo
ten shots after review (a real-looking torque wrench, the phone used like a phone, keys that
stay with the customer) and add the app screens.

Generated pieces land in `generated/`, which is not in git. A piece that exists is never
made again unless you pass `--force`, so a rerun costs nothing.

## Why the cast stays the same

Every first frame is drawn from the same six reference stills (Rosa, Nico, the customer,
the dog, the pickup in the bay, the shop front), and every clip starts on its first frame.
To change a shot, change its entry in `SHOTS` in `gen_film.py`, then run `frames` and
`clips` with `--only <shot> --force`.

## The app screens

`overlay.html` draws five phone screens in the page's look, in English and Spanish: the car's
codes and job list loading, the photo of the new part and its check, the torque reading, the
job that will not seal until the last step is in, and the customer's record and calendar
entry. `SCREENS` in `cut.py` says when each slides in, which side it sits on, and the moment
in the picture it answers to (the shutter, the wrench click). Change a time there and the
next cut redraws the screens. The photo inside the part screen is `generated/overlay-part.jpg`,
cropped from the first frame of shot 4.

The reader, the fault codes and the calendar entry are shown as the product is meant to
work; they are not built yet. The page's "Is all of this running today?" answer says so.

## What the review caught

Every clip was checked two ways: a screenshot of every second, and a video model asked to
list continuity and realism faults (`generated/review/model-notes.txt`). The model flags
something in every clip, so read its notes against the screenshots. What needed fixing:

- A second pair of glasses, and the pickup in the bay before it arrives (shot 2).
- A glowing, bending wrench. Fixed by drawing a reference still of a real click wrench
  first (`wrench` in `REFS`) and building the shot from it.
- Phones shown screen-out to the camera. Fixed by having the phone used the way people use
  one: held over the part to photograph it, or read with its back to us.
- Keys still in the owner's hand after the handover. Fixed by starting the shot with the
  keys already in the customer's hand.
- A second truck appearing when the camera follows the mechanic. Fixed by cutting to a
  separate static shot (`6b`) instead of one long take.

Shots `4b` and `6b` are second halves kept as their own clips. `4b` is the later part of an
earlier take of shot 4, saved as `generated/clip-4b.mp4`.

The pickup carries a maker's emblem in several shots. That was left in for an internal
demo; `python3 gen_film.py unbadge --only frame-3a,...` edits it off the first frames if
the film is ever shown more widely.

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

`endcard.mjs` and `overlay.mjs` need playwright-core and Chrome:
`PLAYWRIGHT_CORE=/path/to/node_modules/playwright-core node endcard.mjs en`.
