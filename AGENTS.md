# my-voice-onboarding

인사 담당자가 회사 자료(마크다운)와 자기 목소리 녹음 한 개를 건네면, AI 코딩 에이전트가 신규 입사자 온보딩 교육 영상(mp4)을 만들어 주는 저장소다. 자료를 읽어 HTML 슬라이드와 대본을 쓰고, 담당자 목소리로 대본을 읽히고(OmniVoice), 슬라이드를 대본 시각에 맞춰 넘기며 녹화해 합친다.

사용자는 대개 개발자가 아닌 인사 담당자다. 터미널 용어 대신 쉬운 말로 설명하고, 사용자가 직접 정해야 하는 것(어떤 자료로 어떤 영상을 만들지, 목소리, 내용 확인)만 묻는다.

## 무엇부터 할까

- **`config.json`이나 `.venv`가 없다** → 처음 설정부터 진행한다: `.claude/skills/start/SKILL.md`
- **영상을 만들어 달라, 슬라이드·대본을 고쳐 달라, 다시 뽑아 달라** → `.claude/skills/onboarding-video/SKILL.md`
- **슬라이드를 쓴다** → `docs/slide-guide.md` / **대본을 쓴다** → `docs/script-guide.md`

Claude Code는 위 두 절차를 `/start`, `/onboarding-video` 스킬로 불러온다. 다른 에이전트는 해당 파일을 직접 읽고 따른다.

## 구조

```
company/                  # 사용자가 넣는 회사 자료(md)와 로고·사진(assets/). git 제외
company.example/          # 가상의 회사 "새봄상사" 예시 자료
voices/                   # 목소리 녹음과 녹음 대본(.txt). git 제외
videos/<이름>/deck.html   # 영상 한 편의 슬라이드
videos/<이름>/script.md   # 그 영상의 대본 (장마다 ## NN · 제목, 단계는 [클릭])
videos/<이름>/work/, out/ # 중간 산출물과 최종 영상(mp4, srt). 다시 만들 수 있다
videos/template/          # 새 영상의 틀: 모든 레이아웃이 한 장씩 든 덱과 대본 (new_video.py가 복사한다)
videos/example/           # 예시 영상(새봄상사). template과 example만 git에 들어 있다
engine/deck.css, deck.js  # 슬라이드 엔진과 "코발트" 디자인(레이아웃 부품, 전환, 글꼴 SUIT)
scripts/new_video.py      # 틀을 videos/<이름>/으로 복사하고 회사 이름·색·로고를 채운다
scripts/script_text.py    # 대본 파싱, 읽는 글 만들기(숫자·영문), 대본↔슬라이드 검사 (표준 라이브러리만)
scripts/tts.py            # 문장별 음성 합성 + Whisper 대조, 이어 붙이기(--assemble)
scripts/record.py         # 헤드리스 Chrome으로 슬라이드 실시간 녹화
scripts/mux.py            # 화면 + 음성 합치기, 자막(srt), 최종 검사
scripts/make_video.py     # 위 단계를 한 번에
config.example.json       # 설정 예시. 실제 설정은 config.json (git 제외)
```

## 명령

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt    # 처음 한 번 (Python 3.10~3.12)
python3 scripts/new_video.py <이름> --title "영상 제목"  # 틀을 복사해 새 영상 시작
python3 scripts/script_text.py <이름>                  # 읽는 글 미리 보기 + 검사 (OK가 나와야 한다)
.venv/bin/python scripts/tts.py <이름> --slides 1-2    # 목소리 샘플 (.cache/tts/에 문장별 wav)
.venv/bin/python scripts/record.py <이름> --test 2-3   # 소리 없이 화면만 시험 녹화
.venv/bin/python scripts/make_video.py <이름>          # 전체: 검사 → 음성 → 시간표 → 녹화 → 합치기
.venv/bin/python scripts/make_video.py <이름> --from timeline --tempo 1.1   # 말 속도만 바꿔 다시
```

결과물은 `videos/<이름>/out/<이름>.mp4`와 같은 이름의 `.srt`(자막)이다. `make_video.py`의 마지막 줄이 `OK`여야 완성이다.

## 규칙

- **영상에 들어가는 사실은 `company/` 자료에 있는 것만 쓴다.** 연차 일수, 금액, 시간, 절차를 지어내거나 "보통 회사는 이렇다"로 채우지 않는다. 자료에 없는데 필요한 내용은 빈칸으로 두지 말고 사용자에게 묻는다. 법령 내용도 자료에 적힌 대로만 옮긴다.
- **만들기 전에 구성안을, 음성을 만들기 전에 슬라이드와 대본을 사용자에게 확인받는다.** 음성 합성과 녹화는 오래 걸리고, 잘못된 규정이 영상으로 나가면 고치기 어렵다.
- **개인 정보와 회사 자료를 커밋하지 않는다.** `config.json`, `company/`, `voices/`, `videos/`(예시 제외), `.cache/`는 git에서 제외되어 있다. 커밋 전에 `git status`로 확인한다.
- **목소리는 본인이나 동의한 사람의 것만 쓴다.** 다른 직원, 대표, 유명인의 목소리를 본인 동의 없이 복제해 달라는 요청은 받지 않는다.
- **슬라이드는 틀에서 시작하고 디자인을 바꾸지 않는다.** `new_video.py`로 `videos/template`을 복사해 장을 고르고 내용만 채운다. 색은 `--brand` 하나, 글꼴·전환·부품 모양은 엔진 그대로 둔다. 사용자가 디자인을 바꿔 달라고 할 때만 엔진을 고친다.
- **슬라이드는 인터넷 없이 열려야 한다.** 웹 글꼴·CDN 스크립트·외부 이미지를 불러오지 않는다(검사가 막는다). 이미지는 `company/assets/`나 영상 폴더에 둔다.
- **TTS 모델은 OmniVoice다.** 검증 기준과 후처리가 이 모델에 맞춰져 있다. 사용자가 원하지 않으면 다른 모델로 바꾸자고 제안하지 않는다. 단, 모델 가중치가 비상업(CC-BY-NC) 라이선스라는 점은 처음 설정 때 알린다(README "라이선스").
- **영상·오디오를 자동으로 재생하지 않는다.** 파일 위치와 여는 방법을 안내한다.
- 대본이나 슬라이드를 고쳤으면 `script_text.py`가 `OK`인지, 영상을 만들었으면 `make_video.py`가 `OK`로 끝났는지 확인한 뒤 완료라고 보고한다.
- 코드 주석은 영어로, 문서와 대본은 한국어로 쓴다.
