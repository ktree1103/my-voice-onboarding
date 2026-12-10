# my-voice-onboarding

**인사 담당자 목소리로 만드는 신규 입사자 온보딩 영상.** 회사 자료(마크다운)와 10초짜리 목소리 녹음 하나를 넣으면, AI가 슬라이드와 대본을 쓰고 그 목소리로 읽어 교육 영상(mp4)으로 만든다. 촬영도, 영상 편집 프로그램도 필요 없다.

> [!TIP]
> ## Claude Code나 Codex 구독 하나면 됩니다
>
> **이미 쓰고 있는 Claude Code 또는 Codex 구독만 있으면, 내 컴퓨터에서 영상이 끝까지 만들어집니다.**
>
> - 영상 제작 서비스, 음성 합성(TTS) 서비스, 영상 편집 프로그램을 **따로 결제하지 않습니다.**
> - API 키를 발급받거나 사용량만큼 요금을 내는 일이 **없습니다.**
> - AI 구독은 슬라이드와 대본을 쓰는 데만 쓰입니다. 목소리 합성과 녹화는 무료 오픈소스 모델과 도구로 **내 컴퓨터 안에서** 돌아갑니다.
> - 영상을 몇 편을 만들든, 몇 번을 고쳐 다시 뽑든 추가 비용이 없습니다.

> [!IMPORTANT]
> ## 디스크 공간이 10 GB쯤 필요합니다
>
> 설치하면 패키지와 AI 모델이 **약 7 GB**를 차지합니다. 여유를 두고 **10 GB 이상** 비워 두고 시작하세요.
>
> | | 크기 |
> |---|---|
> | Python 패키지 (`.venv`) | 약 1.3 GB |
> | 목소리 복제 모델 OmniVoice | 약 3.0 GB |
> | 받아 적기 모델 Whisper large-v3 | 약 2.9 GB |
>
> 모델 두 개는 처음 음성을 만들 때 Hugging Face에서 자동으로 내려받습니다(`~/.cache/huggingface`). 그래서 **첫 실행은 인터넷 속도에 따라 10~30분쯤 더 걸립니다.** 회사 노트북이라면 용량과 내려받기 제한을 먼저 확인하세요.

![예시 영상의 슬라이드 여섯 장](docs/images/preview.png)

위 그림은 저장소에 들어 있는 예시(가상의 회사 "새봄상사")로 만든 영상의 장면이다.

## 목차

