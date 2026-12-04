---
name: stay-evaluator
description: 여행 구간별 숙소를 찾아 점수를 매기고, 구간마다 최선 2곳(+특별 경험 최대 1곳)을 추천하는 스킬. 날짜·도시만 config.yaml에서 바꾸면 다른 여행에도 쓴다. 숙소 비교·추천, 숙박 예산·침대(트윈/더블)·주차·후기 근거를 따지는 요청에 사용한다. 점수·베이지안 보정·필터·순위는 scripts/score.py가 계산한다(암산 금지).
---

# stay-evaluator — 숙소 평가·추천

여행의 구간(도시·날짜)마다 숙소 후보를 모으고, 근거를 남긴 채 점수를 매겨 **구간별 최선 2곳**을 추천한다.
- 1순위: 총점이 가장 높은 곳.
- 2순위: 가격대나 성격이 다른 대안.
- 특별 경험: 동굴 객실·하맘·온천·사우나·벽난로 산장 중 최대 1곳. 없으면 "없음".

## 지켜야 할 원칙
- **가격·후기·침대·주차 정보를 지어내지 않는다.**
  - 확인하지 못한 값은 `미확인`, 근거가 없는 지표는 `정보 없음`(중립 2.5점)으로 둔다.
- **가격은 근거 종류를 구분한다.**
  - `dated`: 이 구간 날짜로 조회한 가격.
  - `neighbor_dated`: 다른 구간 날짜로 조회한 가격.
  - `reference`: 날짜를 지정하지 않은 '최저가'.
- **2곳을 채우려고 기준 미달 숙소를 넣지 않는다.**
  - 부족하면 완화 방법을 제시한다. score.py가 자동으로 만든다.
- **접속이 차단되거나 캡차가 나오면 우회하지 않는다.**
  - 사용자가 직접 확인할 링크를 정리한다. 보고서에 자동으로 들어간다.
  - robots.txt가 막은 주소는 가져오지 않는다.
- **예약·결제·로그인·문의 발송을 하지 않는다.**
  - 영어 문의문은 보고서에 써 주기만 한다.
- **예시 데이터를 실제 결과에 섞지 않는다.**
  - 예시 데이터에는 `is_example: true`를 붙인다.
  - score.py는 `--allow-examples` 없이 예시 데이터를 만나면 멈춘다.
- **숫자 판단은 코드로만 한다.**
  - 예산·차액·배점·충족률은 `config.yaml`에 있고, `scripts/score.py`가 계산한다.
  - 기준표는 `references/rubric.md`에 있다.

## 파일 구성
```
config.yaml                 여행·예산·침대 규칙·배점·구간 정의 (다른 여행은 여기만 바꾼다)
references/rubric.md        지표별 0~5점 기준, 베이지안·충족률·순위 규칙 설명
references/mention_keywords.yaml  후기 키워드(영어·한국어, 부정 표현, 심각 문제)
scripts/fetch_page.py       robots 준수·느린 페이지 가져오기(원본은 data/<trip>/_raw/, git 제외)
scripts/extract_tripcom.py  Trip.com 숙소·후기 페이지 → 추출 JSON
scripts/mentions.py         최근 12개월 후기 → 지표별 긍정/부정 언급 수·심각 문제 후보
scripts/make_candidate.py   추출 JSON → 후보 원자료 JSON(자동 값). 기존 manual 블록은 보존
scripts/score.py            필터·점수·베이지안·순위·합계 → reports/<trip>/report.md, results.json
data/<trip>/<구간>/*.json   후보 원자료(숙소당 1개). _로 시작하는 파일은 보조 파일
data/<trip>/<구간>/_longlist.json  수집한 전체 후보 목록(심층 평가 안 한 곳 포함)
data/<trip>/_notes.yaml     보고서 맨 위·구간별로 붙는 메모(한계·가정)
data/<trip>/_extract/       추출 JSON(후기 포함)
tests/                      가짜 예시 데이터로 경계값(5만/10만/15만/50만) 등 검증
```

## 절차

### 0. 접근 방법 확인 (가장 먼저)
날짜를 넣은 가격을 읽을 수 있는지 확인한다. 각 사이트에서 날짜를 넣은 검색 1번, 숙소 페이지 1번씩 시도해 본다.

