"""Voiceover takes for the SK Stat film (Microsoft neural voice via edge-tts).

    app/.venv/Scripts/python marketing/launch-film/scripts/voiceover.py

Writes public/vo/<take>/<line>.mp3 plus public/vo/<take>/timing.json: each line's duration and its words with
start/end times (seconds), which drive the kinetic captions. The script text is sent to Microsoft's speech service.
"""
import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

OUT = Path(__file__).resolve().parents[1] / "public" / "vo"

LINES = {
    "struggle": "Every harvest ends with a pile of numbers... and weeks of struggling to make sense of them.",
    "reveal": "Meet SK Stat.",
    "how": "Paste your data, click once, and get every table your thesis needs: done right, in seconds.",
    "who": "Free for every student and scientist. Works on your phone. Results you can trust.",
    "end": "SK Stat. Statistics, made simple for agriculture.",
}

TAKES = {
    "A-neerja-natural": dict(voice="en-IN-NeerjaNeural", rate="+0%", pitch="+0Hz"),
    "B-neerja-warm": dict(voice="en-IN-NeerjaNeural", rate="-7%", pitch="-3Hz"),
    "C-neerja-expressive": dict(voice="en-IN-NeerjaExpressiveNeural", rate="-2%", pitch="+0Hz"),
}


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return round(float(out.strip()), 3)


async def line(take: str, key: str, text: str, cfg: dict) -> dict:
    d = OUT / take
    d.mkdir(parents=True, exist_ok=True)
    mp3 = d / f"{key}.mp3"
    words = []
    com = edge_tts.Communicate(text, cfg["voice"], rate=cfg["rate"], pitch=cfg["pitch"], boundary="WordBoundary")
    with open(mp3, "wb") as f:
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = chunk["offset"] / 1e7
                words.append({"text": chunk["text"], "start": round(s, 3), "end": round(s + chunk["duration"] / 1e7, 3)})
    return {"file": f"vo/{take}/{key}.mp3", "text": text, "duration": duration(mp3), "words": words}


async def main():
    for take, cfg in TAKES.items():
        timing = {"take": take, **cfg, "lines": {}}
        for key, text in LINES.items():
            timing["lines"][key] = await line(take, key, text, cfg)
        (OUT / take / "timing.json").write_text(json.dumps(timing, indent=2), encoding="utf-8")
        # one file per take to listen to: the five lines with 0.8 s of silence between them
        keys = list(LINES)
        cmd = ["ffmpeg", "-y", "-loglevel", "error"]
        for k in keys:
            cmd += ["-i", str(OUT / take / f"{k}.mp3")]
        parts = "".join(f"[{n}:a]aresample=48000,aformat=channel_layouts=mono,apad=pad_dur=0.8[a{n}];" for n in range(len(keys)))
        joined = "".join(f"[a{n}]" for n in range(len(keys)))
        cmd += ["-filter_complex", parts + f"{joined}concat=n={len(keys)}:v=0:a=1[out]", "-map", "[out]",
                "-c:a", "libmp3lame", "-q:a", "2", str(OUT / f"take-{take}.mp3")]
        subprocess.run(cmd, check=True)
        total = sum(v["duration"] for v in timing["lines"].values())
        print(f"{take:22s} " + "  ".join(f"{k} {v['duration']:.1f}s" for k, v in timing["lines"].items()) + f"  = {total:.1f}s")


if __name__ == "__main__":
    asyncio.run(main())
