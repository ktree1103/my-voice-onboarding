# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

@AGENTS.md

## Claude Code

- 처음 설정은 `/start`, 영상 만들기는 `/onboarding-video` 스킬이다.
- 음성 합성(`tts.py`, `make_video.py`)과 녹화(`record.py`), 패키지 설치는 오래 걸린다. Bash `run_in_background`로 돌리고 완료 알림을 기다린다.
- 관리자 권한이 필요하거나 대화형인 명령(`brew install`, `sudo apt install`)은 사용자에게 `! <명령>`으로 직접 실행하도록 안내한다.
- 녹화 결과를 확인할 때는 ffmpeg로 프레임을 뽑아 Read로 본다(`/onboarding-video` 스킬 6단계).

## 아키텍처

- **가벼운 층과 무거운 층.** `common.py`와 `script_text.py`는 표준 라이브러리만 쓴다. `tts.py`·`record.py`는 `torch`, `omnivoice`, `faster_whisper`, `playwright`를 함수 안에서 불러온다. 그래서 대본 검사는 `.venv` 없이 시스템 `python3`로 돌고 CI도 패키지를 설치하지 않는다. 무거운 import를 파일 맨 위로 올리지 않는다.
- **대본이 시간의 기준이다.** `tts.py --assemble`이 문장 음성을 이어 붙이며 장마다 시작 시각과 `[클릭]` 시각을 `work/timeline.json`에 적고, `record.py`는 그 시각에 `Deck.go(n)`·`Deck.step()`을 부르며 실시간으로 녹화한다. 대본이나 말 속도를 바꾸면 시간표가 달라지므로 녹화를 다시 한다.
- **문장 음성 캐시는 영상끼리 함께 쓴다.** `.cache/tts/<해시>.wav`의 해시는 읽는 글 + 목소리 녹음(파일과 `.txt`)으로 만든다. 녹음을 바꾸면 모든 문장을 다시 합성한다.
- **엔진과 덱의 약속은 `window.Deck`이다.** `engine/deck.js`가 `go`, `step`, `current`, `pending`, `count`를 내준다. `record.py`와 `script_text.py`(`.frag` 세기)는 이 약속과 `<section class="slide">` 구조에 기대므로, 엔진을 고치면 `videos/example`로 전체 파이프라인을 다시 돌려 본다.
- **`tts.py` 끝의 `os._exit`는 의도한 것이다.** OmniVoice와 CTranslate2를 함께 불러오면 인터프리터 종료 중에 프로세스가 죽는 일이 있다. 그래서 `make_video.py`는 단계를 별도 프로세스로 돌린다.
- **결과 판정은 출력의 마지막 줄이다.** `script_text.py`와 `mux.py`는 `OK` 또는 `PROBLEMS:`, `tts.py`·`record.py`는 `DONE` 또는 `PROBLEMS:`를 낸다.

## 고칠 때 주의할 곳

- `torch`는 `requirements.txt`에 고정된 버전을 유지한다. 2.13.0은 MPS에서 가중치를 불러오다 segfault가 난다.
- 볼륨은 파일 전체에 한 가지 배율로 맞춘다. ffmpeg `loudnorm`의 동적 모드는 조용한 앞부분을 크게 키워 숨소리가 한숨처럼 들린다.
- 문장 앞뒤 숨소리는 소리 크기가 아니라 Silero VAD로 자른다(`trim_breath`). 크기 기준은 약한 첫 자음까지 잘랐다.
- 수치를 바꾸면 문서도 함께 고친다. `MATCH_THRESHOLD`, `VOICE_LUFS`, `LEAD`·`TAIL`은 README와 `/onboarding-video` 스킬에, 숫자 읽기 규칙은 `docs/script-guide.md`에 같은 내용이 있다.
- 슬라이드 부품(CSS 클래스)을 추가하거나 바꾸면 `docs/slide-guide.md`, `videos/template/deck.html`(부품마다 한 장), `videos/example/deck.html`을 함께 고친다. 틀의 장 수나 `.frag` 수를 바꾸면 `videos/template/script.md`도 맞춘다(CI가 두 덱을 검사한다).
- 장 전환(사선 캡슐)은 1초이고 0.54초에 장이 바뀐다. `tts.py`의 `LEAD`(1.5초)와 `record.py`의 `SETTLE`(0.9초)이 이 값에 맞춰져 있다. 전환 길이를 바꾸면 둘 다 고친다.
- `new_video.py`는 틀 안의 문자열(`회사 이름`, `--brand:#2347E8`, `data-title="신규 입사자 온보딩"`, `<div class="mark">`)을 찾아 바꾼다. 틀에서 이 문자열을 바꾸면 스크립트도 고친다.
