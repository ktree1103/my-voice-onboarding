# 슬라이드 작성 가이드

영상 한 편의 슬라이드는 `videos/<이름>/deck.html` 한 파일이다. 엔진(`engine/deck.css`, `engine/deck.js`)이 1600×900 캔버스, 장 넘김, 등장 모션, 디자인을 맡고, 덱에는 장 내용만 쓴다.

**새 영상은 틀을 복사해 시작한다.**

```bash
python3 scripts/new_video.py <이름> --title "복지 제도 안내"
```

`videos/template/`(모든 레이아웃이 한 장씩 들어 있는 틀)가 `videos/<이름>/`으로 복사되고, `config.json`의 회사 이름·색(`brand`)·로고(`logo`)가 채워진다. 틀에서 필요한 장을 골라 내용을 바꾸고, 쓰지 않는 장은 지운다. 같은 레이아웃이 여러 번 필요하면 그 `<section>`을 복사한다. 완성된 예는 `videos/example/deck.html`이다. 브라우저에서 파일을 열고 → 키로 넘겨 본다.

## 디자인 컨셉: 코발트

- 색은 회사 색 하나(`--brand`, 기본 코발트 블루 `#2347E8`)와 그 명도 차이만 쓴다. 옅은 색·짙은 색·그림자는 엔진이 `--brand`에서 만든다. 빨강은 주의·금지에만 쓴다.
- 표지·간지·한 문장·마무리는 회사 색 전면 + 연한 물결 + 큰 숫자(`.year`). 물결은 엔진이 넣는다.
- 본문은 흰 바탕 + 왼쪽 위 라벨 + 가는 파란 선 + 오른쪽 위 회사 이름(또는 로고). 엔진이 넣는다.
- 제목은 가는 첫 마디(`.lt`) + 굵은 핵심: `<h2><span class="lt">근무 시간은</span> 9시부터 6시까지</h2>`
- 장이 바뀔 때 사선 캡슐 두 개가 화면을 쓸고 지나간다(1초).
- 글꼴은 저장소에 들어 있는 SUIT 하나라 인터넷 없이도 같은 모양으로 나온다.

## 뼈대

```html
<head>
  …
  <link rel="stylesheet" href="../../engine/deck.css">
  <style>
    :root{--brand:#2347E8}   /* 회사 색. 로고에서 가장 눈에 띄는 색 하나 */
    /* 이 영상에만 필요한 스타일은 여기에 */
  </style>
</head>
<body data-company="회사 이름" data-title="신규 입사자 온보딩" data-logo="../../company/assets/logo.png">
<main id="deck">
  <section class="slide cover"> … </section>
  <section class="slide" data-sec="02 · 근무와 휴가"> … </section>
</main>
<script src="../../engine/deck.js"></script>
</body>
```

- `data-sec="02 · 근무와 휴가"`: 본문 장 왼쪽 위 라벨. `번호 · 이름`으로 쓰면 "근무와 휴가 / PART 02"로 나온다. 번호 없이 이름만 쓰면 아래 작은 글은 `data-title`이 된다.
- `data-logo`가 있으면 본문 장 오른쪽 위에 로고가, 없으면 `data-company` 글자가 들어간다. 로고는 흰 바탕에서 잘 보이는 것(투명 배경, 가로형)을 쓴다.
- 장은 `<section class="slide">`로 쓰고, `<section>` 안에 `<section>`을 넣지 않는다.
- 등장 모션(차례로 올라오기, 표지 글자 하나씩 나오기)은 엔진이 자동으로 건다. 클래스를 따로 붙이지 않는다.

## 장의 종류

| 클래스 | 쓰임 | 안에 넣는 것 |
|---|---|---|
| `slide cover` | 표지 | `.year`(큰 연도, 선택), `.kicker`, `h1`, `.lead`, `.mark`(로고 `<img>` + 부서 이름) |
| `slide section` | 주제가 바뀌는 간지 | `.year`(큰 번호), `.kicker`, `h2`, `.lead` |
| `slide focus` | 한 문장만 크게 (미션, 꼭 기억할 것) | `.kicker`, `.big`(안에 `.lt`), `.lead` |
| `slide` | 본문 | `h2`, (선택) `.lead`, `.body` 안에 부품 |
| `slide closing` | 마무리 | `.kicker`, `h1`, `.meta`(안에 `<span>`) |

목차는 본문 장에 `.contents`(왼쪽 큰 제목 + 오른쪽 `.toc`)를 쓴다(틀 2번 장).

## 부품

틀(`videos/template/deck.html`)에 모두 한 장씩 들어 있다. 칸 수는 `style="--cols:4"`로 바꾼다.

