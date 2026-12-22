# Mechanic-shop pitch film, version 2: storyboard

**Status: made on 22 Dec 2026, then changed the same day after first viewers' notes** (cleaner garage, instruction-first screens, no connected wrench, the shop grows at the end; see README). The tables below are the original plan; the lines actually spoken are in `gen_voice.py`.

**Original status line:** The films are `web/public/demo/warrant-shops-{en,es}.mp4`.
This page is the plan they were made from; `README.md` says how they were built and where
the plan changed (the voice is generated, the film runs 64 seconds, ten shots were redone
after review, and animated app screens now sit over the picture).

One film of generated live-action scenes. No words on screen until the end card, so the same
picture serves English and Spanish; only the voice changes. Music and quiet shop sounds sit
underneath.

## The story in one line

A shop owner's nightmare rolls past her door. Then we watch one pickup go through her shop
the Warrant way, and come back six months later.

## Cast and places (kept the same in every shot)

| | Look |
|---|---|
| **Rosa, the owner** | Woman in her fifties, grey-streaked hair in a bun, navy work shirt, reading glasses on a cord, always holding a white coffee mug |
| **Nico, the mechanic** | Late twenties, navy coveralls, yellow beanie, easy grin |
| **The customer** | Man in his forties, green jacket |
| **Tuerca, the shop dog** | Small scruffy tan mutt, red bandana |
| **The pickup** | Dusty red mid-size pickup, about ten years old, no badges |
| **The shop** | Small corner garage, one bay, roll-up door, yellow line painted on the floor, blank yellow sign with a wrench shape and no letters |

Four reference stills are generated first (Rosa, Nico, the pickup in the bay, the shop
front). Every clip is built from them, which is how the faces and the truck stay the same.

## Shots

Every prompt starts with the **style line** and ends with the **never line**:

> **Style:** Live action, small independent neighbourhood auto repair shop, warm morning
> light, natural colours, gentle handheld camera, shallow depth of field, light comedy
> timing, 16:9. Sound: ambient shop sounds only, no speech, no music.
>
> **Never:** on-screen text, captions, subtitles, logos, brand names, readable signs, labels
> or licence plates, numbers on any display, watermarks. Phone and tablet screens show only
> plain shapes and colours.

| # | Film time | Clip | What we see | Prompt (after the style line) |
|---|---|---|---|---|
| 1 | 0:00–0:06 | 8 s | The nightmare. A lone wheel rolls down the street past the shop. Rosa and the dog watch it go by. | Street outside the garage, early morning. A single car wheel rolls slowly along the road on its own, wobbling, from left to right past the open bay door. Rosa stands in the doorway holding her coffee mug and turns her head to follow it, deadpan. The small tan dog beside her turns its head the same way. Camera holds still, wide. |
| 2 | 0:06–0:10 | 4 s | The paper checklist, every box ticked the same. Rosa looks over her glasses at Nico. He shrugs. | Close on a clipboard with a paper form: a column of boxes, each with an identical pen tick, the rest of the page abstract lines with no readable writing. Rack focus up to Rosa looking over her glasses, unconvinced. Behind her, out of focus, Nico shrugs. |
| 3 | 0:10–0:15 | 6 s | The pickup pulls in. Nico plugs a small reader in under the dash; a blue light pulses. | The red pickup rolls into the bay and stops on the yellow floor line. Cut inside the cab, low angle: Nico's hand plugs a small plain black device into a socket under the dashboard, and a blue light on it starts to pulse. |
| 4 | 0:15–0:22 | 8 s | Nico props a phone on the fender and shows it a new brake pad box. The phone flashes a big green tick. | Nico props a phone against the pickup's fender, then holds a plain cardboard parts box with a brake pad beside it up to the phone's camera. The phone screen turns solid green with one large white tick shape. Nico nods, pleased, and sets the box down. Medium shot, the phone in the foreground. |
| 5 | 0:22–0:29 | 8 s | Close on a torque wrench on a wheel nut. Click. A light on the wrench turns green, then the phone does. | Macro close-up of a torque wrench on a wheel nut of the red pickup. A gloved hand pulls the handle steadily until the wrench clicks. A small light on the wrench handle changes from white to green. In the soft background, the phone on the fender glows green a moment later. |
| 6 | 0:29–0:35 | 8 s | Nico reaches for the keys early. The phone glows amber. He sighs, goes back, films the brake test. Green. | Nico reaches toward a key hook on the wall. The phone on the fender glows amber and he stops, looks at it, sighs with a smile and walks back to the pickup. He points the phone at the front wheel while pressing the brake by hand; the screen turns green with a white tick shape. |
| 7 | 0:35–0:41 | 6 s | The office. Rosa's tablet shows rows of green dots; one amber dot turns green. She leans back and finally drinks her coffee. | Small glass-walled office looking onto the bay. Rosa sits with a tablet showing a simple grid of green dots and one amber dot, no writing. The amber dot turns green. She leans back in her chair and takes a long, satisfied sip of coffee. Through the glass, the red pickup's bay light is green. |
| 8 | 0:41–0:46 | 6 s | The customer takes his keys. His phone buzzes with a calendar shape; he taps it. Rosa waves him off. | At the bay door, Rosa hands car keys to the customer in the green jacket. His phone buzzes in his other hand; the screen shows a plain calendar-page shape with a yellow dot. He taps it with his thumb, smiles, and climbs into the red pickup. Rosa waves with her mug. |
| 9 | 0:46–0:51 | 6 s | The same street through the seasons: sun, falling leaves, snow, sun again. | Locked-off wide shot of the street and the garage front, time-lapse: bright summer light, then autumn leaves blowing past, then light snow on the pavement, then spring sun again. The garage door opens and closes as clouds race overhead. No people in focus. |
| 10 | 0:51–0:56 | 6 s | The red pickup pulls in again. Rosa, Nico and the dog greet it like an old friend. | The red pickup pulls up to the open bay door in spring sunshine. Rosa raises her mug in greeting, Nico waves with a rag in his hand, and the small tan dog with the red bandana trots out wagging its tail. The customer waves from the driver's window. Warm, wide shot. |
| 11 | 0:56–1:00 | drawn | End card: the Warrant mark and **warrant.tools/demo** on petrol blue with the yellow lane. Not generated. | — |

