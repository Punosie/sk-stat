"""Record the SK Stat capture library: one short, clean clip per shot from the live site.

Each shot runs in a fresh headless Chrome context. Chrome's screencast (CDP Page.startScreencast) streams
timestamped frames at the page's real pixel size; ffmpeg turns them into a constant 60 fps H.264 MP4 that
holds every frame for exactly as long as it was on screen. A DOM cursor (cursor.js) makes mouse moves,
clicks and phone taps visible.

    app/.venv/Scripts/python marketing/capture/record.py                 # every shot
    app/.venv/Scripts/python marketing/capture/record.py --only trait-tabs,excel-export
    app/.venv/Scripts/python marketing/capture/record.py --list
    app/.venv/Scripts/python marketing/capture/record.py --theme light   # writes <id>-light.mp4

Output: marketing/captures/<id>.mp4, <id>.png (poster) and manifest.json; brand assets in marketing/brand/.
Nothing is sent: WhatsApp and the feedback endpoint are blocked, downloads are thrown away.
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import json
import math
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

from playwright.async_api import Page, async_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "marketing" / "captures"
BRAND = ROOT / "marketing" / "brand"
STATIC = ROOT / "app" / "static"
TEST_DATA = ROOT / "test-data" / "multi-character"
BASE_URL = "https://sk-stat.vercel.app"
FPS = 60
MIN_S, MAX_S = 3.0, 10.0

VIEWPORTS = {
    "desktop": dict(viewport={"width": 1920, "height": 1080}, device_scale_factor=1),
    # Instagram Reels / Stories: 1080 x 1920 (9:16) from a common Android phone viewport at 3x
    "phone": dict(viewport={"width": 360, "height": 640}, device_scale_factor=3, is_mobile=True, has_touch=True,
                  user_agent=("Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) "
                              "Chrome/131.0.0.0 Mobile Safari/537.36")),
}
BLOCK = re.compile(r"whatsapp\.com|wa\.me|/api/feedback|/_vercel/(insights|speed-insights)")
IGNORED_CONSOLE = re.compile(r"ERR_FAILED|ERR_BLOCKED|net::ERR_ABORTED|status of 400")


# ---------------------------------------------------------------- shots registry
@dataclass
class Shot:
    id: str
    shows: str
    fn: object
    device: str = "desktop"
    tags: list = field(default_factory=list)
    poster: float | None = None      # seconds into the clip; default: 0.4 s before the end


SHOTS: list[Shot] = []


def shot(id, shows, device="desktop", tags=(), poster=None):
    def deco(fn):
        SHOTS.append(Shot(id, shows, fn, device, list(tags), poster))
        return fn
    return deco


# ---------------------------------------------------------------- recorder
class Recorder:
    def __init__(self, page: Page, frames_dir: Path, size: tuple[int, int]):
        self.page, self.dir, self.size = page, frames_dir, size
        self.frames: list[tuple[Path, float]] = []
        self.cdp = None
        self.t_start = self.t_stop = None
        self._pending: set = set()

    async def start(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        self.cdp = await self.page.context.new_cdp_session(self.page)
        self.cdp.on("Page.screencastFrame", self._on_frame)
        w, h = self.size
        self.t_start = time.time()
        await self.cdp.send("Page.startScreencast",
                            {"format": "jpeg", "quality": 95, "maxWidth": w, "maxHeight": h, "everyNthFrame": 1})

    def _on_frame(self, ev):
        ts = ev["metadata"].get("timestamp") or time.time()
        p = self.dir / f"{len(self.frames):06d}.jpg"
        p.write_bytes(base64.b64decode(ev["data"]))
        self.frames.append((p, ts))
        t = asyncio.ensure_future(self.cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]}))
        self._pending.add(t)
        t.add_done_callback(self._pending.discard)

    async def stop(self):
        self.t_stop = time.time()
        await self.cdp.send("Page.stopScreencast")
        await asyncio.sleep(0.1)
        try:
            await self.cdp.detach()
        except Exception:
            pass

    def encode(self, mp4: Path) -> float:
        if not self.frames:
            raise RuntimeError("no frames captured")
        # the first frame shows from the start of the clip; each frame lasts until the next one arrives
        t0 = min(self.t_start, self.frames[0][1])
        times = [max(ts - t0, 0.0) for _, ts in self.frames]
        times[0] = 0.0
        end = max(self.t_stop - t0, times[-1] + 1 / FPS)
        lines = []
        for i, (p, _) in enumerate(self.frames):
            nxt = times[i + 1] if i + 1 < len(times) else end
            lines.append(f"file '{p.as_posix()}'\nduration {max(nxt - times[i], 0.0005):.6f}")
        lines.append(f"file '{self.frames[-1][0].as_posix()}'")   # concat demuxer ignores the last duration otherwise
        lst = self.dir / "frames.txt"
        lst.write_text("\n".join(lines), encoding="utf-8")
        w, h = self.size
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
               # JPEG frames are full range: convert to standard (TV) range BT.709, which players, editors
               # and Instagram expect
               "-vf", f"fps={FPS},scale={w}:{h}:flags=lanczos+accurate_rnd+full_chroma_int:in_range=pc:out_range=tv"
                      ":out_color_matrix=bt709,format=yuv420p",
               "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "14",
               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
               "-movflags", "+faststart", "-an", "-t", f"{end:.3f}", str(mp4)]
        subprocess.run(cmd, check=True)
        return end


# ---------------------------------------------------------------- director: human-paced actions
def _ease(t):
    return 4 * t * t * t if t < .5 else 1 - (-2 * t + 2) ** 3 / 2


class Director:
    def __init__(self, page: Page, base: str, device: str, rec: Recorder):
        self.page, self.base, self.device, self.rec = page, base, device, rec
        self.mouse = (1500.0, 760.0)
        self.expect: list[str] = []      # selectors that must be visible when the clip ends

    @property
    def phone(self):
        return self.device == "phone"

    # ---- setup (before recording)
    async def goto(self, path="/"):
        await self.page.goto(self.base + path, wait_until="networkidle")
        await self.page.evaluate("document.fonts.ready.then(() => true)")
        if path.startswith("/#") and path not in ("/#template",):
            await self.page.wait_for_selector("#runBtn, .tpl-page", timeout=20000)
        if not self.phone:
            await self.page.mouse.move(*self.mouse)
        await self.hold(400)

    async def start(self):
        await self.rec.start()
        await self.hold(250)

    # ---- primitives
    async def hold(self, ms):
        await asyncio.sleep(ms / 1000)

    async def center(self, sel, jitter=True):
        loc = self.page.locator(sel).filter(visible=True).first
        await loc.wait_for(state="visible", timeout=20000)
        b = await loc.bounding_box()
        jx = random.uniform(-.12, .12) * min(b["width"], 60) if jitter else 0
        jy = random.uniform(-.12, .12) * min(b["height"], 30) if jitter else 0
        return b["x"] + b["width"] / 2 + jx, b["y"] + b["height"] / 2 + jy

    async def scroll(self, y, ms=1200, sel=None):
        await self.page.evaluate("([y, ms, sel]) => window.__cap.scroll(y, ms, sel)", [y, ms, sel])

    async def scroll_by(self, dy, ms=1200):
        y = await self.page.evaluate("document.scrollingElement.scrollTop")
        await self.scroll(y + dy, ms)

    async def reveal(self, sel, ms=900, where=0.45):
        """Smoothly scroll so the element sits at `where` of the viewport height (only if it is not already in view)."""
        loc = self.page.locator(sel).filter(visible=True).first
        await loc.wait_for(state="visible", timeout=20000)
        b = await loc.bounding_box()
        vh = (await self.page.evaluate("innerHeight"))
        if b and 60 <= b["y"] and b["y"] + min(b["height"], vh * .5) <= vh - 40:
            return
        top = await self.page.evaluate("document.scrollingElement.scrollTop")
        await self.scroll(top + b["y"] - vh * where, ms)

    async def scroll_to_el(self, sel, ms=1200, where=0.12):
        loc = self.page.locator(sel).first
        await loc.wait_for(state="attached", timeout=20000)
        b = await loc.bounding_box()
        vh = await self.page.evaluate("innerHeight")
        top = await self.page.evaluate("document.scrollingElement.scrollTop")
        await self.scroll(top + b["y"] - vh * where, ms)

    async def move_to(self, target, ms=None):
        if self.phone:
            return
        x1, y1 = target if isinstance(target, tuple) else await self.center(target)
        x0, y0 = self.mouse
        dist = math.hypot(x1 - x0, y1 - y0)
        ms = ms or min(900, max(380, 260 + dist * 0.55))
        # one bezier control point off the straight line, as a hand would curve
        nx, ny = -(y1 - y0), (x1 - x0)
        n = math.hypot(nx, ny) or 1
        bend = random.uniform(-0.18, 0.18) * dist
        cx, cy = (x0 + x1) / 2 + nx / n * bend, (y0 + y1) / 2 + ny / n * bend
        t_start = time.perf_counter()
        while True:
            t = min(1.0, (time.perf_counter() - t_start) * 1000 / ms)
            e = _ease(t)
            x = (1 - e) ** 2 * x0 + 2 * (1 - e) * e * cx + e * e * x1
            y = (1 - e) ** 2 * y0 + 2 * (1 - e) * e * cy + e * e * y1
            await self.page.mouse.move(x, y)
            if t >= 1:
                break
            await asyncio.sleep(1 / 90)
        self.mouse = (x1, y1)

    async def click(self, sel, reveal=True, pause=350):
        if reveal:
            await self.reveal(sel)
        if self.phone:
            return await self.tap(sel, reveal=False)
        await self.move_to(sel)
        await self.hold(pause)
        await self.page.mouse.down()
        await self.hold(90)
        await self.page.mouse.up()

    async def click_at(self, xy, pause=300):
        await self.move_to(xy)
        await self.hold(pause)
        await self.page.mouse.down()
        await self.hold(90)
        await self.page.mouse.up()

    async def tap(self, sel, reveal=True):
        if reveal:
            await self.reveal(sel)
        x, y = await self.center(sel)
        await self.page.evaluate("([x, y]) => window.__cap.touch(x, y)", [x, y])
        await self.hold(180)
        await self.page.touchscreen.tap(x, y)

    async def type(self, text, lo=70, hi=140):
        for ch in text:
            await self.page.keyboard.type(ch)
            await asyncio.sleep(random.uniform(lo, hi) / 1000 * (1.8 if ch == " " else 1))

    async def replace_text(self, sel, text, lo=70, hi=130, pause=350):
        await self.click(sel, pause=pause)
        await self.page.keyboard.press("Control+A")
        await self.hold(120)
        await self.type(text, lo, hi)

    async def wait(self, sel, timeout=30000):
        await self.page.wait_for_selector(sel, state="visible", timeout=timeout)

    def must_show(self, *sels):
        self.expect += sels

    # ---- common setups (off camera)
    async def results(self, mod="rbd"):
        await self.goto(f"/#{mod}")
        await self.page.click("[data-act=example-all]")
        await self.page.click("#runBtn")
        await self.page.wait_for_selector("#out:not([hidden]) .res-head", timeout=45000)
        await self.hold(1800)                       # let entry animations finish
        await self.toast_gone()
        await self.page.evaluate("document.scrollingElement.scrollTop = 0")
        await self.hold(300)

    async def frame_results(self):
        """Put the results header in the upper third, so the buttons and the first tables are on screen."""
        await self.page.evaluate("document.scrollingElement.scrollTop = "
                                 "document.querySelector('#out').getBoundingClientRect().top + scrollY - 220")
        await self.hold(300)

    async def toast_gone(self):
        """Wait for a setup toast ("Example loaded...") to leave, so it never shows in a clip it doesn't belong to."""
        try:
            await self.page.wait_for_selector("#toast", state="hidden", timeout=15000)
        except Exception:
            await self.page.evaluate("document.querySelector('#toast').hidden = true")

    async def clear_data(self):
        """Empty the data box (off camera), so a level change never flags the example data as wrong."""
        await self.page.fill("#f_data", "")
        await self.page.dispatch_event("#f_data", "input")
        await self.hold(200)

    async def splitsplit_form(self):
        await self.goto("/#splitsplit")
        await self.clear_data()
        for name, val in (("a", "4"), ("b", "3"), ("c", "3"), ("names", "Variety, Geometry, Nitrogen")):
            await self.page.fill(f"#f_{name}", val)

    async def open_upload(self):
        async with self.page.expect_file_chooser() as fc:
            await self.click('[data-act=upload][data-target="data"]')
        await (await fc.value).set_files(str(TEST_DATA / "splitsplit_blocks_per_character.xlsx"))
        await self.wait("#uploadDlg[open] #uploadPreview table")
        sheet = self.page.locator("#upSheet")
        if await sheet.count():
            cur = await sheet.evaluate("s => s.value")
            if "Blocks" not in cur:
                await sheet.select_option(label="Blocks per character")
                await self.page.wait_for_function(
                    "() => (document.querySelector('#uploadInfo')||{}).textContent.includes('Blocks')", timeout=15000)
        await self.hold(500)


