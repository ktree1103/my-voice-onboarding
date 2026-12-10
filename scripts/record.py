"""Record a video's deck.html in real time, following the narration timeline.

    .venv/bin/python scripts/record.py example                # uses work/timeline.json
    .venv/bin/python scripts/record.py example --test 2-3     # two slides, fake timing, no audio

Headless Chrome streams frames over CDP (Page.startScreencast); a writer thread turns the
latest frame into a constant 30 fps H.264 stream, so the video clock is the wall clock and
the deck's own animations play exactly as they do in a browser. Recording therefore takes
as long as the video itself.
"""
import argparse
import asyncio
import base64
import json
import subprocess
import sys
import threading
import time

import script_text
from common import Video, need_ffmpeg, parse_range

W, H, FPS = 1920, 1080, 30
SETTLE = 0.9     # the deck's slide transition is done by then


class Writer(threading.Thread):
    """Feeds ffmpeg the most recent frame at a fixed rate, measured against t0."""

    def __init__(self, out):
        super().__init__(daemon=True)
        self.latest, self.t0, self.stop_at, self.frames = None, None, None, 0
        self.proc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg",
             "-framerate", str(FPS), "-i", "-",
             "-vf", f"scale={W}:{H}:flags=lanczos,format=yuv420p",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", str(FPS),
             "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)

    def run(self):
        while self.t0 is None or self.latest is None:
            time.sleep(0.005)
        while True:
            now = time.monotonic()
            if self.stop_at is not None and now >= self.stop_at:
                break
            due = int((now - self.t0) * FPS) + 1
            while self.frames < due:
                self.proc.stdin.write(self.latest)
                self.frames += 1
            time.sleep(0.25 / FPS)
        self.proc.stdin.close()
        self.proc.wait()


def fake_timeline(video, spec):
    slides = {s["n"]: s for s in script_text.parse(video.script)}
    t, out = 0.0, []
    for n in sorted(parse_range(spec)):
        start = t
        clicks = [round(start + 3 + 2.5 * k, 2) for k in range(slides[n]["clicks"])]
        t = (clicks[-1] if clicks else start) + 5
        out.append({"n": n, "title": slides[n]["title"], "start": start, "clicks": clicks,
                    "end": t})
    return {"total": t, "slides": out}


async def launch(p):
    """The installed Google Chrome if there is one, else Playwright's own Chromium."""
    args = ["--hide-scrollbars", "--force-device-scale-factor=1"]
    try:
        return await p.chromium.launch(channel="chrome", headless=True, args=args)
    except Exception:
        try:
            return await p.chromium.launch(headless=True, args=args)
        except Exception:
            sys.exit("브라우저를 찾지 못했습니다. Google Chrome을 설치하거나 "
                     "`.venv/bin/python -m playwright install chromium`을 실행해 주세요.")


async def record(video, timeline, out):
    from playwright.async_api import async_playwright
    first = timeline["slides"][0]["n"]
    url = f"{video.deck.as_uri()}?rec#{first}"
    out.parent.mkdir(parents=True, exist_ok=True)
    writer = Writer(out)
    problems = []
    async with async_playwright() as p:
        browser = await launch(p)
        page = await browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        page.on("pageerror", lambda e: problems.append(f"deck script error: {e}"))
        await page.goto(url)                      # warm-up: fonts and images into cache
        await page.evaluate("document.fonts.ready.then(()=>1)")
        await page.wait_for_timeout(1200)
        if not await page.evaluate("!!(window.Deck && Deck.count)"):
            sys.exit("PROBLEMS:\ndeck.html에서 슬라이드 엔진(window.Deck)을 찾지 못했습니다")

        cdp = await page.context.new_cdp_session(page)

        def on_frame(ev):
            writer.latest = base64.b64decode(ev["data"])
            asyncio.ensure_future(cdp.send("Page.screencastFrameAck",
                                           {"sessionId": ev["sessionId"]}))
        cdp.on("Page.screencastFrame", on_frame)
        await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": W,
                                                "maxHeight": H, "everyNthFrame": 1})
        await page.goto("about:blank")
        writer.latest = None
        writer.start()
        await page.goto(url, wait_until="domcontentloaded")
        t0 = time.monotonic()
        writer.t0 = t0
        writer.stop_at = t0 + timeline["total"]

        events = []
        for k, s in enumerate(timeline["slides"]):
            if k:
                events.append((s["start"], "slide", s["n"]))
            events += [(c, "click", s["n"]) for c in s["clicks"]]
        events.sort()
        worst = 0.0
        for at, kind, n in events:
            delay = t0 + at - time.monotonic()
            if delay > 0:
                await asyncio.sleep(delay)
            await page.evaluate(f"Deck.go({n})" if kind == "slide" else "Deck.step()")
            worst = max(worst, abs(time.monotonic() - t0 - at))
            if kind == "slide":
                await asyncio.sleep(SETTLE)
                shown = await page.evaluate("Deck.current()")
                if shown != n:
                    problems.append(f"{at:.1f}s: {n}장이어야 하는데 {shown}장이 보입니다")
                print(f"{at / 60:5.1f} min  slide {n:02d}", flush=True)
        await asyncio.sleep(max(0, t0 + timeline["total"] - time.monotonic()) + 0.3)
        final = await page.evaluate("Deck.current()")
        hidden = await page.evaluate("Deck.pending()")
        await cdp.send("Page.stopScreencast")
        await browser.close()
    writer.join()
    want = timeline["slides"][-1]["n"]
    if final != want:
        problems.append(f"{want}장에서 끝나야 하는데 {final}장에서 끝났습니다")
    if hidden:
        problems.append(f"마지막 장에 아직 나오지 않은 단계가 {hidden}개 있습니다")
    if writer.proc.returncode:
        problems.append("ffmpeg가 영상을 쓰지 못했습니다")
    print(f"video -> {out} ({writer.frames} frames, {writer.frames / FPS / 60:.1f} min), "
          f"worst cue lag {worst * 1000:.0f} ms")
    print("PROBLEMS:\n" + "\n".join(problems) if problems else "DONE")
    return 1 if problems else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("slug", help="videos/ 아래 영상 폴더 이름")
    ap.add_argument("--test", help="이 장들만 가짜 시간표로 녹화 (예: 2-3)")
    args = ap.parse_args()
    need_ffmpeg()
    video = Video(args.slug)
    video.work.mkdir(parents=True, exist_ok=True)
    if args.test:
        timeline = fake_timeline(video, args.test)
        out = video.work / f"test-{args.test}.mp4"
    else:
        path = video.work / "timeline.json"
        if not path.exists():
            sys.exit(f"{path}가 없습니다. 먼저 `tts.py {video.slug} --assemble`을 실행해 주세요.")
        timeline = json.loads(path.read_text(encoding="utf-8"))
        out = video.work / "video.mp4"
    sys.exit(asyncio.run(record(video, timeline, out)))


if __name__ == "__main__":
    main()
