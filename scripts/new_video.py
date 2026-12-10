"""Start a new video from the template: copies videos/template to videos/<slug>.

    python3 scripts/new_video.py welcome
    python3 scripts/new_video.py benefits --title "복지 제도 안내"

The copy gets the company name, colour and logo from config.json ("company", "brand",
"logo") so the deck opens with the right look. Standard library only.
"""
import argparse
import os
import re
import sys

from common import ROOT, VIDEOS, load_config, rooted


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("slug", help="새 영상 폴더 이름 (영문 소문자·숫자·하이픈)")
    ap.add_argument("--title", default="신규 입사자 온보딩", help="영상 제목")
    args = ap.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.slug):
        sys.exit(f"영상 이름은 영문 소문자·숫자·하이픈만 씁니다: {args.slug!r}")
    dst = VIDEOS / args.slug
    if dst.exists():
        sys.exit(f"videos/{args.slug} 폴더가 이미 있습니다.")
    cfg = load_config(required=())
    src = VIDEOS / "template"
    deck = (src / "deck.html").read_text(encoding="utf-8")
    script = (src / "script.md").read_text(encoding="utf-8")

    company = cfg.get("company") or "회사 이름"
    deck = deck.replace("회사 이름", company).replace("<title>영상 제목</title>",
                                                  f"<title>{company} {args.title}</title>")
    deck = deck.replace('data-title="신규 입사자 온보딩"', f'data-title="{args.title}"')
    if cfg.get("brand"):
        deck = deck.replace("--brand:#2347E8", f"--brand:{cfg['brand']}")
    logo = cfg.get("logo")
    if logo and rooted(logo).exists():
        rel = os.path.relpath(rooted(logo), dst).replace(os.sep, "/")
        deck = deck.replace(f'data-company="{company}"', f'data-company="{company}" data-logo="{rel}"')
        deck = deck.replace('<div class="mark">', f'<div class="mark"><img src="{rel}" alt="{company}">')
    elif logo:
        print(f"WARNING: config.json의 logo 파일이 없습니다: {logo}")
    script = script.replace("# 영상 제목 (읽지 않습니다)", f"# {company} {args.title}")

    dst.mkdir(parents=True)
    (dst / "deck.html").write_text(deck, encoding="utf-8")
    (dst / "script.md").write_text(script, encoding="utf-8")
    print(f"videos/{args.slug}/deck.html, script.md를 만들었습니다 ({ROOT.name}).")
    print("틀의 장을 고르고 내용을 채운 뒤 `python3 scripts/script_text.py "
          f"{args.slug}`로 검사합니다.")


if __name__ == "__main__":
    main()