| 부품 | 쓰임 | 모양 |
|---|---|---|
| `div.cards > div.card` | 나란히 놓는 2~4가지 | `.chip`(이름표) 또는 `.k`(작은 번호 글), `h3`, `p`, 큰 숫자는 `.bignum`. 강조 카드는 `card hot` |
| `div.cards.flow` | 순서대로 진행 (카드 사이 화살표) | 위와 같다 |
| `div.cards.guard` | 번호를 붙여 짚는 항목 | `.k`(번호), `h3`, `p` |
| `ol.steps > li` | 날짜·단계 일정 (번호는 자동) | `.when`, `h3`, `p` |
| `div.stats > div.stat` | 큰 숫자 2~3개 | `.num`(안에 `<small>`단위), `p` |
| `dl.kv` | 이름–내용 쌍 (근무 시간, 문의처) | `<dt>`, `<dd>내용<small>보충</small></dd>` |
| `table.tbl` | 3열 이하, 5행 이하 표 | `th`, `td` |
| `ul.check > li` | 꼭 할 일, 원칙 | `<li>할 일<small>설명</small></li>` |
| `ul.bullets > li` | 짧은 항목 3~5개 | `<li>큰 글<small>보충</small></li>` |
| `p.note` | 부품 아래 한 줄 결론 | `<em>`은 파란 글자, `<small>`은 위 작은 제목. 주의는 `note warnbox` |
| `div.split` | 좌우 두 칸 | 비율은 `style="--left:1.3fr;--right:1fr"`, 위 맞춤은 `split top` |
| `div.panel` | 제목 띠가 있는 상자 (비교) | `h4`, `ul > li`. 주의 쪽은 `panel dark`, 옛것은 `panel gray` |
| `div.figure` | 사진·그림 | `<img>` |
| `div.caps` | 오른쪽 아래 사선 캡슐 장식 | `<i></i><i></i><i></i>`. 오른쪽이 비는 장(check 등)에만 |
| `div.mascot` | 캐릭터·제품 누끼 그림 (선택) | 투명 배경 PNG `<img>`. 표지·마무리·캡슐 옆. 높이는 `style="--h:440px"` |
| `.hl`, `.warn`, `.chip`, `.pill`, `.src` | 파란 강조, 빨간 경고, 이름표, 알약 버튼 모양, 작은 출처 | |

## 단계 (클릭)

요소에 `class="frag"`를 붙이면 처음에는 숨어 있다가, 대본의 `[클릭]` 차례에 나타난다. **한 장의 `.frag` 개수와 그 장 대본의 `[클릭]` 개수가 같아야 한다**(검사가 확인한다).

```html
<ul class="check">
  <li>처음부터 보이는 항목</li>
  <li class="frag">첫 번째 [클릭]에 나오는 항목</li>
  <li class="frag">두 번째 [클릭]에 나오는 항목</li>
</ul>
```

여러 요소가 한 번에 나와야 하면 첫 요소만 `frag`, 나머지는 `with`를 붙인다(`<dt class="frag">`와 `<dd class="with">`).

해설이 항목을 하나씩 짚어 가는 장에 쓴다. 모든 장에 쓸 필요는 없다.

## 숫자 올라가기

`<span data-count="120">120</span>`처럼 쓰면 장이 나올 때 0에서 그 숫자까지 올라간다. 연도처럼 쉼표가 없어야 하는 숫자는 쉼표 없이, 금액은 `10,000`처럼 쉼표를 넣어 적으면 그대로 따른다.

## 영상용 슬라이드의 원칙

- **한 장에 한 가지.** 해설이 20~40초 동안 말할 내용만 올린다. 자료의 문장을 통째로 옮기지 않고, 해설이 말하는 내용의 핵심어와 숫자만 올린다.
- **글자를 줄이지 않는다.** 휴대폰으로도 본다. 부품의 기본 글자 크기보다 작게 만들지 않는다. 넘치면 장을 나눈다.
- **숫자는 자료와 똑같이.** 연차 일수, 금액, 시간, 내선 번호는 `company/` 자료에서 그대로 옮기고, 옮긴 뒤 자료와 대조한다.
- **이미지는 로컬 파일만.** `company/assets/`에 있는 로고와 사진을 `../../company/assets/…`로 쓴다. 인터넷 주소의 이미지·글꼴·스크립트는 쓰지 않는다. 자료에 없는 사진을 지어내 넣지 않는다.
- **이모지를 쓰지 않는다.** 컴퓨터마다 다르게 그려진다. 번호(`.k`)나 이름표(`.chip`)로 대신한다.
- **파란 전면 장은 아껴 쓴다.** 표지, 마무리, 그리고 주제가 바뀌거나 꼭 기억할 한 문장에만. 본문 서너 장마다 한 번이면 충분하다.
- **새 모양이 필요하면** 덱의 `<style>`에 그 영상용 CSS를 쓴다. 색은 `var(--blue)`, `var(--pale)`, `var(--ink)`, `var(--muted)`, `var(--line)` 같은 엔진 변수를 쓰고 새 색을 들이지 않는다. 엔진 파일은 모든 영상이 함께 쓰므로 한 영상을 위해 고치지 않는다. CSS 애니메이션은 장에 들어올 때(`.slide.on`) 시작하도록 쓴다.
- 길이 기준: 한 편 3~7분, 8~20장. 더 길어지면 주제별로 영상을 나눈다.

## 확인

```bash
python3 scripts/script_text.py <이름>                   # 장 수, [클릭] 수, 없는 파일 검사
.venv/bin/python scripts/record.py <이름> --test 1-5    # 소리 없이 시험 녹화 → work/test-1-5.mp4
```

글자가 넘치거나 겹치는지는 검사가 잡지 못한다. 브라우저로 열어 보거나, 시험 녹화에서 프레임을 뽑아 눈으로 확인한다.