| 환경 | 결과(2026-12 기준 경험) |
|---|---|
| 클라우드 세션(자동 HTTP) | Booking.com·Agoda·Google 호텔은 차단·캡차가 뜬다. Trip.com 숙소 소개·후기 페이지는 robots가 허용하지만, **날짜 검색 목록(`/hotels/list`)은 robots가 금지**한다 |
| 사용자 PC의 Claude Code + Claude in Chrome 또는 데스크톱 앱 내장 브라우저 | 사람이 보는 화면 그대로 날짜 가격·침대 문구를 읽을 수 있다(로그인·예약 없이) |

- 날짜 가격을 읽을 수 없으면 사용자에게 **도구 설정이 필요하다**고 먼저 알린다.
  - 예: "PC의 Claude Code 데스크톱 앱에서 이 스킬을 실행하고 Claude in Chrome을 켜 주세요."
- 그 상태로 진행할 때는 다음을 지킨다.
  - 가격은 참고가로 계산한다.
  - 보고서의 '날짜 넣어 직접 확인할 링크'를 사용자에게 안내한다.
  - 한계를 `_notes.yaml`에 적는다.

### 1. 설정
`config.yaml`에서 아래 값을 바꾼다.
- `trip_id`
- `fx`: 조사일 환율, 출처 2곳 이상으로 교차 확인
- `segments`: 날짜·지역·렌터카 여부·profile·핵심 지점 좌표·구간별 확인 사항

### 2. 후보 수집 (구간당 15곳 이상)
- 목록·지도·검색 결과에서 모은다.
- `_longlist.json`에 기록한다.
  - 필드: name, area, rating, ref_price, deep, note, source
  - 심층 평가를 하지 않은 곳도 이유를 note에 남긴다. 예: 예산 초과, 평점 7점대, 후기 1건.

### 3. 1차 필터
다음 후보를 거른다.
- 예산을 확실히 넘는 곳
- 평점이 낮은 곳
- 렌터카 구간인데 주차가 없는 곳
- 영업을 하지 않는 곳(겨울 휴업 등)

남은 상위 6~8곳(부족하면 더)을 심층 조사한다.

### 4. 심층 조사
1. **숙소 페이지와 후기 페이지 받기**

   후기 페이지는 www(영어 번역)와 kr(한국어 번역)이 서로 다른 후기를 보여주므로 둘 다 받는다.
   ```bash
   python3 -I scripts/fetch_page.py "https://www.trip.com/hotels/<도시>-hotel-detail-<id>/<slug>/" \
       "https://www.trip.com/hotels/<도시>-hotel-detail-<id>/<slug>/review.html" \
       "https://kr.trip.com/hotels/<도시>-hotel-detail-<id>/<slug>/review.html"
   ```
2. **추출하고 후기 합치기**

   후기를 합칠 때 같은 후기는 작성일과 본문으로 중복을 걸러낸다.
   ```bash
   python3 -I scripts/extract_tripcom.py data/<trip>/_raw/<숙소>.html --out data/<trip>/_extract
   python3 -I scripts/extract_tripcom.py data/<trip>/_raw/<후기>.html ... --merge-into data/<trip>/_extract/tripcom-<id>.json
   ```
3. **후보 JSON 만들기**

   다음 값은 자동으로 채운다.
   - 평점
   - 객실 유형별 침대
   - 참고가
   - 후기 언급 수
   - 24시간 프런트·짐 보관·엘리베이터
   - 역 도보 시간
   - 핵심 지점 거리
   - 주차
   - 심각 문제 후보
   ```bash
   python3 -I scripts/make_candidate.py --segment B --extract data/<trip>/_extract/tripcom-<id>.json --asof YYYY-MM-DD
   ```