# ---------------------------------------------------------------- the shots
@shot("home-hero", "Home page: headline and the slowly turning 3D response surface", tags=["home", "hero"], poster=3)
async def _(d: Director):
    await d.goto("/")
    await d.start()
    await d.hold(1800)
    await d.move_to((1180, 470), 1400)
    await d.hold(2600)
    d.must_show(".hero h1")


@shot("home-groups-scroll", "Home page scrolling down to all analyses, grouped by section", tags=["home", "catalogue"])
async def _(d: Director):
    await d.goto("/")
    await d.start()
    await d.hold(600)
    await d.scroll_to_el("#allAnalyses", 4200, where=0.05)
    await d.hold(400)
    cards = d.page.locator("#allAnalyses a, #allAnalyses button").filter(has_text="analyses")
    for i in (0, 2):
        if await cards.count() > i:
            b = await cards.nth(i).bounding_box()
            await d.move_to((b["x"] + b["width"] * .4, b["y"] + b["height"] * .45), 800)
            await d.hold(350)
    await d.hold(500)
    d.must_show("#allAnalyses")


@shot("search-split-plot", "Searching the analysis menu for \"split plot\"", tags=["menu", "search"])
async def _(d: Director):
    await d.goto("/#crd")
    await d.start()
    await d.hold(500)
    await d.click("#search")
    await d.hold(300)
    await d.type("split plot", 90, 150)
    await d.hold(300)
    await d.move_to((420, 520), 700)
    await d.hold(900)
    d.must_show('.nav-item[data-id="split"]')


