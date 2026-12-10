"""Parse a video's script.md into narration sentences and check it against the deck.

Standard library only, so it runs under any python3 (no .venv needed).

    python3 scripts/script_text.py example     # print what will be read aloud, then OK or problems

Script format (videos/<slug>/script.md):

    ## 01 · 표지
    안녕하세요. 새봄상사에 오신 것을 환영합니다.

    ## 02 · 근무 시간
    근무 시간은 오전 9시부터 오후 6시까지입니다. [클릭] 점심시간은 한 시간입니다.
    > 이 줄은 메모라서 읽지 않습니다.

One `## NN · 제목` block per slide, in deck order. `[클릭]` reveals the slide's next `.frag`
right before the sentence that follows it. Lines starting with `>` are notes.
"""
import re
import sys
from pathlib import Path

from common import Video, load_config

CLICK = "[클릭]"
MAX_SEG_CHARS = 80      # longer sentences are split at a comma for steadier TTS
CHARS_PER_SEC = 5.6     # rough speaking rate (Hangul syllables per second) for the estimate

# Written form -> how it is read aloud. config.json "pronunciations" is merged over this.
SPOKEN = {
    "Wi-Fi": "와이파이", "WiFi": "와이파이", "E-mail": "이메일", "e-mail": "이메일",
    "email": "이메일", "Email": "이메일", "Slack": "슬랙", "Notion": "노션", "Zoom": "줌",
    "Google": "구글", "Gmail": "지메일", "Teams": "팀즈", "Excel": "엑셀", "Word": "워드",
    "PowerPoint": "파워포인트", "Jira": "지라", "GitHub": "깃허브", "ChatGPT": "챗지피티",
    "Claude": "클로드", "App": "앱", "app": "앱", "OK": "오케이", "TF": "티에프",
    "Q&A": "큐앤에이", "R&D": "알앤디", "B2B": "비투비", "B2C": "비투씨", "OJT": "오제이티",
    "AI": "에이아이", "IT": "아이티", "HR": "에이치알", "PC": "피씨", "ID": "아이디",
    "FAQ": "에프에이큐", "VPN": "브이피엔", "CEO": "씨이오", "KPI": "케이피아이",
    "OKR": "오케이알", "ERP": "이알피", "QR": "큐알", "MBO": "엠비오",
}
LETTERS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", (
    "에이 비 씨 디 이 에프 지 에이치 아이 제이 케이 엘 엠 엔 오 피 큐 알 에스 티 유 브이 "
    "더블유 엑스 와이 지").split()))
DIGITS = "영일이삼사오육칠팔구"
NATIVE_ONES = ["", "한", "두", "세", "네", "다섯", "여섯", "일곱", "여덟", "아홉"]
NATIVE_TENS = ["", "열", "스물", "서른", "마흔", "쉰", "예순", "일흔", "여든", "아흔"]
# Counters read with native numerals (세 가지, 두 명). Anything else is read Sino-Korean
# (삼 일, 십오 분), so write the number in Hangul when the default is wrong.
NATIVE_COUNTERS = r"가지|개(?!월|인|발|선|정|편)|명|시간|살|군데|곳|잔|사람|마리|켤레|벌|번째"


def sino(n: int) -> str:
    """Sino-Korean reading of a non-negative integer (1200 -> 천이백, 510000 -> 오십일만)."""
    if n == 0:
        return "영"

    def under_10k(x):
        out = ""
        for unit, name in ((1000, "천"), (100, "백"), (10, "십"), (1, "")):
            d, x = divmod(x, unit)
            if d:
                out += ("" if d == 1 and name else DIGITS[d]) + name
        return out

    parts, big = [], ["", "만", "억", "조"]
    k = 0
    while n:
        n, r = divmod(n, 10000)
        if r:
            word = under_10k(r)
            if big[k] == "만" and r == 1:
                word = ""
            parts.append(word + big[k])
        k += 1
    return "".join(reversed(parts))


