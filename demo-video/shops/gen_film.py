#!/usr/bin/env python3
"""Generate the pieces of the mechanic-shop pitch film (version 2) with Google models.

    python3 gen_film.py refs   [--only rosa,nico] [--force]   cast and place stills
    python3 gen_film.py frames [--only 1,4]       [--force]   first frame of every shot
    python3 gen_film.py edits  --only frame-2,frame-9-after   redraw a still by editing another
    python3 gen_film.py unbadge --only frame-3a,frame-5       take maker's emblems off stills
    python3 gen_film.py clips  [--only 1,4]       [--force]   Veo clip from each first frame

Everything lands in ./generated (git-ignored). Every call here costs money: stills about
$0.13 each (gemini-3-pro-image), clips $0.12 per second (veo-3.1-fast, 1080p with sound).
A file that already exists is never regenerated without --force.

The cast and the shop stay the same from shot to shot because every first frame is drawn
from the same reference stills, and every clip starts on its first frame.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "generated"
PROJECT = os.environ.get("GCP_PROJECT", "warrent-505918")
IMAGE_MODEL = os.environ.get("FILM_IMAGE_MODEL", "gemini-3-pro-image")
VEO_MODEL = os.environ.get("FILM_VEO_MODEL", "veo-3.1-fast-generate-001")
VEO_LOCATION = "us-central1"
BUCKET = f"gs://{PROJECT}-agents/veo-shops"

LOOK = ("Photorealistic cinematic film still, live action, 35mm lens, warm morning light, "
        "natural colours, shallow depth of field. A small independent neighbourhood auto "
        "repair shop in a quiet Latin American town. ")
NO_WORDS = (" Absolutely no text anywhere: no letters, words, numbers, captions, logos, brand "
            "names, signs with writing, labels or licence plate characters. Any sign, box, "
            "plate or screen is blank or shows only plain shapes and colours.")

ROSA = ("Rosa, the shop owner: a woman in her fifties with grey-streaked dark hair in a bun, "
        "a navy work shirt with rolled sleeves, one single pair of reading glasses hanging on "
        "a cord at her chest, holding a plain white coffee mug")
# In the checklist shot the same single pair is on her nose, so nothing hangs at her chest.
ROSA_GLASSES_ON = ("Rosa, the shop owner: a woman in her fifties with grey-streaked dark hair in a "
                   "bun, a navy work shirt with rolled sleeves, wearing her one pair of reading "
                   "glasses low on her nose with their cord looping behind her neck (there is no "
                   "second pair of glasses anywhere, nothing hangs at her chest), holding a plain "
                   "white coffee mug")
NICO = ("Nico, the mechanic: a man in his late twenties with short dark hair under a yellow "
        "beanie, navy coveralls, an easy grin")
CUSTOMER = "the customer: a man in his forties with a short beard, wearing a green jacket"
DOG = "Tuerca, the shop dog: a small scruffy tan mixed-breed dog wearing a red bandana"
PICKUP = ("a dusty red mid-size pickup truck about ten years old, with no badges and a "
          "blank licence plate")
SHOP = ("a small single-bay corner garage with a grey roll-up door, cream walls, a bold "
        "yellow line painted on the concrete floor, tool boards on the wall, and above the "
        "door a blank yellow sign bearing only a simple wrench shape")

WRENCH = ("an ordinary mechanic's click-type micrometer torque wrench about 45 cm long: a slim, "
          "straight, polished chrome steel tube; at one end a small rounded ratchet head with a "
          "square drive and a little reversing lever, fitted with a short chrome socket; at the "
          "other end a black knurled cylindrical hand grip, with a band of fine graduation tick "
          "marks just above the grip and a small round locking knob at the very tip. It is a "
          "plain mechanical hand tool with no lights, no screen and no electronics")

# Reference stills that are themselves drawn from another reference.
REF_INPUTS = {"pickupfront": ["bay"]}

REFS = {
    "pickupfront": f"Front three-quarter view of the same pickup as in the reference, parked on the yellow line in the same garage bay: {PICKUP}. Its grille is a plain black mesh with no emblem, no badge and no lettering anywhere on the truck. No people.",
    "wrench": f"Product-style reference photograph, seen from above, the whole tool visible from end to end, lying on a clean steel workbench: {WRENCH}.",
    "rosa": f"Character reference, full body and face clearly visible, standing in the bay doorway. {ROSA}. Deadpan, capable expression.",
    "nico": f"Character reference, full body and face clearly visible, standing beside a workbench. {NICO}, wiping his hands on a rag.",
    "customer": f"Character reference, waist up, face clearly visible, standing on the pavement outside a garage. {CUSTOMER}, friendly, holding a phone.",
    "dog": f"Character reference, whole animal visible, sitting on a concrete garage floor. {DOG}, alert and cheerful.",
    "bay": f"Wide interior view of {SHOP}, seen from inside looking across the bay. Parked on the yellow floor line is {PICKUP}, three-quarter front view. A small glass-walled office is at the back. No people.",
    "front": f"Wide exterior view from across a quiet street of {SHOP}. The roll-up door is open, the bay inside is empty. Low morning sun, long shadows, a few trees. No people, no vehicles.",
}

# number -> (seconds to generate, reference stills, first-frame description, motion prompt)
SHOTS = {
    "1": (8, ["front", "rosa", "dog"],
          f"Wide shot from across the street of the garage front. A single loose car wheel with its tyre stands upright on the road at the far left edge of frame. {ROSA} stands in the open bay doorway and the small tan dog with the red bandana sits beside her. Both look toward the wheel.",
          "The single car wheel rolls slowly on its own along the road from left to right, wobbling slightly, all the way across the frame and out the right side. The woman in the doorway turns her head slowly to follow it, deadpan, mug in hand. The small dog beside her turns its head the same way. The camera stays perfectly still. Comic, dry timing. Sound: a quiet street, the soft rumble of the rolling wheel."),
    "2": (4, ["rosa", "nico", "bay"],
          f"Over a clipboard held in the foreground, in soft focus at the bottom of frame: a paper form with a column of small boxes, each holding the same pen tick, the rest of the page faint ruled lines. In sharp focus behind it, {ROSA_GLASSES_ON}, looking over the top of her glasses, unconvinced, one eyebrow raised. Far behind her, out of focus, the mechanic in a yellow beanie stands at a workbench. The garage bay behind them is empty: there is no vehicle in it at all, only the yellow line on the bare floor.",
          "The woman looks down at the clipboard, then slowly raises her eyes over her glasses with a sceptical look and gives the smallest shake of her head. Behind her, out of focus, the mechanic in the yellow beanie gives a small innocent shrug. Her glasses stay on her nose, her hands stay on the mug. Gentle handheld camera. Sound: quiet shop ambience."),
    "3a": (4, ["bay", "pickupfront", "customer"],
           f"View from inside the garage bay looking out through the open roll-up door to the sunny street. The pickup from the 'pickupfront' reference, {PICKUP}, with a plain black mesh grille and no emblem, is driving in through the doorway toward the camera along the yellow floor line, headlights on. Clearly visible through the windscreen, the driver: the man with the short beard and green jacket, both hands on the steering wheel. The bay is otherwise empty.",
           "The red pickup drives slowly and steadily straight forward into the garage bay along the yellow floor line, its front wheels turning, the driver steering, and comes to a gentle stop close to the camera. The truck keeps the same shape throughout and has no badge. Sound: engine idling, tyres on concrete, then the engine switches off."),
    "3b": (4, ["nico"],
           "Inside a pickup truck cab, seen from the passenger seat looking across at the driver's side: the steering wheel and steering column fill the upper part of the frame and stay there, the pedals are below. The driver's door is open and the mechanic in navy coveralls and a yellow beanie leans in from outside. His hand holds a small black plastic diagnostic dongle, a compact plug about the size of a matchbox with no cable, right at the diagnostic socket under the dashboard beside the steering column.",
           "The mechanic pushes the small black dongle firmly into the socket under the dashboard and takes his hand away. A tiny blue light on the dongle starts to blink slowly. He leans back out of the door. The steering wheel is in view the whole time and nothing else in the cab changes. Sound: a soft click, a quiet electronic chirp."),
    "4": (8, ["nico", "bay"],
          "Close over-the-shoulder shot looking down at a steel workbench in the garage. On a clean blue shop towel lie two new grey brake pads, with their plain brown cardboard box beside them. In the foreground, a mechanic's two hands in navy coverall sleeves hold a smartphone upright a hand's width above the brake pads, exactly like someone taking a photograph of them. The phone's screen faces us and shows the live camera picture of the same two brake pads on the blue towel, with one round white shutter button at the bottom of the screen and nothing else on it. The edge of a yellow beanie and a shoulder are just in frame at the top left. Sharp focus on the phone and the pads.",
          "The mechanic holds the phone steady above the brake pads, then his right thumb presses the round shutter button once. The phone screen blinks white for an instant, like a camera shutter, and then shows the still photograph of the two brake pads. He lowers the phone out of frame with his right hand, and his left hand picks up one of the brake pads from the blue towel. Hands and fingers stay natural, five fingers on each hand, the phone stays rigid. Sound: shop ambience, one camera shutter click."),
    "4b": (8, ["nico", "bay"],
           f"Over-the-shoulder medium shot in the garage bay beside the red pickup's front wheel. A clean blue shop towel is spread on a steel workbench, and on it lie two new grey brake pads and their plain brown cardboard box. {NICO} stands at the bench seen from behind and to the side, holding a smartphone in both hands, aimed down at the brake pads like someone about to take a photograph.",
           "The mechanic steadies the phone over the brake pads and taps it once with his thumb to take a photograph. He lowers the phone, gives a small satisfied nod, slips the phone into his chest pocket, picks up one brake pad and turns toward the pickup's front wheel. Natural, unhurried, realistic hand movements. Sound: shop ambience, one camera shutter click."),
    "5": (8, ["nico", "bay", "wrench"],
          f"Medium low-angle shot at the front wheel of the red pickup, which stands with all four wheels on the garage floor. {NICO} crouches beside the wheel wearing black work gloves. He is tightening a wheel nut with the torque wrench from the 'wrench' reference, {WRENCH}. The socket is seated squarely on one wheel nut, the chrome tube sticks straight out to the side parallel to the floor, his right hand grips the black knurled handle at the far end and his left hand steadies the ratchet head. His eyes are on the wheel nut.",
          "The mechanic pulls the handle of the slim chrome torque wrench downward in one smooth, steady motion, the wrench pivoting about the wheel nut, until it gives a single sharp click and stops; he eases off straight away. He lifts the socket off, seats it on the wheel nut on the opposite side of the hub and begins a second pull. The wrench stays a rigid, straight, plain steel tool throughout: it does not bend, change shape or glow. The wheel and truck do not move. Realistic effort and physics. Sound: shop ambience, one sharp metallic torque-wrench click."),
    "6": (4, ["nico", "bay"],
          f"Medium shot in the garage bay beside the red pickup, bonnet closed. {NICO} stands by the driver's door with a rag over his shoulder, holding a smartphone in one hand at chest height and reading it, the screen turned toward him so we see only the plain black back of the phone. He has a rueful half-smile, like someone caught trying to finish early. The pickup's front wheel is in the lower left of frame.",
          "Static camera, one continuous take. The mechanic reads the phone, lets out a small good-natured sigh and shakes his head with a grin, still looking at the phone. He stays where he is. The red pickup beside him is the only vehicle in the garage and does not move. The phone screen is never visible. Light comedy timing, realistic movement. Sound: shop ambience, a soft sigh."),
    "6b": (4, ["nico", "bay", "pickupfront"],
           f"Low medium shot in the garage bay, camera at wheel height. {NICO}, a rag over his shoulder, crouches beside the front wheel of the red pickup, which stands with all its wheels on and on the floor. He holds a smartphone sideways in both hands with its camera aimed at the wheel, filming the brake behind the wheel spokes; we see the plain black back of the phone, not its screen. His eyes are on the phone, concentrating. The red pickup is the only vehicle in the garage; behind him are only the cream wall and the tool board.",
           "Static camera, one continuous take. The mechanic holds the phone steady, filming the wheel, for two seconds. Then he lowers the phone a little, looks at it, and breaks into a satisfied grin with a small nod. Nothing else in the garage moves and no other vehicle appears. The phone screen is never visible. Sound: shop ambience, one soft confirmation chime."),
    "7": (6, ["rosa", "bay"],
          f"Inside a small glass-walled office that looks onto the garage bay. {ROSA} sits at a tidy desk holding a tablet. The tablet screen shows a simple grid of round green dots with one amber dot, and nothing else. Through the glass behind her, the red pickup in the bay under a green lamp.",
          "On the tablet, the single amber dot turns green so every dot is green. The woman leans back in her chair, relaxes her shoulders, and takes a long, satisfied sip from her white mug, with a small smile. Slow push-in. Sound: quiet office, a soft chime, a contented exhale."),
    "8": (6, ["rosa", "customer", "front", "bay"],
          f"At the open bay door in morning sun, medium shot. {CUSTOMER} stands in the foreground holding his car keys in his right hand and a smartphone in his left, looking down at the phone, which is turned toward him so we see only its back. Beside him {ROSA}, both of her hands round her white coffee mug, her hands holding nothing else. The red pickup is parked just behind them.",
          "The man's phone buzzes; he reads it, smiles and nods, then slips the phone into his jacket pocket, gives the keys in his hand a little toss and catch, and walks to the red pickup's driver door. The woman keeps both hands on her white mug the whole time and raises it in a friendly farewell. She never holds any keys. Gentle handheld camera. Sound: street ambience, a phone buzz, keys jingling."),
    "9": (8, ["front"],
          "Locked-off wide shot from across the street of the garage front in bright late-summer light, green leaves on the tree, the roll-up door open and the bay empty. No people, no vehicles.",
          "Time-lapse of half a year passing over the same locked-off view while the small garage is renovated and grows. In order: the tree's leaves turn orange and fall; scaffolding goes up and painters and builders flicker around the building in fast motion as a second bay is built beside the first and the walls are painted; the bare tree stands under a grey winter sky; then fresh green leaves return in bright spring sunshine, the scaffolding comes away, a new sign is up and cars arrive on the clean forecourt. Clouds race overhead and shadows sweep across the building. This is one fixed camera on one town street the whole time: the camera never moves, and the dirt street, the neighbouring houses on the left, the power lines and the position and shape of the tree stay exactly the same throughout; only the leaves on the tree and the garage building itself change. It ends exactly on the finished, larger, freshly painted two-bay workshop. Sound: wind, soft rushing air, faint hammering."),
    "10": (6, ["frame-9-after", "pickupfront", "rosa", "nico", "dog"],
           "(drawn by the 'edits' step from frame-9-after)",
           "The red pickup rolls slowly the last metre to a stop in front of the open bay door and the driver lifts one hand from the wheel in a relaxed wave through the open window. The woman stays where she is and raises her white mug in greeting, the mechanic in the yellow beanie gives one friendly wave with his empty hand, and the small tan dog trots toward the truck wagging its tail. Inside the second bay another mechanic keeps working under the car on the lift. Everyone keeps their natural proportions and the building does not change. Warm, happy, busy mood. Sound: engine idling then off, a cheerful bark, birdsong, faint workshop sounds."),
}

# Stills made by editing another still: name -> (stills handed over, first one is the one to
# change, what to change). Used to tidy the garage in a first frame without redrawing the
# shot, and to draw the shop after it has grown.
TIDY = ("Edit the first photograph and change only the condition of the building. It is the same "
        "small neighbourhood garage, now clean and well looked after: the concrete floor is "
        "smooth, sealed and light grey with no cracks, stains, dust or oil, and the yellow line "
        "on it is crisp and freshly painted; the walls are freshly painted cream with a neat "
        "teal lower band, no stains, no peeling; the roll-up door is clean grey metal with no "
        "rust; tools hang in tidy rows, the benches are orderly, there are no loose cables, "
        "rags or clutter on the floor; the light is bright and clean. Keep everything else "
        "exactly as it is: the same camera position and framing, the same people with the same "
        "faces, clothes, poses and whatever they hold, the same pickup in the same place, the "
        "same room layout. It stays a modest independent shop, not a dealership. No text "
        "anywhere.")
AFTER = ("Edit the first photograph. Keep the same camera position, the same street, the same "
         "tree on the left in full green leaf and the same morning sunlight. The small garage "
         "has been renovated and has grown into a proud, busy, modern independent workshop on "
         "the same corner: the building is now about twice as wide, with two service bays side "
         "by side, each with a new clean roll-up door, both open; the walls are freshly painted "
         "white with a deep petrol-blue lower band and a thin yellow stripe; above the doors is "
         "a larger new yellow sign with the same simple wrench shape and no writing, with neat "
         "lamps over it; the forecourt is clean new paving with fresh yellow parking lines; the "
         "left bay is empty and ready, and in the right bay a car is raised on a lift; two "
         "ordinary customer cars are parked waiting at the right side of the forecourt; a "
         "couple of potted plants stand by the wall. The street in front is clean. No people. "
         "No text, letters, numbers or logos anywhere.")
RETURN = ("The first photograph is the renovated workshop. Keep the building, street, tree, "
          "parked cars and light exactly as they are and add only this: the red pickup from the "
          f"'pickupfront' reference, {PICKUP}, is pulling up on the forecourt in front of the "
          "open left bay door, seen from behind and to the side, with a man with a short beard "
          "in a green jacket at the wheel, his window down. In the left bay doorway stand the "
          "woman from the 'rosa' reference with her white mug and the mechanic from the 'nico' "
          "reference in navy coveralls and a yellow beanie, both smiling toward the pickup, and "
          "the small tan dog with the red bandana from the 'dog' reference stands in front of "
          "them. In the right bay, a second mechanic in navy coveralls works under the car on "
          "the lift. Photorealistic, natural proportions. No text, letters, numbers or logos "
          "anywhere.")
EDITS = {
    "frame-2": (["frame-2"], TIDY + " The clipboard in the foreground and the paper form on it stay "
                "exactly as they are, with the same ruled lines and the same column of pen ticks."),
    "frame-3a": (["frame-3a"], TIDY),
    "frame-6": (["frame-6"], TIDY),
    "frame-6b": (["frame-6b"], TIDY),
    "frame-9-after": (["frame-9"], AFTER),
    "frame-10": (["frame-9-after", "pickupfront", "rosa", "nico", "dog"], RETURN),
}
# Shots whose clip is steered to end on a given still as well as start on its first frame.
LAST_FRAME = {"9": "frame-9-after"}

VEO_NEGATIVE = ("text, captions, subtitles, letters, words, numbers, logos, brand names, "
                "watermark, readable signs, speech, dialogue, talking, music")


_IMAGE_CLIENT = None


def image_client():
    """One client for the whole run: a client that goes out of scope closes its connection."""
    global _IMAGE_CLIENT
    if _IMAGE_CLIENT is None:
        from google import genai
        _IMAGE_CLIENT = genai.Client(vertexai=True, project=PROJECT, location="global")
    return _IMAGE_CLIENT


def make_image(prompt: str, refs: list[Path], dest: Path) -> None:
    from google.genai import types
    parts: list = []
    for ref in refs:
        parts.append(types.Part.from_bytes(data=ref.read_bytes(), mime_type="image/png"))
    lead = ""
    if refs:
        names = ", ".join(r.stem for r in refs)
        lead = (f"The attached reference images show, in order: {names}. Keep each person, "
                "animal, vehicle and building looking exactly as in its reference. Take only the "
                "appearance of the people and the dog from their references and ignore the "
                "backgrounds there: the place is always the garage in the 'bay' and 'front' "
                "references, with cream walls, a grey roll-up door and the yellow sign with "
                "the wrench shape, and the pickup is always the one in the 'bay' reference, "
                "with no maker's badge. ")
    parts.append(lead + LOOK + prompt + NO_WORDS)
    config = types.GenerateContentConfig(
        response_modalities=["IMAGE"],
        image_config=types.ImageConfig(aspect_ratio="16:9", image_size="2K"))
    for attempt in range(8):
        try:
            response = image_client().models.generate_content(
                model=IMAGE_MODEL, contents=parts, config=config)
            break
        except Exception as error:  # noqa: BLE001
            # The image model runs on shared capacity and refuses bursts; a refusal is free.
            if "429" not in str(error) or attempt == 7:
                raise
            time.sleep(20 + 15 * attempt)
    for part in response.candidates[0].content.parts:
        if part.inline_data and part.inline_data.data:
            dest.write_bytes(part.inline_data.data)
            return
    raise RuntimeError(f"{dest.name}: no image came back: {response}")


def unbadge(path: Path) -> None:
    """Edit a still in place so the pickup carries no car maker's emblem anywhere."""
    from google.genai import types
    ask = ("Edit this photograph and change only this: remove every car maker's emblem, badge "
           "and logo from the pickup truck. The grille becomes plain black mesh with nothing "
           "in its centre, the wheel centre caps become plain smooth metal discs, the tailgate "
           "and steering wheel carry no emblem. Keep everything else exactly as it is: same "
           "framing, people, lighting, colours and details. No text anywhere.")
    config = types.GenerateContentConfig(
        response_modalities=["IMAGE"],
        image_config=types.ImageConfig(aspect_ratio="16:9", image_size="2K"))
    for attempt in range(8):
        try:
            response = image_client().models.generate_content(
                model=IMAGE_MODEL, config=config,
                contents=[types.Part.from_bytes(data=path.read_bytes(), mime_type="image/png"), ask])
            break
        except Exception as error:  # noqa: BLE001
            if "429" not in str(error) or attempt == 7:
                raise
            time.sleep(20 + 15 * attempt)
    for part in response.candidates[0].content.parts:
        if part.inline_data and part.inline_data.data:
            path.write_bytes(part.inline_data.data)
            return
    raise RuntimeError(f"{path.name}: no image came back")