@shot("choose-analysis", "Opening Experimental Designs in the menu and choosing RBD; its form opens", tags=["menu", "form"])
async def _(d: Director):
    await d.goto("/#crd")
    await d.start()
    await d.hold(400)
    await d.click('.nav-group:has(.nav-item[data-id="rbd"]) > button')
    await d.hold(500)
    await d.click('.nav-item[data-id="rbd"]')
    await d.hold(300)
    await d.move_to((1000, 560), 700)
    await d.hold(1200)
    d.must_show("#runBtn", '.nav-item.active[data-id="rbd"]')


@shot("rbd-example-analyse", "RBD: Load example, Analyse, results appear", tags=["rbd", "analyse", "results"])
async def _(d: Director):
    await d.goto("/#rbd")
    await d.start()
    await d.hold(500)
    await d.click("[data-act=example-all]")
    await d.hold(700)
    await d.click("#runBtn")
    await d.wait("#out:not([hidden]) .res-head", 45000)
    await d.hold(2800)
    d.must_show("#out .res-head")


@shot("rbd-results-scroll", "Slow scroll over the RBD results: ANOVA, SE(m), C.D., C.V., mean groups",
      tags=["rbd", "results", "tables"], poster=2.5)
async def _(d: Director):
    await d.results("rbd")
    await d.page.evaluate("document.querySelector('#out').scrollIntoView({block: 'start'})")
    await d.move_to((1780, 600), 300)
    await d.hold(400)
    await d.start()
    await d.hold(600)
    await d.scroll_to_el("#sec7", 6800, where=0.08)
    await d.hold(900)
    d.must_show("#sec7")


