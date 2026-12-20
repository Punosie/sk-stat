# SK Stat launch film (Remotion)

A ~60 s product film built only from real app captures (`marketing/captures/`, from `marketing/capture/record.py`)
and hand-built motion graphics. It is not part of the deployed app.

## Build
```
cd marketing/launch-film
npm install                                                     # once (Remotion 4.0.550, React 19)
../../app/.venv/Scripts/python scripts/voiceover.py             # voice takes A/B/C (edge-tts, en-IN Neerja)
../../app/.venv/Scripts/python scripts/audio_prep.py            # sound effects (synthesised) + beat maps
node prepare.mjs                                                # link captures, brand, timings into public/ and src/
npm run studio                                                  # preview and edit
node render.mjs                                                 # all outputs, 60 fps, -14 LUFS
node render.mjs --fps 30 --only Film-16x9 --take B              # a quick cut with another voice take
node render.mjs --only Film-16x9 --stills 0,8,14,30,45,58       # review frames
```
Rendering uses the locally installed Google Chrome (no browser download).

## Outputs (`out/`, not committed)
| Composition | Size | Length | Music |
|---|---|---|---|
| Film-16x9 | 1920x1080 | 60 s | #3 yourtunes "Uplifting Corporate" |
| Film-9x16 | 1080x1920 (Reels) | 60 s | #3 |
| Film-1x1 | 1080x1080 | 60 s | #3 |
| Teaser-16x9 / Teaser-9x16 | as named | 15 s | #6 maeve-reels "Catchy Reels School" |
| Poster | 1920x1080 PNG | | |

## Story
0–8 s the struggle: a field book is filled in, then turns into a messy spreadsheet (music only) ·
8–14 s logo reveal on the music's lift · 14–40 s seven app shots, cut on the beat ·
40–52 s phone + "Free · No sign-up · Your data stays yours" · 52–60 s end card with sk-stat.vercel.app.

## Assets and licences
- Music: Pixabay Content License (free, no attribution needed), files in `public/music/` (not committed).
  Sources: pixabay.com/music/corporate-uplifting-corporate-201556/ and
  pixabay.com/music/old-school-hip-hop-catchy-reels-school-529806/ (plus four alternatives listed in `public/beats.json`).
- Voice: Microsoft neural TTS via edge-tts (en-IN-NeerjaNeural).
- Sound effects: synthesised with ffmpeg in `scripts/audio_prep.py`.
- Fonts: Inter, Space Grotesk, JetBrains Mono (SIL OFL), from the app.
