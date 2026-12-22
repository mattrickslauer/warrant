#!/usr/bin/env python3
"""Voice the film's lines with Google's speech model, one WAV per line.

    python3 gen_voice.py [en|es] [--only 3,7] [--voice Sulafat] [--force]

Writes generated/audio/<lang>-<nn>.wav (24 kHz mono). Each line is then transcribed back by
a Gemini model and the transcript printed beside it, since nobody is listening at the time.
A line costs a fraction of a cent.
"""
import argparse, sys, time, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "generated" / "audio"
PROJECT = "warrent-505918"
TTS_MODEL = "gemini-3.8-flash-tts"
CHECK_MODEL = "gemini-3.5-flash"

# The style travels in its own field, never in the words: an instruction written into the
# text gets read aloud (the first pass did exactly that on three lines).
STYLE = {
    "en": "warm, wry storyteller with a smile in the voice; unhurried, friendly, natural",
    "es": ("warm, wry storyteller with a smile in the voice; unhurried, friendly, natural; "
           "neutral Latin American Spanish"),
}

# (start second in the film, line)
LINES = {
    "en": [
        (1.0, "Every shop owner knows this nightmare."),
        (6.2, "The checklist said it was done. The checklist always says that."),
        (10.6, "With Warrant, the job starts by listening to the car."),
        (16.5, "Then the phone gives the instructions, step by step, and asks for proof at each one."),
        (24.1, "The right torque is on the screen, not left to memory."),
        (29.6, "And the job can't close until every step is there."),
        (35.6, "From the office, you see every job, every mechanic, every step."),
        (41.4, "Your customer drives off with the proof, and the next visit already in their calendar."),
        (47.6, "Six months later…"),
        (52.2, "…they're back. And they're not alone."),
        (56.6, "Warrant. Every job done by the book. Every car booked to come back."),
    ],
    "es": [
        (1.0, "Todo dueño de taller ha tenido esta pesadilla."),
        (6.2, "La lista decía que estaba hecho. La lista siempre dice eso."),
        (10.6, "Con Warrant, el trabajo parte escuchando al auto."),
        (16.5, "Después, el teléfono da las instrucciones, paso a paso, y pide una prueba en cada uno."),
        (24.1, "El torque correcto está en la pantalla, no en la memoria."),
        (29.6, "Y el trabajo no se cierra hasta que esté todo."),
        (35.6, "Desde la oficina ves cada trabajo, cada mecánico, cada paso."),
        (41.4, "Tu cliente se va con la prueba, y con la próxima mantención ya en su calendario."),
        (47.6, "Seis meses después…"),
        (52.2, "…vuelve. Y no viene solo."),
        (56.6, "Warrant. Cada trabajo hecho como corresponde. Cada auto de vuelta en tu taller."),
    ],
}

_client = None


def client():
    global _client
    if _client is None:
        from google import genai
        _client = genai.Client(vertexai=True, project=PROJECT, location="global")
    return _client


def speak(lang: str, index: int, text: str, voice: str, dest: Path) -> str:
    from google.genai import types
    import base64, json, subprocess, urllib.request
    token = subprocess.run(["gcloud", "auth", "print-access-token"], capture_output=True,
                           text=True, check=True).stdout.strip()
    # Plain REST: the installed SDK predates the speech_metadata field.
    url = (f"https://aiplatform.googleapis.com/v1beta1/projects/{PROJECT}/locations/global/"
           f"publishers/google/models/{TTS_MODEL}:generateContent")
    body = {"contents": [{"role": "user", "parts": [
                {"text": text, "speech_metadata": {"style": STYLE[lang]}}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    for attempt in range(6):
        try:
            request = urllib.request.Request(
                url, data=json.dumps(body).encode(),
                headers={"Authorization": "Bearer " + token,
                         "Content-Type": "application/json"})
            reply = json.load(urllib.request.urlopen(request, timeout=180))
            part = reply["candidates"][0]["content"]["parts"][0]["inlineData"]
            raw = base64.b64decode(part["data"])
            break
        except Exception as error:  # noqa: BLE001
            detail = error.read().decode()[:300] if hasattr(error, "read") else str(error)[:300]
            if attempt == 5 or " 400" in str(error):
                return f"  FAILED  {lang}-{index:02d}: {error} {detail}"
            time.sleep(10 + 10 * attempt)
    if raw[:4] == b"RIFF":
        dest.write_bytes(raw)
    else:
        with wave.open(str(dest), "wb") as wav:
            wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(24000)
            wav.writeframes(raw)
    with wave.open(str(dest), "rb") as wav:
        seconds = wav.getnframes() / wav.getframerate()
    heard = client().models.generate_content(
        model=CHECK_MODEL,
        contents=[types.Part.from_bytes(data=dest.read_bytes(), mime_type="audio/wav"),
                  "Transcribe exactly what is spoken. Output only the words."]).text.strip()
    return f"  {lang}-{index:02d}  {seconds:4.1f}s  {heard}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("lang", nargs="?", choices=["en", "es"])
    parser.add_argument("--only", default="")
    parser.add_argument("--voice", default="Sulafat")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    only = [int(x) for x in args.only.split(",") if x]
    jobs = []
    for lang in ([args.lang] if args.lang else ["en", "es"]):
        for index, (_, text) in enumerate(LINES[lang], 1):
            dest = OUT / f"{lang}-{index:02d}.wav"
            if (only and index not in only) or (dest.exists() and not args.force):
                continue
            jobs.append((lang, index, text, args.voice, dest))
    client()
    with ThreadPoolExecutor(3) as pool:
        for line in pool.map(lambda j: speak(*j), jobs):
            print(line, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