def edit_image(stems: list[str], ask: str, dest: Path) -> None:
    """Draw dest by editing the first still named, with any others handed over as references."""
    from google.genai import types
    parts = [types.Part.from_bytes(data=(OUT / f"{stem}.png").read_bytes(), mime_type="image/png")
             for stem in stems]
    if len(stems) > 1:
        ask = "The attached images are, in order: the photograph to edit, then references named " \
              + ", ".join(stems[1:]) + ". " + ask
    config = types.GenerateContentConfig(
        response_modalities=["IMAGE"],
        image_config=types.ImageConfig(aspect_ratio="16:9", image_size="2K"))
    for attempt in range(8):
        try:
            response = image_client().models.generate_content(
                model=IMAGE_MODEL, config=config, contents=[*parts, ask])
            break
        except Exception as error:  # noqa: BLE001
            if "429" not in str(error) or attempt == 7:
                raise
            time.sleep(20 + 15 * attempt)
    for part in response.candidates[0].content.parts:
        if part.inline_data and part.inline_data.data:
            dest.write_bytes(part.inline_data.data)
            return
    raise RuntimeError(f"{dest.name}: no image came back")


def as_jpg(stem: str) -> bytes:
    jpg = OUT / f".{stem}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / f"{stem}.png"), "-vf",
                    "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080",
                    "-q:v", "2", str(jpg)], check=True)
    return jpg.read_bytes()


