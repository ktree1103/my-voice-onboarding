"""Join the recorded deck and the narration into the final video, with subtitles.

    .venv/bin/python scripts/mux.py example      # -> videos/example/out/example.mp4 + .srt

Ends with OK, or PROBLEMS: and a list.
"""
import argparse
import json
import sys

from common import Video, duration, ffmpeg, loudness, need_ffmpeg


def stamp(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(timeline, path):
    cues = [c for s in timeline["slides"] for c in s.get("cues", [])]
    lines = []
    for k, c in enumerate(cues, 1):
        lines += [str(k), f"{stamp(c['start'])} --> {stamp(c['end'])}", c["text"], ""]
    path.write_text("\n".join(lines), encoding="utf-8")
    return len(cues)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("slug", help="videos/ 아래 영상 폴더 이름")
    args = ap.parse_args()
    need_ffmpeg()
    video = Video(args.slug)
    picture, voice = video.work / "video.mp4", video.work / "narration.wav"
    tl_path = video.work / "timeline.json"
    for f in (picture, voice, tl_path):
        if not f.exists():
            sys.exit(f"{f}가 없습니다. tts.py → tts.py --assemble → record.py 순서로 먼저 실행해 주세요.")
    timeline = json.loads(tl_path.read_text(encoding="utf-8"))
    video.out.mkdir(parents=True, exist_ok=True)
    out = video.out / f"{video.slug}.mp4"
    ffmpeg("-i", picture, "-i", voice, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out)
    srt = out.with_suffix(".srt")
    cues = write_srt(timeline, srt)

    problems = []
    total, v, a, final = timeline["total"], duration(picture), duration(voice), duration(out)
    if abs(v - a) > 0.5:
        problems.append(f"화면({v:.1f}초)과 음성({a:.1f}초) 길이가 다릅니다. "
                        "대본을 고쳤다면 --assemble 뒤에 record.py를 다시 실행해야 합니다.")
    if abs(final - total) > 0.7:
        problems.append(f"최종 영상이 {final:.1f}초입니다(시간표는 {total:.1f}초)")
    lufs, peak = loudness(out)
    if not -19 <= lufs <= -13:
        problems.append(f"소리 크기가 {lufs} LUFS입니다(기준 -16)")
    if peak > -0.5:
        problems.append(f"소리가 찌그러질 수 있습니다(최대 {peak} dBFS)")
    print(f"{out}\n  {final / 60:.1f}분, {len(timeline['slides'])}장, 자막 {cues}줄({srt.name}), "
          f"{lufs} LUFS")
    print("PROBLEMS:\n" + "\n".join(problems) if problems else "OK")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