@shot("bar-chart-letters", "Bar chart of treatment means with letter groups; hovering a bar",
      tags=["rbd", "graph", "chart"])
async def _(d: Director):
    await d.results("rbd")
    await d.page.evaluate("document.querySelector('#sec7 .chart').scrollIntoView({block: 'center'})")
    await d.hold(400)
    await d.page.evaluate("document.querySelectorAll('.chart').forEach(f => f.classList.add('anim'))")
    b = await d.page.locator("#sec7 .chart").first.bounding_box()
    await d.move_to((b["x"] + b["width"] + 60, b["y"] + b["height"] * .3), 300)
    await d.start()
    await d.hold(700)
    for fx in (.75, .5):
        await d.move_to((b["x"] + b["width"] * fx, b["y"] + b["height"] * .62), 700)
        await d.hold(500)
    # the tallest bar (first after sorting): click shows its tooltip
    bar = d.page.locator("#sec7 .chart rect").filter(visible=True)
    best, top = None, 1e9
    for i in range(await bar.count()):
        bb = await bar.nth(i).bounding_box()
        if bb and 8 < bb["width"] < b["width"] * .3 and bb["height"] > 40 and bb["y"] < top:
            best, top = bb, bb["y"]
    if best:
        await d.click_at((best["x"] + best["width"] / 2, best["y"] + best["height"] * .5))
    await d.hold(1600)
    d.must_show("#sec7 .chart")


