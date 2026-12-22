#!/usr/bin/env python3
"""Generate the pieces of the mechanic-shop pitch film (version 2) with Google models.

    python3 gen_film.py refs   [--only rosa,nico] [--force]   cast and place stills
    python3 gen_film.py frames [--only 1,4]       [--force]   first frame of every shot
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
        "a navy work shirt with rolled sleeves, reading glasses on a cord round her neck, "
        "holding a plain white coffee mug")
NICO = ("Nico, the mechanic: a man in his late twenties with short dark hair under a yellow "
        "beanie, navy coveralls, an easy grin")
CUSTOMER = "the customer: a man in his forties with a short beard, wearing a green jacket"
DOG = "Tuerca, the shop dog: a small scruffy tan mixed-breed dog wearing a red bandana"
PICKUP = ("a dusty red mid-size pickup truck about ten years old, with no badges and a "
          "blank licence plate")
SHOP = ("a small single-bay corner garage with a grey roll-up door, cream walls, a bold "
        "yellow line painted on the concrete floor, tool boards on the wall, and above the "
        "door a blank yellow sign bearing only a simple wrench shape")

REFS = {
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
          f"Over a clipboard held in the foreground, in soft focus at the bottom of frame: a paper form with a column of small boxes, each holding the same pen tick, the rest of the page faint ruled lines. In sharp focus behind it, {ROSA} looks over her reading glasses, unconvinced, one eyebrow raised. Far behind her, out of focus in the bay, the mechanic in a yellow beanie.",
          "The woman looks down at the clipboard, then slowly raises her eyes over her glasses with a sceptical look. Behind her, out of focus, the mechanic in the yellow beanie gives a small innocent shrug. Gentle handheld camera. Sound: quiet shop ambience."),
    "3a": (4, ["front", "bay"],
           f"View from inside the garage bay looking out through the open roll-up door to the sunny street. {PICKUP.capitalize()} is turning in from the street, nose just entering the doorway, headlights on. The yellow line on the floor leads from the camera to the truck.",
           "The red pickup drives slowly forward into the garage bay along the yellow floor line and comes to a gentle stop close to the camera. Sound: engine idling, tyres on concrete, then the engine switches off."),
    "3b": (4, ["nico"],
           "Low angle inside a pickup truck cab, the footwell under the steering column. A man's hand in a navy coverall sleeve holds a small plain black plastic device with a short plug, about to push it into a socket under the dashboard. A yellow beanie is just visible at the top edge of frame.",
           "The hand pushes the small black device firmly into the socket under the dashboard and lets go. A small blue light on the device starts to pulse slowly. Sound: a soft click, then a quiet electronic chirp."),
    "4": (8, ["nico", "bay"],
          f"Medium shot beside the front wing of the red pickup in the garage bay. A smartphone is propped upright on the wing in the foreground, its screen a plain dark grey. {NICO} stands behind it holding a plain brown cardboard box in one hand and a new grey brake pad in the other, looking at the phone.",
          "The mechanic holds the plain cardboard box and the brake pad up toward the phone's camera and keeps them still for a moment. The phone screen turns solid bright green with one large white tick shape. The mechanic grins, nods, and sets the box down on the wing. Sound: shop ambience, a bright confirmation chime."),
    "5": (8, ["bay"],
          "Macro close-up of the front wheel of a red pickup truck in a garage. A chrome torque wrench with a black handle sits on one wheel nut, held by a hand in a black work glove. A small white indicator light glows on the wrench handle. In the soft background, a smartphone propped on the wing shows a plain dark grey screen.",
          "The gloved hand pulls the torque wrench handle down steadily until the wrench gives a sharp click and stops. The small light on the wrench handle changes from white to green. A moment later the phone in the soft background turns green. Sound: the ratchet, one sharp metallic click, a soft chime."),
    "6": (8, ["nico", "bay"],
          f"Medium wide shot in the garage bay. {NICO} reaches up toward a set of car keys hanging on a hook on the wall at the right of frame. In the left foreground a smartphone propped on the red pickup's wing glows solid amber. The red pickup fills the left half of the frame.",
          "The mechanic's hand stops just short of the keys. He looks over at the amber phone, lets out a good-natured sigh and smiles, then walks back to the pickup and picks up the phone. The phone screen turns from amber to solid green with a white tick shape. Light comedy timing. Sound: shop ambience, a soft warning tone, then a bright chime."),
    "7": (6, ["rosa", "bay"],
          f"Inside a small glass-walled office that looks onto the garage bay. {ROSA} sits at a tidy desk holding a tablet. The tablet screen shows a simple grid of round green dots with one amber dot, and nothing else. Through the glass behind her, the red pickup in the bay under a green lamp.",
          "On the tablet, the single amber dot turns green so every dot is green. The woman leans back in her chair, relaxes her shoulders, and takes a long, satisfied sip from her white mug, with a small smile. Slow push-in. Sound: quiet office, a soft chime, a contented exhale."),
    "8": (6, ["rosa", "customer", "front", "bay"],
          f"At the open bay door in morning sun. {ROSA} holds out a set of car keys to {CUSTOMER}, who holds a smartphone in his other hand. The phone screen shows a plain white calendar-page shape with a yellow dot. The red pickup is parked just behind them.",
          "The man takes the keys, glances at his phone as it buzzes, taps the screen with his thumb and smiles. The woman raises her white mug in a friendly farewell as he turns toward the red pickup. Gentle handheld camera. Sound: street ambience, a phone buzz, a soft chime."),
    "9": (6, ["front"],
          "Locked-off wide shot from across the street of the garage front in bright summer light, green leaves on the trees, the roll-up door open. No people, no vehicles.",
          "Time-lapse of the seasons passing over the same locked-off view: summer sun, then autumn with orange leaves blowing along the street, then winter with snow settling on the pavement and roof, then the snow melts into bright spring sunshine with fresh green leaves. Clouds race overhead and shadows sweep across the building. The camera never moves. Sound: wind, soft rushing air."),
    "10": (6, ["front", "bay", "rosa", "nico", "dog"],
           f"Wide shot of the garage front in bright spring sunshine. {PICKUP.capitalize()} is pulling up to the open bay door, a man in a green jacket at the wheel with his arm out of the window. {ROSA} and {NICO} stand in the doorway, and the small tan dog with the red bandana stands in front of them.",
           "The red pickup rolls to a stop at the bay door and the driver waves from the window. The woman raises her white mug in greeting, the mechanic in the yellow beanie waves with a rag in his hand, and the small tan dog trots toward the truck wagging its tail. Warm, happy mood. Sound: engine, a cheerful bark, birdsong."),
}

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


def make_clip(key: str, dest: Path) -> None:
    from google import genai
    from google.genai import types
    seconds, _, _, motion = SHOTS[key]
    frame = OUT / f"frame-{key}.png"
    jpg = OUT / f".frame-{key}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(frame), "-vf",
                    "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080",
                    "-q:v", "2", str(jpg)], check=True)
    client = genai.Client(vertexai=True, project=PROJECT, location=VEO_LOCATION)
    prompt = ("Live action, cinematic, natural motion, realistic physics. " + motion +
              " No on-screen text, no speech, no music.")
    operation = client.models.generate_videos(
        model=VEO_MODEL,
        source=types.GenerateVideosSource(
            prompt=prompt,
            image=types.Image(image_bytes=jpg.read_bytes(), mime_type="image/jpeg")),
        config=types.GenerateVideosConfig(
            number_of_videos=1, duration_seconds=seconds, aspect_ratio="16:9",
            resolution="1080p", negative_prompt=VEO_NEGATIVE, person_generation="allow_adult",
            generate_audio=True, output_gcs_uri=BUCKET))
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
    parser.add_argument("what", choices=["refs", "frames", "clips"])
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
            jobs.append((name, dest, lambda p=prompt, d=dest: make_image(p, [], d)))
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
