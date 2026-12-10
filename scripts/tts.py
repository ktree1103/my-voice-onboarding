"""Read a video's script in the narrator's own voice (OmniVoice clone + Whisper check).

    .venv/bin/python scripts/tts.py example --slides 1-2     # voice sample
    .venv/bin/python scripts/tts.py example                  # every slide (cached per sentence)
    .venv/bin/python scripts/tts.py example --assemble       # narration.wav + timeline.json
    .venv/bin/python scripts/tts.py --transcribe-ref         # write voices/<name>.txt with Whisper

Each sentence is cached as .cache/tts/<sha>.wav (+ .json with the Whisper score), so a rerun
only synthesizes sentences that changed. Heavy packages are imported inside functions so the
argument errors and --help stay instant.
"""
import argparse
import difflib
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import script_text
from common import CACHE, ffmpeg, load_config, loudness, need_ffmpeg, parse_range, rooted

TTS_CACHE = CACHE / "tts"
TRIM_PRE, TRIM_POST = 0.12, 0.15   # padding kept around the speech VAD finds
MATCH_THRESHOLD = 0.85
RETRIES = 3
VOICE_LUFS = -16
SR = 24000
# Video timing (seconds)
LEAD_FIRST = 2.2     # cover entry animation before the first words
LEAD = 1.5           # wipe transition (1 s, slide swaps at 0.54 s) + entry animation
CLICK_EARLY = 0.15   # reveal the step just before its sentence starts
TAIL = 0.9
TAIL_LAST = 3.0
# Caption/outro phrases Whisper invents on silence; they never occur in a script.
HALLUCINATION = re.compile(r"(한글)?자막.*$|시청해 ?주셔서 감사합니다.*$|이 시각 세계였습니다.*$"
                           r"|오늘 영상은.*$|이 영상은.*$")


def transcribe(whisper, path):
    # VAD + no previous-text conditioning: without them large-v3 repeats the line or
    # appends YouTube-caption boilerplate ("한글자막 by …") over the trailing silence.
    segs, _ = whisper.transcribe(str(path), language="ko", vad_filter=True,
                                 condition_on_previous_text=False)
    text = " ".join(s.text.strip() for s in segs).strip()
    return HALLUCINATION.sub("", text).strip()


def pick_device():
    import torch
    if torch.cuda.is_available():
        return "cuda", torch.float16
    if torch.backends.mps.is_available():
        return "mps", torch.float16
    return "cpu", torch.float32


def free_memory(device):
    import torch
    if device == "cuda":
        torch.cuda.empty_cache()
    elif device == "mps":
        torch.mps.empty_cache()


def load_whisper():
    from faster_whisper import WhisperModel
    return WhisperModel("large-v3", device="cpu", compute_type="int8")


def reference(cfg):
    """(recording path, transcript path). The transcript sits next to the recording as .txt."""
    src = rooted(cfg["voice"])
    if not src.exists():
        sys.exit(f"목소리 녹음 파일이 없습니다: {src} (voices/README.md 참고)")
    return src, src.with_suffix(".txt")


def prepare_ref(src):
    """24 kHz mono copy of the recording for the model, with warnings about a poor recording."""
    import soundfile as sf
    TTS_CACHE.mkdir(parents=True, exist_ok=True)
    ref = TTS_CACHE / "ref.wav"
    ffmpeg("-i", src, "-ac", "1", "-ar", SR, "-sample_fmt", "s16", ref)
    info = sf.info(str(src)) if src.suffix.lower() in (".wav", ".flac") else None
    seconds = sf.info(str(ref)).duration
    if info and info.samplerate < 16000:
        print(f"WARNING: 녹음이 {info.samplerate} Hz입니다. 전화 음질이라 목소리가 먹먹해집니다.")
    if seconds < 6 or seconds > 20:
        print(f"WARNING: 녹음이 {seconds:.1f}초입니다. 8~15초가 가장 잘 됩니다.")
    return ref


def ref_key(src, ref_txt):
    return hashlib.sha1(src.read_bytes() + ref_txt.read_bytes()).hexdigest()[:12]


def key(text, ref_hash):
    return hashlib.sha1(f"{text}|{ref_hash}".encode()).hexdigest()[:16]


def transcribe_ref(cfg):
    src, ref_txt = reference(cfg)
    ref = prepare_ref(src)
    text = transcribe(load_whisper(), ref)
    ref_txt.write_text(text + "\n", encoding="utf-8")
    print(f"받아 적은 내용을 {ref_txt}에 저장했습니다. 실제로 말한 것과 다르면 고쳐 주세요:\n  {text}")


