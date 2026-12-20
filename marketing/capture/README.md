# SK Stat capture library

`record.py` drives the **live site** (https://sk-stat.vercel.app) in headless Chrome and records each shot as
its own clip, for the launch film, reels, talks and the website. Every frame is the real app. The cursor is a DOM
overlay (`cursor.js`) that follows the real mouse events, so hovers and clicks behave exactly as they do for a user.

```
app/.venv/Scripts/python marketing/capture/record.py                      # all shots (~7 min)
app/.venv/Scripts/python marketing/capture/record.py --only trait-tabs    # re-record one (comma-separate more)
app/.venv/Scripts/python marketing/capture/record.py --list               # ids, devices, what each shows
app/.venv/Scripts/python marketing/capture/record.py --theme light        # light versions, written as <id>-light.mp4
app/.venv/Scripts/python marketing/capture/record.py --base-url http://127.0.0.1:8000   # a local server instead
```

Set `PYTHONIOENCODING=utf-8` if the console complains about characters. Needs Google Chrome and ffmpeg on PATH.

## Output (`marketing/captures/`, media not committed)
- `<id>.mp4`: H.264 High, yuv420p, BT.709 TV range, constant 60 fps, +faststart, no audio.
  Desktop clips are 1920x1080. Phone clips are 1080x1920 (9:16, Instagram Reels): a 360x640 viewport at 3x.
- `<id>.png`: the poster frame.
- `manifest.json` (committed): id, duration, size, viewport, theme, what each clip shows, tags, problems.
  `--only` updates its entries and keeps the rest.

## How it works
Chrome's screencast (`Page.startScreencast`) sends a timestamped frame each time the page repaints, usually
30–60 a second. ffmpeg then shows each frame for exactly as long as it was on screen and resamples to a steady
60 fps, so the timing stays true and motion stays smooth.

Each shot gets a fresh browser context with these settings:
- Dark theme, unless `--theme light` is passed.
- Clipboard access is allowed.
- WhatsApp, the feedback endpoint and Vercel analytics are blocked, so nothing is ever sent or counted.
- Downloads are thrown away.

Setup steps (loading an example, running an analysis) happen before recording starts.

A shot fails, and the run reports it, if any of these happen:
- A console error.
- A visible spinner or error box at the end.
- A missing end element.
- A length outside 3–10 s.

## Adding a shot
Write an `async def` decorated with `@shot(id, shows, device=..., tags=..., poster=...)`. Do the setup, then call
`await d.start()`, then use the `Director` actions:
- `click`, `tap`, `move_to`, `type`, `replace_text`
- `scroll`, `scroll_to_el`, `reveal`
- `hold`, `wait`
- `must_show`

## Brand assets (`marketing/brand/`)
`logo.svg`, `brand.json` (the light and dark CSS variables from `app/static/app.css` plus key colours) and the
fonts (Inter, Space Grotesk, JetBrains Mono, OFL) are refreshed on every run.