4. **사람이 확인한 값을 `manual` 블록에 넣는다.** 자동 값은 덮어쓰지 않는다.
   - 다음 키는 기존 값과 합쳐진다: `facts`, `mentions`, `analyst`.
   - 다음 키는 통째로 바뀐다: `options`, `availability`, `red_flags`, `special`, `pros`, `cons`, `check_before_booking`, `segment_checks`, `ratings_cross_check`, `area`, `character` 등.
   - **날짜 가격 옵션**
     ```json
     {"name": "Deluxe Twin Room", "bed_text": "2 single beds",
      "price": {"amount": 241282, "currency": "KRW", "per": "stay", "basis": "dated", "taxes_included": true,
                "checked_at": "2026-12-04", "source": "<URL>"},
      "cancel_free_until": "2026-12-20", "cancel_text": "Free cancellation before ...", "breakfast_included": false}
     ```
     - 침대 판정은 객실 이름이 아니라 `bed_text`(예약 옵션 문구)로 한다.
     - 소파베드·보조침대는 침대로 세지 않는다.
     - "or"·"on request" 같은 문구는 `확인 필요`로 분류한다.
   - **사실 값**
     - `airport_min`, `airport_mode`, `airport_source`
     - `extra_costs_known`, `extra_cost_krw_total`
     - `parking`: `type`, `walk_m`, `fee_krw_per_night`, `reservation`, `winter_access`
     - `balloon_pickup`, `snow_access`, `key_spot_m`
     - 추정한 값은 근거 문장에 `EST`를 붙인다.
   - **심각 문제 자동 탐지**
     - 인용문을 직접 읽는다.
     - 오탐이면 `dismissed: "<사유>"`를 쓴다.
     - 실제 문제면 `verified` 메모를 남긴다.
   - **휴업**: `availability: {"status": "closed", "note": "..."}`
   - **특별 경험**: `special: {type, description, evidence: [후기 인용...], what_you_get_extra}`
     - 뷰·고급스러움은 특별 경험이 아니다.
   - **다른 플랫폼 점수**: `ratings_cross_check`에 넣는다.
     - 웹 검색 요약값이면 "미검증"이라고 적는다.
     - 이 값은 점수 계산에 들어가지 않는다.
   - **장점·단점·예약 전 확인**: 후기 날짜와 함께 3개씩 쓴다.

### 5. 점수 계산
```bash
python3 scripts/score.py            # 전체
python3 scripts/score.py --segment C
python3 scripts/score.py --check    # 데이터 형식만 검사
```
- 결과는 `reports/<trip>/report.md`(한국어 보고서)와 `results.json`에 저장된다.
- 계산 규칙은 `references/rubric.md`에 있다.

### 6. 최종 후보 재확인
1. 1·2순위와 특별 경험 숙소의 원문 페이지를 다시 받는다.
2. 처음 수집한 값과 비교한다.
   - 가격
   - 객실별 침대 구성
   - 주차
   - 평점
3. 차이가 있으면 데이터를 고치고 다시 계산한다.
4. 재확인 결과를 `_notes.yaml`에 적는다.

### 7. 보고
보고서는 한국어로 쓴다. 각 구간에 아래 내용을 넣는다.
- 추천 표: 총점, 항목 점수, 1박·총액(원/현지 통화), 가격 근거, 침대, 트윈−더블 차액, 주차, 무료 취소 마감, 근거 충족률, 링크
- 장점 3개, 단점 3개
- 예약 전 확인할 것
- 영어 문의문
- 추천을 다 채우지 못했을 때
  - 완화 방법
  - 충족률 미달 상위 후보(부족한 근거와 날짜 확인 링크 포함)

마지막에 A~D 숙박 총액과 1인당 금액을 넣는다. 사용자에게 답할 때는 다음도 함께 알린다.
- 가격 근거의 한계
- 직접 확인할 링크

## 다른 여행에 다시 쓰기
1. `config.yaml`을 바꾼다.
   - `trip_id`, `title`, `travelers`, `fx`
   - `segments`: id·이름·도시·날짜·profile(city/car)·car·key_spot(좌표)·location_indicators·extra_checks
   - 예산·침대 규칙은 필요할 때만 바꾼다.
2. `data/<새 trip_id>/`에 후보를 모은다(절차 2~4).
3. `python3 scripts/score.py`를 실행한다.

구간 id가 A~D가 아니면 `score.py`의 `inquiry_needed`에서 구간별 문의 항목을 확인한다.
- 늦은 체크인: A
- 열기구: B
- 스키: C
- 새해: D

## 테스트
```bash
python3 -m unittest discover -s .claude/skills/stay-evaluator/tests -v
```
- 가짜 예시 데이터(`tests/fixtures/`)만 쓴다.
- 확인하는 것:
  - 예산 경계 15만·50만
  - 침대 차액 경계 5만·10만
  - 소파베드 제외
  - 특별 경험 거부(뷰)
  - 심각 문제 반복 탈락
  - 주차 없음 탈락
  - 휴업 탈락
  - 인접 날짜 가격 표시
  - 무료 취소(마감일 미상)
  - 참고가 보정 중앙값
  - 한국어 부정 표현
  - 후기 병합 중복 제거
  - 결정론(같은 입력 → 같은 결과)
  - 실제 data/에 예시 데이터가 없는지