@shot("rsm-3d-surface", "Response surface: Analyse, rotate the 3D surface, switch to the contour view",
      tags=["rsm", "graph", "3d"], poster=6.3)
async def _(d: Director):
    await d.goto("/#rsm")
    await d.page.click("[data-act=example-all]")
    await d.toast_gone()
    await d.start()
    await d.hold(400)
    await d.click("#runBtn")
    await d.wait("#out:not([hidden]) .res-head", 45000)
    await d.hold(600)
    sec = "section.sec:has([data-act=contour])"
    await d.scroll_to_el(sec, 1300, where=0.06)
    await d.hold(300)
    b = await d.page.locator(f"{sec} .chart").first.bounding_box()
    cx, cy = b["x"] + b["width"] * .45, b["y"] + b["height"] * .5
    await d.move_to((cx, cy), 600)
    await d.page.mouse.down()
    await d.move_to((cx + 260, cy + 30), 1500)
    await d.page.mouse.up()
    await d.hold(500)
    await d.click(f"{sec} [data-act=contour]", reveal=False)
    await d.hold(1500)
    d.must_show(f"{sec} .chart")


@shot("upload-dialog", "Split-split plot: set levels 4, 3, 3 and factor names, upload an Excel file, preview",
      tags=["upload", "excel", "splitsplit", "multi-trait"])
async def _(d: Director):
    await d.goto("/#splitsplit")
    await d.clear_data()
    await d.page.evaluate("document.querySelector('#f_a').scrollIntoView({block: 'center'})")
    await d.hold(300)
    await d.start()
    await d.hold(300)
    for name, val in (("a", "4"), ("b", "3"), ("c", "3")):
        await d.replace_text(f"#f_{name}", val, pause=220)
    await d.replace_text("#f_names", "Variety, Geometry, Nitrogen", 28, 48, pause=220)
    await d.hold(150)
    await d.open_upload()
    await d.hold(900)
    d.must_show("#uploadDlg[open] #uploadPreview")


@shot("upload-insert-analyse", "Insert the uploaded data, Analyse: one result tab per trait",
      tags=["upload", "splitsplit", "multi-trait", "analyse"])
async def _(d: Director):
    await d.splitsplit_form()
    await d.open_upload()
    await d.start()
    await d.hold(500)
    await d.click("#uploadOk", reveal=False)
    await d.hold(700)
    await d.click("#runBtn")
    await d.wait(".char-tab", 45000)
    await d.hold(400)
    await d.reveal(".char-tabs", 800, where=0.2)
    await d.hold(1500)
    d.must_show(".char-tab")


@shot("trait-tabs", "Switching between the Plant height and Bolls per plant tabs",
      tags=["multi-trait", "tabs", "splitsplit"], poster=2.6)
async def _(d: Director):
    await d.splitsplit_form()
    await d.open_upload()
    await d.page.click("#uploadOk")
    await d.page.click("#runBtn")
    await d.page.wait_for_selector(".char-tab", timeout=45000)
    await d.hold(1500)
    await d.page.evaluate("document.querySelector('.char-tabs').scrollIntoView({block: 'start'}); "
                          "document.scrollingElement.scrollTop -= 140")
    await d.hold(300)
    await d.start()
    await d.hold(500)
    await d.click('.char-tab:has-text("Plant height")', reveal=False)
    await d.hold(1500)
    await d.click('.char-tab:has-text("Bolls per plant")', reveal=False)
    await d.hold(1500)
    d.must_show('.char-tab[aria-selected="true"]')


@shot("excel-export", "Exporting the results to Excel: the Thesis-ready toast", tags=["export", "excel"])
async def _(d: Director):
    await d.results("rbd")
    await d.frame_results()
    await d.start()
    await d.hold(400)
    await d.click("[data-act=xlsx]")
    await d.wait("#toast:not([hidden])", 20000)
    await d.hold(2200)
    d.must_show("#toast")


@shot("writeup-panel", "Opening the draft write-up (results, methods, references) and reading it",
      tags=["writeup", "thesis"], poster=4)
