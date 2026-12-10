"""Paths, config and small ffmpeg helpers shared by every stage. Standard library only."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

# On Windows, output captured by another program (an AI agent, make_video.py) is encoded in
# the system code page (cp949); a character outside it must not crash the script.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = ROOT / "videos"
CACHE = ROOT / ".cache"            # per-sentence audio, shared by every video
CONFIG = ROOT / "config.json"
CONFIG_EXAMPLE = ROOT / "config.example.json"

DEFAULTS = {
    "company": "",
    "voice": None,                 # recording of the narrator, e.g. voices/hr.m4a
    "tempo": 1.0,                  # speech speed applied after synthesis (pitch kept)
    "brand": None,                 # deck colour for new videos, e.g. "#2347E8"
    "logo": None,                  # logo for new videos, e.g. company/assets/logo.png
    "pronunciations": {},          # written form -> how it is read aloud
}


def load_config(required=("voice",)):
    """config.json merged over the defaults. Exits with a plain message if a key is missing."""
    cfg = dict(DEFAULTS)
    if CONFIG.exists():
        cfg.update(json.loads(CONFIG.read_text(encoding="utf-8")))
    missing = [k for k in required if not cfg.get(k)]
    if missing:
        sys.exit(f"config.json에 {', '.join(missing)} 값이 없습니다. "
                 f"config.example.json을 config.json으로 복사해 채워 주세요.")
    return cfg


def rooted(path):
    path = Path(path).expanduser()
    return path if path.is_absolute() else ROOT / path


class Video:
    """Where one video's files live: videos/<slug>/{deck.html, script.md, work/, out/}."""

    def __init__(self, slug):
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
            sys.exit(f"영상 이름은 영문 소문자·숫자·하이픈만 씁니다: {slug!r}")
        self.slug = slug
        self.dir = VIDEOS / slug
        self.deck = self.dir / "deck.html"
        self.script = self.dir / "script.md"
        self.work = self.dir / "work"
        self.out = self.dir / "out"
        if not self.dir.is_dir():
            have = sorted(p.name for p in VIDEOS.iterdir() if p.is_dir()) if VIDEOS.is_dir() else []
            sys.exit(f"videos/{slug} 폴더가 없습니다. 있는 영상: {', '.join(have) or '(없음)'}")


def need_ffmpeg():
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool}를 찾지 못했습니다. macOS: brew install ffmpeg / "
                     "Ubuntu: sudo apt install ffmpeg / Windows: winget install ffmpeg")


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if r.returncode:
        sys.exit(f"명령이 실패했습니다: {' '.join(map(str, cmd[:3]))} …\n"
                 f"{r.stderr.decode(errors='replace')[-800:]}")


def ffmpeg(*args):
    run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)])


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout
    return float(out.strip())


def loudness(path):
    """(integrated LUFS, true peak dBFS) measured by ffmpeg ebur128."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", out)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)
    return float(i[-1]), float(p[-1])


def parse_range(spec):
    """'1-2' or '1,5,8-10' -> {1, 2} / {1, 5, 8, 9, 10}."""
    want = set()
    for part in spec.split(","):
        a, _, b = part.partition("-")
        want.update(range(int(a), int(b or a) + 1))
    return want
