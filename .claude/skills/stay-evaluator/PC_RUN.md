# PC에서 크롬으로 '예약 가능' 확인하기

클라우드 세션은 사용자 PC의 크롬에 접속할 수 없어서, 날짜 조회는 PC에서 해야 한다.

## 사용자가 할 일

1. PC에서 **Claude 데스크톱 앱**을 연다.
2. **Code** 탭에서 새 세션을 연다. 작업 폴더는 아무 빈 폴더나 쓴다(예: 바탕화면에 `숙소조사` 폴더를 만들어 선택).
3. 크롬에 Claude 확장이 켜져 있는지 확인한다.
4. 아래 상자 안의 글을 통째로 복사해 붙여넣고 보낸다.
5. 크롬에 캡차(로봇 확인)가 뜨면 직접 풀어 준다. 그 밖에는 기다리면 된다.

## 붙여넣을 글

```
내 PC의 크롬(Claude in Chrome)으로 튀르키예 여행 숙소의 날짜별 '예약 가능' 여부·가격·침대 문구를 확인하는 작업이야.
기술적인 건 나한테 묻지 말고 직접 판단해서 끝까지 해줘. 로그인·예약·결제·숙소 문의 발송은 절대 하지 마.
캡차가 나오면 우회하지 말고 나한테 풀어달라고 해.

1) 스킬 받기
   - 아래 zip을 내려받아 이 작업 폴더에 풀고, 그 안의 .claude/skills/stay-evaluator 폴더를
     이 작업 폴더 바로 아래 stay-evaluator 로 복사해.
     https://codeload.github.com/woyong3159/phyto-sim-kr/zip/refs/heads/claude/turkey-stay-evaluator-skill-wx6oxf
   - git이 있으면 다음 명령으로 받아도 돼.
     git clone -b claude/turkey-stay-evaluator-skill-wx6oxf https://github.com/woyong3159/phyto-sim-kr.git
2) 파이썬 준비
   - python --version 으로 확인해. 없으면 winget install -e --id Python.Python.3.12 로 설치하고,
     python -m pip install pyyaml 을 실행해.
   - 한글 출력 오류가 나면 PYTHONUTF8=1 환경변수를 켜고 실행해.
3) stay-evaluator/SKILL.md 를 읽고 '0-B. 크롬으로 날짜 조회' 순서를 그대로 따라.
   크롬 도구를 처음 쓰기 전에 chrome-browser 스킬이 있으면 먼저 읽어.
4) 조회 대상
   - 날짜: A 12/26~28(재확인), B 12/28~30, C 12/30~31, D 2026-12-31~2027-01-02.
     모두 성인 2명, 객실 1개.
   - 숙소: stay-evaluator/reports/turkey-2026-12/report.md 에서 구간별로 고른다.
     · '날짜 조회 대상' 표 상위 8~10곳
     · 이미 추천에 있는 숙소
     · 표의 링크를 쓴다.
   - 사이트: Booking.com을 우선 보고, Trip.com도 본다.
   - 숙소마다 예약 가능한 객실 옵션을 모두 기록한다.
     · 기록할 값: 객실 이름, 침대 문구(화면 그대로), 세금 포함 총액, 무료 취소 마감일, 조식
     · 기록 방법: python stay-evaluator/scripts/record.py option ...
     · 카파도키아(B)는 동굴(Cave) 객실이면 --cave yes 를 붙인다.
   - 예약 가능한 객실이 없으면 record.py unavailable 로 기록한다.
   - Booking.com 평점·후기 수·청결/위치/직원 점수는 record.py rating 으로 넣는다.
   - C(에르지예스)는 리프트까지 거리, 스키 인·아웃, 셔틀, 스키 보관실을 숙소 설명에서 확인해 record.py fact 로 고친다.
5) 계산
   - python stay-evaluator/scripts/score.py 를 실행한다.
   - 추천에 오른 숙소는 가격·침대·주차를 화면에서 한 번 더 확인한다.
6) 보고
   - report.md 를 바탕으로 한국어로 정리해서 보여줘.
     · 구간별 1·2순위와 특별 경험(없으면 '없음')
     · 숙소마다 1박·총액, 침대, 무료 취소 마감, 장점 3·단점 3, 예약 전 확인할 것
     · A~D 숙박비 합계와 1인당 금액
   - 날짜를 넣어 확인한 가격과 참고 가격을 구분해서 써.
7) stay-evaluator 폴더의 data 와 reports 를 zip으로 묶어 바탕화면에 '숙소조사결과.zip' 으로 저장해 줘.
```

## 참고(기술)

- 스크립트는 윈도우에서 `python` 또는 `py`로 실행한다. `python3 -I`는 리눅스용 표기다.
- `record.py`는 값을 `data/turkey-2026-12/<구간>/<숙소>.json`의 `manual` 블록에만 쓴다. 자동 수집 값은 그대로 둔다.
- 날짜 옵션을 처음 넣으면 그 숙소의 참고가 옵션과 인접 날짜 옵션이 지워진다. 그리고 `availability`가 `available`이 된다.
