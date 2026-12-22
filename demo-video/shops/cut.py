#!/usr/bin/env python3
"""Cut the mechanic-shop pitch film from its generated pieces. Costs nothing: ffmpeg only.

    python3 cut.py en|es [--music generated/audio/music-pro-a.mp3] [--voice-dir DIR]

Needs, in ./generated: clip-<shot>.mp4 (gen_film.py), audio/<lang>-NN.wav (gen_voice.py, or
your own recordings under the same names in --voice-dir), a music file, and the end card
frames in endcard-<lang>/ (endcard.mjs). Writes generated/warrant-shops-<lang>.mp4 and .jpg.

The picture is the same in both languages apart from the end card. Only the voice changes.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GEN = HERE / "generated"
FPS = 24

# shot, first and last second used from the clip, seconds it fills in the film, sound level
CUT = [
    ("1", 0.0, 7.0, 5.6, 0.60),    # the wheel rolls past
    ("2", 0.0, 4.0, 5.2, 0.30),    # the ticked checklist
    ("3a", 1.2, 3.8, 2.6, 0.35),   # the pickup pulls in
    ("3b", 0.6, 3.4, 2.8, 0.45),   # the reader goes in
    ("4", 0.2, 7.8, 7.6, 0.35),    # the part, proven
    ("5", 1.5, 7.3, 5.8, 0.55),    # the wrench clicks
    ("6", 0.2, 7.8, 5.4, 0.35),    # not yet: the phone says no
    ("7", 0.0, 6.0, 6.6, 0.30),    # the office, and the coffee
    ("8", 0.0, 5.2, 5.2, 0.30),    # keys and a calendar
    ("9", 0.5, 6.0, 5.0, 0.20),    # the seasons
    ("10", 0.1, 5.9, 5.8, 0.45),   # back again
]
END_CARD = 6.4
# When each voice line starts. Line 11 begins over the last shot and lands on the end card.
VOICE_AT = [1.2, 5.7, 11.4, 16.5, 24.1, 30.0, 35.3, 41.7, 48.3, 52.8, 55.6]
MUSIC_GAIN_DB = -8.5
TOTAL = sum(c[3] for c in CUT) + END_CARD


def run(args, **kw):
    return subprocess.run(args, check=True, capture_output=True, text=True, **kw)


def seconds(path: Path) -> float:
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "default=nw=1:nk=1", str(path)]).stdout)


def tidy_voice(lang: str, voice_dir: Path) -> list[Path]:
    """Trim the silence off both ends of every line and check none runs into the next."""
    out = []
    for i, at in enumerate(VOICE_AT, 1):
        src = voice_dir / f"{lang}-{i:02d}.wav"
        dst = GEN / "audio" / f".trim-{lang}-{i:02d}.wav"
        quiet = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02"
        run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af",
             f"{quiet},areverse,{quiet},areverse,aresample=48000", str(dst)])
        end = at + seconds(dst)
        limit = VOICE_AT[i] if i < len(VOICE_AT) else TOTAL - 0.4
        flag = "" if end <= limit - 0.1 else "   <-- runs into the next line"
        print(f"  line {i:2d}  {at:5.1f} to {end:5.1f}{flag}")
        if flag:
            raise SystemExit(f"{lang} line {i} is too long for its place; shorten it or move VOICE_AT")
        out.append(dst)
    return out


def loudness(args: list[str]) -> dict:
    proc = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args, "-f", "null", "-"],
                          capture_output=True, text=True)
    return json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", proc.stderr, re.S).group(0))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("lang", choices=["en", "es"])
    parser.add_argument("--music", default=str(GEN / "audio" / "music-pro-a.mp3"))
    parser.add_argument("--voice-dir", default=str(GEN / "audio"))
    args = parser.parse_args()
    lang, music = args.lang, Path(args.music)
    lines = tidy_voice(lang, Path(args.voice_dir))

    inputs, parts = [], []
    for shot, *_ in CUT:
        inputs += ["-i", str(GEN / f"clip-{shot}.mp4")]
    n = len(CUT)
    inputs += ["-framerate", str(FPS), "-i", str(GEN / f"endcard-{lang}" / "%04d.png")]
    inputs += ["-i", str(music)]
    for line in lines:
        inputs += ["-i", str(line)]

    video, sound = [], []
    for i, (shot, a, b, fill, level) in enumerate(CUT):
        speed = (b - a) / fill
        parts.append(f"[{i}:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{speed:.5f},fps={FPS},"
                     f"scale=1920:1080,setsar=1,format=yuv420p,trim=0:{fill},setpts=PTS-STARTPTS[v{i}]")
        tempo = f"atempo={speed:.5f}," if abs(speed - 1) > 0.01 else ""
        parts.append(f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,{tempo}aresample=48000,"
                     f"aformat=channel_layouts=stereo,apad,atrim=0:{fill},asetpts=PTS-STARTPTS,"
                     f"afade=in:d=0.08,afade=out:st={fill - 0.1:.2f}:d=0.1,volume={level}[a{i}]")
        video.append(f"[v{i}]"); sound.append(f"[a{i}]")
    parts.append(f"[{n}:v]scale=1920:1080:out_color_matrix=bt709:out_range=tv,setsar=1,"
                 f"format=yuv420p,fps={FPS},trim=0:{END_CARD},setpts=PTS-STARTPTS[vend]")
    parts.append(f"{''.join(video)}[vend]concat=n={n + 1}:v=1:a=0,"
                 f"fade=in:d=0.4,fade=out:st={TOTAL - 0.5}:d=0.5[vout]")
    parts.append(f"{''.join(sound)}concat=n={n}:v=0:a=1,apad,atrim=0:{TOTAL}[amb]")

    voice = []
    for j, at in enumerate(VOICE_AT):
        ms = int(at * 1000)
        parts.append(f"[{n + 2 + j}:a]highpass=f=70,aformat=channel_layouts=stereo,"
                     f"adelay={ms}|{ms}[l{j}]")
        voice.append(f"[l{j}]")
    parts.append(f"{''.join(voice)}amix=inputs={len(voice)}:normalize=0,apad,atrim=0:{TOTAL},"
                 f"acompressor=threshold=-20dB:ratio=3:attack=10:release=200:makeup=2,"
                 f"volume=VOICEGAINdB,asplit=2[vo][key]")
    stretch = seconds(music) / (TOTAL + 0.2)
    parts.append(f"[{n + 1}:a]atempo={stretch:.5f},aresample=48000,aformat=channel_layouts=stereo,"
                 f"atrim=0:{TOTAL},volume={MUSIC_GAIN_DB}dB,afade=in:d=0.3,"
                 f"afade=out:st={TOTAL - 1.2}:d=1.2[mus]")
    parts.append("[mus][key]sidechaincompress=threshold=0.03:ratio=5:attack=40:release=450[duck]")
    parts.append("[amb][duck][vo]amix=inputs=3:normalize=0,volume=-1.5dB,alimiter=limit=0.7:level=false[mix]")
    graph = ";".join(parts)

    # The voice sets the level: measure it alone, then bring it to a broadcast-style -17 LUFS.
    probe = []
    for j, at in enumerate(VOICE_AT):
        probe += ["-i", str(lines[j])]
    joined = "".join(f"[{j}:a]" for j in range(len(lines)))
    found = loudness([*probe, "-filter_complex",
                      f"{joined}concat=n={len(lines)}:v=0:a=1,"
                      "acompressor=threshold=-20dB:ratio=3:attack=10:release=200:makeup=2,"
                      "loudnorm=print_format=json", ])
    gain = -17.0 - float(found["input_i"])
    graph = graph.replace("VOICEGAINdB", f"{gain:.2f}dB")
    print(f"  voice measured {found['input_i']} LUFS, gain {gain:+.1f} dB; "
          f"music played {stretch:.3f}x to end with the picture")

    out = GEN / f"warrant-shops-{lang}.mp4"
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", graph,
         "-map", "[vout]", "-map", "[mix]", "-t", f"{TOTAL}",
         "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-maxrate", "3500k", "-bufsize", "7000k",
         "-pix_fmt", "yuv420p",
         "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
         "-color_trc", "bt709", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", str(out)])
    run(["ffmpeg", "-v", "error", "-y", "-ss", "2.6", "-i", str(out), "-frames:v", "1",
         "-q:v", "3", str(out.with_suffix(".jpg"))])
    final = loudness(["-i", str(out), "-af", "loudnorm=print_format=json"])
    print(f"  wrote {out.name}: {seconds(out):.1f} s, {out.stat().st_size / 1e6:.1f} MB, "
          f"{final['input_i']} LUFS, peak {final['input_tp']} dBTP")
    return 0


if __name__ == "__main__":
    sys.exit(main())
