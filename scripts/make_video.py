"""Run every stage for one video: check -> voice -> timeline -> record -> join.

    .venv/bin/python scripts/make_video.py example
    .venv/bin/python scripts/make_video.py example --tempo 1.1     # faster speech
    .venv/bin/python scripts/make_video.py example --from record   # redo from a later stage

Stages run as separate processes (the TTS stage has to hard-exit, see tts.py). The last line
is OK when the final video passed its checks.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402,F401  (console encoding guard)

HERE = Path(__file__).resolve().parent
STAGES = ["check", "voice", "timeline", "record", "join"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("slug", help="videos/ 아래 영상 폴더 이름")
    ap.add_argument("--tempo", type=float, help="말 속도 (기본: config.json의 tempo)")
    ap.add_argument("--from", dest="start", choices=STAGES, default="check",
                    help="이 단계부터 다시 실행")
    args = ap.parse_args()
    tempo = ["--tempo", str(args.tempo)] if args.tempo else []
    commands = {
        "check": ["script_text.py", args.slug],
        "voice": ["tts.py", args.slug],
        "timeline": ["tts.py", args.slug, "--assemble", *tempo],
        "record": ["record.py", args.slug],
        "join": ["mux.py", args.slug],
    }
    for stage in STAGES[STAGES.index(args.start):]:
        print(f"\n=== {stage} ===", flush=True)
        script, *rest = commands[stage]
        quiet = stage == "check"       # the spoken text was reviewed before this point
        # UTF-8 mode so the captured Korean output decodes the same way on Windows.
        r = subprocess.run([sys.executable, str(HERE / script), *rest],
                           stdout=subprocess.PIPE if quiet else None, text=True,
                           encoding="utf-8", errors="replace",
                           env={**os.environ, "PYTHONUTF8": "1"})
        if quiet:
            print("\n".join(r.stdout.strip().splitlines()[-2:]) if r.returncode == 0 else r.stdout)
        if r.returncode:
            sys.exit(f"'{stage}' 단계에서 멈췄습니다. 위 메시지를 확인해 주세요.")


if __name__ == "__main__":
    main()