def native(n: int) -> str:
    """Native Korean counting form for 1-99 (3 -> 세, 20 -> 스무, 21 -> 스물한)."""
    if not 1 <= n <= 99:
        return sino(n)
    if n == 20:
        return "스무"
    return NATIVE_TENS[n // 10] + NATIVE_ONES[n % 10]


def number_words(text: str) -> str:
    # Phone and extension numbers are read digit by digit (02-123-4567).
    def phone(m):
        return ", ".join("".join("공" if c == "0" else DIGITS[int(c)] for c in g)
                         for g in m.group(0).split("-"))
    text = re.sub(r"(?<!\d)\d{2,4}-\d{3,4}(?:-\d{4})?(?!\d)", phone, text)

    # Extension and other "번호" numbers too (내선 1234 -> 일이삼사).
    text = re.sub(r"((?:내선|번호)[^\d.,?!]{0,6})(\d{3,})",
                  lambda m: m.group(1) + "".join("공" if c == "0" else DIGITS[int(c)]
                                                 for c in m.group(2)), text)

    # Clock times: 9:30 -> 아홉 시 삼십 분, 18:00 -> 열여덟 시.
    def clock(m):
        h, mi = int(m.group(1)), int(m.group(2))
        return f"{native(h)} 시" + (f" {sino(mi)} 분" if mi else "")
    text = re.sub(r"(?<!\d)(\d{1,2}):(\d{2})(?!\d)", clock, text)
    text = re.sub(r"(?<!\d)(\d{1,2})\s?~\s?(?=\d{1,2}\s?시(?!간))",
                  lambda m: f"{native(int(m.group(1)))} 시에서 ", text)      # 9~18시
    text = re.sub(r"(?<!\d)(\d{1,2})\s?시(?!간)(?=$|[\s.,?!~]|에|부터|까지|쯤|반|가|로|를|는|이)",
                  lambda m: f"{native(int(m.group(1)))} 시", text)
    text = re.sub(rf"(?<![\d.,])(\d{{1,2}})\s?({NATIVE_COUNTERS})",
                  lambda m: f"{native(int(m.group(1)))} {m.group(2)}", text)
    text = re.sub(r"(?<=[가-힣\d])\s?~\s?(?=[가-힣\d])", "에서 ", text)

    def plain(m):
        whole, frac = m.group(1).replace(",", ""), m.group(2)
        s = sino(int(whole))
        if frac:
            s += " 점 " + "".join(DIGITS[int(c)] for c in frac[1:])
        return s
    text = re.sub(r"(\d[\d,]*)(\.\d+)?", plain, text)
    return text.replace("%", " 퍼센트")


def _spoken_table(extra=None):
    table = dict(SPOKEN)
    table.update(extra or {})
    return sorted(table.items(), key=lambda kv: -len(kv[0]))


_TABLE = None


def speak(text: str) -> str:
    """Turn a written script sentence into what TTS should read."""
    global _TABLE
    if _TABLE is None:
        _TABLE = _spoken_table(load_config(required=()).get("pronunciations"))
    for written, spoken in _TABLE:
        # Whole words only, so "IT" does not rewrite the middle of another English word.
        text = re.sub(rf"(?<![A-Za-z]){re.escape(written)}(?![A-Za-z])", spoken, text)
    # Remaining all-caps abbreviations are spelled out letter by letter (SNS -> 에스엔에스).
    text = re.sub(r"(?<![A-Za-z])[A-Z]{2,5}(?![A-Za-z])",
                  lambda m: "".join(LETTERS[c] for c in m.group(0)), text)
    text = number_words(text)
    text = text.replace("&", " 앤 ").replace("/", " ").replace("·", ", ")
    text = re.sub(r"[\"'“”‘’`()\[\]<>*_→]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def comparable(text: str) -> str:
    """Normalize either the script or a Whisper transcript for similarity scoring."""
    return re.sub(r"[^가-힣]", "", speak(text)).replace("내", "네")


def _split_long(sentence: str) -> list:
    if len(sentence) <= MAX_SEG_CHARS:
        return [sentence]
    commas = [m.end() for m in re.finditer(r",\s", sentence)]
    if not commas:
        return [sentence]
    mid = len(sentence) / 2
    cut = min(commas, key=lambda c: abs(c - mid))
    return _split_long(sentence[:cut].strip()) + _split_long(sentence[cut:].strip())


def parse(path: Path) -> list:
    """Slides in order: {n, title, clicks, segments:[{text, tts, click, pause}]}."""
    slides, cur, para = [], None, []

    def flush_para():
        if cur is None or not para:
            para.clear()
            return
        text = " ".join(para).strip()
        para.clear()
        # A [클릭] marker may sit at the start of a paragraph or mid-paragraph.
        for k, piece in enumerate(text.split(CLICK)):
            piece = piece.strip()
            sentences = [s for s in re.split(r"(?<=[.?!])\s+", piece) if s.strip()] if piece else []
            if k > 0:
                cur["clicks"] += 1
                cur["click_has_text"].append(bool(sentences))
            for j, sent in enumerate(sentences):
                for q, chunk in enumerate(_split_long(sent)):
                    cur["segments"].append({
                        "text": chunk, "tts": speak(chunk),
                        "click": k > 0 and j == 0 and q == 0, "pause": 0.45,
                    })
        if cur["segments"]:
            cur["segments"][-1]["pause"] = 0.85     # longer breath between paragraphs

    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^##\s+(\d+)\s*[·.\-:]\s*(.+?)\s*$", line)
        if m:
            flush_para()
            cur = {"n": int(m.group(1)), "title": m.group(2), "clicks": 0,
                   "click_has_text": [], "segments": []}
            slides.append(cur)
            continue
        if cur is None or line.startswith(">") or line.startswith("#") or line.strip() == "---":
            flush_para()
            continue
        if not line.strip():
            flush_para()
        else:
            para.append(line.strip())
    flush_para()
    return slides


def deck_sections(deck: Path) -> list:
    html = re.sub(r"<!--.*?-->", "", deck.read_text(encoding="utf-8"), flags=re.S)
    return re.findall(r"<section\b[^>]*\bclass=\"[^\"]*(?<![\w-])slide(?![\w-])[^\"]*\"[^>]*>"
                      r".*?</section>", html, re.S)


def deck_frag_counts(deck: Path) -> list:
    return [len(re.findall(r"class=\"[^\"]*(?<![\w-])frag(?![\w-])", s))
            for s in deck_sections(deck)]


def deck_problems(deck: Path) -> list:
    """Things that break a recording: missing local files, resources fetched from the internet."""
    html = re.sub(r"<!--.*?-->", "", deck.read_text(encoding="utf-8"), flags=re.S)
    problems = []
    for ref in sorted(set(re.findall(r"(?:src|href)=\"([^\"#]+)\"", html)
                          + re.findall(r"url\(['\"]?([^'\")]+)['\"]?\)", html))):
        if ref.startswith("data:"):
            continue
        if re.match(r"^(https?:)?//", ref):
            problems.append(f"deck: 인터넷 주소를 불러옵니다(오프라인·녹화에서 빠질 수 있음): {ref}")
        elif not (deck.parent / ref.split("?")[0]).exists():
            problems.append(f"deck: 파일이 없습니다: {ref}")
    if "engine/deck.js" not in html:
        problems.append("deck: engine/deck.js를 불러오지 않습니다")
    return problems


def check(video: Video, slides: list) -> list:
    problems = []
    if not video.deck.exists():
        return [f"{video.deck} 파일이 없습니다"]
    frags = deck_frag_counts(video.deck)
    if len(slides) != len(frags):
        problems.append(f"대본은 {len(slides)}장, 슬라이드는 {len(frags)}장입니다")
    for k, s in enumerate(slides):
        if s["n"] != k + 1:
            problems.append(f"대본 장 번호가 {k + 1}이어야 할 자리에 {s['n']}입니다")
        if s["n"] <= len(frags) and s["clicks"] != frags[s["n"] - 1]:
            problems.append(f"{s['n']}장: 대본의 [클릭]은 {s['clicks']}번, "
                            f"슬라이드의 .frag는 {frags[s['n'] - 1]}개입니다")
        if not all(s["click_has_text"]):
            problems.append(f"{s['n']}장: [클릭] 바로 뒤에 읽을 문장이 없습니다")
        for seg in s["segments"]:
            if re.search(r"[A-Za-z0-9]", seg["tts"]):
                problems.append(f"{s['n']}장: 읽는 법을 모르는 글자가 남았습니다 → {seg['tts']}\n"
                                "    (config.json의 pronunciations에 읽는 법을 넣거나 한글로 적습니다)")
        if not s["segments"]:
            problems.append(f"{s['n']}장: 읽을 대사가 없습니다")
    return problems + deck_problems(video.deck)


def load(slug: str):
    """(video, slides) after a passing check; exits with the problem list otherwise."""
    video = Video(slug)
    if not video.script.exists():
        sys.exit(f"{video.script} 파일이 없습니다")
    slides = parse(video.script)
    problems = check(video, slides)
    if problems:
        sys.exit("PROBLEMS:\n" + "\n".join(problems))
    return video, slides


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 scripts/script_text.py <영상 이름>")
    video = Video(sys.argv[1])
    if not video.script.exists():
        sys.exit(f"{video.script} 파일이 없습니다")
    slides = parse(video.script)
    chars = 0
    for s in slides:
        print(f"\n## {s['n']:02d} {s['title']} · 클릭 {s['clicks']}")
        for seg in s["segments"]:
            print(("  [클릭] " if seg["click"] else "  ") + seg["tts"])
            chars += len(re.sub(r"[^가-힣]", "", seg["tts"]))
    pauses = sum(seg["pause"] for s in slides for seg in s["segments"]) + 2.4 * len(slides)
    est = chars / CHARS_PER_SEC + pauses
    print(f"\n{len(slides)}장, 읽는 글자 {chars}자, 예상 길이 약 {est / 60:.1f}분")
    problems = check(video, slides)
    print("PROBLEMS:\n" + "\n".join(problems) if problems else "OK")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