Generated footage per full pass: **66 seconds** (ten clips).

## Voice

One take per language, recorded as WAV or M4A in a quiet room. Each line starts at the time
shown; leave the pauses. Send the two files and they are laid under the picture.

| Starts | English | Español |
|---|---|---|
| 0:01 | Every shop owner knows this nightmare. | Todo dueño de taller ha tenido esta pesadilla. |
| 0:06 | The checklist said it was done. The checklist always says that. | La lista decía que estaba hecho. La lista siempre dice eso. |
| 0:10 | With Warrant, the job starts by listening to the car. | Con Warrant, el trabajo parte escuchando al auto. |
| 0:15 | Then the phone asks for proof at every step. The right part, going in. | Después, el teléfono pide una prueba en cada paso. El repuesto correcto, instalado. |
| 0:22 | The torque, straight from the wrench. Nobody types a number. | El torque, directo desde la llave. Nadie escribe un número. |
| 0:29 | And the job can't close until every step is there. | Y el trabajo no se cierra hasta que esté todo. |
| 0:35 | From the office, you see every job, every mechanic, every step. | Desde la oficina ves cada trabajo, cada mecánico, cada paso. |
| 0:41 | Your customer drives off with the proof, and with the next visit already in their calendar. | Tu cliente se va con la prueba, y con la próxima mantención ya en su calendario. |
| 0:47 | Six months later… | Seis meses después… |
| 0:52 | …they're back. | …vuelve. |
| 0:56 | Warrant. Every job done by the book. Every car booked to come back. | Warrant. Cada trabajo hecho como corresponde. Cada auto de vuelta en tu taller. |

## Music and sound

- **Music:** one 60-second instrumental. Playful garage groove at about 104 beats a minute:
  clean electric guitar, upright bass, brushed drums, handclaps. It stops dead for a beat on
  the rolling wheel, comes in when the pickup arrives, and lifts on the return.
- **Shop sounds:** the clips come with their own (the wrench click, the roll-up door, the
  dog). They stay low under the voice.

## Cost, for approval

Prices are from `~/Code/studio/lambda/api/pricing.mjs`, dated 26 Sep, and get re-checked
before the first paid call.

| | Per full pass | With the usual two or three passes |
|---|---|---|
| Veo 3.1 Fast, 1080p ($0.12 per second) | about $8 | $16–24 |
| Veo 3.1 Standard ($0.40 per second) | about $26 | $53–79 |
| Four reference stills | under $1 | under $1 |
| Music | to be quoted with the tool chosen | |

What it actually cost is in `README.md`: about $12, in one pass on Veo 3.1 Fast.

## What can go wrong

- **Faces and the truck drifting between shots.** The reference stills are the guard; a
  shot that drifts is redone, which is what the extra passes are for.
- **Gibberish writing** on a box, a sign or a screen. The prompts forbid it, and any clip
  where it shows is redone or cropped.
- **Shot 6** asks for the most acting in one clip. If it will not land, it splits into two
  shorter clips.