def make_clip(key: str, dest: Path) -> None:
    from google import genai
    from google.genai import types
    seconds, _, _, motion = SHOTS[key]
    last = ({"last_frame": types.Image(image_bytes=as_jpg(LAST_FRAME[key]), mime_type="image/jpeg")}
            if key in LAST_FRAME else {})
    client = genai.Client(vertexai=True, project=PROJECT, location=VEO_LOCATION)
    prompt = ("Live action, cinematic, natural motion, realistic physics. " + motion +
              " No on-screen text, no speech, no music.")
    operation = client.models.generate_videos(
        model=VEO_MODEL,
        source=types.GenerateVideosSource(
            prompt=prompt,
            image=types.Image(image_bytes=as_jpg(f"frame-{key}"), mime_type="image/jpeg")),
        config=types.GenerateVideosConfig(
            number_of_videos=1, duration_seconds=seconds, aspect_ratio="16:9",
            resolution="1080p", negative_prompt=VEO_NEGATIVE, person_generation="allow_adult",
            generate_audio=True, output_gcs_uri=BUCKET, **last))
    for _ in range(60):
        if operation.done:
            break
        time.sleep(15)
        operation = client.operations.get(operation)
    else:
        raise RuntimeError(f"shot {key}: still running after 15 minutes")
    if getattr(operation, "error", None):
        raise RuntimeError(f"shot {key}: {operation.error}")
    videos = getattr(operation.response, "generated_videos", None) or []
    if not videos:
        raise RuntimeError(f"shot {key}: finished with no video: {operation.response}")
    video = videos[0].video
    if getattr(video, "video_bytes", None):
        dest.write_bytes(video.video_bytes)
    else:
        subprocess.run(["gcloud", "storage", "cp", video.uri, str(dest)], check=True,
                       capture_output=True)