async def _(d: Director):
    await d.results("rbd")
    await d.start()
    await d.hold(400)
    await d.click("[data-act=writeup]")
    await d.page.wait_for_function("() => { const w = document.querySelector('#writeup');"
                                   " return w && !w.hidden && w.textContent.trim().length > 200 }", timeout=30000)
    await d.hold(800)
    await d.scroll_to_el("#writeup", 1400, where=0.1)
    await d.hold(600)
    await d.scroll_by(420, 2200)
    await d.hold(800)
    d.must_show("#writeup")


@shot("copy-all", "Copy all results to paste into Excel or Word", tags=["export", "word", "copy"])
async def _(d: Director):
    await d.results("rbd")
    await d.frame_results()
    await d.start()
    await d.hold(400)
    await d.click("[data-act=copy-all]")
    await d.wait("#toast:not([hidden])", 20000)
    await d.hold(2000)
    d.must_show("#toast")


@shot("whatsapp-button", "The WhatsApp share button on the results (nothing is sent)", tags=["share", "whatsapp"])
async def _(d: Director):
    await d.results("rbd")
    await d.frame_results()
    await d.start()
    await d.hold(300)
    await d.move_to("[data-act=whatsapp]")
    await d.hold(900)
    await d.click("[data-act=whatsapp]", reveal=False)
    await d.hold(1200)
    d.must_show("[data-act=whatsapp]")


@shot("data-template", "The data template page: one row per plot, factors then characters",
      tags=["template", "data-sheet"])
async def _(d: Director):
    await d.goto("/#template")
    await d.page.wait_for_selector(".tpl-page", timeout=20000)
    await d.hold(600)
    await d.start()
    await d.hold(900)
    await d.scroll_to_el(".tpl-example", 2200, where=0.18)
    await d.hold(700)
    await d.move_to(".tpl-example", 900)
    await d.hold(1600)
    d.must_show(".tpl-example")


@shot("convert-to-template", "Convert data to template: an example layout becomes the standard sheet",
      tags=["convert", "template", "data-sheet"])
async def _(d: Director):
    await d.goto("/#convert")
    await d.start()
    await d.hold(400)
    await d.click("[data-act=example-all]")
    await d.hold(800)
    await d.click("#runBtn")
    await d.wait("#out:not([hidden]) .use-bar", 45000)
    await d.hold(500)
    await d.scroll_to_el("#out", 1400, where=0.05)
    await d.hold(1800)
    d.must_show(".use-bar")


@shot("thesis-set", "Thesis set: one sheet gives ANOVA, genetic parameters, correlations and path analysis",
      tags=["thesis", "genetics", "breeding"], poster=6)
async def _(d: Director):
    await d.goto("/#thesis")
    await d.start()
    await d.hold(400)
    await d.click("[data-act=example-all]")
    await d.hold(600)
    await d.click("#runBtn")
    await d.wait("#out:not([hidden]) .res-head", 60000)
    await d.hold(400)
    await d.scroll_to_el("#out .sec:nth-of-type(3)", 1700, where=0.08)
    await d.hold(300)
    await d.scroll_by(1600, 2300)
    await d.hold(500)
    d.must_show("#out .res-head")


@shot("field-layout", "Field layout: randomize an RBD and see the coloured field map", tags=["layout", "planning"])
async def _(d: Director):
    await d.goto("/#layout")
    await d.start()
    await d.hold(400)
    await d.click("#runBtn")
    await d.wait("#out:not([hidden]) .res-head", 45000)
    await d.hold(600)
    sel = "#out .chart" if await d.page.locator("#out .chart").count() else "#out .sec"
    await d.scroll_to_el(sel, 1600, where=0.1)
    await d.hold(2000)
    d.must_show("#out .res-head")


@shot("feedback-dialog", "The Feedback button: send a feature request or feedback (nothing is sent)",
      tags=["feedback"], poster=5.2)
async def _(d: Director):
    await d.goto("/#rbd")
    await d.start()
    await d.hold(400)
    await d.click("#feedbackBtn", reveal=False)
    await d.wait("#feedbackDlg[open]")
    await d.hold(900)
    await d.click('#feedbackDlg label:has(input[value="feature"])', reveal=False)
    await d.hold(1300)
    await d.click("#feedbackDlg footer [data-close]", reveal=False)
    await d.hold(500)
    d.must_show("#feedbackBtn")


@shot("phone-flow", "On a phone: scroll to the popular analyses, tap RBD (sample data filled in), analyse, scroll the results",
      device="phone", tags=["phone", "mobile", "rbd", "reel"], poster=8)
