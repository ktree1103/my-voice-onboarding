---
name: start
description: 처음 설정. 이 저장소를 막 받은 인사 담당자와 함께 실행 환경(ffmpeg, Python 패키지, Chrome)을 설치하고, 목소리 녹음을 등록해 config.json을 만들고, 회사 자료를 company/ 폴더에 넣고, 예시로 짧은 목소리 샘플을 만들어 확인하기까지 진행한다. "시작하자", "처음인데 뭐부터 해?", "설정해 줘", "내 목소리 등록", "목소리 다시 녹음했어", "회사 자료 넣었어", "/start" 요청이나, config.json 없이 영상을 만들어 달라는 요청에 사용한다.
---

# 처음 설정

사용자는 개발자가 아닐 수 있다. 터미널 용어 대신 쉬운 말로 한 단계씩 진행하고, 사용자가 답해야 하는 것만 묻는다. 명령은 저장소 루트에서 실행한다.

이미 `config.json`이 있으면 현재 설정(회사 이름, 목소리 파일, 말 속도)을 보여 주고, 무엇을 바꿀지 물어 그 단계만 진행한다.

## 1. 실행 환경

아래를 확인하고, 없는 것만 설치한다. 패키지 설치는 오래 걸리니(수 GB) 백그라운드로 돌리고 그동안 2~3단계를 진행한다.

- **컴퓨터:** Apple Silicon Mac(M1 이상)이나 NVIDIA GPU가 있는 PC를 권장한다. 그 밖의 컴퓨터는 CPU로 돌아가지만 음성 합성이 몇 배 느리다고 미리 알린다. 검증은 Apple Silicon Mac에서 했다.
- **ffmpeg:** `ffmpeg -version`. 없으면 macOS는 `brew install ffmpeg`, Ubuntu는 `sudo apt install ffmpeg`, Windows는 `winget install ffmpeg`. 관리자 권한이 필요한 설치는 사용자에게 `! <명령>`으로 직접 실행하도록 안내한다.
- **Google Chrome:** 슬라이드 녹화에 쓴다. 설치되어 있지 않으면 설치를 권하거나, `.venv`를 만든 뒤 `.venv/bin/python -m playwright install chromium`으로 대신한다.
- **Python:** 3.10~3.12여야 한다(3.12에서 검증). `python3 --version`이 3.13 이상이면 `python3.12`가 있는지 보고, 없으면 `uv`(`uv venv --python 3.12 .venv`)나 `brew install python@3.12`를 쓴다.
- **패키지:** `.venv`가 없으면 만든다.
  ```bash
  python3.12 -m venv .venv
  .venv/bin/pip install -r requirements.txt
  ```
  `uv`가 있으면 `uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt`가 훨씬 빠르다. Windows에서는 `.venv/bin/python` 대신 `.venv\Scripts\python`이다.
  첫 음성 합성 때 OmniVoice와 Whisper large-v3 모델을 Hugging Face에서 받는다(수 GB). 디스크 공간과 시간이 든다고 알린다.

### Windows

Windows에서는 명령이 다르다. README의 "Windows에서 쓰기" 절을 따른다. 요점:

- `python3` 대신 `py -3.12`, `.venv/bin/python` 대신 `.venv\Scripts\python`.
- 설치는 `winget`(Python 3.12, ffmpeg, Git, Chrome). 설치 뒤 터미널을 새로 열어야 `ffmpeg`가 잡힌다.
- **NVIDIA GPU가 있으면 CUDA용 torch로 바꿔 설치해야 GPU를 쓴다.** 기본 설치는 CPU용이다. `tts.py` 출력의 `device:` 줄이 `cuda`인지 확인한다.
- GPU가 없는 사무용 노트북이면 음성 합성이 매우 느리다는 점을 샘플을 만들기 전에 알린다.
- Windows에서는 검증하지 않았다. 막히면 오류 메시지를 그대로 사용자에게 전하고, 해결했으면 README에 반영하도록 권한다.

## 2. 알려야 할 것 두 가지

설정을 진행하기 전에 짧게 알리고 넘어간다.

- **회사 자료는 AI 서비스로 전달된다.** 에이전트가 `company/`의 글을 읽으면 그 내용이 AI 회사 서버로 간다. 대외비 문서나 개인 정보(주민등록번호, 개인 연락처, 급여)는 넣지 말라고 안내한다. 음성 합성과 녹화는 이 컴퓨터 안에서만 처리된다.
- **목소리 모델은 비상업 라이선스다.** OmniVoice 가중치는 CC-BY-NC다. 사내 교육 영상이 여기에 해당하는지는 회사가 판단해야 하고, 영상을 팔거나 유료 교육에 쓰려면 다른 모델이 필요하다(README "라이선스"). 판단을 대신 내려 주지 않는다.

## 3. 목소리

