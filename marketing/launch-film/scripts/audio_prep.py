"""Hand-made sound effects (ffmpeg synthesis, nothing downloaded) and a beat map for each music track.

    app/.venv/Scripts/python marketing/launch-film/scripts/audio_prep.py

public/sfx/*.wav   click, whoosh, pop, chime (logo sting), paper (soft rustle)
public/beats.json  per track: duration, tempo (BPM), first beat, beat times, and a loudness-based "drop" guess
"""
import json
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / "public"
SR = 48000


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def sfx():
    d = PUB / "sfx"
    d.mkdir(parents=True, exist_ok=True)
    # click: a 2 ms filtered noise tick plus a tiny high sine body, like a trackpad click
    ff("-f", "lavfi", "-i", f"anoisesrc=d=0.035:c=white:a=0.9:r={SR}",
       "-f", "lavfi", "-i", f"sine=f=2400:d=0.035:r={SR}",
       "-filter_complex", "[0]highpass=f=1800,afade=t=out:st=0.002:d=0.02[n];[1]volume=0.25,afade=t=out:st=0:d=0.025[s];"
                          "[n][s]amix=inputs=2:normalize=0,volume=0.7", "-ac", "2", str(d / "click.wav"))
    # whoosh: pink noise through a band-pass sweeping up then down, faded in and out
    ff("-f", "lavfi", "-i", f"anoisesrc=d=0.6:c=pink:a=0.8:r={SR}",
       "-af", "bandpass=f=900:w=1.2,volume='0.2+1.6*sin(PI*t/0.6)':eval=frame,"
              "afade=t=in:d=0.25,afade=t=out:st=0.3:d=0.3,aecho=0.6:0.5:40:0.25,"
              "stereotools=mlev=1:slev=1.4", "-ac", "2", str(d / "whoosh.wav"))
    # pop: a quick downward pitch blip, for UI chips and caption words
    ff("-f", "lavfi", "-i", f"aevalsrc='0.6*sin(2*PI*(900-700*t/0.09)*t)*exp(-t*38)':d=0.12:s={SR}",
       "-ac", "2", str(d / "pop.wav"))
    # chime: a soft major-triad bell (C6 E6 G6 C7) with staggered starts and long decay, for the logo sting
    notes = [(1046.5, 0.0), (1318.5, 0.06), (1568.0, 0.12), (2093.0, 0.2)]
    expr = "+".join(f"0.22*between(t,{s},9)*sin(2*PI*{f}*(t-{s}))*exp(-(t-{s})*2.4)"
                    f"+0.07*between(t,{s},9)*sin(2*PI*{2 * f}*(t-{s}))*exp(-(t-{s})*5)" for f, s in notes)
    ff("-f", "lavfi", "-i", f"aevalsrc='{expr}':d=2.6:s={SR}",
       "-af", "aecho=0.7:0.6:120|240:0.3|0.18,afade=t=out:st=1.8:d=0.8", "-ac", "2", str(d / "chime.wav"))
    # paper: brown noise rustle with a few amplitude flutters, under the field-book opening
    ff("-f", "lavfi", "-i", f"anoisesrc=d=1.2:c=brown:a=0.5:r={SR}",
       "-af", "highpass=f=400,lowpass=f=5000,volume='0.3+0.7*abs(sin(13*t))*abs(sin(5*t))':eval=frame,"
              "afade=t=in:d=0.15,afade=t=out:st=0.8:d=0.4", "-ac", "2", str(d / "paper.wav"))
    print("sfx:", ", ".join(p.name for p in sorted(d.glob("*.wav"))))


def decode(path: Path, sr=11025) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def beats(path: Path) -> dict:
    """Tempo and beat grid from the onset-strength envelope (spectral flux + autocorrelation)."""
    sr, hop, n = 11025, 64, 1024
    x = decode(path, sr)
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    mag = np.log1p(np.abs(np.fft.rfft(frames, axis=1)))
    flux = np.maximum(np.diff(mag, axis=0), 0).sum(axis=1)
    flux = (flux - flux.mean()) / (flux.std() + 1e-9)
    fps = sr / hop
    ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
    lags = np.arange(len(ac))
    bpm_of = 60 * fps / np.maximum(lags, 1)
    ok = (bpm_of >= 70) & (bpm_of <= 180)
    # prefer tempos near 120 (a log-normal weight), the usual choice for beat trackers
    w = np.exp(-0.5 * (np.log2(bpm_of / 120) / 1.0) ** 2)
    lag = int(lags[ok][np.argmax((ac * w)[ok])])
    # sub-frame peak (parabola through the three samples around it), so the grid doesn't drift over a minute
    a, b, c = ac[lag - 1], ac[lag], ac[lag + 1]
    frac = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) else 0.0
    bpm = 60 * fps / (lag + frac)
    # phase: the offset whose comb of beats collects the most onset strength
    period = lag
    per = fps * 60 / bpm
    phase = max(range(int(per)), key=lambda p: flux[np.round(p + per * np.arange(int((len(flux) - p) / per))).astype(int)].sum())
    t0 = phase / fps
    dur = len(x) / sr
    grid = [round(t0 + k * 60 / bpm, 3) for k in range(int((dur - t0) * bpm / 60) + 1)]
    # loudness per second, to find where the track gets big (the "drop")
    rms = [float(np.sqrt(np.mean(x[i * sr:(i + 1) * sr] ** 2) + 1e-12)) for i in range(int(dur))]
    jump = int(np.argmax(np.diff(np.convolve(rms, np.ones(3) / 3, "same")))) + 1 if len(rms) > 4 else 0
    return {"duration": round(dur, 3), "bpm": round(float(bpm), 2), "first_beat": round(t0, 3),
            "beats": grid, "drop_guess_s": jump}


def beat_map():
    out = {}
    for mp3 in sorted((PUB / "music").glob("*.mp3")):
        b = beats(mp3)
        out[mp3.name] = b
        print(f"{mp3.name:52s} {b['duration']:6.1f}s  {b['bpm']:6.1f} BPM  first beat {b['first_beat']:.2f}s  "
              f"drop ~{b['drop_guess_s']}s")
    (PUB / "beats.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sfx()
    beat_map()
