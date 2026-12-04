#!/usr/bin/env python3
"""robots.txt를 지키는 느린 페이지 가져오기 도구.

- 사이트의 robots.txt가 막은 주소는 가져오지 않는다(우회 금지).
- 요청 사이에 기본 4초 쉰다. 한 번 실행에 최대 30개.
- 봇 확인 화면·캡차·빈 페이지로 보이면 저장하지 않고 멈춘다.
- 정직한 User-Agent를 쓴다(브라우저인 척하지 않는다).
- 원본 HTML은 data/<trip_id>/_raw/ (git에 올리지 않음)에 저장하고, 주소·시각을 .meta.json에 남긴다.

사용법:
  python3 scripts/fetch_page.py URL [URL ...] [--out DIR] [--delay 4]
출력: 저장한 파일 경로를 한 줄씩. 막힌 주소는 'BLOCKED <이유> <URL>'.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from pathlib import Path

import yaml

SKILL_DIR = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (compatible; stay-evaluator/1.0; personal trip research; low-rate)"
MAX_URLS = 30
CHALLENGE_PATTERNS = [
    r"captcha", r"are you a robot", r"verify you are human", r"just a moment", r"access denied",
    r"unusual traffic", r"challenge-platform", r"px-captcha", r"bot detection",
]
_robots: dict[str, urllib.robotparser.RobotFileParser] = {}


def robots_ok(url: str) -> tuple[bool, str]:
    u = urllib.parse.urlsplit(url)
    base = f"{u.scheme}://{u.netloc}"
    rp = _robots.get(base)
    if rp is None:
        rp = urllib.robotparser.RobotFileParser()
        try:
            req = urllib.request.Request(base + "/robots.txt", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=20) as r:
                rp.parse(r.read().decode("utf-8", "ignore").splitlines())
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                return False, f"robots.txt 접근 거부({e.code})"
            rp.parse([])  # 404 등: 제한 없음으로 본다
        except Exception as e:  # 네트워크 오류: 안전하게 중단
            return False, f"robots.txt 확인 실패: {e}"
        _robots[base] = rp
    path = u.path + ("?" + u.query if u.query else "")
    # 표준 robotparser는 '*' 와일드카드를 처리하지 못하므로 직접 한 번 더 확인
    if not rp.can_fetch(UA, url) or not _wildcard_ok(rp, path):
        return False, "robots.txt가 금지한 주소"
    return True, ""


def _wildcard_ok(rp: urllib.robotparser.RobotFileParser, path: str) -> bool:
    entry = getattr(rp, "default_entry", None)
    if not entry:
        return True
    best = None  # (길이, 허용여부)
    for line in entry.rulelines:
        pat = line.path
        if not pat:
            continue
        rx = "^" + re.escape(urllib.parse.unquote(pat)).replace(r"\*", ".*")
        if rx.endswith(r"\$"):
            rx = rx[:-2] + "$"
        if re.match(rx, urllib.parse.unquote(path)):
            if best is None or len(pat) > best[0]:
                best = (len(pat), line.allowance)
    return True if best is None else best[1]


def looks_blocked(status: int, html: str) -> str | None:
    if status in (202, 401, 403, 429, 503):
        return f"HTTP {status}"
    low = html[:20000].lower()
    if len(html) < 2000:
        return "내용이 거의 없음(빈 페이지 또는 자바스크립트 전용)"
    for p in CHALLENGE_PATTERNS:
        if re.search(p, low):
            return f"봇 확인 화면 의심('{p}')"
    return None


def fetch(url: str, out_dir: Path) -> tuple[Path | None, str]:
    ok, why = robots_ok(url)
    if not ok:
        return None, why
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            status = r.status
            html = r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}"
    except Exception as e:
        return None, f"오류: {e}"
    blocked = looks_blocked(status, html)
    if blocked:
        return None, blocked
    out_dir.mkdir(parents=True, exist_ok=True)
    name = hashlib.sha1(url.encode()).hexdigest()[:16]
    p = out_dir / f"{name}.html"
    p.write_text(html, encoding="utf-8")
    meta = {"url": url, "fetched_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "status": status, "bytes": len(html), "user_agent": UA}
    (out_dir / f"{name}.meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return p, ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--out", help="저장 폴더(기본 data/<trip_id>/_raw)")
    ap.add_argument("--delay", type=float, default=4.0)
    a = ap.parse_args(argv)
    if len(a.urls) > MAX_URLS:
        print(f"한 번에 최대 {MAX_URLS}개까지만 가져옵니다.", file=sys.stderr)
        return 2
    cfg = yaml.safe_load((SKILL_DIR / "config.yaml").read_text(encoding="utf-8"))
    out = Path(a.out) if a.out else SKILL_DIR / "data" / cfg["trip_id"] / "_raw"
    blocked_hosts: set[str] = set()
    for i, url in enumerate(a.urls):
        host = urllib.parse.urlsplit(url).netloc
        if host in blocked_hosts:
            print(f"SKIPPED 같은 사이트가 앞에서 막힘 {url}")
            continue
        if i:
            time.sleep(max(a.delay, 2.0))
        p, why = fetch(url, out)
        if p:
            print(p)
        else:
            print(f"BLOCKED {why} {url}")
            if not why.startswith("robots") and why not in ("HTTP 404", "HTTP 410"):
                blocked_hosts.add(host)  # 차단·캡차가 나오면 그 사이트는 더 시도하지 않는다
    return 0


if __name__ == "__main__":
    sys.exit(main())