def synthesize(slides, cfg):
    import numpy as np
    import soundfile as sf
    src, ref_txt = reference(cfg)
    if not ref_txt.exists():
        sys.exit(f"{ref_txt} 파일이 없습니다. 녹음에서 말한 문장을 그대로 적거나 "
                 "`tts.py --transcribe-ref`로 받아 적은 뒤 확인해 주세요.")
    ref_hash = ref_key(src, ref_txt)
    ref = prepare_ref(src)
    ref_text = ref_txt.read_text(encoding="utf-8").strip()
    todo, seen = [], set()
    for s in slides:
        for seg in s["segments"]:
            h = key(seg["tts"], ref_hash)
            if h not in seen and not (TTS_CACHE / f"{h}.wav").exists():
                seen.add(h)
                todo.append((s, seg, h))
    print(f"{len(todo)} sentences to synthesize", flush=True)
    if not todo:
        print("DONE (모두 캐시에 있습니다)")
        return

    device, dtype = pick_device()
    print(f"device: {device}", flush=True)
    whisper = load_whisper()
    from omnivoice import OmniVoice
    model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=device, dtype=dtype)
    sr = getattr(model, "sampling_rate", SR)

    low = []
    for k, (s, seg, h) in enumerate(todo, 1):
        best = None
        for take in range(RETRIES):
            a = np.asarray(model.generate(text=seg["tts"], language="Korean", ref_audio=str(ref),
                                          ref_text=ref_text)[0], dtype=np.float32).squeeze()
            tmp = TTS_CACHE / "take.wav"
            sf.write(tmp, a, sr)
            heard = transcribe(whisper, tmp)
            score = difflib.SequenceMatcher(
                None, script_text.comparable(seg["tts"]), script_text.comparable(heard)).ratio()
            if best is None or score > best[0]:
                best = (score, a, heard)
            if score >= MATCH_THRESHOLD:
                break
        score, a, heard = best
        sf.write(TTS_CACHE / f"{h}.wav", a, sr)
        (TTS_CACHE / f"{h}.json").write_text(json.dumps(
            {"text": seg["tts"], "heard": heard, "score": round(score, 3),
             "seconds": round(len(a) / sr, 2), "takes": take + 1}, ensure_ascii=False),
            encoding="utf-8")
        flag = "" if score >= MATCH_THRESHOLD else "  <-- CHECK"
        if flag:
            low.append((s["n"], seg["tts"], heard, score))
        print(f"[{k}/{len(todo)}] s{s['n']:02d} {len(a) / sr:5.1f}s match={score:.2f} "
              f"takes={take + 1} | {heard}{flag}", flush=True)
        free_memory(device)
    (TTS_CACHE / "take.wav").unlink(missing_ok=True)
    print(f"\nDONE {len(todo)} sentences, {len(low)} below {MATCH_THRESHOLD}")
    for n, text, heard, score in low:
        print(f"  s{n:02d} {score:.2f}\n    script: {text}\n    heard:  {heard}")