- 녹음 파일이 있으면 경로를 받는다(m4a, mp3, wav 모두 된다). 없으면 `voices/README.md`의 녹음 방법과 읽을 문장을 보여 주고 녹음을 부탁한다.
- **본인 목소리이거나 본인이 동의한 녹음인지 확인한다.** 다른 직원이나 대표의 목소리라면 그 사람의 동의를 받았는지 묻고, 아니라면 진행하지 않는다.
- 받은 파일을 `voices/`로 복사한다. 이름은 영문 소문자로 짓는다(`voices/hr.m4a`). 원본은 옮기거나 지우지 않는다.
- **녹음 대본(`voices/<이름>.txt`)**
  - README의 문장을 그대로 읽었다면 그 문장을 적는다.
  - 다른 말을 녹음했다면 4단계에서 `config.json`을 만든 뒤 아래 명령으로 받아 적고, 사용자에게 보여 주어 틀린 곳을 고쳐 받는다. 이름 같은 고유명사는 Whisper가 자주 틀린다.
    ```bash
    .venv/bin/python scripts/tts.py --transcribe-ref
    ```
  - 스크립트가 `WARNING:`(녹음 길이, 전화 음질)을 내면 그대로 전하고 다시 녹음하기를 권한다.

## 4. config.json

`config.example.json`을 바탕으로 `config.json`을 쓴다. 이 파일은 git에서 제외되어 있다.

```json
{
  "company": "회사 이름",
  "voice": "voices/hr.m4a",
  "tempo": 1.0,
  "brand": "#2347E8",
  "logo": "company/assets/logo.png",
  "pronunciations": {}
}
```

- `company`: 슬라이드와 인사말에 쓰는 회사 이름.
- `tempo`: 말 속도. 1.0은 녹음한 속도 그대로다. 샘플을 듣고 느리다고 하면 1.1~1.15로 올린다.
- `brand`: 슬라이드 색. 5단계에서 로고를 받으면 로고에서 가장 눈에 띄는 색으로 채운다. 로고가 없으면 회사 대표 색을 묻고, 그것도 없으면 기본 코발트 블루(`#2347E8`)를 둔다. 너무 옅은 색(노랑, 연두)은 흰 글자가 안 보이니 한 단계 짙은 색으로 권한다.
- `logo`: 로고 파일 경로. 없으면 이 줄을 뺀다(회사 이름이 글자로 들어간다).
- `pronunciations`: 회사·제품·시스템 이름처럼 영문으로 쓰는 말의 읽는 법. 지금은 비워 두고, 대본 검사에서 걸릴 때 채운다.

## 5. 회사 자료

- `company/README.md`를 보여 주고, 신규 입사자에게 알려 줄 자료를 `company/`에 md 파일로 넣어 달라고 한다. 로고와 사진은 `company/assets/`에 넣는다.
- 사용자가 한글(HWP)·워드·PDF·PPT 파일을 주면 읽어서 md로 옮겨 준다. 옮길 때 내용을 줄이거나 고치지 않고, 옮긴 뒤 **숫자·날짜·금액이 원문과 같은지 사용자에게 확인을 부탁한다.** 읽을 수 없는 형식이면 내용을 복사해 붙여 달라고 한다.
- 로고를 받으면 열어서 가장 눈에 띄는 색을 확인하고 `config.json`의 `brand`와 `logo`를 채운다. 로고는 흰 바탕에서 잘 보이는 투명 배경 가로형이 좋다.
- 자료가 아직 없어도 6단계는 예시로 진행할 수 있다.

## 6. 목소리 샘플

예시 영상의 앞 두 장만 만들어 목소리를 확인한다. Apple Silicon 기준 2~4분쯤 걸리고, 첫 실행은 모델을 받느라 더 걸린다. 백그라운드로 실행한다.

```bash
.venv/bin/python scripts/tts.py example --slides 1-2
```

- 출력의 문장마다 `match=`(받아 적은 글과 대본의 일치율)가 나온다. 0.85 미만에는 `<-- CHECK`가 붙는다.
- 만들어진 문장 음성은 `.cache/tts/`에 있다. 가장 최근 wav 두세 개의 경로를 알려 주고 들어 보라고 한다(자동 재생하지 않는다).
- 목소리가 덜 닮았거나 잡음이 섞이면 대개 녹음 문제다. `voices/README.md`의 조건(조용한 곳, 8~15초, 녹음과 `.txt`가 정확히 같은지)을 다시 확인한다.

## 7. 다음 안내

설정이 끝나면 이렇게 부탁하면 된다고 알린다.

```
company 폴더 자료로 신규 입사자 온보딩 영상 만들어 줘
복지 제도만 3분짜리 영상으로 만들어 줘
예시 영상을 우리 회사 목소리로 한번 끝까지 만들어 봐
```