- [무엇을 해 주나](#무엇을-해-주나)
- [전체 흐름](#전체-흐름)
- [무엇이 필요한가](#무엇이-필요한가)
- [빠른 시작: AI 에이전트와 함께](#빠른-시작-ai-에이전트와-함께)
- [Windows에서 쓰기](#windows에서-쓰기)
- [단계별 안내](#단계별-안내)
- [영상을 고칠 때](#영상을-고칠-때)
- [AI 에이전트 없이 직접 실행하기](#ai-에이전트-없이-직접-실행하기)
- [폴더 구조](#폴더-구조)
- [슬라이드 디자인과 틀](#슬라이드-디자인과-틀)
- [대본 형식](#대본-형식)
- [명령 모음](#명령-모음)
- [설정 파일 config.json](#설정-파일-configjson)
- [어떻게 동작하나](#어떻게-동작하나)
- [자주 겪는 문제](#자주-겪는-문제)
- [개인 정보와 회사 자료](#개인-정보와-회사-자료)
- [라이선스](#라이선스)

## 무엇을 해 주나

신규 입사자가 올 때마다 같은 설명을 되풀이하는 일을 영상으로 바꾼다.

- **자료만 넣으면 된다.** 회사 소개, 취업규칙, 복지, 첫 주 안내 같은 문서를 `company/` 폴더에 넣으면 AI가 읽고 영상 구성안, 슬라이드, 대본을 쓴다.
- **내 목소리로 읽는다.** 8~15초 녹음 하나로 목소리를 복제해 대본 전체를 읽는다. 매번 녹음하지 않는다.
- **규정이 바뀌면 그 문장만 고친다.** 자료와 대본의 해당 문장을 고쳐 다시 뽑으면 된다. 바뀐 문장만 새로 합성한다.
- **디자인을 고민하지 않는다.** 정해진 슬라이드 틀에서 시작하고, 회사 색과 로고만 넣으면 모든 영상이 같은 모양으로 나온다.
- **자막이 함께 나온다.** 문장 단위 자막 파일(srt)을 같이 만든다.
- **구독 하나로 끝난다.** Claude Code나 Codex 구독 말고는 돈이 들지 않는다. 음성 합성 서비스나 영상 제작 서비스를 따로 결제하지 않고, API 키도 필요 없다.
- **내 컴퓨터에서 만든다.** 음성 합성과 녹화는 모두 로컬에서 처리한다. 영상 편수나 다시 만드는 횟수에 제한이 없다.

만들 수 있는 영상의 예: 회사 소개, 근무 시간과 휴가 제도, 복지 제도와 신청 방법, 입사 첫 주 안내, 사내 시스템 사용법, 보안 수칙.

## 전체 흐름

```
① 자료 넣기            ② AI가 쓰기              ③ 담당자 확인        ④ 영상 만들기
company/*.md      →   구성안                →   숫자·절차가       →   내 목소리로 읽기
company/assets/       슬라이드(deck.html)       자료와 맞는지         슬라이드 녹화
(로고, 사진)          대본(script.md)           직접 확인             mp4 + 자막(srt)
```

사람이 하는 일은 ①과 ③이다. ③을 건너뛰지 않는다. AI가 쓴 글에는 틀린 내용이 있을 수 있고, 근로 조건은 틀리면 안 되기 때문이다.

## 무엇이 필요한가

| | |
|---|---|
| 컴퓨터 | Apple Silicon Mac(M1 이상) 또는 NVIDIA GPU가 있는 PC 권장. CPU만으로도 돌아가지만 음성 합성이 훨씬 느리다. **Apple Silicon Mac에서만 검증했다.** Windows는 [Windows에서 쓰기](#windows에서-쓰기)를 본다. |
| 프로그램 | Python 3.10~3.12(3.12에서 검증), [ffmpeg](https://ffmpeg.org/), Google Chrome |
| 디스크 | **10 GB 이상의 빈 공간.** 패키지 1.3 GB + OmniVoice 모델 3.0 GB + Whisper large-v3 모델 2.9 GB = 약 7 GB를 쓴다. 모델은 첫 생성 때 Hugging Face에서 받는다. |
| 녹음 | 조용한 곳에서 녹음한 8~15초 목소리. 휴대폰 음성 메모면 된다. |
| AI 에이전트 | **[Claude Code](https://claude.com/claude-code) 또는 [Codex](https://openai.com/codex/) 구독.** 폴더의 파일을 읽고 쓰는 AI 코딩 에이전트면 된다. 슬라이드와 대본을 쓰는 데 필요하다. 이미 쓴 슬라이드·대본으로 영상을 뽑는 것은 에이전트 없이 된다. |
| 그 밖의 비용 | **없다.** 음성 모델(OmniVoice), 받아 적기 모델(Whisper), ffmpeg, Chrome은 모두 무료이고 내 컴퓨터에서 돌아간다. |

걸리는 시간(Apple Silicon 기준):

| 작업 | 시간 |
|---|---|
| 처음 설치(패키지 + 모델 내려받기) | 인터넷 속도에 따라 10~30분 |
| 목소리 샘플(문장 6개) | 2~4분 |
| 3분짜리 영상 한 편 | 10~15분 (음성 합성 5~8분 + 실시간 녹화 3분) |
| 대본 한두 문장을 고친 뒤 다시 만들기 | 4~5분 (고친 문장만 합성 + 녹화) |

## 빠른 시작: AI 에이전트와 함께

코드를 몰라도 된다. 저장소를 받아 그 폴더에서 AI 에이전트를 켜고 말로 부탁한다.

```bash
git clone https://github.com/ktree1103/my-voice-onboarding.git
cd my-voice-onboarding
claude          # Claude Code를 쓸 때
codex           # Codex를 쓸 때 (둘 중 하나만)
```

```
시작하자. 내 목소리 녹음은 ~/Downloads/voice.m4a야.
```

에이전트가 설치, 목소리 등록, 설정을 진행하고 예시로 목소리 샘플을 만들어 준다. 그다음 회사 자료를 `company/` 폴더에 넣고 이렇게 부탁한다.

```
company 폴더 자료로 신규 입사자 온보딩 영상 만들어 줘
```

Claude Code에서는 `/start`(처음 설정)와 `/onboarding-video`(영상 만들기) 명령으로도 부를 수 있다. Codex를 비롯한 다른 에이전트는 `AGENTS.md`를 읽고 같은 절차를 따른다. 어느 쪽이든 말로 부탁하는 방법은 같다.

## Windows에서 쓰기

> [!WARNING]
> **Windows에서는 아직 끝까지 돌려 보지 못했다.** 아래는 코드를 Windows에서도 돌아가도록 쓰고 정리한 안내이고, 실제 검증은 Apple Silicon Mac에서만 했다. 막히는 곳이 있으면 오류 메시지와 함께 이슈로 알려 주면 반영한다.

### 먼저 확인할 것: 그래픽카드

목소리 합성은 그래픽카드(GPU)가 있어야 빠르다. 작업 관리자(Ctrl+Shift+Esc) → 성능 → GPU에서 이름을 확인한다.

| 내 컴퓨터 | 결과 |
|---|---|
| NVIDIA 그래픽카드(GeForce RTX 등) | 쓸 수 있다. 아래 4단계에서 GPU용 torch를 설치한다. |
| 내장 그래픽만 있는 사무용 노트북(Intel, AMD) | 돌아가기는 하지만 CPU로 합성해서 **매우 느리다.** 3분짜리 영상에 한 시간 넘게 걸릴 수 있다(재 보지 않은 예상이다). 문장 두세 개로 먼저 시험해 본다. |

슬라이드와 대본을 쓰고 브라우저로 넘겨 보는 것까지는 어느 컴퓨터에서나 된다. 느린 것은 목소리 합성 단계뿐이다.

### 1. 프로그램 설치

PowerShell(시작 메뉴에서 "PowerShell" 검색)을 열고 한 줄씩 실행한다. 이미 있는 것은 건너뛴다.

```powershell
winget install Python.Python.3.12
winget install Gyan.FFmpeg
winget install Git.Git
winget install Google.Chrome
```

**설치가 끝나면 PowerShell 창을 닫고 새로 연다.** 그래야 `ffmpeg`와 `git` 명령이 잡힌다. 새 창에서 확인한다.

```powershell
py -3.12 --version     # Python 3.12.x
ffmpeg -version
git --version
```

### 2. AI 에이전트 설치

Claude Code나 Codex 가운데 구독하고 있는 것을 설치한다. 설치 방법은 바뀔 수 있으니 공식 안내를 따른다.

- Claude Code: <https://code.claude.com/docs/en/setup>
- Codex: <https://learn.chatgpt.com/docs/codex/cli>

### 3. 저장소 받기

경로에 한글이나 공백이 없는 곳에 받는 것이 안전하다(예: `C:\work`).

```powershell
mkdir C:\work
cd C:\work
git clone https://github.com/ktree1103/my-voice-onboarding.git
cd my-voice-onboarding
```

여기서 `claude`(또는 `codex`)를 실행해 "시작하자"라고 하면 아래 4~6단계를 에이전트가 진행한다. 직접 하려면 계속 읽는다.

### 4. 패키지 설치

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

**NVIDIA 그래픽카드가 있으면 한 가지를 더 한다.** 위 명령은 CPU용 torch를 설치하므로, GPU용으로 바꿔 설치해야 그래픽카드를 쓴다. <https://pytorch.org/get-started/locally/>에서 Stable · Windows · Pip · Python · CUDA를 고르면 설치 명령이 나온다. 그 명령 맨 끝의 주소(`--index-url …`)를 그대로 써서 아래처럼 실행한다.

```powershell
.venv\Scripts\python -m pip install --force-reinstall torch torchaudio --index-url <사이트가 알려 준 주소>
```

GPU가 잡혔는지 확인한다. `True`가 나와야 한다.

```powershell
.venv\Scripts\python -c "import torch; print(torch.cuda.is_available())"
```

`False`면 NVIDIA 그래픽 드라이버를 최신으로 올리고 다시 설치해 본다. (`requirements.txt`가 torch를 2.12.0으로 고정한 것은 Mac에서 겪은 문제 때문이라, Windows에서는 사이트가 주는 최신 버전을 써도 된다.)

### 5. 목소리와 설정

- 녹음은 휴대폰 음성 메모나 Windows "녹음기" 앱으로 한다. 파일을 `voices` 폴더에 `hr.m4a`로 넣고, 녹음에서 말한 문장을 메모장으로 `voices\hr.txt`에 적는다. **저장할 때 인코딩을 UTF-8로 고른다.**
- 설정 파일을 만든다.

```powershell
copy config.example.json config.json
notepad config.json        # voice를 내 녹음 경로로 고친다. 저장 인코딩은 UTF-8
```

### 6. 예시 영상 만들기

Mac용 안내의 명령에서 두 가지만 바꾸면 된다.

| Mac·Linux | Windows |
|---|---|
| `python3 scripts/…` | `py -3.12 scripts\…` |
| `.venv/bin/python scripts/…` | `.venv\Scripts\python scripts\…` |

```powershell
py -3.12 scripts\script_text.py example                      # 대본 검사, 마지막 줄 OK
.venv\Scripts\python scripts\tts.py example --slides 1-2     # 목소리 샘플
.venv\Scripts\python scripts\make_video.py example           # 영상 생성, 마지막 줄 OK
start videos\example\out\example.mp4                         # 결과 열기
start videos\example\deck.html                               # 슬라이드를 브라우저로 열기
```

목소리 샘플을 만들 때 출력 첫머리의 `device:` 줄을 본다. `cuda`면 그래픽카드를 쓰는 것이고, `cpu`면 4단계의 GPU용 torch 설치가 되지 않은 것이다.

### Windows에서 자주 겪는 문제

- **`ffmpeg`를 찾지 못한다**: 설치한 뒤 PowerShell을 새로 열지 않은 경우다. 창을 닫고 다시 연다.
- **`python`을 치면 Microsoft Store가 열린다**: `python` 대신 `py -3.12`를 쓴다.
- **글자가 깨져 보인다(대본·설정 파일)**: 메모장에서 "다른 이름으로 저장" → 인코딩 UTF-8로 다시 저장한다.
- **모델을 받을 때 symlink 경고가 나온다**: Hugging Face가 내는 안내이고 무시해도 된다. 디스크를 조금 더 쓸 뿐이다.
- **메모리가 부족하다는 오류(`CUDA out of memory`)**: 다른 프로그램(특히 게임, 브라우저 탭)을 닫고 다시 실행한다. 만든 문장은 저장되어 있어 이어서 진행된다.
- **회사 컴퓨터에서 `winget`이나 설치가 막혀 있다**: 관리자 권한이 필요한 경우다. 전산 담당자에게 Python 3.12, ffmpeg, Git, Chrome 설치와 Hugging Face(`huggingface.co`) 접속 허용을 요청한다.

WSL(Windows 안의 리눅스)을 쓰는 사람은 Linux 안내대로 설치하면 된다. 그때는 Chrome 대신 `.venv/bin/python -m playwright install --with-deps chromium`으로 녹화용 브라우저를 설치한다.

## 단계별 안내

### 1. 설치

에이전트가 아래를 확인하고 없는 것을 설치한다.

- **ffmpeg**: macOS `brew install ffmpeg` / Ubuntu `sudo apt install ffmpeg` / Windows `winget install ffmpeg`
- **Python 3.10~3.12와 패키지**: 저장소 안의 `.venv` 폴더에 설치한다. 3.12에서 검증했고, 더 새 버전에서는 확인하지 않았다.
- **Google Chrome**: 슬라이드를 녹화하는 데 쓴다. 없으면 Playwright의 Chromium으로 대신할 수 있다.

### 2. 목소리 녹음

조용한 방에서 휴대폰 음성 메모로 아래 문장을 또박또박 읽어 녹음한다. 영상에서 듣고 싶은 말투와 속도로 읽는다. 녹음의 톤이 영상의 톤이 된다.

> 안녕하세요. 입사를 진심으로 환영합니다. 오늘은 첫 주에 꼭 알아야 할 내용을 차근차근 안내해 드리겠습니다. 궁금한 점은 언제든지 편하게 물어보세요.

파일(m4a, mp3, wav)을 에이전트에게 건네면 `voices/` 폴더에 넣고, 녹음한 문장을 같은 이름의 `.txt`로 저장한다. 자세한 조건은 [voices/README.md](voices/README.md)에 있다.

### 3. 회사 자료 넣기

`company/` 폴더에 마크다운(`.md`) 파일로 넣는다. 파일 이름과 개수는 자유다.

```
company/
├── 01-회사소개.md         회사 이름, 하는 일, 연혁, 미션, 조직
├── 02-근무와-휴가.md      취업규칙 가운데 신규 입사자가 알아야 할 부분
├── 03-복지.md             복지 제도와 신청 방법
├── 04-첫-주-안내.md       첫날·첫 주 일정, 꼭 할 일, 문의처
└── assets/
    ├── logo.png           회사 로고 (투명 배경, 가로형이 좋다)
    └── office.jpg         슬라이드에 넣을 사진
```

- 한글(HWP)·워드·PDF 문서밖에 없으면 에이전트에게 "company 폴더에 md로 옮겨 줘"라고 한다. 옮긴 뒤 숫자와 날짜가 원문과 같은지 확인한다.
- 어떻게 쓰는지는 `company.example/`(가상의 회사 새봄상사)을 본다. 형식에 얽매이지 않고 평소 문서처럼 쓰면 된다.
- 주민등록번호, 개인 연락처, 급여 같은 개인 정보와 대외비 문서는 넣지 않는다([개인 정보와 회사 자료](#개인-정보와-회사-자료)).

### 4. 영상 만들기

```
company 폴더 자료로 신규 입사자 온보딩 영상 만들어 줘
복지 제도만 3분짜리 영상으로 만들어 줘
```

에이전트는 이 순서로 진행한다.

1. **구성안**: 영상을 몇 편으로 나눌지, 편마다 어떤 장이 들어가는지 보여 준다. 자료에 빠진 내용(문의처 등)이나 자료끼리 어긋나는 내용이 있으면 이때 묻는다.
2. **슬라이드와 대본**: 틀을 복사해 `videos/<이름>/deck.html`과 `script.md`를 쓴다.
3. **담당자 확인**: 슬라이드는 브라우저로 열어 → 키로 넘겨 본다. 대본은 읽어 본다. 연차 일수, 금액, 시간, 절차가 맞는지 확인한다.
4. **영상 생성**: 확인이 끝나면 음성을 만들고 녹화해 합친다.

결과물은 `videos/<이름>/out/` 폴더에 생긴다.

| 파일 | 내용 |
|---|---|
| `<이름>.mp4` | 영상 (1920×1080, 30fps, H.264 + AAC) |
| `<이름>.srt` | 자막. 영상과 같은 폴더에 같은 이름으로 두면 대부분의 플레이어가 함께 띄운다. 사내 교육 시스템이나 유튜브에 따로 올릴 수도 있다. |

한 편은 3~7분이 알맞다. 자료가 많으면 주제별로 여러 편으로 나눈다.

## 영상을 고칠 때

말로 부탁하면 에이전트가 필요한 단계부터 다시 돌린다.

```
연차 규정이 바뀌었어. 자료 고쳤으니까 영상도 고쳐 줘
말이 조금 느려. 1.1배로 다시 뽑아 줘
7번 장 제목을 "연차 신청 방법"으로 바꿔 줘
목소리 다시 녹음했어. 새 녹음으로 다시 만들어 줘
```

| 바꾼 것 | 다시 하는 일 | 시간(3분 영상) |
|---|---|---|
| 대본 문장 | 바뀐 문장만 새로 합성 + 녹화 | 4~5분 |
| 슬라이드 모양 (장 수·단계 수는 그대로) | 녹화만 | 3~4분 |
| 말 속도 | 이어 붙이기 + 녹화 | 3~4분 |
| 목소리 녹음 | 모든 문장을 새로 합성 + 녹화 | 10~15분 |

## AI 에이전트 없이 직접 실행하기

예시 영상을 내 목소리로 만들어 보는 순서다. 아래는 Mac·Linux 기준이고, Windows 명령은 [Windows에서 쓰기](#windows에서-쓰기)에 있다.

```bash
# 1. 설치
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. 설정: config.json의 voice를 내 녹음 경로로 고친다
cp config.example.json config.json
#    voices/hr.m4a  ← 녹음 파일
#    voices/hr.txt  ← 녹음에서 말한 문장 그대로

# 3. 대본 검사: 실제로 읽히는 글이 출력된다. 마지막 줄이 OK
python3 scripts/script_text.py example

# 4. 목소리 샘플: 앞 두 장만 합성 (.cache/tts/ 에 문장별 wav)
.venv/bin/python scripts/tts.py example --slides 1-2

# 5. 영상 생성: 마지막 줄이 OK
.venv/bin/python scripts/make_video.py example
#    → videos/example/out/example.mp4, example.srt
```

새 영상을 직접 쓰려면 틀을 복사해 시작한다.

```bash
python3 scripts/new_video.py benefits --title "복지 제도 안내"
# videos/benefits/deck.html  ← 슬라이드 (docs/slide-guide.md)
# videos/benefits/script.md  ← 대본 (docs/script-guide.md)
python3 scripts/script_text.py benefits
.venv/bin/python scripts/make_video.py benefits
```

## 폴더 구조

```
my-voice-onboarding/
├── company/                  회사 자료(md)와 로고·사진(assets/)       ← 내가 넣는다
├── voices/                   목소리 녹음과 녹음 대본(.txt)            ← 내가 넣는다
├── config.json               회사 이름, 목소리, 말 속도, 색, 로고     ← 처음 설정 때 만든다
├── videos/
│   ├── <이름>/
│   │   ├── deck.html         슬라이드
│   │   ├── script.md         대본
│   │   ├── work/             중간 산출물(음성, 시간표, 화면 녹화)
│   │   └── out/              최종 영상(mp4)과 자막(srt)
│   ├── template/             새 영상의 틀: 모든 레이아웃이 한 장씩 든 덱과 대본
│   └── example/              예시 영상(새봄상사)
├── company.example/          예시 회사 자료
├── engine/                   슬라이드 엔진과 디자인(deck.css, deck.js), 글꼴
├── scripts/                  파이프라인 스크립트
├── docs/                     슬라이드 가이드, 대본 가이드
├── .claude/skills/           AI 에이전트용 절차(/start, /onboarding-video)
└── AGENTS.md                 AI 에이전트가 가장 먼저 읽는 안내서
```

`company/`, `voices/`, `config.json`, `videos/`(틀과 예시 제외)는 git에서 제외되어 있다.

## 슬라이드 디자인과 틀

슬라이드는 HTML 한 파일이고, 브라우저로 열면 발표 자료처럼 넘겨 볼 수 있다. 디자인은 "코발트" 컨셉 하나로 정해져 있다.

- 색은 회사 색 하나와 그 명도 차이만 쓴다. `config.json`의 `brand`를 바꾸면 표지, 카드, 선, 그림자가 모두 따라 바뀐다.
- 표지·간지·마무리는 회사 색 전면에 연한 물결과 큰 숫자, 본문은 흰 바탕에 왼쪽 위 라벨과 가는 선, 오른쪽 위 로고.
- 제목은 가는 첫 마디 + 굵은 핵심("근무 시간은 **9시부터 6시까지**").
- 장이 바뀔 때 사선 캡슐이 화면을 쓸고 지나가고, 내용은 차례로 올라온다. 숫자는 0에서 올라간다.
- 글꼴(SUIT)이 저장소에 들어 있어 인터넷 없이도 같은 모양으로 나온다.

틀(`videos/template/deck.html`)에는 아래 레이아웃이 한 장씩 들어 있다. 새 영상은 여기서 필요한 장을 골라 내용만 채운다.

| 레이아웃 | 쓰임 |
|---|---|
| 표지 / 마무리 | 영상의 시작과 끝 |
| 목차 | 오늘 볼 내용 |
| 간지 | 주제가 바뀔 때 |
| 한 문장 | 미션, 꼭 기억할 한 가지 |
| 큰 숫자 | 설립 연도, 인원처럼 숫자 2~3개 |
| 카드 | 나란히 놓는 2~4가지, 강조 카드 |
| 순서 카드 | 화살표로 이어지는 절차 |
| 번호 카드 | 번호를 붙여 짚는 확인 사항 |
| 일정 | 날짜·단계를 따라가는 일정 |
| 이름–내용 | 근무 시간, 문의처 같은 짝 |
| 비교 | 해도 되는 것과 조심할 것 |
| 표 | 3열 이하의 정리 표 |
| 꼭 할 일 | 체크 목록 |
| 목록 | 짧은 항목 3~5개, 주의 알림 |

틀을 브라우저로 열어 보면 전체 모양을 볼 수 있다(`videos/template/deck.html`). 부품 목록과 쓰는 법은 [슬라이드 가이드](docs/slide-guide.md)에 있다.

슬라이드 조작: `→` 또는 스페이스(다음), `←`(이전), `F`(전체화면), `Home`/`End`.

## 대본 형식

대본은 마크다운 한 파일이다. 슬라이드 한 장마다 `## 번호 · 제목` 한 덩어리를 쓴다.

```markdown
## 06 · 근무 시간

기본 근무 시간은 오전 9시부터 오후 6시까지이고, 점심시간은 12시부터 1시까지입니다.

[클릭] 시차 출퇴근제가 있어서 출근 시각을 8시에서 10시 사이에서 고를 수 있습니다.

> 이 줄은 메모라서 읽지 않습니다.
```

- `[클릭]`은 그 장의 다음 항목을 화면에 띄우는 표시다. 바로 뒤 문장이 시작되기 직전에 나온다.
- 숫자와 영문은 평소처럼 쓰면 읽는 글로 바뀐다. `9시` → 아홉 시, `3가지` → 세 가지, `10,000원` → 만원, `HR` → 에이치알, `Slack` → 슬랙.
- 회사·제품 이름 같은 영문 단어의 읽는 법은 `config.json`의 `pronunciations`에 넣는다.
- `python3 scripts/script_text.py <이름>`이 실제로 읽히는 글을 보여 주고, 대본과 슬라이드가 맞는지(장 수, `[클릭]` 수) 검사한다.

읽기 규칙 전체와 분량 기준은 [대본 가이드](docs/script-guide.md)에 있다.

## 명령 모음

| 명령 | 하는 일 |
|---|---|
| `python3 scripts/new_video.py <이름> --title "제목"` | 틀을 복사해 새 영상 폴더를 만든다 |
| `python3 scripts/script_text.py <이름>` | 읽는 글 미리 보기 + 대본·슬라이드 검사 (`OK`) |
| `.venv/bin/python scripts/tts.py --transcribe-ref` | 목소리 녹음을 받아 적어 `.txt`로 저장한다 |
| `.venv/bin/python scripts/tts.py <이름> --slides 1-2` | 일부 장만 음성 합성(목소리 샘플) |
| `.venv/bin/python scripts/record.py <이름> --test 1-5` | 소리 없이 화면만 시험 녹화 |
| `.venv/bin/python scripts/make_video.py <이름>` | 전체: 검사 → 음성 → 시간표 → 녹화 → 합치기 (`OK`) |
| `.venv/bin/python scripts/make_video.py <이름> --from record` | 녹화부터 다시 (슬라이드 모양만 고쳤을 때) |
| `.venv/bin/python scripts/make_video.py <이름> --from timeline --tempo 1.1` | 말 속도를 바꿔 다시 |

`make_video.py`가 차례로 부르는 단계는 따로 실행할 수도 있다: `tts.py <이름>`(음성), `tts.py <이름> --assemble`(시간표), `record.py <이름>`(녹화), `mux.py <이름>`(합치기).

## 설정 파일 config.json

`config.example.json`을 복사해 만든다. git에 올라가지 않는다.

```json
{
  "company": "새봄상사",
  "voice": "voices/hr.m4a",
  "tempo": 1.0,
  "brand": "#2347E8",
  "logo": "company/assets/logo.png",
  "pronunciations": { "ERP": "이알피" }
}
```

| 키 | 뜻 | 기본값 |
|---|---|---|
| `company` | 회사 이름. 새 영상의 슬라이드에 들어간다. | (빈 값) |
| `voice` | 목소리 녹음 경로. 같은 이름의 `.txt`에 녹음한 문장을 둔다. | (필수) |
| `tempo` | 말 속도. 1.0은 녹음한 속도 그대로다. 음 높이는 바뀌지 않는다. | `1.0` |
| `brand` | 슬라이드 색. 로고에서 가장 눈에 띄는 색 하나. 흰 글자가 보이도록 너무 옅지 않은 색을 고른다. | `#2347E8` |
| `logo` | 로고 파일 경로. 새 영상의 표지와 본문 장 오른쪽 위에 들어간다. | (없음) |
| `pronunciations` | 영문 단어의 읽는 법. | `{}` |

`brand`와 `logo`는 `new_video.py`가 새 영상을 만들 때 채워 넣는 값이다. 이미 만든 영상의 색은 그 영상 `deck.html`의 `--brand`를 고친다.

## 어떻게 동작하나

1. **대본 → 읽는 글.** 대본을 장과 문장으로 나누고, 숫자와 영문을 읽는 대로 바꾼다. 대본의 `[클릭]` 수와 슬라이드의 단계 수가 같은지, 슬라이드가 없는 파일이나 인터넷 주소를 불러오지 않는지 검사한다.
2. **문장별 음성.** [OmniVoice](https://github.com/k2-fsa/OmniVoice)가 녹음된 목소리로 한 문장씩 읽는다. [faster-whisper](https://github.com/SYSTRAN/faster-whisper)(Whisper large-v3)가 그 소리를 다시 받아 적고, 대본과 85% 넘게 같아질 때까지 최대 세 번 다시 만든다. 문장마다 캐시해 두어 고친 문장만 다시 만든다.
3. **시간표.** 문장 앞뒤 숨소리를 잘라 내고 쉼을 넣어 이어 붙인 뒤 소리 크기를 맞춘다(-16 LUFS). 장마다 시작 시각과 `[클릭]` 시각을 시간표(`timeline.json`)로 남긴다.
4. **녹화.** 화면 없는 Chrome에서 슬라이드를 열고 시간표대로 장을 넘기며 실시간으로 녹화한다(1920×1080, 30fps). 브라우저에서 보던 등장 모션과 전환이 그대로 담긴다.
5. **합치기.** 화면과 음성을 합쳐 mp4로 만들고, 문장 시각으로 자막(srt)을 쓴다. 화면과 음성의 길이, 소리 크기를 검사해 모두 통과하면 `OK`를 출력한다.

대본이 시간의 기준이다. 대본이나 말 속도가 바뀌면 시간표가 달라지므로 녹화를 다시 한다.

## 자주 겪는 문제

**설치할 때 `torch`나 `omnivoice`가 설치되지 않는다.**
Python 버전을 확인한다(`python3 --version`). 검증한 버전은 3.12다. 더 새 버전이면 3.12를 설치해 `python3.12 -m venv .venv`로 다시 만들어 본다.

**`TypeError: open() got an unexpected keyword argument 'metadata_errors'`**
PyAV 19 이상이 설치된 것이다. `requirements.txt`가 `av==18.1.0`으로 고정하고 있으니 `.venv/bin/pip install -r requirements.txt`로 다시 맞춘다.

**목소리가 덜 닮았거나 잡음이 섞인다.**
대개 녹음 문제다. 조용한 곳에서 8~15초로 다시 녹음하고, `.txt`가 녹음에서 말한 것과 토씨까지 같은지 확인한다. 녹음 앞의 숨소리나 "음…"은 잘라 낸다.

**말이 느리다, 빠르다.**
`config.json`의 `tempo`를 바꾼다(1.1이면 10% 빠르게). 톤 자체가 마음에 들지 않으면 원하는 톤으로 다시 녹음한다.

**숫자나 영문을 이상하게 읽는다.**
`python3 scripts/script_text.py <이름>`으로 읽는 글을 확인한다. 어색한 곳은 대본에 한글로 풀어 쓴다(`1번` → 한 번, `2일` → 이틀). 영문 단어는 `pronunciations`에 넣는다.

**검사에서 "읽는 법을 모르는 글자가 남았습니다"가 나온다.**
대본에 읽는 법을 모르는 영문 단어가 있다. `config.json`의 `pronunciations`에 `"단어": "읽는 법"`을 넣거나 대본에 한글로 쓴다.

**검사에서 "[클릭]은 2번, .frag는 3개입니다"가 나온다.**
그 장의 대본에 있는 `[클릭]` 수와 슬라이드에서 단계로 나오는 요소(`class="frag"`) 수가 다르다. 둘 중 하나를 맞춘다.

**음성 합성 결과에 `<-- CHECK`가 붙은 문장이 있다.**
받아 적은 글이 대본과 85% 미만으로 같다는 뜻이다. `script:`와 `heard:`를 비교해, 띄어쓰기나 숫자 표기만 다르면 문제가 아니다. 단어가 빠졌거나 다르게 읽혔으면 그 문장을 더 짧고 쉽게 고쳐 쓴다.

**영상에서 화면과 말이 어긋난다.**
대본을 고친 뒤 녹화를 다시 하지 않은 경우다. `make_video.py <이름>`을 처음부터 다시 돌린다.

**녹화 화면이 뚝뚝 끊긴다.**
녹화는 실시간이라 그동안 무거운 작업을 같이 돌리면 프레임이 줄어든다. 다른 영상의 음성 합성이나 큰 프로그램을 멈추고 `--from record`로 다시 녹화한다.

**"브라우저를 찾지 못했습니다"가 나온다.**
Google Chrome을 설치하거나 `.venv/bin/python -m playwright install chromium`을 실행한다.

## 개인 정보와 회사 자료

- `config.json`, 목소리 녹음(`voices/`), 회사 자료(`company/`), 만든 영상(`videos/`, 틀과 예시 제외)은 `.gitignore`에 들어 있다. 이 저장소를 포크해 올려도 함께 올라가지 않는다.
- 음성 합성, 받아 적기, 녹화는 모두 내 컴퓨터에서 처리한다. 인터넷은 Hugging Face에서 모델을 받을 때만 쓴다.
- **AI 에이전트가 읽은 회사 자료와 나눈 대화는 그 에이전트의 서비스로 전달된다.** 대외비 문서와 개인 정보(주민등록번호, 개인 연락처, 급여)는 `company/`에 넣지 않거나, 회사의 AI 사용 규정을 먼저 확인한다.
- **목소리는 본인이 직접 녹음했거나, 영상에 쓰는 데 동의한 사람의 것만 쓴다.** 다른 직원이나 유명인의 목소리를 허락 없이 복제하지 않는다. 담당자가 바뀌면 그 목소리로 새 영상을 만들지 않는 것이 원칙이다.
- **AI가 쓴 슬라이드와 대본은 담당자가 확인한다.** 연차, 급여, 근무 시간처럼 틀리면 안 되는 내용은 영상으로 만들기 전에 자료와 대조한다.

## 라이선스

이 저장소의 코드, 슬라이드 엔진, 틀, 예시는 [MIT](LICENSE)다. 쓰는 모델과 라이브러리는 각자의 라이선스를 따른다.

| 구성 요소 | 라이선스 |
|---|---|
| faster-whisper, Whisper | MIT |
| Playwright | Apache-2.0 |
| 슬라이드 글꼴 SUIT | [SIL OFL 1.1](engine/fonts/LICENSE-SUIT.txt) |
| OmniVoice 코드 | Apache-2.0 |
| **OmniVoice 사전 학습 모델** | **[CC-BY-NC](https://huggingface.co/k2-fsa/OmniVoice) (비상업적 용도만)** |

**OmniVoice 모델의 비상업 제한은 이 저장소가 MIT여도 그대로 적용된다.** 회사 안에서 쓰는 교육 영상이 "비상업적 용도"에 해당하는지는 분명하지 않으므로 회사에서 직접 판단해야 한다. 영상을 판매하거나 유료 교육·외부 서비스에 쓰려면 상업적 사용이 허용된 다른 음성 모델로 바꿔야 한다.

예시 자료의 "새봄상사"는 지어낸 회사이고, 실제 회사와 관계가 없다.

## 기여

버그 제보와 개선 제안은 이슈로 받는다. 코드를 고쳐 보낼 때는 아래를 확인한다.

```bash
python3 scripts/script_text.py example     # OK
python3 scripts/script_text.py template    # OK
```

슬라이드 엔진이나 파이프라인을 고쳤으면 `make_video.py example`을 끝까지 돌려 `OK`를 확인한다. 구조와 주의할 곳은 [CLAUDE.md](CLAUDE.md)에 있다.