def trim_breath(path, a, sr):
    """Cut the breath/room tone OmniVoice puts before and after the words.

    The model copies the breath and room noise at the start of the reference recording in
    front of most sentences (-50 to -60 dB, 0.5-1.1 s). It is only ~30 dB under the speech,
    too close for a level threshold that must keep soft first consonants, so speech is
    located with Silero VAD (bundled with faster-whisper) and padded by TRIM_PRE/TRIM_POST."""
    import numpy as np
    from faster_whisper.audio import decode_audio
    from faster_whisper.vad import VadOptions, get_speech_timestamps
    ts = get_speech_timestamps(decode_audio(str(path), sampling_rate=16000),
                               VadOptions(min_silence_duration_ms=300, speech_pad_ms=0))
    if not ts:
        return a
    start = max(0, int((ts[0]["start"] / 16000 - TRIM_PRE) * sr))
    end = min(len(a), int((ts[-1]["end"] / 16000 + TRIM_POST) * sr))
    out = a[start:end].copy()
    fade = min(int(sr * 0.01), len(out) // 2)          # 10 ms fades so the cuts do not click
    out[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
    out[len(out) - fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    return out


def prepared(path, tempo):
    """The sentence with breath trimmed and sped up (pitch kept), cached next to the take."""
    import soundfile as sf
    out = path.with_name(f"{path.stem}_vad_x{tempo:g}.wav")
    if not out.exists():
        a, sr = sf.read(path, dtype="float32")
        trimmed = path.with_name(f"{path.stem}_trim.tmp.wav")
        sf.write(trimmed, trim_breath(path, a, sr), sr)
        speed = [] if abs(tempo - 1) < 1e-6 else ["-filter:a", f"atempo={tempo}"]
        ffmpeg("-i", trimmed, *speed, "-ar", SR, "-ac", "1", out)
        trimmed.unlink()
    return out


def assemble(video, slides, cfg, tempo):
    """Lay the cached sentences on one timeline; write narration.wav and timeline.json.

    Only the speech is sped up; pauses, slide leads and tails keep their length so the
    deck's transitions still have room."""
    import numpy as np
    import soundfile as sf
    src, ref_txt = reference(cfg)
    ref_hash = ref_key(src, ref_txt)
    pieces, t, timeline = [], 0.0, []

    def silence(sec):
        nonlocal t
        pieces.append(np.zeros(int(round(sec * SR)), dtype=np.float32))
        t += len(pieces[-1]) / SR

    for idx, s in enumerate(slides):
        start = t
        silence(LEAD_FIRST if idx == 0 else LEAD)
        clicks, cues = [], []
        for seg in s["segments"]:
            path = TTS_CACHE / f"{key(seg['tts'], ref_hash)}.wav"
            if not path.exists():
                sys.exit(f"{s['n']}장의 음성이 아직 없습니다: {seg['tts']}\n"
                         f"먼저 `tts.py {video.slug}`를 실행해 주세요.")
            a, file_sr = sf.read(prepared(path, tempo), dtype="float32")
            assert file_sr == SR, file_sr
            if seg["click"]:
                clicks.append(round(t - CLICK_EARLY, 3))
            cues.append({"start": round(t, 3), "end": round(t + len(a) / SR, 3),
                         "text": seg["text"]})
            pieces.append(a)
            t += len(a) / SR
            silence(seg["pause"])
        silence(TAIL_LAST if idx == len(slides) - 1 else TAIL)
        timeline.append({"n": s["n"], "title": s["title"], "start": round(start, 3),
                         "clicks": clicks, "end": round(t, 3), "cues": cues})
    video.work.mkdir(parents=True, exist_ok=True)
    raw = video.work / "narration_raw.wav"
    sf.write(raw, np.concatenate(pieces), SR)
    out = video.work / "narration.wav"
    # One static gain for the whole file. loudnorm's dynamic mode boosts the quiet start of
    # the file by ~35 dB, turning a -54 dB breath into an audible sigh before the first words.
    gain = VOICE_LUFS - loudness(raw)[0]
    ffmpeg("-i", raw, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false,"
           "aresample=48000", "-ac", "2", "-ar", "48000", out)
    raw.unlink()
    (video.work / "timeline.json").write_text(json.dumps(
        {"total": round(t, 3), "tempo": tempo, "slides": timeline},
        ensure_ascii=False, indent=1), encoding="utf-8")
    i_lufs, peak = loudness(out)
    print(f"narration {t / 60:.1f} min at x{tempo:g} -> {out} ({i_lufs} LUFS, peak {peak} dBFS)")
    print(f"timeline -> {video.work / 'timeline.json'}")
    print("DONE")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("slug", nargs="?", help="videos/ 아래 영상 폴더 이름")
    p.add_argument("--slides", help="예: 1-2 또는 1,5,8-10 (기본: 모든 장)")
    p.add_argument("--assemble", action="store_true", help="narration.wav와 timeline.json 만들기")
    p.add_argument("--tempo", type=float, help="말 속도 (기본: config.json의 tempo)")
    p.add_argument("--transcribe-ref", action="store_true",
                   help="목소리 녹음을 받아 적어 voices/<이름>.txt로 저장")
    args = p.parse_args()
    need_ffmpeg()
    cfg = load_config()
    if args.transcribe_ref:
        transcribe_ref(cfg)
    else:
        if not args.slug:
            p.error("영상 이름이 필요합니다")
        video, slides = script_text.load(args.slug)
        if args.slides:
            want = parse_range(args.slides)
            slides = [s for s in slides if s["n"] in want]
        if args.assemble:
            assemble(video, slides, cfg, args.tempo or float(cfg["tempo"]))
        else:
            synthesize(slides, cfg)
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)   # OmniVoice + CTranslate2 can crash during interpreter teardown


if __name__ == "__main__":
    main()