async def _(d: Director):
    await d.goto("/")
    await d.start()
    await d.hold(450)
    await d.scroll_to_el('#home a[href="#rbd"]', 1500, where=0.4)
    await d.hold(250)
    await d.tap('#home a[href="#rbd"]', reveal=False)
    await d.wait("#runBtn")
    await d.scroll_to_el("#formCard", 700, where=0.02)
    await d.hold(900)
    await d.tap("#runBtn")
    await d.wait("#out:not([hidden]) .res-head", 45000)
    await d.hold(550)
    await d.scroll_to_el("#out .res-head", 900, where=0.08)
    await d.hold(400)
    await d.scroll_by(700, 1600)
    await d.hold(500)
    d.must_show("#out .res-head")


# ---------------------------------------------------------------- running a shot
CHECK_JS = """(sels) => {
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' &&
      r.bottom > 0 && r.top < innerHeight; };
  const bad = [];
  document.querySelectorAll('.spinner').forEach(e => vis(e) && bad.push('spinner visible'));
  document.querySelectorAll('.alert[role=alert]').forEach(e => vis(e) && bad.push('error box: ' + e.textContent.trim().slice(0, 80)));
  for (const s of sels) { const e = document.querySelector(s); if (!e) bad.push('missing ' + s); }
  return bad;
}"""


async def record(pw, browser, s: Shot, base: str, theme: str, keep_frames: bool) -> dict:
    suffix = "" if theme == "dark" else f"-{theme}"
    name = s.id + suffix
    vp = VIEWPORTS[s.device]
    size = (vp["viewport"]["width"] * vp["device_scale_factor"], vp["viewport"]["height"] * vp["device_scale_factor"])
    dl_dir = Path(tempfile.mkdtemp(prefix="skstat-dl-"))
    ctx = await browser.new_context(**vp, color_scheme=theme, accept_downloads=True, locale="en-IN",
                                    timezone_id="Asia/Kolkata", reduced_motion="no-preference")
    await ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=base)
    await ctx.add_init_script(f"try {{ localStorage.setItem('opstat-theme', '{theme}') }} catch (e) {{}}")
    cursor = (HERE / "cursor.js").read_text(encoding="utf-8").replace("__CURSOR_MODE__",
                                                                      "touch" if s.device == "phone" else "mouse")
    await ctx.add_init_script(cursor)
    await ctx.route(BLOCK, lambda route: route.abort())
    errors: list[str] = []
    page = await ctx.new_page()
    ctx.on("page", lambda p: asyncio.ensure_future(p.close()))      # popups (WhatsApp) close at once
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" and not IGNORED_CONSOLE.search(m.text) else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("download", lambda dl: asyncio.ensure_future(dl.save_as(dl_dir / dl.suggested_filename)))

    frames = OUT / "frames" / name
    shutil.rmtree(frames, ignore_errors=True)
    rec = Recorder(page, frames, size)
    d = Director(page, base, s.device, rec)
    problems: list[str] = []
    try:
        await s.fn(d)
        problems += await page.evaluate(CHECK_JS, d.expect)
    except Exception as e:     # a failed step fails the shot, the run goes on
        problems.append(f"{type(e).__name__}: {str(e).splitlines()[0][:200]}")
    finally:
        if rec.t_start:
            await rec.stop()
        await ctx.close()
        shutil.rmtree(dl_dir, ignore_errors=True)
    problems += [f"console: {m[:160]}" for m in errors]

    mp4, png = OUT / f"{name}.mp4", OUT / f"{name}.png"
    duration = 0.0
    if rec.frames:
        duration = rec.encode(mp4)
        at = s.poster if s.poster is not None else max(duration - 0.4, 0)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{min(at, duration - 0.05):.3f}", "-i", str(mp4),
                        "-frames:v", "1", str(png)], check=True)
    else:
        problems.append("no frames recorded")
    if duration and not (MIN_S <= duration <= MAX_S):
        problems.append(f"duration {duration:.1f}s outside {MIN_S:.0f}-{MAX_S:.0f}s")
    if not keep_frames:
        shutil.rmtree(frames, ignore_errors=True)
    return {
        "id": name, "file": f"{name}.mp4", "poster": f"{name}.png", "duration_s": round(duration, 2), "fps": FPS,
        "width": size[0], "height": size[1], "device": s.device,
        "viewport": f'{vp["viewport"]["width"]}x{vp["viewport"]["height"]}@{vp["device_scale_factor"]}x',
        "theme": theme, "shows": s.shows, "tags": s.tags, "source": base, "frames_captured": len(rec.frames),
        "recorded": time.strftime("%Y-%m-%d %H:%M"), "ok": not problems, "problems": problems,
    }