def run(jobs: list[tuple[str, Path, callable]], workers: int) -> int:
    failed = 0

    def one(job):
        name, dest, fn = job
        try:
            fn()
            return f"  wrote   {dest.name}"
        except Exception as error:  # noqa: BLE001 - report every failure, keep the others
            return f"  FAILED  {name}: {str(error)[:400]}"

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for line in pool.map(one, jobs):
            print(line, flush=True)
            failed += "FAILED" in line
    return failed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("what", choices=["refs", "frames", "edits", "unbadge", "clips"])
    parser.add_argument("--only", default="")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--take", default="", help="suffix for an extra take, e.g. b")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    only = [x for x in args.only.split(",") if x]
    jobs = []
    if args.what == "refs":
        for name, prompt in REFS.items():
            dest = OUT / f"{name}.png"
            if (only and name not in only) or (dest.exists() and not args.force):
                continue
            inputs = [OUT / f"{r}.png" for r in REF_INPUTS.get(name, [])]
            jobs.append((name, dest, lambda p=prompt, r=inputs, d=dest: make_image(p, r, d)))
    elif args.what == "unbadge":
        # The image model likes to put a real maker's emblem on the pickup. Name the stills to
        # clean with --only, by file stem: frame-3a, pickupfront.
        for stem in only:
            dest = OUT / f"{stem}.png"
            jobs.append((stem, dest, lambda d=dest: unbadge(d)))
    elif args.what == "edits":
        # Always named with --only, and always redrawn: an edit replaces the still it starts from.
        for stem in only:
            stems, ask = EDITS[stem]
            dest = OUT / f"{stem}.png"
            jobs.append((stem, dest, lambda s=stems, a=ask, d=dest: edit_image(s, a, d)))
    elif args.what == "frames":
        for key, (_, refs, still, _) in SHOTS.items():
            dest = OUT / f"frame-{key}.png"
            if (only and key not in only) or (dest.exists() and not args.force):
                continue
            paths = [OUT / f"{r}.png" for r in refs]
            jobs.append((key, dest, lambda p=still, r=paths, d=dest: make_image(p, r, d)))
    else:
        seconds = 0
        for key in SHOTS:
            dest = OUT / f"clip-{key}{args.take}.mp4"
            if (only and key not in only) or (dest.exists() and not args.force):
                continue
            seconds += SHOTS[key][0]
            jobs.append((key, dest, lambda k=key, d=dest: make_clip(k, d)))
        print(f"  {seconds} s of video on {VEO_MODEL}")
    print(f"  {len(jobs)} to make")
    if jobs and args.what != "clips":
        image_client()
    failed = run(jobs, workers=4 if args.what == "clips" else 2)
    log = OUT / "spend.jsonl"
    with log.open("a") as fh:
        fh.write(json.dumps({"when": time.strftime("%F %T"), "what": args.what,
                             "made": len(jobs) - failed,
                             "seconds": sum(SHOTS[k][0] for k, _, _ in jobs)
                             if args.what == "clips" else 0}) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
