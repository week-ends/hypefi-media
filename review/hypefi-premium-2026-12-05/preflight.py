#!/usr/bin/env python3
"""인스타그램 게시물 폴더의 발행 전 자동 검사 도구.

사용법:
    python3 preflight.py <게시물 폴더>...
    python3 preflight.py --media-base https://week-ends.github.io/hypefi-media/<폴더> <게시물 폴더>

게시물 폴더에는 caption.txt, alt.json, NN.jpg(tomorrowfit 폴더는 slides/ 아래)가 있어야 한다.
인자가 없으면 render/posts/*/instagram-v3 와 render/posts/tomorrowfit-*/instagram-v2 전체를 검사한다.

검사 항목은 PASS, FAIL, WARN, INFO 로 한 줄씩 출력한다.
FAIL 이 하나라도 있으면 종료 코드 1, 없으면 0 이다.
--media-base 는 폴더 하나를 줄 때만 쓰며, 그 주소의 NN.jpg 가 HTTP 200 인지와
로컬 파일과 바이트가 같은지 curl 로 확인한다.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

POSTS_DIR = Path(__file__).resolve().parent.parent / "posts"

CAPTION_LIMIT = 2100
CAPTION_HARD_LIMIT = 2200
MAX_HASHTAGS = 5
MIN_IMAGES = 2
MAX_IMAGES = 20
IMAGE_SIZE = (1080, 1350)
MAX_IMAGE_BYTES = 8 * 1024 * 1024
ALT_LIMIT = 1000

HASHTAG_RE = re.compile(r"(?:^|\s)#(\w+)", re.UNICODE)
BOLD_RE = re.compile(r"\*\*[^*\n]+\*\*|__[^_\n]+__")
AD_NOTICE_RE = re.compile(
    r"광고|협찬|제휴|no\s*ad\b|not\s+sponsored|no\s+sponsor|#ad\b|sponsored",
    re.IGNORECASE,
)
LOW_RE = re.compile(r"최저\s*(-?\d+(?:\.\d+)?)\s*(?:℃|°C|°|도)")
HIGH_RE = re.compile(r"최고\s*(-?\d+(?:\.\d+)?)\s*(?:℃|°C|°|도)")
ISSUED_RE = re.compile(r"발표|issued", re.IGNORECASE)
IMAGE_NAME_RE = re.compile(r"^(\d{2})\.jpg$")


class Report:
    """한 폴더의 검사 결과를 모아 출력하고 FAIL 개수를 센다."""

    def __init__(self, folder):
        self.folder = folder
        self.counts = {"PASS": 0, "FAIL": 0, "WARN": 0, "INFO": 0}

    def add(self, level, item, detail):
        self.counts[level] += 1
        print(f"  [{level}] {item}: {detail}")

    def check(self, ok, item, detail):
        self.add("PASS" if ok else "FAIL", item, detail)

    def summary(self):
        c = self.counts
        print(
            f"  요약 {self.folder}: PASS {c['PASS']}, FAIL {c['FAIL']}, "
            f"WARN {c['WARN']}, INFO {c['INFO']}"
        )

    @property
    def failed(self):
        return self.counts["FAIL"] > 0


def utf16_length(text):
    """UTF-16 코드 단위 수를 센다. 이모지 등 보충 평면 문자는 2로 센다."""
    return len(text.encode("utf-16-le")) // 2


def find_default_folders():
    """기본 검사 대상 폴더 목록을 반환한다."""
    found = set(POSTS_DIR.glob("*/instagram-v3"))
    found.update(POSTS_DIR.glob("tomorrowfit-*/instagram-v2"))
    return sorted(p for p in found if p.is_dir())


def image_dir_for(folder):
    """이미지가 들어 있는 폴더를 고른다. tomorrowfit 폴더는 slides/ 아래를 본다."""
    slides = folder / "slides"
    if "tomorrowfit" in str(folder) and slides.is_dir():
        return slides
    if not any(IMAGE_NAME_RE.match(p.name) for p in folder.iterdir()) and slides.is_dir():
        return slides
    return folder


def read_caption(folder, report):
    """caption.txt 를 읽어 반환한다. 없으면 FAIL 을 기록하고 None 을 반환한다."""
    path = folder / "caption.txt"
    if not path.is_file():
        report.check(False, "caption.txt", "파일 없음")
        return None
    return path.read_text(encoding="utf-8")


def check_caption_length(caption, report):
    """캡션 글자 수를 코드포인트와 UTF-16 단위로 재고 큰 쪽을 상한과 비교한다."""
    text = caption.strip()
    code_points = len(text)
    units = utf16_length(text)
    worst = max(code_points, units)
    report.check(
        worst <= CAPTION_LIMIT,
        "1 캡션 글자 수",
        f"코드포인트 {code_points}, UTF-16 {units}, 판정값 {worst} "
        f"(기준 {CAPTION_LIMIT} 이하, 인스타 상한 {CAPTION_HARD_LIMIT})",
    )


def check_caption_markup(caption, report):
    """해시태그 개수, 코드 블록 표시, 마크다운 굵게 표시를 검사한다."""
    tags = HASHTAG_RE.findall(caption)
    report.check(
        len(tags) <= MAX_HASHTAGS,
        "2a 해시태그 수",
        f"{len(tags)}개 (기준 {MAX_HASHTAGS}개 이하) {' '.join('#' + t for t in tags)}",
    )
    fence_hits = []
    if "`" in caption:
        fence_hits.append(f"백틱 {caption.count('`')}개")
    if "~~~" in caption:
        fence_hits.append(f"~~~ {caption.count('~~~')}개")
    report.check(
        not fence_hits,
        "2b 코드 블록 표시",
        ", ".join(fence_hits) if fence_hits else "없음",
    )
    bold = BOLD_RE.findall(caption)
    report.check(
        not bold,
        "2c 마크다운 굵게 표시",
        f"{len(bold)}곳 {bold[:3]}" if bold else "없음",
    )


def check_images(folder, report):
    """NN.jpg 연속성, 장수, 규격, 용량을 검사하고 장수와 파일 목록을 반환한다."""
    img_dir = image_dir_for(folder)
    where = "slides/" if img_dir != folder else "폴더 바로 아래"
    files = sorted(
        p for p in img_dir.iterdir() if IMAGE_NAME_RE.match(p.name)
    )
    numbers = [int(IMAGE_NAME_RE.match(p.name).group(1)) for p in files]
    expected = list(range(1, len(numbers) + 1))
    report.check(
        bool(numbers) and numbers == expected,
        "3a 이미지 번호 연속",
        f"{where} {[p.name for p in files]}" if files else f"{where} NN.jpg 없음",
    )
    report.check(
        MIN_IMAGES <= len(files) <= MAX_IMAGES,
        "3b 이미지 장수",
        f"{len(files)}장 (기준 {MIN_IMAGES}~{MAX_IMAGES}장)",
    )
    bad = []
    for p in files:
        size_bytes = p.stat().st_size
        try:
            with Image.open(p) as im:
                fmt, dims = im.format, im.size
        except Exception as exc:
            bad.append(f"{p.name} 열기 실패 {exc}")
            continue
        problems = []
        if fmt != "JPEG":
            problems.append(f"형식 {fmt}")
        if dims != IMAGE_SIZE:
            problems.append(f"크기 {dims[0]}x{dims[1]}")
        if size_bytes > MAX_IMAGE_BYTES:
            problems.append(f"용량 {size_bytes}B")
        if problems:
            bad.append(f"{p.name} " + ", ".join(problems))
    largest = max((p.stat().st_size for p in files), default=0)
    report.check(
        not bad and bool(files),
        "3c 이미지 규격",
        (
            f"전체 {len(files)}장 {IMAGE_SIZE[0]}x{IMAGE_SIZE[1]} JPEG, "
            f"최대 {largest}B (기준 {MAX_IMAGE_BYTES}B 이하)"
            if not bad and files
            else "; ".join(bad) if bad else "검사할 이미지 없음"
        ),
    )
    return files


def check_safe_area(folder, files, report):
    """Require image-bound text boxes for every card, including logo, source and page number."""
    path = folder / "evidence/layout.json"
    if not path.is_file():
        report.check(False, "9 안전 영역", "evidence/layout.json 없음: 안전 영역 확인 불가")
        return
    try:
        records = json.loads(path.read_text())
        indexed = {int(r["card"]): r for r in records}
        if len(indexed) != len(records):
            raise ValueError("중복 카드 좌표")
        bad = []
        for p in files:
            record = indexed[int(p.stem)]
            if record.get("sha256") != hashlib.sha256(p.read_bytes()).hexdigest():
                bad.append(p.name + " 좌표와 이미지 해시 불일치")
            if not record["boxes"]:
                bad.append(p.name + " 글자 좌표 없음")
            for text, box in record["boxes"]:
                if len(box) != 4 or not all(isinstance(v, (float, int)) and __import__('math').isfinite(v) for v in box):
                    raise ValueError("잘못된 글자 좌표")
                l, t, r, b = box
                if not (96 <= l <= r <= 984 and 135 <= t <= b <= 1215):
                    bad.append(f"{p.name} {text[:24]} {box}")
        report.check(bool(files) and not bad, "9 안전 영역", "; ".join(bad) if bad else f"{len(files)}장 글자 상자 전체 x=96~984, y=135~1215 안 / SHA-256 일치")
    except Exception as exc:
        report.check(False, "9 안전 영역", f"좌표 검사 실패: {exc}")


def check_alt(folder, image_count, report):
    """alt.json 의 항목 수, 빈 항목, 길이를 검사한다."""
    path = folder / "alt.json"
    if not path.is_file():
        report.check(False, "4 alt.json", "파일 없음")
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        report.check(False, "4 alt.json", f"JSON 읽기 실패 {exc}")
        return
    if not isinstance(data, list):
        report.check(False, "4a alt.json 항목 수", f"배열이 아님({type(data).__name__})")
        return
    report.check(
        len(data) == image_count,
        "4a alt.json 항목 수",
        f"{len(data)}개, 이미지 {image_count}장",
    )
    empty = [i + 1 for i, v in enumerate(data) if not isinstance(v, str) or not v.strip()]
    report.check(
        not empty,
        "4b alt 비어 있는 항목",
        f"{empty}번" if empty else "없음",
    )
    lengths = [len(v) if isinstance(v, str) else 0 for v in data]
    over = [i + 1 for i, n in enumerate(lengths) if n > ALT_LIMIT]
    report.check(
        not over,
        "4c alt 길이",
        f"최대 {max(lengths, default=0)}자 (기준 {ALT_LIMIT}자 이하)"
        + (f", 초과 {over}번" if over else ""),
    )


def check_dashes(caption, report):
    """캡션의 줄표(em dash, en dash)를 검사한다."""
    lines = [
        f"{n}행" for n, line in enumerate(caption.splitlines(), 1) if "—" in line or "–" in line
    ]
    count = caption.count("—") + caption.count("–")
    report.check(
        count == 0,
        "5 줄표",
        f"{count}개 ({', '.join(lines[:5])})" if count else "없음",
    )


def check_ad_notice(caption, report):
    """광고 또는 No ad 류 고지 줄이 있는지 본다. 없으면 WARN 이다."""
    hits = [line.strip() for line in caption.splitlines() if AD_NOTICE_RE.search(line)]
    if hits:
        report.add("PASS", "6 광고 고지 줄", f"{len(hits)}줄 첫 줄 '{hits[0][:60]}'")
    else:
        report.add("WARN", "6 광고 고지 줄", "광고 또는 No ad 류 문구 없음")


def show_weather(caption, report):
    """날씨 글의 최저, 최고 기온과 발표 시각을 뽑아 표시한다. 판정은 사람이 한다."""
    lows = LOW_RE.findall(caption)
    highs = HIGH_RE.findall(caption)
    issued = [line.strip() for line in caption.splitlines() if ISSUED_RE.search(line)]
    report.add("INFO", "7 날씨 최저", ", ".join(f"{v}℃" for v in lows) or "찾지 못함")
    report.add("INFO", "7 날씨 최고", ", ".join(f"{v}℃" for v in highs) or "찾지 못함")
    report.add("INFO", "7 날씨 발표", " / ".join(issued) or "찾지 못함")


def curl_fetch(url):
    """curl 로 URL 을 받아 (HTTP 코드, 본문 바이트) 를 반환한다. 실패 시 코드는 0 이다."""
    try:
        proc = subprocess.run(
            ["curl", "-sL", "--max-time", "30", "-w", "\n%{http_code}", url],
            capture_output=True,
            timeout=45,
        )
    except Exception:
        return 0, b""
    out = proc.stdout
    body, _, code = out.rpartition(b"\n")
    try:
        return int(code.decode().strip()), body
    except ValueError:
        return 0, b""


def check_media(base, files, report):
    """원격 NN.jpg 가 HTTP 200 이고 로컬 파일과 바이트가 같은지 검사한다."""
    base = base.rstrip("/")
    for p in files:
        url = f"{base}/{p.name}"
        code, body = curl_fetch(url)
        if code != 200:
            report.check(False, f"8 원격 {p.name}", f"HTTP {code} {url}")
            continue
        local = p.read_bytes()
        same = hashlib.sha256(body).digest() == hashlib.sha256(local).digest()
        report.check(
            same,
            f"8 원격 {p.name}",
            f"HTTP 200, 원격 {len(body)}B, 로컬 {len(local)}B, "
            + ("바이트 동일" if same else "바이트 다름"),
        )


def inspect(folder, media_base):
    """폴더 하나를 검사하고 Report 를 반환한다."""
    print(f"\n== {folder}")
    report = Report(folder)
    if not folder.is_dir():
        report.check(False, "폴더", "없음")
        report.summary()
        return report
    caption = read_caption(folder, report)
    if caption is not None:
        forbidden_path = Path(__file__).resolve().parents[2] / "research/forbidden-handles.json"
        forbidden = json.loads(forbidden_path.read_text()) if forbidden_path.exists() else []
        public_files = [folder / name for name in ("caption.txt", "alt.json", "cards.json")]
        remnants = [str(p.name) + ": " + handle for p in public_files if p.exists() for handle in forbidden if handle in p.read_text()]
        report.check(not remnants, "금지 핸들", ", ".join(remnants) if remnants else "없음")
        check_caption_length(caption, report)
        check_caption_markup(caption, report)
        check_dashes(caption, report)
        check_ad_notice(caption, report)
        if "tomorrowfit" in str(folder) or folder.name.startswith("look-"):
            show_weather(caption, report)
    files = check_images(folder, report)
    check_alt(folder, len(files), report)
    check_safe_area(folder, files, report)
    if media_base:
        check_media(media_base, files, report)
    report.summary()
    return report


def main(argv=None):
    global MAX_IMAGES
    parser = argparse.ArgumentParser(description="인스타그램 게시물 발행 전 검사")
    parser.add_argument("folders", nargs="*", help="게시물 폴더")
    parser.add_argument("--media-base", help="원격 이미지 기준 주소(폴더 하나일 때만)")
    parser.add_argument("--max-images", type=int, default=MAX_IMAGES)
    args = parser.parse_args(argv)
    MAX_IMAGES = args.max_images

    folders = [Path(f).resolve() for f in args.folders] or find_default_folders()
    media_base = args.media_base
    if media_base and len(folders) != 1:
        print("WARN: --media-base 는 폴더 하나일 때만 쓸 수 있어 원격 검사를 건너뜁니다")
        media_base = None

    reports = [inspect(f, media_base) for f in folders]
    failed = [r for r in reports if r.failed]
    print(f"\n전체 {len(reports)}개 폴더, FAIL 폴더 {len(failed)}개")
    for r in failed:
        print(f"  FAIL {r.folder}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