# ---------------------------------------------------------------- brand assets
def export_brand():
    BRAND.mkdir(parents=True, exist_ok=True)
    shutil.copy2(STATIC / "logo.svg", BRAND / "logo.svg")
    fonts = BRAND / "fonts"
    fonts.mkdir(exist_ok=True)
    for f in (STATIC / "fonts").iterdir():
        shutil.copy2(f, fonts / f.name)
    css = (STATIC / "app.css").read_text(encoding="utf-8")

    def block(selector_regex):
        m = re.search(selector_regex + r"\s*\{(.*?)\n\}", css, re.S)
        return dict(re.findall(r"--([\w-]+):\s*([^;]+);", m.group(1))) if m else {}

    light = block(r"(?m)^:root")
    dark = block(r'(?m)^:root\[data-theme="dark"\]') or block(r'(?m)^\[data-theme="dark"\]')
    out = {
        "source": "app/static/app.css",
        "fonts": {"body": "Inter (InterVariable.woff2)", "display": "Space Grotesk (SpaceGrotesk.woff2)",
                  "mono": "JetBrains Mono (JetBrainsMono.woff2)", "licence": "SIL Open Font License (see fonts/OFL-*.txt)"},
        "logo": "logo.svg",
        "key": {k: light.get(k) for k in ("brand", "brand-deep", "accent", "bg", "surface", "ink", "muted", "sig") if k in light},
        "key_dark": {k: dark.get(k, light.get(k)) for k in ("primary", "accent", "sig", "chart-bar", "brand", "brand-deep", "bg", "surface", "surface-2",
                                                            "ink", "muted", "line") if k in dark or k in light},
        "light": light,
        "dark": dark,
    }
    (BRAND / "brand.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- main
def load_manifest():
    p = OUT / "manifest.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"clips": []}


def save_manifest(entries: dict):
    order = {s.id: i for i, s in enumerate(SHOTS)}
    clips = sorted(entries.values(), key=lambda c: (order.get(c["id"].removesuffix("-light"), 99), c["id"]))
    data = {"generator": "marketing/capture/record.py", "site": BASE_URL, "fps": FPS, "clips": clips}
    (OUT / "manifest.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


async def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", help="comma-separated shot ids to (re-)record")
    ap.add_argument("--list", action="store_true", help="list the shot ids and exit")
    ap.add_argument("--base-url", default=BASE_URL)
    ap.add_argument("--theme", choices=["dark", "light"], default="dark")
    ap.add_argument("--keep-frames", action="store_true")
    ap.add_argument("--headed", action="store_true", help="show the browser (debugging)")
    a = ap.parse_args()
    if a.list:
        for i, s in enumerate(SHOTS, 1):
            print(f"{i:2d}  {s.id:24s} {s.device:7s} {s.shows}")
        return
    todo = SHOTS
    if a.only:
        want = [x.strip() for x in a.only.split(",") if x.strip()]
        unknown = set(want) - {s.id for s in SHOTS}
        if unknown:
            sys.exit(f"unknown shot ids: {', '.join(sorted(unknown))}")
        todo = [s for s in SHOTS if s.id in want]
    OUT.mkdir(parents=True, exist_ok=True)
    export_brand()
    entries = {c["id"]: c for c in load_manifest()["clips"]}
    failed = 0
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel="chrome", headless=not a.headed,
                                           args=["--hide-scrollbars", "--force-color-profile=srgb",
                                                 "--font-render-hinting=none"])
        for s in todo:
            t = time.time()
            res = await record(pw, browser, s, a.base_url.rstrip("/"), a.theme, a.keep_frames)
            entries[res["id"]] = res
            save_manifest(entries)
            fps_seen = res["frames_captured"] / res["duration_s"] if res["duration_s"] else 0
            status = "OK  " if res["ok"] else "FAIL"
            print(f"{status} {res['id']:24s} {res['duration_s']:5.1f}s  {res['width']}x{res['height']}  "
                  f"{fps_seen:4.0f} unique fps  ({time.time() - t:.0f}s)", flush=True)
            for pr in res["problems"]:
                print(f"       - {pr}", flush=True)
            failed += not res["ok"]
        await browser.close()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    asyncio.run(main())
