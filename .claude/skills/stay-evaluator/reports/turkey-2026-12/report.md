# 튀르키예 2026–27 겨울 여행 숙소 평가

- 생성: 2026-12-04 17:17 · 인원: 성인 남성 2명, 객실 1개
- 환율(2026-12-04): 1 TRY = 25.94원, 1 EUR = 1,429.45원, 1 USD = 1,319.7원 — open.er-api.com (2026-12-04 00:02 UTC 갱신값) 사용. 교차 확인: ECB(frankfurter, 2026-12-03) EUR 1,430.79원 / TRY 약 25.97원, fawazahmed0 currency-api(2026-12-04) EUR 1,421.99원 / TRY 25.80원.
- 예산: 1박 150,000원 이하(세금·수수료 포함), 특별 경험 예외 500,000원까지
- 가격 표시: **날짜 확인** = 해당 날짜·2인 조건으로 조회한 가격 / **참고용** = 날짜 미반영 최저가 등 / **미확인**
- 참고가 보정: 날짜 미지정 '최저가'는 실제 날짜 가격보다 낮게 나옵니다. 이 여행에서 두 가격이 모두 있는 10곳의 비율(날짜 가격 ÷ 참고가) 중앙값 **1.55배**를 가격 점수에만 적용했습니다(비율 범위 1.03~2.63). 예산 탈락은 보정 전 가격으로만 판정합니다.
- **2차 조사(2026-12-04, 사용자 요청 반영)**: ① '예약 가능'을 날짜로 확인한 숙소만 추천에 올립니다(확인 전 후보는 '날짜 조회 대상' 표). ② B 카파도키아는 '동굴 객실' 항목(15점)을 새로 넣었습니다. ③ C 에르지예스는 스키장 거리·접근성(위치 25점), 후기(10점), 편의(스키 보관 등)를 강화했습니다. ④ D 이스탄불은 탁심 광장 1km 이내를 빼고 카라쾨이·갈라타 일대 후보 14곳을 새로 평가했습니다.
- **예약 가능 확인이 아직 안 된 이유(중요)**: 이 계산은 클라우드 세션에서 했고, 클라우드 세션은 사용자 PC의 크롬에 접속할 수 없습니다 (PC가 클라우드 세션에 폴더를 내주지 않음 — 이유는 표시되지 않음). Booking.com·Agoda·Google 호텔은 자동 접속이 차단되고, Trip.com 날짜 검색 페이지는 robots.txt가 자동 수집을 금지해 우회하지 않았습니다. 그래서 A 구간만 날짜 가격이 있고, B·C·D는 '날짜 조회 대상' 표로 남겨 두었습니다.
- **날짜 조회 방법**: 사용자 PC의 Claude 데스크톱 앱 → Code 세션에서 이 스킬을 실행하면 크롬으로 각 숙소의 날짜 가격·예약 가능·침대 문구를 읽어 scripts/record.py로 기록하고 다시 계산합니다(SKILL.md '0-B'). 로그인·예약·결제는 하지 않습니다.
- 후기: Trip.com 최근 12개월 후기(영어 번역 www + 한국어 번역 kr 페이지를 합쳐 숙소당 약 6~30건)를 코드로 집계했습니다. 다른 플랫폼(Booking.com 등)은 웹 검색 요약으로 점수만 교차 확인했고 점수 계산에는 넣지 않았습니다(페이지 직접 열람 불가).
- 실제 검색 일시 2026-12-04(UTC). 가격·재고는 수시로 바뀌므로 예약 직전에 링크로 다시 확인하세요.
- **1차 최종 후보 재확인(2026-12-04 08:41 UTC, Trip.com 숙소 페이지 다시 받음)**: Germir Palas·Taxim Lounge·Heybe·Şah Saray·Mint Residence 5곳 모두 평점·후기 수, 객실별 침대 구성, 주차 항목이 처음 수집 때와 같았습니다. 참고가는 달러 표시로 바뀌어 원화 환산 시 −0.8%~+0.4% 차이(Şah Saray만 US$155 ≈ 204,554원, −7.3%).

## 구간 A — 이스탄불 1차 (2026-12-26 → 2026-12-28, 2박)

- 지역: 탁심(Taksim) 우선, 이동이 편하면 다른 지역·공항 근처도 비교 · 렌터카: 없음 · 배점: city
- 후보 수집 23곳 → 심층 평가 12곳 → 탈락 3곳
- 날짜 확인 가격은 Trip.com 목록(12/26~28, 성인 2, 객실 1, 세금·수수료 포함 총액) 기준입니다. 목록 상위에 나온 숙소만 날짜 가격이 있습니다.
- 친구 12/26 20:00 IST 도착 → 숙소 도착 22시 전후. 모든 후보가 24시간 프런트입니다.
- Akka 두 곳(Akka Suites·Akka Lush)의 날짜 가격 옵션은 '30-minute Cancellation Window'(예약 후 30분 안에만 취소) — 사실상 환불 불가로 계산했습니다.

### 추천

| 순위 | 숙소 | 총점 | 1박(원) | 총액(원 / 현지) | 가격 근거 | 침대 | 트윈−더블 차액 | 주차 | 무료취소 | 근거 충족률 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1순위 | [Germir Palas Hotel - Special Class](https://www.trip.com/hotels/istanbul-hotel-detail-2496349/germir-palas-hotel-special-class/) | **73.3** | 120,641원 | 241,282원 / 241,282 KRW | 날짜 확인 | 침대 2개(보장): 2 single beds | 트윈 가격만 있음 | 해당 없음 | Free Cancellation(무료 취소 — 마감일 미확인) | 75% |
| 2순위 | [Taxim Lounge Hotel Special Category](https://www.trip.com/hotels/istanbul-hotel-detail-2509821/taxim-lounge-hotel-special-category/) | **71.9** | 81,189원 | 162,378원 / 162,378 KRW | 날짜 확인 | 침대 1개: 1 double bed | 침대 1개 옵션만 있음 | 해당 없음 | 미확인 | 75% |

- 1순위 선정 이유: 총점 최고
- 2순위 선정 이유: 가격대가 다른 대안
- 특별 경험 후보: 없음

### 날짜 조회 대상 — 예약 가능 확인 전 잠정 순위

이 날짜에 예약 가능한지 아직 확인하지 못한 후보를 총점 순으로 보여줍니다. 날짜를 넣어 예약 가능·가격·침대 문구를 확인하고(근거 충족률 60% 이상이면) 추천으로 올라갑니다. 충족률 미달 후보도 날짜 조회 때 평점·후기가 더 채워지므로 함께 조회합니다.

| 잠정 | 숙소 | 총점 | 1박(원) | 가격 근거 | 침대 | 충족률 | 날짜 넣어 확인 |
|---|---|---|---|---|---|---|---|
| 1 | [Mint Residence Taksim](https://www.trip.com/hotels/istanbul-hotel-detail-3929075/mint-residence-taksim/) | 69.3 | 34,551원 | 참고용(날짜 미반영) | 미확인 | 70% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=3929075&checkIn=2026-12-26&checkOut=2026-12-28&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Mint+Residence+Taksim&checkin=2026-12-26&checkout=2026-12-28&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 2 | [Taksim Bosphorus Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-115059721/taksim-bosphorus-hotel/) | 68.2 | 66,918원 | 참고용(날짜 미반영) | 미확인 | 53% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=115059721&checkIn=2026-12-26&checkOut=2026-12-28&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Taksim+Bosphorus+Hotel&checkin=2026-12-26&checkout=2026-12-28&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |

### Germir Palas Hotel - Special Class

- 평점: 원점수 9.00/10 → 베이지안 보정 8.98/10 (후기 356건, trip.com)
- 다른 플랫폼 교차 확인(점수 계산 미반영): booking.com 8.1/10 (후기 수 미확인) — 검색 결과 요약에 나온 값(2026-12-04, 페이지 직접 열람 아님·미검증) https://www.booking.com/hotel/tr/germir-palas.html
- 다른 플랫폼 교차 확인(점수 계산 미반영): lastminute.com 9.0/10 (후기 561건) — 검색 결과 요약에 나온 값(2026-12-04, 페이지 직접 열람 아님·미검증) https://www.lastminute.com/hotels/turkey/istanbul/germir-palas-hotel-special-class_hid-178434
- 읽은 후기: 23건 (2025-12-04 ~ 2026-12-04), 겨울 후기 1건

| 항목 | 점수/배점 | 세부 근거 |
|---|---|---|
| 가격 대비 성능 | 25.7/30 | 가격 수준 3.6 (1박 120,641원); 평판 품질(베이지안 평점) 4.3 (베이지안 평점 8.98/10 (원점수 9.00, 후기 356건)); 숨은 비용 5.0 (숨은 비용 없음(가격에 포함)) |
| 청결 | 11.5/15 | 객실 청결 4.3 (긍정 5 · 부정 0 · 플랫폼 cleanliness 9.07/10(보정)); 침구 청결 4.4 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.07/10(보정)); 욕실 청결 4.4 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.07/10(보정)); 냄새·곰팡이 3.0 (긍정 0 · 부정 1 · 플랫폼 cleanliness 9.07/10(보정)); 벌레·빈대 3.0 (긍정 0 · 부정 1 · 플랫폼 cleanliness 9.07/10(보정)) |
| 소음·방음 | 6.1/10 | 도로 소음 3.0 (긍정 2 · 부정 1); 옆방·복도 소음 2.5 (정보 없음(언급 0건)); 주변 업소 소음 3.3 (긍정 1 · 부정 0); 새벽 소음 3.3 (긍정 1 · 부정 0) |
| 침대·수면 | 4.7/10 | 매트리스 2.5 (긍정 1 · 부정 1); 베개·이불 2.5 (정보 없음(언급 0건)); 침대 크기 1.7 (긍정 0 · 부정 1); 실내 온도 2.5 (긍정 1 · 부정 1); 채광·암막 2.5 (정보 없음(언급 0건)) |
| 난방·온수·욕실 | 6.0/10 | 난방 2.5 (정보 없음(언급 0건)); 수압 2.5 (정보 없음(언급 0건)); 온수 지속 2.5 (정보 없음(언급 0건)); 배수 2.5 (정보 없음(언급 0건)); 전용 욕실 5.0 (전용 욕실) |
| 위치·이동 | 11.9/15 | 대중교통 4.8 (철도역까지 도보 6분); 공항 이동 3.9 (공항까지 약 61분(도보 6분 + 지하철 M2→M11(환승 포함) 약 55분 EST)); 주변 식당·마트 4.7 (긍정 19 · 부정 1 · 플랫폼 location 9.34/10(보정)); 언덕·계단 2.5 (정보 없음(언급 0건)) |
| 직원·체크인 | 4.5/5 | 친절·응대 4.1 (긍정 7 · 부정 1 · 플랫폼 service 8.98/10(보정)); 늦은 체크인 5.0 (24시간 프런트); 짐 보관 5.0 (짐 보관 가능); 문제 해결 3.8 (긍정 1 · 부정 0 · 플랫폼 service 8.98/10(보정)) |
| 부대시설·조식 | 1.7/3 | 조식 3.9 (긍정 6 · 부정 1); 와이파이 2.5 (정보 없음(언급 0건)); 콘센트 2.5 (정보 없음(언급 0건)); 엘리베이터 2.5 (정보 없음 — 정보 없음) |
| 취소 정책 | 1.2/2 | 무료 취소 기한 3.0 (무료 취소 표시(마감일 미확인)) |
| **합계** | **73.3/100** | 근거 충족률 75% |

- 객실 유형(숙소 소개 페이지 기준, 예약 옵션 아님): 침대 2개 객실 5종 — Deluxe Twin Room with Park View(2 Single bed); Deluxe Twin Room(2 Single bed); Deluxe Twin Room With Bosphorus And Park View(2 Single bed); Standard Single(1 King bed and 1 Double bed and 1 Queen bed)
- 침대 옵션(예약 옵션의 침대 문구 기준):
  - 침대 2개 쪽: Deluxe Twin Room — "2 single beds" (침대 2개(보장)) 1박 120,641원
  - 판정: 트윈 가격만 있음
- **장점**
  - 탁심 광장 바로 옆, 지하철역 도보 6분·공항버스(Havaist) 정류장 도보 5분 안팎(후기 다수) — 12/26 밤 도착·이동이 편함
  - 날짜 확인 트윈 'Deluxe Twin Room(2 single beds)' 1박 120,641원, 'Free Cancellation' 표시
  - 청결 평가 좋음(청결 언급 긍정 5·부정 0, Trip.com 청결 보정 9.07)
- **단점**
  - 거리 소음·방음 불만이 반복(2026-11 '2박 내내 시끄러움', AI 요약 '방음 개선 요청')
  - 오래된 건물 — 일부 방은 창이 건물 안쪽 채광정을 향함(2026-11), 담배 냄새·어두운 방(2026-02 겨울 후기)
  - 2026-08 화장실 바퀴벌레 목격 1건, 2026-02 '더블룸은 싱글 침대 2개를 붙인 것'. Booking.com 점수는 8.1로 Trip.com(9.0)보다 낮음(검색 요약)
- **예약 전 확인할 것**
  - 예약 옵션 침대 문구가 '2 single beds'인지, 무료 취소 마감일
  - 광장·대로 반대쪽 또는 높은 층 조용한 방 요청
- 경고: 최근 후기 단발 문제(자동 탐지): 빈대·벌레 1건
- 날짜 넣어 직접 확인할 링크: [Trip.com](https://www.trip.com/hotels/detail/?hotelId=2496349&checkIn=2026-12-26&checkOut=2026-12-28&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Germir+Palas+Hotel+-+Special+Class&checkin=2026-12-26&checkout=2026-12-28&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW)

### Taxim Lounge Hotel Special Category

- 평점: 원점수 9.20/10 → 베이지안 보정 9.12/10 (후기 151건, trip.com)
- 읽은 후기: 20건 (2025-12-04 ~ 2026-12-04), 겨울 후기 0건

| 항목 | 점수/배점 | 세부 근거 |
|---|---|---|
| 가격 대비 성능 | 27.7/30 | 가격 수준 4.4 (1박 81,189원); 평판 품질(베이지안 평점) 4.5 (베이지안 평점 9.12/10 (원점수 9.20, 후기 151건)); 숨은 비용 5.0 (숨은 비용 없음(가격에 포함)) |
| 청결 | 12.4/15 | 객실 청결 4.5 (긍정 7 · 부정 0 · 플랫폼 cleanliness 9.19/10(보정)); 침구 청결 3.9 (긍정 1 · 부정 0 · 플랫폼 cleanliness 9.19/10(보정)); 욕실 청결 4.6 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.19/10(보정)); 냄새·곰팡이 3.1 (긍정 0 · 부정 1 · 플랫폼 cleanliness 9.19/10(보정)); 벌레·빈대 4.6 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.19/10(보정)) |
| 소음·방음 | 2.6/10 | 도로 소음 1.4 (긍정 3 · 부정 9); 옆방·복도 소음 2.5 (정보 없음(언급 0건)); 주변 업소 소음 0.6 (긍정 0 · 부정 7); 새벽 소음 0.7 (긍정 0 · 부정 5) |
| 침대·수면 | 5.7/10 | 매트리스 4.3 (긍정 5 · 부정 0); 베개·이불 2.5 (정보 없음(언급 0건)); 침대 크기 2.5 (정보 없음(언급 0건)); 실내 온도 1.7 (긍정 0 · 부정 1); 채광·암막 3.3 (긍정 1 · 부정 0) |
| 난방·온수·욕실 | 4.7/10 | 난방 2.5 (정보 없음(언급 0건)); 수압 2.5 (정보 없음(언급 0건)); 온수 지속 2.5 (정보 없음(언급 0건)); 배수 1.7 (긍정 0 · 부정 1); 전용 욕실 2.5 (정보 없음 — 정보 없음) |
| 위치·이동 | 11.2/15 | 대중교통 4.2 (철도역까지 도보 9분); 공항 이동 3.7 (공항까지 약 64분(도보 9분 + 지하철 M2→M11(환승 포함) 약 55분 EST)); 주변 식당·마트 4.5 (긍정 14 · 부정 1 · 플랫폼 location 9.19/10(보정)); 언덕·계단 2.5 (정보 없음(언급 0건)) |
| 직원·체크인 | 4.5/5 | 친절·응대 4.7 (긍정 11 · 부정 0 · 플랫폼 service 9.34/10(보정)); 늦은 체크인 5.0 (24시간 프런트); 짐 보관 5.0 (짐 보관 가능); 문제 해결 3.2 (긍정 0 · 부정 1 · 플랫폼 service 9.34/10(보정)) |
| 부대시설·조식 | 2.1/3 | 조식 4.2 (긍정 9 · 부정 1); 와이파이 2.5 (정보 없음(언급 0건)); 콘센트 2.5 (정보 없음(언급 0건)); 엘리베이터 5.0 (엘리베이터 있음) |
| 취소 정책 | 1.0/2 | 무료 취소 기한 2.5 (정보 없음 — 정보 없음) |
| **합계** | **71.9/100** | 근거 충족률 75% |

- 객실 유형(숙소 소개 페이지 기준, 예약 옵션 아님): 침대 2개 객실 4종 — Comfort Triple Room(3 Single bed); Standard Twin Room(2 Single bed); Comfort Quarduple Room(1 Queen bed and 2 Single bed); Family Quadruple Room, 1 Bedroom(1 Queen bed and 2 Single bed)
- 침대 옵션(예약 옵션의 침대 문구 기준):
  - 침대 1개 쪽: Economy Double Room — "1 double bed" 1박 81,189원
  - 판정: 침대 1개 옵션만 있음
- **장점**
  - 평점 9.2(151건), 청결 언급 긍정 7·부정 0, 직원 친절 긍정 11·부정 0
  - 날짜 확인 가격이 저렴(더블 'Economy Double Room' 1박 81,189원, 세금 포함)
  - 이스티클랄 거리 바로 옆, 탁심역 도보 9분, 24시간 프런트·짐 보관
- **단점**
  - 밤늦은 음악 소음이 가장 큰 약점(소음 언급: 거리 부정 9, 업소·음악 부정 7, 야간 부정 5)
  - 트윈(Standard Twin Room) 날짜 가격을 못 찾음 — 표시 가격은 더블 기준
  - 배수구 냄새 1건(2026-10), 실내 온도 불만 1건
- **예약 전 확인할 것**
  - Standard Twin Room의 12/26~28 가격과 '2 single beds' 문구
  - 음악 소리가 덜한 높은 층·뒤쪽 방 가능 여부
  - 취소 규정(목록에 무료 취소 표시 없음)
- 경고: 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요; 트윈 객실 유형은 있으나 그 날짜 가격 미확인 — 표시 가격·점수는 더블 기준
- 날짜 넣어 직접 확인할 링크: [Trip.com](https://www.trip.com/hotels/detail/?hotelId=2509821&checkIn=2026-12-26&checkOut=2026-12-28&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Taxim+Lounge+Hotel+Special+Category&checkin=2026-12-26&checkout=2026-12-28&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW)

<details><summary>숙소에 보낼 영어 문의문</summary>

```
Subject: Room question – 26 December 2026 to 28 December 2026, 2 adults, 1 room

Hello Taxim Lounge Hotel Special Category team,

We are two adults planning to stay from 26 December 2026 to 28 December 2026 (2 night(s), 1 room). Before booking, could you please confirm the following?

1. Can you guarantee two separate beds (for example 2 single beds, or 1 double + 1 single) for our booking? A sofa bed or extra bed would not work for us. Which room type should we book to be sure?

Thank you very much. We look forward to your reply.
Best regards
```

</details>

### 최종 후보 간 트윈−더블 차액(1박)

| 트윈(숙소) | 더블(숙소) | 차액 | 규칙 |
|---|---|---|---|
| Germir Palas Hotel - Special Class | Taxim Lounge Hotel Special Category | 39,452원 | 침대 2개 선택(차액 ≤ 5만) |

### 전체 평가표

| 숙소 | 상태 | 총점 | 1박(원) | 가격 근거 | 침대 | 근거 충족률 | 탈락·경고 |
|---|---|---|---|---|---|---|---|
| [Germir Palas Hotel - Special Class](https://www.trip.com/hotels/istanbul-hotel-detail-2496349/germir-palas-hotel-special-class/) | 통과 | 73.3 | 120,641원 | 날짜 확인 | 침대 2개(보장): 2 single beds | 75% | 최근 후기 단발 문제(자동 탐지): 빈대·벌레 1건 |
| [Taxim Lounge Hotel Special Category](https://www.trip.com/hotels/istanbul-hotel-detail-2509821/taxim-lounge-hotel-special-category/) | 통과 | 71.9 | 81,189원 | 날짜 확인 | 침대 1개: 1 double bed | 75% | 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요; 트윈 객실 유형은 있으나 그 날짜 가격 미확인 — 표시 가격·점수는 더블 기준 |
| [Holiday Inn ISTANBUL - OLD CITY by IHG](https://www.trip.com/hotels/istanbul-hotel-detail-744504/holiday-inn-istanbul-old-city-by-ihg/) | 통과 | 71.8 | 128,989원 | 날짜 확인 | 침대 2개(보장): 2 single beds | 71% |  |
| [Akka Suites Taksim-Special Class](https://www.trip.com/hotels/istanbul-hotel-detail-47890433/akka-suites-taksim/) | 통과 | 71.6 | 95,132원 | 날짜 확인 | 침대 2개(보장): 2 single beds | 79% |  |
| [Actuel Life Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-101121587/actuel-life-hotel/) | 통과 | 71.1 | 65,958원 | 날짜 확인 | 침대 1개: 1 queen bed | 73% | 최근 후기 단발 문제(자동 탐지): 추가금 강요 1건; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요; 트윈 객실 유형은 있으나 그 날짜 가격 미확인 — 표시 가격·점수는 더블 기준 |
| [Akka Hotels Lush](https://www.trip.com/hotels/istanbul-hotel-detail-11133676/akka-hotels-lush/) | 통과 | 70.5 | 112,833원 | 날짜 확인 | 침대 2개(보장): 2 single beds | 73% |  |
| [Sahinler Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-7196170/sahinler-hotel/) | 통과 | 68.3 | 78,765원 | 날짜 확인 | 침대 2개(보장): 2 single beds | 62% |  |
| [Heaven Inn Hotel-İstanbul Airport](https://www.trip.com/hotels/istanbul-hotel-detail-105444959/heaven-inn-hotel-istanbul-airport/) | 탈락 | 65.0 | 36,668원 | 날짜 확인 | 침대 2개(보장): 2 single beds | 76% | 최근 후기 반복 문제(자동 탐지): 빈대·벌레 3건 |
| [Midtown Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-744516/midtown-hotel/) | 탈락 | 73.7 | 미확인 | 미확인 | 침대 2개(보장) | 62% | 예산 초과: 1박 216,576원 > 상한 150,000원; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요 |
| [Mint Residence Taksim](https://www.trip.com/hotels/istanbul-hotel-detail-3929075/mint-residence-taksim/) | 통과 | 69.3 | 34,551원 | 참고용(날짜 미반영) | 미확인 | 70% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Ramada Plaza by Wyndham Istanbul City Center](https://www.trip.com/hotels/istanbul-hotel-detail-744510/ramada-plaza-by-wyndham-istanbul-city-center/) | 탈락 | 68.9 | 미확인 | 미확인 | 침대 2개(보장) | 60% | 예산 초과: 1박 157,362원 > 상한 150,000원; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요 |
| [Taksim Bosphorus Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-115059721/taksim-bosphorus-hotel/) | 통과(근거 부족) | 68.2 | 66,918원 | 참고용(날짜 미반영) | 미확인 | 53% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |

<details><summary>수집한 후보 23곳 (심층 평가 전 목록)</summary>

| 숙소 | 지역 | 평점(플랫폼, 후기 수) | 참고 가격 | 심층 평가 | 메모 |
|---|---|---|---|---|---|
| Actuel Life Hotel | Taksim | 8.5 (trip.com, 126건) | KRW 56,394 참고가 | 예 | 표시 객실 1 queen bed 1박 65,958원(12/26~28 날짜 가격) |
| Akka Hotels Lush | Taksim | 9.0 (trip.com, 167건) | KRW 110,008 참고가 | 예 | 표시 객실 1 queen bed 1박 97,052원(12/26~28 날짜 가격); 트윈 2 single beds 1박 112,833원(12/26~28 날짜 가격) |
| Akka Suites Taksim-Special Class | Taksim | 9.3 (trip.com, 293건) | KRW 76,450 참고가 | 예 | 표시 객실 1 queen bed 1박 93,402원(12/26~28 날짜 가격); 트윈 2 single beds 1박 95,132원(12/26~28 날짜 가격) |
| Germir Palas Hotel - Special Class | Taksim | 9.0 (trip.com, 356건) | KRW 76,251 참고가 | 예 | 트윈 2 single beds 1박 120,641원(12/26~28 날짜 가격) |
| Heaven Inn Hotel-İstanbul Airport |  | 8.3 (trip.com, 161건) | KRW 27,800 참고가 | 예 | 트윈 2 single beds 1박 36,668원(12/26~28 날짜 가격) |
| Holiday Inn ISTANBUL - OLD CITY by IHG | Laleli | 8.8 (trip.com, 117건) | KRW 78,634 참고가 | 예 | 트윈 2 single beds 1박 128,989원(12/26~28 날짜 가격) |
| Midtown Hotel | Taksim | 9.3 (trip.com, 222건) | KRW 95,115 참고가 | 예 | 트윈 2 single beds 1박 216,576원(12/26~28 날짜 가격) |
| Mint Residence Taksim | Taksim | 9.0 (trip.com, 197건) | KRW 34,551 참고가 | 예 |  |
| Ramada Plaza by Wyndham Istanbul City Center | Nisantasi | 8.8 (trip.com, 274건) | KRW 97,101 참고가 | 예 | 표시 객실 2 single beds 1박 157,362원(12/26~28 날짜 가격); 트윈 2 single beds 1박 157,362원(12/26~28 날짜 가격) |
| Sahinler Hotel | Laleli | 8.3 (trip.com, 43건) | KRW 29,984 참고가 | 예 | 트윈 2 single beds 1박 78,765원(12/26~28 날짜 가격) |
| Taksim Bosphorus Hotel | Taksim | 9.0 (trip.com, 44건) | KRW 66,918 참고가 | 예 |  |
| Taxim Lounge Hotel Special Category | Taksim | 9.2 (trip.com, 151건) | KRW 53,217 참고가 | 예 | 표시 객실 1 double bed 1박 81,189원(12/26~28 날짜 가격) |
| Swissotel the Bosphorus Istanbul | Taksim · Besiktas | 9.1 (trip.com, 224건) | 표시 객실 1 king bed 1박 408,330원(12/26~28 날짜 가격) | 아니오 | 예산 초과 |
| Moxy Istanbul Taksim | Taksim · Near Istiklal Avenue | 9.1 (trip.com, 313건) | 표시 객실 1 queen bed 1박 178,992원(12/26~28 날짜 가격) | 아니오 | 예산 초과 |
| Aliée Istanbul - A Paris Society Collection Hotel | Golden Horn · Near Galata Tower | 9.6 (trip.com, 58건) | 표시 객실 1 queen bed 1박 1,082,880원(12/26~28 날짜 가격) | 아니오 | 예산 초과 |
| Sirkeci Mansion | Sirkeci · Near Hagia Sophia | 9.6 (trip.com, 145건) | 표시 객실 1 double bed 1박 213,202원(12/26~28 날짜 가격) | 아니오 | 예산 초과 |
| Budak Residence | Taksim · Near Istiklal Avenue | 7.2 (trip.com, 474건) | 표시 객실 1 double bed 1박 35,576원(12/26~28 날짜 가격) | 아니오 | 평점 7점대·후기 확인 필요 |
| Marmaray Hotel | Fatih · Old City Sultanahmet | 7.4 (trip.com, 16건) | 표시 객실 2 single beds or 1 double bed 1박 76,159원(12/26~28 날짜 가격) | 아니오 | 평점 7점대·후기 확인 필요 |
| Hotel Genova Istanbul Old City | Laleli · Old City Sultanahmet | 8.7 (trip.com, 49건) | 표시 객실 1 double bed or 2 single beds 1박 67,941원(12/26~28 날짜 가격) | 아니오 | 날짜 가격은 예산 안 — 시간 제약으로 심층 평가 안 함 |
| Hilton Garden Inn Istanbul Atatürk Airport | Bahcelievler · Near Mimar Sinan Metro Station | 8.9 (trip.com, 267건) | 트윈 2 single beds 1박 105,836원(12/26~28 날짜 가격) | 아니오 | 공항(아타튀르크) 쪽·IST와 멂 |
| Mercure Istanbul Sirkeci | Near Historic Areas of Istanbul · Fatih | 9.2 (trip.com, 190건) | 트윈 2 single beds 1박 160,078원(12/26~28 날짜 가격) | 아니오 | 예산 초과 |
| Abir Hotel | Laleli · Near Vezneciler Metro Station | 10.0 (trip.com, 1건) | 트윈 2 single beds 1박 128,262원(12/26~28 날짜 가격) | 아니오 | 후기 1건뿐 |
| Conrad Istanbul Bosphorus | Besiktas · Near Besiktas Square | 8.8 (trip.com, 194건) | 트윈 2 single beds 1박 256,478원(12/26~28 날짜 가격) | 아니오 | 예산 초과 |

</details>

## 구간 B — 카파도키아 (2026-12-28 → 2026-12-30, 2박)

- 지역: 괴레메 우선(열기구 픽업·식당 접근), 위르귑·우치히사르 비교 · 렌터카: 있음 · 배점: car_cave
- 후보 수집 18곳 → 심층 평가 13곳 → 탈락 1곳
- 동굴 객실 항목(15점) = 진짜 동굴 여부(후기 근거) + 점수에 쓴 예약 옵션이 동굴 객실인지(날짜 조회 때 확인). 같은 숙소 안에서는 예산 안의 동굴 객실 옵션을 먼저 고릅니다.
- 진짜 동굴(후기 근거): Şah Saray, Anatolian Houses, Henna, Travel Inn, Turquaz(후기가 1년 이상 전). 일부만 동굴: Kismet, Bedrock. 동굴 '스타일'(실제 동굴 아님): Göreme Rock Cave. 동굴 아님: Heybe, Osmanli, Volare, Divin.
- 모든 가격이 참고가입니다(날짜 미반영). 참고가는 실제 날짜 가격보다 낮게 나오는 경향이 있어 보정 배수를 점수에만 적용했습니다.
- Emre's Stone House는 여러 예약 사이트에 '11/15~3/31 휴업' 표시가 있어 탈락시켰습니다.

### 추천: 기준을 통과한 숙소가 없습니다

**추천 2곳을 채우지 못했습니다.** 기준 미달 숙소로 채우지 않았습니다. 완화 방법:
- 근거 충족률 미달 후보: Anatolian Houses Cave Hotel & Spa(57%), Bedrock Cave Hotel(41%), Cappadocia Divin House(56%), Göreme Rock Cave(58%), Henna Hotel(47%), Kismet Cave Mansion(53%), Osmanli Cappadocia Hotel(58%), Travel Inn Cave Hotel(56%), Turquaz Cave Hotel(47%), Volare Stone Hotel(50%) — 후기·사실 정보를 더 모으면 추천 대상이 됩니다.
- 예약 가능 여부 미확인 후보: Heybe Hotel & Spa, Şah Saray Cave Suites Halal Hotel — 날짜를 넣어 예약 가능·가격·침대 문구를 확인하면 추천 대상이 됩니다.

근거 충족률이 60%에 못 미쳐 추천에서 뺀 상위 후보(참고용 — 아래 '부족한 근거'를 확인하면 추천 대상이 될 수 있음):

| 숙소 | 총점 | 1박(원) | 가격 근거 | 충족률 | 부족한 근거(배점 큰 순) | 날짜 가격 확인 |
|---|---|---|---|---|---|---|
| [Anatolian Houses Cave Hotel & Spa](https://www.trip.com/hotels/goreme-hotel-detail-3176718/anatolian-houses-hotel/) | 73.8 | 123,709원 | 참고용(날짜 미반영) | 57% | 동굴 객실: 예약 옵션이 동굴 객실인지; 난방·온수·욕실: 수압·온수 지속·배수·전용 욕실; 가격 대비 성능: 숨은 비용; 소음·방음: 옆방·복도 소음·주변 업소 소음·새벽 소음 | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=3176718&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Anatolian+Houses+Cave+Hotel+%26+Spa&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| [Travel Inn Cave Hotel](https://www.trip.com/hotels/goreme-hotel-detail-9851281/travel-inn-cave-hotel/) | 73.5 | 65,925원 | 참고용(날짜 미반영) | 56% | 난방·온수·욕실: 난방·수압·온수 지속·배수·전용 욕실; 동굴 객실: 예약 옵션이 동굴 객실인지; 가격 대비 성능: 숨은 비용; 침대·수면: 베개·이불·침대 크기·실내 온도·채광·암막 | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=9851281&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Travel+Inn+Cave+Hotel&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| [Henna Hotel](https://www.trip.com/hotels/goreme-hotel-detail-9851282/henna-konak-hotel/) | 68.6 | 93,129원 | 참고용(날짜 미반영) | 47% | 주차: 주차 유형·주차 도보 거리·주차 1박 요금·주차 예약 필요·겨울 진입로; 동굴 객실: 예약 옵션이 동굴 객실인지; 가격 대비 성능: 숨은 비용; 소음·방음: 도로 소음·옆방·복도 소음·주변 업소 소음·새벽 소음 | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=9851282&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Henna+Hotel&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |

### 날짜 조회 대상 — 예약 가능 확인 전 잠정 순위

이 날짜에 예약 가능한지 아직 확인하지 못한 후보를 총점 순으로 보여줍니다. 날짜를 넣어 예약 가능·가격·침대 문구를 확인하고(근거 충족률 60% 이상이면) 추천으로 올라갑니다. 충족률 미달 후보도 날짜 조회 때 평점·후기가 더 채워지므로 함께 조회합니다.

| 잠정 | 숙소 | 총점 | 1박(원) | 가격 근거 | 침대 | 충족률 | 날짜 넣어 확인 |
|---|---|---|---|---|---|---|---|
| 1 | [Anatolian Houses Cave Hotel & Spa](https://www.trip.com/hotels/goreme-hotel-detail-3176718/anatolian-houses-hotel/) | 73.8 | 123,709원 | 참고용(날짜 미반영) | 미확인 | 57% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=3176718&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Anatolian+Houses+Cave+Hotel+%26+Spa&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 2 | [Travel Inn Cave Hotel](https://www.trip.com/hotels/goreme-hotel-detail-9851281/travel-inn-cave-hotel/) | 73.5 | 65,925원 | 참고용(날짜 미반영) | 미확인 | 56% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=9851281&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Travel+Inn+Cave+Hotel&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 3 | [Şah Saray Cave Suites Halal Hotel](https://www.trip.com/hotels/goreme-hotel-detail-82118110/ah-saray-cave-suites-halal-hotel/) (특별 경험) | 71.3 | 220,612원 | 참고용(날짜 미반영) | 미확인 | 62% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=82118110&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=%C5%9Eah+Saray+Cave+Suites+Halal+Hotel&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 4 | [Henna Hotel](https://www.trip.com/hotels/goreme-hotel-detail-9851282/henna-konak-hotel/) | 68.6 | 93,129원 | 참고용(날짜 미반영) | 미확인 | 47% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=9851282&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Henna+Hotel&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 5 | [Göreme Rock Cave](https://www.trip.com/hotels/goreme-hotel-detail-81457513/greme-rock-cave/) | 66.2 | 57,387원 | 참고용(날짜 미반영) | 미확인 | 58% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=81457513&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=G%C3%B6reme+Rock+Cave&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 6 | [Heybe Hotel & Spa](https://www.trip.com/hotels/goreme-hotel-detail-6164070/heybe-hotel-and-spa/) | 66.1 | 86,180원 | 참고용(날짜 미반영) | 미확인 | 61% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=6164070&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Heybe+Hotel+%26+Spa&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 7 | [Turquaz Cave Hotel](https://www.trip.com/hotels/goreme-hotel-detail-2564594/turquaz-cave-hotel/) | 65.3 | 139,992원 | 참고용(날짜 미반영) | 미확인 | 47% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=2564594&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Turquaz+Cave+Hotel&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 8 | [Cappadocia Divin House](https://www.trip.com/hotels/goreme-hotel-detail-123847033/cappadocia-divin-house/) | 64.2 | 57,983원 | 참고용(날짜 미반영) | 미확인 | 56% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=123847033&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Cappadocia+Divin+House&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 9 | [Kismet Cave Mansion](https://www.trip.com/hotels/goreme-hotel-detail-127135195/kismet-cave-mansion/) | 62.8 | 139,396원 | 참고용(날짜 미반영) | 미확인 | 53% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=127135195&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Kismet+Cave+Mansion&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 10 | [Volare Stone Hotel](https://www.trip.com/hotels/goreme-hotel-detail-96216494/volare-stone-hotel/) | 61.9 | 83,201원 | 참고용(날짜 미반영) | 미확인 | 50% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=96216494&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Volare+Stone+Hotel&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |

아래는 잠정 1·2순위와 특별 경험 후보 상세입니다(예약 가능 미확인).

### Anatolian Houses Cave Hotel & Spa

- 평점: 원점수 9.50/10 → 베이지안 보정 9.31/10 (후기 40건, trip.com)
- 다른 플랫폼 교차 확인(점수 계산 미반영): booking.com 9.2/10 (후기 수 미확인) — 검색 결과 요약에 나온 값(2026-12-04, 페이지 직접 열람 아님·미검증) https://www.booking.com/hotel/tr/anatolian-houses.html
- 읽은 후기: 23건 (2025-12-04 ~ 2026-12-04), 겨울 후기 3건

| 항목 | 점수/배점 | 세부 근거 |
|---|---|---|
| 가격 대비 성능 | 13.4/21 | 가격 수준 2.4 (참고가 1박 123,709원 × 보정 1.55 = 추정 192,244원); 평판 품질(베이지안 평점) 4.7 (베이지안 평점 9.31/10 (원점수 9.50, 후기 40건)); 숨은 비용 2.5 (정보 없음 — 추가 비용 정보 없음) |
| 청결 | 11.1/12 | 객실 청결 4.5 (긍정 11 · 부정 1 · 플랫폼 cleanliness 9.27/10(보정)); 침구 청결 4.7 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.27/10(보정)); 욕실 청결 4.7 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.27/10(보정)); 냄새·곰팡이 4.7 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.27/10(보정)); 벌레·빈대 4.7 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.27/10(보정)) |
| 소음·방음 | 3.8/7 | 도로 소음 3.3 (긍정 1 · 부정 0); 옆방·복도 소음 2.5 (정보 없음(언급 0건)); 주변 업소 소음 2.5 (정보 없음(언급 0건)); 새벽 소음 2.5 (정보 없음(언급 0건)) |
| 침대·수면 | 4.5/8 | 매트리스 2.5 (정보 없음(언급 0건)); 베개·이불 2.5 (정보 없음(언급 0건)); 침대 크기 2.5 (정보 없음(언급 0건)); 실내 온도 3.3 (긍정 1 · 부정 0); 채광·암막 3.3 (긍정 1 · 부정 0) |
| 난방·온수·욕실 | 5.0/9 | 난방 3.8 (긍정 2 · 부정 0 — 자동 집계 + 다른 플랫폼 겨울 후기 1건(바닥 난방으로 매우 따뜻)); 수압 2.5 (정보 없음(언급 0건)); 온수 지속 2.5 (정보 없음(언급 0건)); 배수 2.5 (정보 없음(언급 0건)); 전용 욕실 2.5 (정보 없음 — 정보 없음) |
| 위치·이동 | 7.5/8 | 핵심 지점 거리 4.3 (괴레메 중심가(버스터미널 부근)까지 325m); 열기구 픽업 5.0 (열기구 호텔 픽업 가능); 주변 식당·마트 4.8 (긍정 10 · 부정 0 · 플랫폼 location 9.45/10(보정)) |
| 주차 | 11.7/13 | 주차 유형 5.0 (무료 자체 주차); 주차 도보 거리 5.0 (주차 위치까지 도보 0m); 주차 1박 요금 5.0 (1박 0원); 주차 예약 필요 5.0 (예약 불필요); 겨울 진입로 2.5 (정보 없음 — 정보 없음) |
| 직원·체크인 | 3.9/4 | 친절·응대 4.8 (긍정 15 · 부정 0 · 플랫폼 service 9.36/10(보정)); 늦은 체크인 5.0 (24시간 프런트); 짐 보관 5.0 (짐 보관 가능); 문제 해결 4.8 (긍정 0 · 부정 0 · 플랫폼 service 9.36/10(보정)) |
| 부대시설·조식 | 1.1/2 | 조식 3.8 (긍정 2 · 부정 0); 와이파이 2.5 (정보 없음(언급 0건)); 콘센트 2.5 (정보 없음(언급 0건)); 엘리베이터 2.5 (정보 없음 — 정보 없음) |
| 취소 정책 | 0.5/1 | 무료 취소 기한 2.5 (정보 없음 — 정보 없음) |
| 동굴 객실 | 11.2/15 | 진짜 동굴 객실 여부 5.0 (암반을 파낸 진짜 동굴 객실 — 후기 2026-11-15 'It's a genuine cave hotel!'(영하에도 따뜻), 2026-07-28 'Our cave room was spacious'(Trip.com)); 예약 옵션이 동굴 객실인지 2.5 (정보 없음 — 예약 옵션의 동굴 여부 미확인) |
| **합계** | **73.8/100** | 근거 충족률 57% |

- 객실 유형(숙소 소개 페이지 기준, 예약 옵션 아님): 침대 2개 객실 3종 — Family Suite(Bedroom 1:1 King bed ● Bedroom 2:2 Single bed); Standard Twin Room, Multiple Beds(1 Single bed and 1 Single bed); Standard Twin Cave Room(2 Single bed)
- 경고: 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요; 참고가 보정 추정 1박 192,244원 → 날짜 가격은 예산 초과 가능성; 근거 충족률 57% < 60% — 최종 추천 제외
- 날짜 넣어 직접 확인할 링크: [Trip.com](https://www.trip.com/hotels/detail/?hotelId=3176718&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Anatolian+Houses+Cave+Hotel+%26+Spa&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW)

<details><summary>숙소에 보낼 영어 문의문</summary>

```
Subject: Room question – 28 December 2026 to 30 December 2026, 2 adults, 1 room

Hello Anatolian Houses Cave Hotel & Spa team,

We are two adults planning to stay from 28 December 2026 to 30 December 2026 (2 night(s), 1 room). Before booking, could you please confirm the following?

1. Can you guarantee two separate beds (for example 2 single beds, or 1 double + 1 single) for our booking? A sofa bed or extra bed would not work for us. Which room type should we book to be sure?
2. What is the total price for these dates, including all taxes, city tax and fees?
3. We will have a rental car. Where can we park (on site or nearby), how far is it on foot, how much per night, and do we need to reserve? Is the access road steep or narrow in snow?

Thank you very much. We look forward to your reply.
Best regards
```

</details>

### Travel Inn Cave Hotel

- 평점: 원점수 8.80/10 → 베이지안 보정 8.98/10 (후기 51건, trip.com)
- 읽은 후기: 9건 (2025-12-04 ~ 2026-12-04), 겨울 후기 0건

| 항목 | 점수/배점 | 세부 근거 |
|---|---|---|
| 가격 대비 성능 | 15.0/21 | 가격 수준 4.0 (참고가 1박 65,925원 × 보정 1.55 = 추정 102,447원); 평판 품질(베이지안 평점) 4.3 (베이지안 평점 8.98/10 (원점수 8.80, 후기 51건)); 숨은 비용 2.5 (정보 없음 — 추가 비용 정보 없음) |
| 청결 | 10.2/12 | 객실 청결 4.3 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.03/10(보정)); 침구 청결 3.8 (긍정 1 · 부정 0 · 플랫폼 cleanliness 9.03/10(보정)); 욕실 청결 4.3 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.03/10(보정)); 냄새·곰팡이 4.3 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.03/10(보정)); 벌레·빈대 4.3 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.03/10(보정)) |
| 소음·방음 | 4.1/7 | 도로 소음 3.3 (긍정 1 · 부정 0); 옆방·복도 소음 2.5 (정보 없음(언급 0건)); 주변 업소 소음 2.5 (정보 없음(언급 0건)); 새벽 소음 3.3 (긍정 1 · 부정 0) |
| 침대·수면 | 4.3/8 | 매트리스 3.3 (긍정 1 · 부정 0); 베개·이불 2.5 (정보 없음(언급 0건)); 침대 크기 2.5 (정보 없음(언급 0건)); 실내 온도 2.5 (정보 없음(언급 0건)); 채광·암막 2.5 (정보 없음(언급 0건)) |
| 난방·온수·욕실 | 4.5/9 | 난방 2.5 (정보 없음(언급 0건)); 수압 2.5 (정보 없음(언급 0건)); 온수 지속 2.5 (정보 없음(언급 0건)); 배수 2.5 (정보 없음(언급 0건)); 전용 욕실 2.5 (정보 없음 — 정보 없음) |
| 위치·이동 | 7.3/8 | 핵심 지점 거리 4.7 (괴레메 중심가(버스터미널 부근)까지 234m); 열기구 픽업 5.0 (열기구 호텔 픽업 가능); 주변 식당·마트 4.0 (긍정 2 · 부정 0 · 플랫폼 location 8.93/10(보정)) |
| 주차 | 11.7/13 | 주차 유형 5.0 (무료 자체 주차); 주차 도보 거리 5.0 (주차 위치까지 도보 0m); 주차 1박 요금 5.0 (1박 0원); 주차 예약 필요 5.0 (예약 불필요); 겨울 진입로 2.5 (정보 없음 — 정보 없음) |
| 직원·체크인 | 3.7/4 | 친절·응대 3.9 (긍정 1 · 부정 0 · 플랫폼 service 9.13/10(보정)); 늦은 체크인 5.0 (24시간 프런트); 짐 보관 5.0 (짐 보관 가능); 문제 해결 4.5 (긍정 0 · 부정 0 · 플랫폼 service 9.13/10(보정)) |
| 부대시설·조식 | 1.1/2 | 조식 3.3 (긍정 1 · 부정 0); 와이파이 2.5 (정보 없음(언급 0건)); 콘센트 2.5 (정보 없음(언급 0건)); 엘리베이터 2.5 (정보 없음 — 정보 없음) |
| 취소 정책 | 0.5/1 | 무료 취소 기한 2.5 (정보 없음 — 정보 없음) |
| 동굴 객실 | 11.2/15 | 진짜 동굴 객실 여부 5.0 (암반을 파낸 진짜 동굴 객실 — 후기 2026-07-30 'poor ventilation (it's a cave, after all)'(Trip.com). 객실 이름엔 cave 없음 — 객실별 확인); 예약 옵션이 동굴 객실인지 2.5 (정보 없음 — 예약 옵션의 동굴 여부 미확인) |
| **합계** | **73.5/100** | 근거 충족률 56% |

- 객실 유형(숙소 소개 페이지 기준, 예약 옵션 아님): 침대 2개 객실 2종 — Family Room(1 King bed and 2 Single bed); Standard Twin Room(2 Single bed)
- 경고: 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요; 근거 충족률 56% < 60% — 최종 추천 제외
- 날짜 넣어 직접 확인할 링크: [Trip.com](https://www.trip.com/hotels/detail/?hotelId=9851281&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Travel+Inn+Cave+Hotel&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW)

<details><summary>숙소에 보낼 영어 문의문</summary>

```
Subject: Room question – 28 December 2026 to 30 December 2026, 2 adults, 1 room

Hello Travel Inn Cave Hotel team,

We are two adults planning to stay from 28 December 2026 to 30 December 2026 (2 night(s), 1 room). Before booking, could you please confirm the following?

1. Can you guarantee two separate beds (for example 2 single beds, or 1 double + 1 single) for our booking? A sofa bed or extra bed would not work for us. Which room type should we book to be sure?
2. What is the total price for these dates, including all taxes, city tax and fees?
3. We will have a rental car. Where can we park (on site or nearby), how far is it on foot, how much per night, and do we need to reserve? Is the access road steep or narrow in snow?

Thank you very much. We look forward to your reply.
Best regards
```

</details>

### Şah Saray Cave Suites Halal Hotel

- 평점: 원점수 9.50/10 → 베이지안 보정 9.43/10 (후기 181건, trip.com)
- 읽은 후기: 20건 (2025-12-04 ~ 2026-12-04), 겨울 후기 2건

| 항목 | 점수/배점 | 세부 근거 |
|---|---|---|
| 가격 대비 성능 | 11.7/21 | 가격 수준 0.9 (참고가 1박 220,612원 × 보정 1.55 = 추정 342,831원); 평판 품질(베이지안 평점) 4.9 (베이지안 평점 9.43/10 (원점수 9.50, 후기 181건)); 숨은 비용 2.5 (정보 없음 — 추가 비용 정보 없음) |
| 청결 | 10.6/12 | 객실 청결 4.6 (긍정 5 · 부정 0 · 플랫폼 cleanliness 9.51/10(보정)); 침구 청결 4.2 (긍정 1 · 부정 0 · 플랫폼 cleanliness 9.51/10(보정)); 욕실 청결 5.0 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.51/10(보정)); 냄새·곰팡이 3.3 (긍정 0 · 부정 1 · 플랫폼 cleanliness 9.51/10(보정)); 벌레·빈대 5.0 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.51/10(보정)) |
| 소음·방음 | 3.8/7 | 도로 소음 3.3 (긍정 1 · 부정 0); 옆방·복도 소음 2.5 (정보 없음(언급 0건)); 주변 업소 소음 2.5 (정보 없음(언급 0건)); 새벽 소음 2.5 (정보 없음(언급 0건)) |
| 침대·수면 | 4.3/8 | 매트리스 3.3 (긍정 1 · 부정 0); 베개·이불 2.5 (정보 없음(언급 0건)); 침대 크기 2.5 (정보 없음(언급 0건)); 실내 온도 2.5 (정보 없음(언급 0건)); 채광·암막 2.5 (정보 없음(언급 0건)) |
| 난방·온수·욕실 | 5.4/9 | 난방 2.5 (정보 없음(언급 0건)); 수압 2.5 (정보 없음(언급 0건)); 온수 지속 3.3 (긍정 1 · 부정 0); 배수 1.7 (긍정 0 · 부정 1); 전용 욕실 5.0 (전용 욕실) |
| 위치·이동 | 7.1/8 | 핵심 지점 거리 3.9 (괴레메 중심가(버스터미널 부근)까지 454m); 열기구 픽업 5.0 (열기구 호텔 픽업 가능); 주변 식당·마트 4.4 (긍정 3 · 부정 0 · 플랫폼 location 9.35/10(보정)) |
| 주차 | 11.7/13 | 주차 유형 5.0 (무료 자체 주차); 주차 도보 거리 5.0 (주차 위치까지 도보 0m); 주차 1박 요금 5.0 (1박 0원); 주차 예약 필요 5.0 (예약 불필요); 겨울 진입로 2.5 (정보 없음 — 정보 없음) |
| 직원·체크인 | 4.0/4 | 친절·응대 4.8 (긍정 8 · 부정 0 · 플랫폼 service 9.58/10(보정)); 늦은 체크인 5.0 (24시간 프런트); 짐 보관 5.0 (짐 보관 가능); 문제 해결 5.0 (긍정 0 · 부정 0 · 플랫폼 service 9.58/10(보정)) |
| 부대시설·조식 | 1.1/2 | 조식 4.7 (긍정 14 · 부정 0); 와이파이 2.5 (정보 없음(언급 0건)); 콘센트 2.5 (정보 없음(언급 0건)); 엘리베이터 1.5 (엘리베이터 없음(계단)) |
| 취소 정책 | 0.5/1 | 무료 취소 기한 2.5 (정보 없음 — 정보 없음) |
| 동굴 객실 | 11.2/15 | 진짜 동굴 객실 여부 5.0 (암반을 파낸 진짜 동굴 객실 — 후기 2026-10-04 'The cave room is stunning…', 2026-10-29 동굴 스위트 추천(Trip.com)); 예약 옵션이 동굴 객실인지 2.5 (정보 없음 — 예약 옵션의 동굴 여부 미확인) |
| **합계** | **71.3/100** | 근거 충족률 62% |

- 객실 유형(숙소 소개 페이지 기준, 예약 옵션 아님): 침대 2개 객실 1종 — Mahidevran Room(1 King bed and 2 Single bed and 1 Sofa bed)
- **장점**
  - 진짜 동굴 객실 — '원형 대형 욕조·아치형 창의 동굴 방'(2026-10 후기)
  - 평점 9.5(181건)로 후보 중 최고 수준, 조식 언급 긍정 14·부정 0, 직원 친절 긍정 8·부정 0
  - 무료 자체 주차·예약 불필요
- **단점**
  - 비쌈: 참고가 1박 220,612원(날짜 미반영), 보정 추정 약 34만 원 — 1순위보다 2박 기준 약 27만 원 더(참고가 기준)
  - 침대 2개가 보장되는 객실은 'Mahidevran Room'(킹 1 + 싱글 2, 75㎡ — 큰 방이라 더 비쌀 가능성) 하나뿐, 'Deluxe Double or Twin Room'은 더블/트윈 선택형(보장 아님), 나머지는 킹·퀸 1개
  - 언덕 오르막(2026-06), 엘리베이터 없음, 하수구 냄새·세면대 누수(2026-04 한국어 후기)
- **예약 전 확인할 것**
  - 'Mahidevran Room'의 12/28~30 날짜 가격(세금 포함)이 1박 50만 원 이하인지, 또는 'Deluxe Double or Twin Room'을 트윈으로 확정할 수 있는지(영어 문의문 참고)
  - 12/28~30 날짜 가격(세금 포함)
- **구간별 추가 확인**
  - 열기구 픽업: 괴레메 — 업체 픽업 구역
  - 동굴 여부: 동굴 객실(후기 확인)
  - 주차·언덕: 자체 무료 주차, 오르막 언급 1건
- **특별 경험**: 진짜 동굴 객실(암반을 파낸 객실) — 괴레메 암반을 파낸 동굴 스위트 호텔(호텔 이름·객실 구성 자체가 동굴 객실)
  - 근거: 후기 2026-10-04(Trip.com): "The cave room is stunning with a huge round bathtub and a gorgeous arched window"
  - 근거: 후기 2026-10-26(Trip.com): 괴레메의 동굴 호텔 중 골랐다는 후기
  - 근거: 반대 의견 2026-04-12(Trip.com, 한국어): "동굴 스타일을 정말 좋아하는 분이 아니라면 신중하게" — 어메니티·디퓨저 향 불만
  - 추가 금액으로 얻는 것: 진짜 동굴 객실 + 평점 9.5(181건). 다만 침대 2개 보장 객실은 'Mahidevran Room'(75㎡) 하나뿐이고 'Deluxe Double or Twin Room'은 보장 아님 — 문의 필수
- 경고: 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요
- 날짜 넣어 직접 확인할 링크: [Trip.com](https://www.trip.com/hotels/detail/?hotelId=82118110&checkIn=2026-12-28&checkOut=2026-12-30&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=%C5%9Eah+Saray+Cave+Suites+Halal+Hotel&checkin=2026-12-28&checkout=2026-12-30&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW)

<details><summary>숙소에 보낼 영어 문의문</summary>

```
Subject: Room question – 28 December 2026 to 30 December 2026, 2 adults, 1 room

Hello Şah Saray Cave Suites Halal Hotel team,

We are two adults planning to stay from 28 December 2026 to 30 December 2026 (2 night(s), 1 room). Before booking, could you please confirm the following?

1. Can you guarantee two separate beds (for example 2 single beds, or 1 double + 1 single) for our booking? A sofa bed or extra bed would not work for us. Which room type should we book to be sure?
2. What is the total price for these dates, including all taxes, city tax and fees?
3. We will have a rental car. Where can we park (on site or nearby), how far is it on foot, how much per night, and do we need to reserve? Is the access road steep or narrow in snow?

Thank you very much. We look forward to your reply.
Best regards
```

</details>

### 전체 평가표

| 숙소 | 상태 | 총점 | 1박(원) | 가격 근거 | 침대 | 근거 충족률 | 탈락·경고 |
|---|---|---|---|---|---|---|---|
| [Şah Saray Cave Suites Halal Hotel](https://www.trip.com/hotels/goreme-hotel-detail-82118110/ah-saray-cave-suites-halal-hotel/) | 특별 예외 | 71.3 | 220,612원 | 참고용(날짜 미반영) | 미확인 | 62% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Anatolian Houses Cave Hotel & Spa](https://www.trip.com/hotels/goreme-hotel-detail-3176718/anatolian-houses-hotel/) | 통과(근거 부족) | 73.8 | 123,709원 | 참고용(날짜 미반영) | 미확인 | 57% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Bedrock Cave Hotel](https://www.trip.com/hotels/goreme-hotel-detail-6313383/bedrock-cave-hotel/) | 통과(근거 부족) | 60.1 | 81,811원 | 참고용(날짜 미반영) | 미확인 | 41% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Cappadocia Divin House](https://www.trip.com/hotels/goreme-hotel-detail-123847033/cappadocia-divin-house/) | 통과(근거 부족) | 64.2 | 57,983원 | 참고용(날짜 미반영) | 미확인 | 56% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Emre's Stone House](https://www.trip.com/hotels/goreme-hotel-detail-6069509/emre-s-stone-house/) | 탈락 | 68.2 | 48,054원 | 참고용(날짜 미반영) | 미확인 | 55% | 해당 날짜 영업 안 함 — 여러 예약 사이트(Hotels.com·Expedia·Travelocity) 숙소 안내에 '11/15~3/31 휴업' 표시 — 최근 12개월 겨울 후기 0건과도 일치; 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요 |
| [Göreme Rock Cave](https://www.trip.com/hotels/goreme-hotel-detail-81457513/greme-rock-cave/) | 통과(근거 부족) | 66.2 | 57,387원 | 참고용(날짜 미반영) | 미확인 | 58% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Henna Hotel](https://www.trip.com/hotels/goreme-hotel-detail-9851282/henna-konak-hotel/) | 통과(근거 부족) | 68.6 | 93,129원 | 참고용(날짜 미반영) | 미확인 | 47% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Heybe Hotel & Spa](https://www.trip.com/hotels/goreme-hotel-detail-6164070/heybe-hotel-and-spa/) | 통과 | 66.1 | 86,180원 | 참고용(날짜 미반영) | 미확인 | 61% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Kismet Cave Mansion](https://www.trip.com/hotels/goreme-hotel-detail-127135195/kismet-cave-mansion/) | 통과(근거 부족) | 62.8 | 139,396원 | 참고용(날짜 미반영) | 미확인 | 53% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Osmanli Cappadocia Hotel](https://www.trip.com/hotels/goreme-hotel-detail-2560355/osmanli-manor-hotel/) | 통과(근거 부족) | 60.0 | 89,555원 | 참고용(날짜 미반영) | 미확인 | 58% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Travel Inn Cave Hotel](https://www.trip.com/hotels/goreme-hotel-detail-9851281/travel-inn-cave-hotel/) | 통과(근거 부족) | 73.5 | 65,925원 | 참고용(날짜 미반영) | 미확인 | 56% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Turquaz Cave Hotel](https://www.trip.com/hotels/goreme-hotel-detail-2564594/turquaz-cave-hotel/) | 통과(근거 부족) | 65.3 | 139,992원 | 참고용(날짜 미반영) | 미확인 | 47% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Volare Stone Hotel](https://www.trip.com/hotels/goreme-hotel-detail-96216494/volare-stone-hotel/) | 통과(근거 부족) | 61.9 | 83,201원 | 참고용(날짜 미반영) | 미확인 | 50% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |

<details><summary>수집한 후보 18곳 (심층 평가 전 목록)</summary>

| 숙소 | 지역 | 평점(플랫폼, 후기 수) | 참고 가격 | 심층 평가 | 메모 |
|---|---|---|---|---|---|
| Şah Saray Cave Suites Halal Hotel |  | 9.5 (trip.com, 181건) | KRW 220,612 참고가 | 예 |  |
| Anatolian Houses Cave Hotel & Spa |  | 9.5 (trip.com, 40건) | KRW 123,709 참고가 | 예 |  |
| Bedrock Cave Hotel |  | 8.4 (trip.com, 110건) | KRW 81,811 참고가 | 예 |  |
| Cappadocia Divin House |  | 9.2 (trip.com, 248건) | KRW 57,983 참고가 | 예 |  |
| Emre's Stone House |  | 9.3 (trip.com, 77건) | KRW 48,054 참고가 | 예 |  |
| Göreme Rock Cave |  | 9.4 (trip.com, 66건) | KRW 57,387 참고가 | 예 |  |
| Henna Hotel |  | 9.4 (trip.com, 107건) | KRW 93,129 참고가 | 예 |  |
| Heybe Hotel & Spa |  | 9.0 (trip.com, 97건) | KRW 86,180 참고가 | 예 |  |
| Kismet Cave Mansion |  | 8.9 (trip.com, 122건) | KRW 139,396 참고가 | 예 |  |
| Osmanli Cappadocia Hotel |  | 9.4 (trip.com, 246건) | KRW 89,555 참고가 | 예 |  |
| Travel Inn Cave Hotel |  | 8.8 (trip.com, 51건) | KRW 65,925 참고가 | 예 |  |
| Turquaz Cave Hotel |  | 9.0 (trip.com, 40건) | KRW 139,992 참고가 | 예 |  |
| Volare Stone Hotel |  | 9.3 (trip.com, 148건) | KRW 83,201 참고가 | 예 |  |
| Katapa Stone House | Göreme | 8.9 (trip.com, 124건) | 미확인 | 아니오 | Trip.com 괴레메 목록 — 석조(동굴 아님), 시간 제약으로 심층 평가 안 함 |
| Erbelya Cappadocia House | Göreme | 9.5 (trip.com, 23건) | 미확인 | 아니오 | 후기 23건으로 적음 |
| Kelebek Cave Hotel | Göreme | 미확인 | 미확인 | 아니오 | 웹 검색에서 이름만 확인 |
| Doors of Cappadocia | Göreme | 미확인 | 미확인 | 아니오 | 웹 검색: 야외 수영장만 10/20~5/20 운영 중단, 호텔은 영업 |
| Traveller's Cave Hotel | Göreme | 미확인 | 미확인 | 아니오 | 웹 검색에서 이름만 확인 |

</details>

## 구간 C — 에르지예스 스키장 (2026-12-30 → 2026-12-31, 1박)

- 지역: 에르지예스 스키 리조트(테키르 게이트·하чılar 게이트) 또는 카이세리 시내 · 렌터카: 있음 · 배점: ski
- 후보 수집 20곳 → 심층 평가 10곳 → 탈락 0곳
- 배점(ski): 위치·접근성 25(리프트 거리·리프트 접근 방식·눈길·공항), 후기 10(베이지안 평점·후기 수), 가격 15, 부대시설 7(스키 보관실·조식 등).
- 스키장 안 숙소는 Trip.com 후기가 적어 근거가 부족합니다. 날짜 조회 때 Booking.com 평점·후기를 넣으면 충족률이 올라갑니다.
- 카이세리 시내 숙소는 공항 15분이지만 스키장까지 차로 30~40분입니다(리프트 거리 점수 낮음).
- 12/31 16:00 카이세리 출발 → 렌터카 반납·수속을 생각하면 스키는 12/31 오전까지만 가능합니다.

### 추천: 기준을 통과한 숙소가 없습니다

**추천 2곳을 채우지 못했습니다.** 기준 미달 숙소로 채우지 않았습니다. 완화 방법:
- 근거 충족률 미달 후보: KAF MOUNT ERCİYES(37%), LİV HOTELS ERCİYES(42%), Zümrüt Palas Otel(59%) — 후기·사실 정보를 더 모으면 추천 대상이 됩니다.
- 예약 가능 여부 미확인 후보: Radisson Blu Hotel, Kayseri, Wyndham Grand Kayseri, Holiday Inn KAYSERI - DUVENONU by IHG, Novotel Kayseri, Four Mansions Hotel, Radisson Blu Hotel, Mount Erciyes — 날짜를 넣어 예약 가능·가격·침대 문구를 확인하면 추천 대상이 됩니다.
- 가격 미확인 후보: KAF MOUNT ERCİYES, LİV HOTELS ERCİYES — 날짜 넣은 가격을 확인하면 판정 가능.

근거 충족률이 60%에 못 미쳐 추천에서 뺀 상위 후보(참고용 — 아래 '부족한 근거'를 확인하면 추천 대상이 될 수 있음):

| 숙소 | 총점 | 1박(원) | 가격 근거 | 충족률 | 부족한 근거(배점 큰 순) | 날짜 가격 확인 |
|---|---|---|---|---|---|---|
| [Zümrüt Palas Otel](https://www.trip.com/hotels/hisarcik-erciyes-mahallesi-hotel-detail-84707965/zmrt-palas-otel/) | 68.1 | 53,039원 | 참고용(날짜 미반영) | 59% | 난방·온수·욕실: 난방·수압·온수 지속·배수·전용 욕실; 가격 대비 성능: 숨은 비용; 침대·수면: 매트리스·베개·이불·침대 크기·실내 온도·채광·암막; 주차: 주차 도보 거리·주차 예약 필요·겨울 진입로 | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=84707965&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Z%C3%BCmr%C3%BCt+Palas+Otel&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| [KAF MOUNT ERCİYES](https://www.trip.com/hotels/hacilar-1-hotel-detail-126844896/kaf-mount-erciyes/) | 60.6 | 미확인 | 미확인 | 37% | 가격 대비 성능: 가격 수준·숨은 비용; 주차: 주차 유형·주차 도보 거리·주차 1박 요금·주차 예약 필요·겨울 진입로; 침대·수면: 매트리스·베개·이불·침대 크기·실내 온도·채광·암막; 부대시설·조식: 스키 보관실·조식·와이파이·엘리베이터 | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=126844896&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=KAF+MOUNT+ERC%C4%B0YES&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| [LİV HOTELS ERCİYES](https://www.trip.com/hotels/hisarcik-erciyes-mahallesi-hotel-detail-125760917/liv-hotels-erciyes/) | 55.5 | 미확인 | 미확인 | 42% | 가격 대비 성능: 가격 수준·숨은 비용; 주차: 주차 유형·주차 도보 거리·주차 1박 요금·주차 예약 필요·겨울 진입로; 난방·온수·욕실: 난방·수압·온수 지속·배수·전용 욕실; 침대·수면: 매트리스·베개·이불·침대 크기·실내 온도·채광·암막 | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=125760917&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=L%C4%B0V+HOTELS+ERC%C4%B0YES&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |

### 날짜 조회 대상 — 예약 가능 확인 전 잠정 순위

이 날짜에 예약 가능한지 아직 확인하지 못한 후보를 총점 순으로 보여줍니다. 날짜를 넣어 예약 가능·가격·침대 문구를 확인하고(근거 충족률 60% 이상이면) 추천으로 올라갑니다. 충족률 미달 후보도 날짜 조회 때 평점·후기가 더 채워지므로 함께 조회합니다.

| 잠정 | 숙소 | 총점 | 1박(원) | 가격 근거 | 침대 | 충족률 | 날짜 넣어 확인 |
|---|---|---|---|---|---|---|---|
| 1 | [Zümrüt Palas Otel](https://www.trip.com/hotels/hisarcik-erciyes-mahallesi-hotel-detail-84707965/zmrt-palas-otel/) | 68.1 | 53,039원 | 참고용(날짜 미반영) | 미확인 | 59% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=84707965&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Z%C3%BCmr%C3%BCt+Palas+Otel&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 2 | [Radisson Blu Hotel, Kayseri](https://www.trip.com/hotels/kayseri-hotel-detail-3457147/radisson-blu-hotel-kayseri/) | 66.4 | 122,732원 | 참고용(날짜 미반영) | 미확인 | 65% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=3457147&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Radisson+Blu+Hotel%2C+Kayseri&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 3 | [Wyndham Grand Kayseri](https://www.trip.com/hotels/kayseri-hotel-detail-2254111/wyndham-grand-kayseri/) | 64.7 | 83,141원 | 참고용(날짜 미반영) | 미확인 | 67% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=2254111&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Wyndham+Grand+Kayseri&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 4 | [Holiday Inn KAYSERI - DUVENONU by IHG](https://www.trip.com/hotels/kayseri-hotel-detail-8991817/holiday-inn-kayseri-duvenonu-by-ihg/) | 64.1 | 117,453원 | 참고용(날짜 미반영) | 미확인 | 65% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=8991817&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Holiday+Inn+KAYSERI+-+DUVENONU+by+IHG&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 5 | [Novotel Kayseri](https://www.trip.com/hotels/kayseri-hotel-detail-2215549/novotel-kayseri/) | 63.6 | 100,297원 | 참고용(날짜 미반영) | 미확인 | 68% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=2215549&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Novotel+Kayseri&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 6 | [X Mountain Lodge Erciyes](https://www.trip.com/hotels/hacilar-1-hotel-detail-21851412/amalia-hotel-all-inclusive/) (특별 경험) | 63.6 | 154,091원 | 참고용(날짜 미반영) | 미확인 | 52% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=21851412&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=X+Mountain+Lodge+Erciyes&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 7 | [Four Mansions Hotel](https://www.trip.com/hotels/kayseri-hotel-detail-109050776/four-mansions-hotel/) | 62.9 | 92,379원 | 참고용(날짜 미반영) | 미확인 | 64% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=109050776&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Four+Mansions+Hotel&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 8 | [Radisson Blu Hotel, Mount Erciyes](https://www.trip.com/hotels/hisarcik-erciyes-mahallesi-hotel-detail-83333300/radisson-blu-hotel-mount-erciyes/) (특별 경험) | 61.2 | 407,665원 | 참고용(날짜 미반영) | 미확인 | 62% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=83333300&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Radisson+Blu+Hotel%2C+Mount+Erciyes&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 9 | [KAF MOUNT ERCİYES](https://www.trip.com/hotels/hacilar-1-hotel-detail-126844896/kaf-mount-erciyes/) | 60.6 | 미확인 | 미확인 | 미확인 | 37% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=126844896&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=KAF+MOUNT+ERC%C4%B0YES&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 10 | [LİV HOTELS ERCİYES](https://www.trip.com/hotels/hisarcik-erciyes-mahallesi-hotel-detail-125760917/liv-hotels-erciyes/) | 55.5 | 미확인 | 미확인 | 미확인 | 42% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=125760917&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=L%C4%B0V+HOTELS+ERC%C4%B0YES&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |

아래는 잠정 1·2순위와 특별 경험 후보 상세입니다(예약 가능 미확인).

### Zümrüt Palas Otel

- 평점: 원점수 8.40/10 → 베이지안 보정 8.48/10 (후기 38건, trip.com)
- 다른 플랫폼 교차 확인(점수 계산 미반영): etstur.com 8.7/10 (후기 수 미확인) — 검색 결과 요약에 나온 값(2026-12-04, 페이지 직접 열람 아님·미검증) https://www.etstur.com/Zumrut-Palas-Otel
- 다른 플랫폼 교차 확인(점수 계산 미반영): ucuzabilet.com 8.6/10 (후기 175건) — 검색 결과 요약에 나온 값(2026-12-04, 페이지 직접 열람 아님·미검증) https://www.ucuzabilet.com/otel/Zumrut-Palas-Otel
- 다른 플랫폼 교차 확인(점수 계산 미반영): j2ski.com 9.1/10 (후기 52건) — 검색 결과 요약에 나온 값(2026-12-04, 페이지 직접 열람 아님·미검증) https://au.j2ski.com/ski_hotels/Turkey/Erciyes/Zumrut_Palas_Otel.html
- 읽은 후기: 6건 (2025-12-04 ~ 2026-12-04), 겨울 후기 1건

| 항목 | 점수/배점 | 세부 근거 |
|---|---|---|
| 가격 대비 성능 | 10.3/15 | 가격 수준 4.4 (참고가 1박 53,039원 × 보정 1.55 = 추정 82,423원); 숨은 비용 2.5 (정보 없음 — 추가 비용 정보 없음) |
| 후기(평점·후기 수) | 6.2/10 | 평점(베이지안) 3.5 (베이지안 평점 8.48/10 (원점수 8.40, 후기 38건)); 후기 수 2.6 (후기 38건(trip.com)) |
| 청결 | 6.2/9 | 객실 청결 3.4 (긍정 1 · 부정 0 · 플랫폼 cleanliness 8.44/10(보정)); 침구 청결 3.5 (긍정 0 · 부정 0 · 플랫폼 cleanliness 8.44/10(보정)); 욕실 청결 3.5 (긍정 0 · 부정 0 · 플랫폼 cleanliness 8.44/10(보정)); 냄새·곰팡이 3.5 (긍정 0 · 부정 0 · 플랫폼 cleanliness 8.44/10(보정)); 벌레·빈대 3.5 (긍정 0 · 부정 0 · 플랫폼 cleanliness 8.44/10(보정)) |
| 소음·방음 | 2.0/4 | 도로 소음 2.5 (정보 없음(언급 0건)); 옆방·복도 소음 2.5 (정보 없음(언급 0건)); 주변 업소 소음 2.5 (정보 없음(언급 0건)); 새벽 소음 2.5 (정보 없음(언급 0건)) |
| 침대·수면 | 3.5/7 | 매트리스 2.5 (정보 없음(언급 0건)); 베개·이불 2.5 (정보 없음(언급 0건)); 침대 크기 2.5 (정보 없음(언급 0건)); 실내 온도 2.5 (정보 없음(언급 0건)); 채광·암막 2.5 (정보 없음(언급 0건)) |
| 난방·온수·욕실 | 4.0/8 | 난방 2.5 (정보 없음(언급 0건)); 수압 2.5 (정보 없음(언급 0건)); 온수 지속 2.5 (정보 없음(언급 0건)); 배수 2.5 (정보 없음(언급 0건)); 전용 욕실 2.5 (정보 없음 — 정보 없음) |
| 위치·이동 | 20.6/25 | 핵심 지점 거리 4.8 (에르지예스 스키 리프트(곤돌라·체어리프트 탑승장)까지 190m); 리프트 접근 방식 4.0 (리프트까지 도보); 눈길 접근성 3.0 (완만한 경사·제설 보통); 공항 이동 4.7 (공항까지 약 40분(렌터카, 카이세리 공항→테키르 게이트(문화관광부 안내 40분, skiresort.info 약 34분))) |
| 주차 | 6.3/9 | 주차 유형 5.0 (무료 자체 주차); 주차 도보 거리 2.5 (정보 없음 — 정보 없음); 주차 1박 요금 5.0 (1박 0원); 주차 예약 필요 2.5 (정보 없음 — 정보 없음); 겨울 진입로 2.5 (정보 없음 — 정보 없음) |
| 직원·체크인 | 3.0/4 | 친절·응대 4.0 (긍정 7 · 부정 0 · 플랫폼 service 8.52/10(보정)); 늦은 체크인 5.0 (24시간 프런트); 짐 보관 2.5 (정보 없음 — 정보 없음); 문제 해결 3.5 (긍정 1 · 부정 0 · 플랫폼 service 8.52/10(보정)) |
| 부대시설·조식 | 5.0/7 | 스키 보관실 5.0 (스키 보관실·락커 있음); 조식 1.7 (긍정 0 · 부정 1 — 조식 불포함·미제공 표시(etstur·obilet 숙소 안내, 검색 요약)); 와이파이 2.5 (정보 없음(언급 0건)); 엘리베이터 5.0 (엘리베이터 있음) |
| 취소 정책 | 1.0/2 | 무료 취소 기한 2.5 (정보 없음 — 정보 없음) |
| **합계** | **68.1/100** | 근거 충족률 59% |

- 객실 유형(숙소 소개 페이지 기준, 예약 옵션 아님): 침대 2개 객실 5종 — Standard Room(1 Double bed and 1 Single bed); Standard Suite Room(Bedroom 1:1 Double bed and 1 Single bed ● Living Room:1 Sofa bed); Quadruple Room(2 Single bed and 1 Double bed); Roof Standard Room(1 Double bed and 1 Single bed)
- 뷰(점수 미반영, 참고): 테키르 게이트 바로 맞은편, 슬로프까지 약 150m(검색 요약). 일부 사이트: 커플 투숙 시 혼인 증명 요구 — 남성 2인 동성 투숙객과는 무관하나 보수적 운영
- 경고: 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요; 근거 충족률 59% < 60% — 최종 추천 제외
- 날짜 넣어 직접 확인할 링크: [Trip.com](https://www.trip.com/hotels/detail/?hotelId=84707965&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Z%C3%BCmr%C3%BCt+Palas+Otel&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW)

<details><summary>숙소에 보낼 영어 문의문</summary>

```
Subject: Room question – 30 December 2026 to 31 December 2026, 2 adults, 1 room

Hello Zümrüt Palas Otel team,

We are two adults planning to stay from 30 December 2026 to 31 December 2026 (1 night(s), 1 room). Before booking, could you please confirm the following?

1. Can you guarantee two separate beds (for example 2 single beds, or 1 double + 1 single) for our booking? A sofa bed or extra bed would not work for us. Which room type should we book to be sure?
2. What is the total price for these dates, including all taxes, city tax and fees?
3. We will have a rental car. Where can we park (on site or nearby), how far is it on foot, how much per night, and do we need to reserve? Is the access road steep or narrow in snow?
4. Can we leave our luggage at the hotel after check-out until the evening?

Thank you very much. We look forward to your reply.
Best regards
```

</details>

### Radisson Blu Hotel, Kayseri

- 평점: 원점수 9.70/10 → 베이지안 보정 9.26/10 (후기 82건, trip.com)
- 읽은 후기: 10건 (2025-12-04 ~ 2026-12-04), 겨울 후기 0건

| 항목 | 점수/배점 | 세부 근거 |
|---|---|---|
| 가격 대비 성능 | 7.3/15 | 가격 수준 2.4 (참고가 1박 122,732원 × 보정 1.55 = 추정 190,726원); 숨은 비용 2.5 (정보 없음 — 추가 비용 정보 없음) |
| 후기(평점·후기 수) | 7.9/10 | 평점(베이지안) 4.7 (베이지안 평점 9.26/10 (원점수 9.70, 후기 82건)); 후기 수 3.2 (후기 82건(trip.com)) |
| 청결 | 8.2/9 | 객실 청결 4.4 (긍정 4 · 부정 0 · 플랫폼 cleanliness 9.20/10(보정)); 침구 청결 4.6 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.20/10(보정)); 욕실 청결 4.6 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.20/10(보정)); 냄새·곰팡이 4.6 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.20/10(보정)); 벌레·빈대 4.6 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.20/10(보정)) |
| 소음·방음 | 2.0/4 | 도로 소음 2.5 (정보 없음(언급 0건)); 옆방·복도 소음 2.5 (정보 없음(언급 0건)); 주변 업소 소음 2.5 (정보 없음(언급 0건)); 새벽 소음 2.5 (정보 없음(언급 0건)) |
| 침대·수면 | 3.5/7 | 매트리스 2.5 (정보 없음(언급 0건)); 베개·이불 2.5 (정보 없음(언급 0건)); 침대 크기 2.5 (정보 없음(언급 0건)); 실내 온도 2.5 (정보 없음(언급 0건)); 채광·암막 2.5 (정보 없음(언급 0건)) |
| 난방·온수·욕실 | 4.0/8 | 난방 2.5 (정보 없음(언급 0건)); 수압 2.5 (정보 없음(언급 0건)); 온수 지속 2.5 (정보 없음(언급 0건)); 배수 2.5 (정보 없음(언급 0건)); 전용 욕실 2.5 (정보 없음 — 정보 없음) |
| 위치·이동 | 14.4/25 | 핵심 지점 거리 0.5 (에르지예스 스키 리프트(곤돌라·체어리프트 탑승장)까지 21,446m); 리프트 접근 방식 3.0 (숙소 셔틀로 리프트 이동); 눈길 접근성 3.0 (완만한 경사·제설 보통); 공항 이동 5.0 (공항까지 약 15분(렌터카, 시내→카이세리 공항 EST(공항이 시내 북쪽 약 5~10km))) |
| 주차 | 8.1/9 | 주차 유형 5.0 (무료 자체 주차); 주차 도보 거리 5.0 (주차 위치까지 도보 0m); 주차 1박 요금 5.0 (1박 0원); 주차 예약 필요 5.0 (예약 불필요); 겨울 진입로 2.5 (정보 없음 — 정보 없음) |
| 직원·체크인 | 3.9/4 | 친절·응대 4.6 (긍정 8 · 부정 0 · 플랫폼 service 9.32/10(보정)); 늦은 체크인 5.0 (24시간 프런트); 짐 보관 5.0 (짐 보관 가능); 문제 해결 4.7 (긍정 0 · 부정 0 · 플랫폼 service 9.32/10(보정)) |
| 부대시설·조식 | 6.2/7 | 스키 보관실 5.0 (스키 보관실·락커 있음); 조식 4.4 (긍정 6 · 부정 0); 와이파이 3.3 (긍정 1 · 부정 0); 엘리베이터 5.0 (엘리베이터 있음) |
| 취소 정책 | 1.0/2 | 무료 취소 기한 2.5 (정보 없음 — 정보 없음) |
| **합계** | **66.4/100** | 근거 충족률 65% |

- 객실 유형(숙소 소개 페이지 기준, 예약 옵션 아님): 침대 2개 객실 안 보임
- 경고: 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인; 트윈(침대 2개) 객실 유형이 보이지 않음 — 침대 1개 객실만 있을 수 있음; 참고가 보정 추정 1박 190,726원 → 날짜 가격은 예산 초과 가능성
- 날짜 넣어 직접 확인할 링크: [Trip.com](https://www.trip.com/hotels/detail/?hotelId=3457147&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Radisson+Blu+Hotel%2C+Kayseri&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW)

<details><summary>숙소에 보낼 영어 문의문</summary>

```
Subject: Room question – 30 December 2026 to 31 December 2026, 2 adults, 1 room

Hello Radisson Blu Hotel, Kayseri team,

We are two adults planning to stay from 30 December 2026 to 31 December 2026 (1 night(s), 1 room). Before booking, could you please confirm the following?

1. Can you guarantee two separate beds (for example 2 single beds, or 1 double + 1 single) for our booking? A sofa bed or extra bed would not work for us. Which room type should we book to be sure?
2. What is the total price for these dates, including all taxes, city tax and fees?
3. We will have a rental car. Where can we park (on site or nearby), how far is it on foot, how much per night, and do we need to reserve? Is the access road steep or narrow in snow?

Thank you very much. We look forward to your reply.
Best regards
```

</details>

### X Mountain Lodge Erciyes

- 평점: 원점수 8.40/10 → 베이지안 보정 8.51/10 (후기 12건, trip.com)
- 읽은 후기: 0건 (2025-12-04 ~ 2026-12-04), 겨울 후기 0건

| 항목 | 점수/배점 | 세부 근거 |
|---|---|---|
| 가격 대비 성능 | 6.2/15 | 가격 수준 1.7 (참고가 1박 154,091원 × 보정 1.55 = 추정 239,457원); 숨은 비용 2.5 (정보 없음 — 추가 비용 정보 없음) |
| 후기(평점·후기 수) | 5.2/10 | 평점(베이지안) 3.6 (베이지안 평점 8.51/10 (원점수 8.40, 후기 12건)); 후기 수 1.6 (후기 12건(trip.com)) |
| 청결 | 6.5/9 | 객실 청결 3.6 (긍정 0 · 부정 0 · 플랫폼 cleanliness 8.51/10(보정)); 침구 청결 3.6 (긍정 0 · 부정 0 · 플랫폼 cleanliness 8.51/10(보정)); 욕실 청결 3.6 (긍정 0 · 부정 0 · 플랫폼 cleanliness 8.51/10(보정)); 냄새·곰팡이 3.6 (긍정 0 · 부정 0 · 플랫폼 cleanliness 8.51/10(보정)); 벌레·빈대 3.6 (긍정 0 · 부정 0 · 플랫폼 cleanliness 8.51/10(보정)) |
| 소음·방음 | 2.0/4 | 도로 소음 2.5 (정보 없음(언급 0건)); 옆방·복도 소음 2.5 (정보 없음(언급 0건)); 주변 업소 소음 2.5 (정보 없음(언급 0건)); 새벽 소음 2.5 (정보 없음(언급 0건)) |
| 침대·수면 | 3.5/7 | 매트리스 2.5 (정보 없음(언급 0건)); 베개·이불 2.5 (정보 없음(언급 0건)); 침대 크기 2.5 (정보 없음(언급 0건)); 실내 온도 2.5 (정보 없음(언급 0건)); 채광·암막 2.5 (정보 없음(언급 0건)) |
| 난방·온수·욕실 | 4.0/8 | 난방 2.5 (정보 없음(언급 0건)); 수압 2.5 (정보 없음(언급 0건)); 온수 지속 2.5 (정보 없음(언급 0건)); 배수 2.5 (정보 없음(언급 0건)); 전용 욕실 2.5 (정보 없음 — 정보 없음) |
| 위치·이동 | 19.3/25 | 핵심 지점 거리 4.1 (에르지예스 스키 리프트(곤돌라·체어리프트 탑승장)까지 380m); 리프트 접근 방식 4.0 (리프트까지 도보); 눈길 접근성 2.5 (정보 없음 — 정보 없음); 공항 이동 4.8 (공항까지 약 35분(렌터카, 하즐라르(Hacılar) 쪽 접근 EST — 공항과 직선거리가 테키르보다 짧음. 도로 정보 부족)) |
| 주차 | 8.1/9 | 주차 유형 5.0 (무료 자체 주차); 주차 도보 거리 5.0 (주차 위치까지 도보 0m); 주차 1박 요금 5.0 (1박 0원); 주차 예약 필요 5.0 (예약 불필요); 겨울 진입로 2.5 (정보 없음 — 정보 없음) |
| 직원·체크인 | 3.4/4 | 친절·응대 3.6 (긍정 0 · 부정 0 · 플랫폼 service 8.51/10(보정)); 늦은 체크인 5.0 (24시간 프런트); 짐 보관 5.0 (짐 보관 가능); 문제 해결 3.6 (긍정 0 · 부정 0 · 플랫폼 service 8.51/10(보정)) |
| 부대시설·조식 | 4.4/7 | 스키 보관실 5.0 (스키 보관실·락커 있음); 조식 2.5 (정보 없음(언급 0건)); 와이파이 2.5 (정보 없음(언급 0건)); 엘리베이터 2.5 (정보 없음 — 정보 없음) |
| 취소 정책 | 1.0/2 | 무료 취소 기한 2.5 (정보 없음 — 정보 없음) |
| **합계** | **63.6/100** | 근거 충족률 52% |

- 객실 유형(숙소 소개 페이지 기준, 예약 옵션 아님): 침대 2개 객실 1종 — Junior Deluxe Room(1 Double bed and 1 Single bed)
- **특별 경험**: 전통 하맘 — 하즐라르 쪽 산장형 숙소 — 시설 목록에 하맘·사우나
  - 근거: Trip.com 시설 목록: Turkish bath (hammam), Sauna — 후기로 확인된 이용 경험은 없음(최근 12개월 후기 0건)
  - 추가 금액으로 얻는 것: 하맘·사우나(시설 목록 기준). 후기 근거가 없어 확인 필요
- 경고: 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요; 근거 충족률 52% < 60% — 최종 추천 제외
- 날짜 넣어 직접 확인할 링크: [Trip.com](https://www.trip.com/hotels/detail/?hotelId=21851412&checkIn=2026-12-30&checkOut=2026-12-31&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=X+Mountain+Lodge+Erciyes&checkin=2026-12-30&checkout=2026-12-31&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW)

<details><summary>숙소에 보낼 영어 문의문</summary>

```
Subject: Room question – 30 December 2026 to 31 December 2026, 2 adults, 1 room

Hello X Mountain Lodge Erciyes team,

We are two adults planning to stay from 30 December 2026 to 31 December 2026 (1 night(s), 1 room). Before booking, could you please confirm the following?

1. Can you guarantee two separate beds (for example 2 single beds, or 1 double + 1 single) for our booking? A sofa bed or extra bed would not work for us. Which room type should we book to be sure?
2. What is the total price for these dates, including all taxes, city tax and fees?
3. We will have a rental car. Where can we park (on site or nearby), how far is it on foot, how much per night, and do we need to reserve? Is the access road steep or narrow in snow?
4. How far is the hotel from the nearest ski lift, and is there a shuttle? Are the access roads cleared of snow, or will we need snow chains?

Thank you very much. We look forward to your reply.
Best regards
```

</details>

### 전체 평가표

| 숙소 | 상태 | 총점 | 1박(원) | 가격 근거 | 침대 | 근거 충족률 | 탈락·경고 |
|---|---|---|---|---|---|---|---|
| [Four Mansions Hotel](https://www.trip.com/hotels/kayseri-hotel-detail-109050776/four-mansions-hotel/) | 통과 | 62.9 | 92,379원 | 참고용(날짜 미반영) | 미확인 | 64% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Holiday Inn KAYSERI - DUVENONU by IHG](https://www.trip.com/hotels/kayseri-hotel-detail-8991817/holiday-inn-kayseri-duvenonu-by-ihg/) | 통과 | 64.1 | 117,453원 | 참고용(날짜 미반영) | 미확인 | 65% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [KAF MOUNT ERCİYES](https://www.trip.com/hotels/hacilar-1-hotel-detail-126844896/kaf-mount-erciyes/) | 통과(근거 부족) | 60.6 | 미확인 | 미확인 | 미확인 | 37% | 가격 미확인 — 예산 필터 적용 불가; 해당 날짜 재고 미확인; 주차 정보 미확인 |
| [LİV HOTELS ERCİYES](https://www.trip.com/hotels/hisarcik-erciyes-mahallesi-hotel-detail-125760917/liv-hotels-erciyes/) | 통과(근거 부족) | 55.5 | 미확인 | 미확인 | 미확인 | 42% | 가격 미확인 — 예산 필터 적용 불가; 해당 날짜 재고 미확인; 주차 정보 미확인 |
| [Novotel Kayseri](https://www.trip.com/hotels/kayseri-hotel-detail-2215549/novotel-kayseri/) | 통과 | 63.6 | 100,297원 | 참고용(날짜 미반영) | 미확인 | 68% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Radisson Blu Hotel, Kayseri](https://www.trip.com/hotels/kayseri-hotel-detail-3457147/radisson-blu-hotel-kayseri/) | 통과 | 66.4 | 122,732원 | 참고용(날짜 미반영) | 미확인 | 65% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Radisson Blu Hotel, Mount Erciyes](https://www.trip.com/hotels/hisarcik-erciyes-mahallesi-hotel-detail-83333300/radisson-blu-hotel-mount-erciyes/) | 특별 예외 | 61.2 | 407,665원 | 참고용(날짜 미반영) | 미확인 | 62% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Wyndham Grand Kayseri](https://www.trip.com/hotels/kayseri-hotel-detail-2254111/wyndham-grand-kayseri/) | 통과 | 64.7 | 83,141원 | 참고용(날짜 미반영) | 미확인 | 67% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [X Mountain Lodge Erciyes](https://www.trip.com/hotels/hacilar-1-hotel-detail-21851412/amalia-hotel-all-inclusive/) | 특별 예외 | 63.6 | 154,091원 | 참고용(날짜 미반영) | 미확인 | 52% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Zümrüt Palas Otel](https://www.trip.com/hotels/hisarcik-erciyes-mahallesi-hotel-detail-84707965/zmrt-palas-otel/) | 통과(근거 부족) | 68.1 | 53,039원 | 참고용(날짜 미반영) | 미확인 | 59% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |

<details><summary>수집한 후보 20곳 (심층 평가 전 목록)</summary>

| 숙소 | 지역 | 평점(플랫폼, 후기 수) | 참고 가격 | 심층 평가 | 메모 |
|---|---|---|---|---|---|
| Four Mansions Hotel | Kayseri 시내 | 9.5 (trip.com, 108건) | USD 70 참고가 | 예 |  |
| Holiday Inn KAYSERI - DUVENONU by IHG | Kayseri 시내 | 9.3 (trip.com, 62건) | USD 89 참고가 | 예 |  |
| KAF MOUNT ERCİYES | Erciyes Hacılar | 8.0 (trip.com, 1건) | 미확인 | 예 |  |
| LİV HOTELS ERCİYES | Erciyes Tekir | 6.1 (trip.com, 3건) | 미확인 | 예 |  |
| Novotel Kayseri | Kayseri 시내 | 8.7 (trip.com, 71건) | USD 76 참고가 | 예 |  |
| Radisson Blu Hotel, Kayseri | Kayseri 시내 | 9.7 (trip.com, 82건) | USD 93 참고가 | 예 |  |
| Radisson Blu Hotel, Mount Erciyes | Erciyes Tekir | 8.5 (trip.com, 64건) | KRW 407,665 참고가 | 예 |  |
| Wyndham Grand Kayseri | Kayseri 시내 | 8.8 (trip.com, 129건) | USD 63 참고가 | 예 |  |
| X Mountain Lodge Erciyes | Erciyes Hacılar | 8.4 (trip.com, 12건) | KRW 154,091 참고가 | 예 |  |
| Zümrüt Palas Otel | Erciyes Tekir | 8.4 (trip.com, 38건) | KRW 53,039 참고가 | 예 |  |
| Megasaray Mount Erciyes | Erciyes | 미확인 | 미확인 | 아니오 | Trip.com 페이지에 숙소 데이터가 없어 추출 실패 |
| Prime Inn City | Kayseri 시내 | 9.1 (trip.com) | 미확인 | 아니오 | 시간 제약으로 심층 평가 안 함 |
| Büpa delüxe hotel | Kayseri 시내 | 9.2 (trip.com) | 미확인 | 아니오 | 후기 수 미확인 |
| Dedeman Kayseri | Kayseri 시내 | 8.6 (trip.com) | 미확인 | 아니오 | 시간 제약으로 심층 평가 안 함 |
| Bupa Hotel | Kayseri 시내 | 8.2 (trip.com) | 미확인 | 아니오 |  |
| Fier Life Center | Kayseri 시내 | 8.0 (trip.com) | 미확인 | 아니오 |  |
| Ibis Kayseri | Kayseri 시내 | 7.8 (trip.com) | 미확인 | 아니오 | 평점 7점대 |
| Camlica Hotel | Kayseri 시내 | 7.7 (trip.com) | 미확인 | 아니오 | 평점 7점대 |
| Atalay Hotel | Kayseri 시내 | 6 (trip.com) | 미확인 | 아니오 | 평점 낮음 |
| Talaslioglu Hotel | Kayseri 시내 | 5.9 (trip.com) | 미확인 | 아니오 | 평점 낮음 |

</details>

## 구간 D — 이스탄불 2차(연말) (2026-12-31 → 2027-01-02, 2박)

- 지역: 카라쾨이·갈라타 등 탁심 광장에서 조금 떨어진 곳(사용자 요청 2026-12-04). SAW 도착 추정, 1/2 21:55 IST 출국 · 렌터카: 없음 · 배점: city
- 후보 수집 46곳 → 심층 평가 24곳 → 탈락 11곳
- 사용자 요청으로 탁심 광장 1km 이내는 탈락, 카라쾨이·갈라타·시시하네·토파네 등 밖의 지역(라렐리·시실리 등)도 추천에서 뺐습니다(config의 area_rule).
- 카라쾨이·갈라타 후보 23곳을 모아 14곳을 심층 평가했습니다. 가격은 모두 Trip.com 참고가(날짜 미반영)입니다.
- 새해 전야 소음은 지역 기준 판단(EST)입니다. 갈라타 다리·카라쾨이 해안은 새해 야경 관람 인파가 생길 수 있고, 골목 안쪽은 비교적 조용한 편으로 봤습니다.
- 공항 이동은 M2 시시하네역 → 가이레테페 → M11 기준 약 60~68분(EST). 갈라타 언덕은 경사가 심해 짐 끌기가 힘듭니다(언덕 지표).
- 12/31 SAW 도착(추정) → 카라쾨이까지 택시 약 60~90분(교통 상황에 따라, EST). 1/2 21:55 IST 출국 → 체크아웃 후 짐 보관 필요.

### 추천: 기준을 통과한 숙소가 없습니다

**추천 2곳을 채우지 못했습니다.** 기준 미달 숙소로 채우지 않았습니다. 완화 방법:
- 근거 충족률 미달 후보: Center Port Hotel Karakoy(52%), Fama Karaköy(59%), Galata Guest Teori(50%), Galata Rasso Hotel(59%), Galata Times Hotel(56%), Hotel des Arts Galata(56%), The Tram Karakoy(52%), World House Boutique Hotel Galata(56%) — 후기·사실 정보를 더 모으면 추천 대상이 됩니다.
- 예약 가능 여부 미확인 후보: Walton Hotels Galata, Nabu Hotel, Meroddi Barnathan Hotel, 10 Karakoy Istanbul, Galatahan Hotel Istanbul Karakoy — 날짜를 넣어 예약 가능·가격·침대 문구를 확인하면 추천 대상이 됩니다.

근거 충족률이 60%에 못 미쳐 추천에서 뺀 상위 후보(참고용 — 아래 '부족한 근거'를 확인하면 추천 대상이 될 수 있음):

| 숙소 | 총점 | 1박(원) | 가격 근거 | 충족률 | 부족한 근거(배점 큰 순) | 날짜 가격 확인 |
|---|---|---|---|---|---|---|
| [World House Boutique Hotel Galata](https://www.trip.com/hotels/istanbul-hotel-detail-68261094/world-house-boutique-hotel-galata/) | 68.5 | 131,970원 | 참고용(날짜 미반영) | 56% | 가격 대비 성능: 숨은 비용; 소음·방음: 도로 소음·옆방·복도 소음·주변 업소 소음·새벽 소음; 침대·수면: 매트리스·베개·이불·침대 크기·채광·암막; 청결: 침구 청결·욕실 청결·냄새·곰팡이·벌레·빈대 | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=68261094&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=World+House+Boutique+Hotel+Galata&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| [Galata Times Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-38425752/galata-times-boutique-hotel/) | 68.4 | 108,215원 | 참고용(날짜 미반영) | 56% | 가격 대비 성능: 숨은 비용; 소음·방음: 도로 소음·옆방·복도 소음·주변 업소 소음·새벽 소음; 침대·수면: 매트리스·베개·이불·침대 크기·실내 온도; 난방·온수·욕실: 난방·수압·온수 지속 | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=38425752&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Galata+Times+Hotel&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| [Hotel des Arts Galata](https://www.trip.com/hotels/istanbul-hotel-detail-47591530/hotel-des-arts-istanbul/) | 68.0 | 80,502원 | 참고용(날짜 미반영) | 56% | 가격 대비 성능: 숨은 비용; 난방·온수·욕실: 난방·수압·온수 지속·배수·전용 욕실; 청결: 침구 청결·욕실 청결·냄새·곰팡이·벌레·빈대; 침대·수면: 베개·이불·침대 크기·채광·암막 | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=47591530&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Hotel+des+Arts+Galata&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |

### 날짜 조회 대상 — 예약 가능 확인 전 잠정 순위

이 날짜에 예약 가능한지 아직 확인하지 못한 후보를 총점 순으로 보여줍니다. 날짜를 넣어 예약 가능·가격·침대 문구를 확인하고(근거 충족률 60% 이상이면) 추천으로 올라갑니다. 충족률 미달 후보도 날짜 조회 때 평점·후기가 더 채워지므로 함께 조회합니다.

| 잠정 | 숙소 | 총점 | 1박(원) | 가격 근거 | 침대 | 충족률 | 날짜 넣어 확인 |
|---|---|---|---|---|---|---|---|
| 1 | [Walton Hotels Galata](https://www.trip.com/hotels/istanbul-hotel-detail-4971192/walton-hotels-galata/) | 71.9 | 43,550원 | 참고용(날짜 미반영) | 미확인 | 65% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=4971192&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Walton+Hotels+Galata&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 2 | [World House Boutique Hotel Galata](https://www.trip.com/hotels/istanbul-hotel-detail-68261094/world-house-boutique-hotel-galata/) | 68.5 | 131,970원 | 참고용(날짜 미반영) | 미확인 | 56% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=68261094&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=World+House+Boutique+Hotel+Galata&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 3 | [Galata Times Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-38425752/galata-times-boutique-hotel/) | 68.4 | 108,215원 | 참고용(날짜 미반영) | 미확인 | 56% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=38425752&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Galata+Times+Hotel&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 4 | [Hotel des Arts Galata](https://www.trip.com/hotels/istanbul-hotel-detail-47591530/hotel-des-arts-istanbul/) | 68.0 | 80,502원 | 참고용(날짜 미반영) | 미확인 | 56% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=47591530&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Hotel+des+Arts+Galata&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 5 | [Nabu Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-9032226/nabu-hotel/) | 67.4 | 92,379원 | 참고용(날짜 미반영) | 미확인 | 60% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=9032226&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Nabu+Hotel&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 6 | [Meroddi Barnathan Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-92672715/meroddi-barnathan-hotel/) | 66.6 | 114,814원 | 참고용(날짜 미반영) | 미확인 | 65% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=92672715&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Meroddi+Barnathan+Hotel&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 7 | [Fama Karaköy](https://www.trip.com/hotels/istanbul-hotel-detail-81136764/fama-karaky/) | 66.5 | 93,699원 | 참고용(날짜 미반영) | 미확인 | 59% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=81136764&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Fama+Karak%C3%B6y&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 8 | [Center Port Hotel Karakoy](https://www.trip.com/hotels/istanbul-hotel-detail-126893100/center-port-hotel-karakoy/) | 66.3 | 85,781원 | 참고용(날짜 미반영) | 미확인 | 52% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=126893100&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Center+Port+Hotel+Karakoy&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 9 | [10 Karakoy Istanbul](https://www.trip.com/hotels/istanbul-hotel-detail-2945907/10-karakoy-istanbul/) | 66.0 | 125,372원 | 참고용(날짜 미반영) | 미확인 | 61% | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=2945907&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=10+Karakoy+Istanbul&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |
| 10 | [Galata Rasso Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-96211325/galata-rasso-hotel/) | 65.9 | 63,346원 | 참고용(날짜 미반영) | 미확인 | 59% ⚠ | [Trip.com](https://www.trip.com/hotels/detail/?hotelId=96211325&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Galata+Rasso+Hotel&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW) |

아래는 잠정 1·2순위 상세입니다(예약 가능 미확인).

### Walton Hotels Galata

- 평점: 원점수 9.10/10 → 베이지안 보정 9.08/10 (후기 115건, trip.com)
- 읽은 후기: 22건 (2025-12-04 ~ 2026-12-04), 겨울 후기 3건

| 항목 | 점수/배점 | 세부 근거 |
|---|---|---|
| 가격 대비 성능 | 23.1/30 | 가격 수준 4.6 (참고가 1박 43,550원 × 보정 1.55 = 추정 67,677원); 평판 품질(베이지안 평점) 4.4 (베이지안 평점 9.08/10 (원점수 9.10, 후기 115건)); 숨은 비용 2.5 (정보 없음 — 추가 비용 정보 없음) |
| 청결 | 13.2/15 | 객실 청결 4.4 (긍정 5 · 부정 0 · 플랫폼 cleanliness 9.15/10(보정)); 침구 청결 4.1 (긍정 2 · 부정 0 · 플랫폼 cleanliness 9.15/10(보정)); 욕실 청결 4.5 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.15/10(보정)); 냄새·곰팡이 4.5 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.15/10(보정)); 벌레·빈대 4.5 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.15/10(보정)) |
| 소음·방음 | 5.6/10 | 도로 소음 2.8 (긍정 4 · 부정 3); 옆방·복도 소음 2.5 (정보 없음(언급 0건)); 주변 업소 소음 2.5 (정보 없음(언급 0건)); 새벽 소음 3.3 (긍정 1 · 부정 0); 12/31 밤 소음 3.0 (갈라타 탑 149m — 새해 밤 관광객 인파 가능 · 탁심 광장 직선 1,657m. 근거: istanbul.com 'New Year's Eve in Istanbul'(갈라타 다리·카라쾨이 해안은 새해 야경 관람 지점), In Your Pocket 'New Year's Eve in Istanbul 2026'(탁심은 대규모 인파·경찰 통제)) |
| 침대·수면 | 6.2/10 | 매트리스 4.6 (긍정 10 · 부정 0); 베개·이불 3.3 (긍정 1 · 부정 0); 침대 크기 2.5 (정보 없음(언급 0건)); 실내 온도 2.5 (정보 없음(언급 0건)); 채광·암막 2.5 (정보 없음(언급 0건)) |
| 난방·온수·욕실 | 5.0/10 | 난방 2.5 (정보 없음(언급 0건)); 수압 1.7 (긍정 0 · 부정 1); 온수 지속 3.3 (긍정 1 · 부정 0); 배수 2.5 (정보 없음(언급 0건)); 전용 욕실 2.5 (정보 없음 — 정보 없음) |
| 위치·이동 | 11.3/15 | 대중교통 4.2 (철도역까지 도보 9분); 공항 이동 3.9 (공항까지 약 61분(도보 약 4분(시시하네역까지 직선 232m, 언덕) + 지하철 M2→가이레테페→M11 약 57분 EST)); 주변 식당·마트 4.7 (긍정 12 · 부정 0 · 플랫폼 location 9.29/10(보정)); 언덕·계단 1.0 (긍정 0 · 부정 3); 선호 지역 적합도 5.0 (선호 지역(카라쾨이·갈라타·시시하네·토파네 등) · 탁심 광장에서 직선 1,657m) |
| 직원·체크인 | 4.5/5 | 친절·응대 3.8 (긍정 3 · 부정 1 · 플랫폼 service 9.01/10(보정)); 늦은 체크인 5.0 (24시간 프런트); 짐 보관 5.0 (짐 보관 가능); 문제 해결 4.3 (긍정 0 · 부정 0 · 플랫폼 service 9.01/10(보정)) |
| 부대시설·조식 | 2.0/3 | 조식 3.3 (긍정 7 · 부정 3); 와이파이 2.5 (정보 없음(언급 0건)); 콘센트 2.5 (정보 없음(언급 0건)); 엘리베이터 5.0 (엘리베이터 있음) |
| 취소 정책 | 1.0/2 | 무료 취소 기한 2.5 (정보 없음 — 정보 없음) |
| **합계** | **71.9/100** | 근거 충족률 65% |

- 객실 유형(숙소 소개 페이지 기준, 예약 옵션 아님): 침대 2개 객실 2종 — Family Connecting (No Window)(2 Queen bed); Deluxe Double Bed Room(Extra Bed)(1 Queen bed and 1 Single bed)
- 경고: 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인; 최근 후기 단발 문제(자동 탐지): 안전 문제 1건; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요
- 날짜 넣어 직접 확인할 링크: [Trip.com](https://www.trip.com/hotels/detail/?hotelId=4971192&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=Walton+Hotels+Galata&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW)

<details><summary>숙소에 보낼 영어 문의문</summary>

```
Subject: Room question – 31 December 2026 to 02 January 2027, 2 adults, 1 room

Hello Walton Hotels Galata team,

We are two adults planning to stay from 31 December 2026 to 02 January 2027 (2 night(s), 1 room). Before booking, could you please confirm the following?

1. Can you guarantee two separate beds (for example 2 single beds, or 1 double + 1 single) for our booking? A sofa bed or extra bed would not work for us. Which room type should we book to be sure?
2. What is the total price for these dates, including all taxes, city tax and fees?
3. Is there a mandatory New Year's Eve gala dinner or any extra charge for the night of 31 December? How noisy is the area around the hotel on New Year's Eve?

Thank you very much. We look forward to your reply.
Best regards
```

</details>

### World House Boutique Hotel Galata

- 평점: 원점수 9.50/10 → 베이지안 보정 9.35/10 (후기 105건, trip.com)
- 읽은 후기: 6건 (2025-12-04 ~ 2026-12-04), 겨울 후기 1건

| 항목 | 점수/배점 | 세부 근거 |
|---|---|---|
| 가격 대비 성능 | 18.9/30 | 가격 수준 2.2 (참고가 1박 131,970원 × 보정 1.55 = 추정 205,081원); 평판 품질(베이지안 평점) 4.8 (베이지안 평점 9.35/10 (원점수 9.50, 후기 105건)); 숨은 비용 2.5 (정보 없음 — 추가 비용 정보 없음) |
| 청결 | 14.1/15 | 객실 청결 4.4 (긍정 3 · 부정 0 · 플랫폼 cleanliness 9.35/10(보정)); 침구 청결 4.8 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.35/10(보정)); 욕실 청결 4.8 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.35/10(보정)); 냄새·곰팡이 4.8 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.35/10(보정)); 벌레·빈대 4.8 (긍정 0 · 부정 0 · 플랫폼 cleanliness 9.35/10(보정)) |
| 소음·방음 | 5.2/10 | 도로 소음 2.5 (정보 없음(언급 0건)); 옆방·복도 소음 2.5 (정보 없음(언급 0건)); 주변 업소 소음 2.5 (정보 없음(언급 0건)); 새벽 소음 2.5 (정보 없음(언급 0건)); 12/31 밤 소음 3.0 (갈라타 탑 124m — 새해 밤 관광객 인파 가능 · 탁심 광장 직선 1,470m. 근거: istanbul.com 'New Year's Eve in Istanbul'(갈라타 다리·카라쾨이 해안은 새해 야경 관람 지점), In Your Pocket 'New Year's Eve in Istanbul 2026'(탁심은 대규모 인파·경찰 통제)) |
| 침대·수면 | 4.7/10 | 매트리스 2.5 (정보 없음(언급 0건)); 베개·이불 2.5 (정보 없음(언급 0건)); 침대 크기 2.5 (정보 없음(언급 0건)); 실내 온도 1.7 (긍정 0 · 부정 1); 채광·암막 2.5 (정보 없음(언급 0건)) |
| 난방·온수·욕실 | 6.3/10 | 난방 2.5 (정보 없음(언급 0건)); 수압 2.5 (정보 없음(언급 0건)); 온수 지속 3.3 (긍정 1 · 부정 0); 배수 2.5 (정보 없음(언급 0건)); 전용 욕실 5.0 (전용 욕실) |
| 위치·이동 | 12.0/15 | 대중교통 5.0 (철도역까지 도보 5분); 공항 이동 4.0 (공항까지 약 60분(도보 약 3분(시시하네역까지 직선 137m, 언덕) + 지하철 M2→가이레테페→M11 약 57분 EST)); 주변 식당·마트 4.3 (긍정 2 · 부정 0 · 플랫폼 location 9.35/10(보정)); 언덕·계단 1.7 (긍정 0 · 부정 1); 선호 지역 적합도 5.0 (선호 지역(카라쾨이·갈라타·시시하네·토파네 등) · 탁심 광장에서 직선 1,470m) |
| 직원·체크인 | 4.8/5 | 친절·응대 4.5 (긍정 4 · 부정 0 · 플랫폼 service 9.35/10(보정)); 늦은 체크인 5.0 (24시간 프런트); 짐 보관 5.0 (짐 보관 가능); 문제 해결 4.8 (긍정 0 · 부정 0 · 플랫폼 service 9.35/10(보정)) |
| 부대시설·조식 | 1.5/3 | 조식 2.5 (정보 없음(언급 0건)); 와이파이 2.5 (정보 없음(언급 0건)); 콘센트 2.5 (정보 없음(언급 0건)); 엘리베이터 2.5 (정보 없음 — 정보 없음) |
| 취소 정책 | 1.0/2 | 무료 취소 기한 2.5 (정보 없음 — 정보 없음) |
| **합계** | **68.5/100** | 근거 충족률 56% |

- 객실 유형(숙소 소개 페이지 기준, 예약 옵션 아님): 침대 2개 객실 2종 — Suite, 2 Bedrooms, Connecting Rooms, City View(Bedroom 1:1 Queen bed ● Bedroom 2:1 Queen bed); Panoramic Room, 2 Bedrooms, Terrace, Sea View(Bedroom 1:1 Queen bed ● Bedroom 2:1 Queen bed)
- 경고: 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요; 참고가 보정 추정 1박 205,081원 → 날짜 가격은 예산 초과 가능성; 근거 충족률 56% < 60% — 최종 추천 제외
- 날짜 넣어 직접 확인할 링크: [Trip.com](https://www.trip.com/hotels/detail/?hotelId=68261094&checkIn=2026-12-31&checkOut=2027-01-02&adult=2&crn=1&children=0&curr=KRW) · [Booking.com](https://www.booking.com/searchresults.ko.html?ss=World+House+Boutique+Hotel+Galata&checkin=2026-12-31&checkout=2027-01-02&group_adults=2&no_rooms=1&group_children=0&selected_currency=KRW)

<details><summary>숙소에 보낼 영어 문의문</summary>

```
Subject: Room question – 31 December 2026 to 02 January 2027, 2 adults, 1 room

Hello World House Boutique Hotel Galata team,

We are two adults planning to stay from 31 December 2026 to 02 January 2027 (2 night(s), 1 room). Before booking, could you please confirm the following?

1. Can you guarantee two separate beds (for example 2 single beds, or 1 double + 1 single) for our booking? A sofa bed or extra bed would not work for us. Which room type should we book to be sure?
2. What is the total price for these dates, including all taxes, city tax and fees?
3. Is there a mandatory New Year's Eve gala dinner or any extra charge for the night of 31 December? How noisy is the area around the hotel on New Year's Eve?

Thank you very much. We look forward to your reply.
Best regards
```

</details>

### 전체 평가표

| 숙소 | 상태 | 총점 | 1박(원) | 가격 근거 | 침대 | 근거 충족률 | 탈락·경고 |
|---|---|---|---|---|---|---|---|
| [10 Karakoy Istanbul](https://www.trip.com/hotels/istanbul-hotel-detail-2945907/10-karakoy-istanbul/) | 통과 | 66.0 | 125,372원 | 참고용(날짜 미반영) | 미확인 | 61% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Akka Hotels Lush](https://www.trip.com/hotels/istanbul-hotel-detail-11133676/akka-hotels-lush/) | 탈락 | 63.5 | 112,833원 | 인접 날짜 확인(이 구간 날짜 아님) | 침대 2개(보장): 2 single beds | 65% | 탁심 광장 1,000m 이내(직선 270m) — 사용자 요청: 탁심 광장보다 조금 떨어진 곳; 다른 날짜(인접 구간)에 조회한 가격 — 이 구간 날짜로 재확인 필요(연말은 더 비쌀 수 있음); 해당 날짜 재고 미확인 |
| [Akka Suites Taksim-Special Class](https://www.trip.com/hotels/istanbul-hotel-detail-47890433/akka-suites-taksim/) | 탈락 | 64.8 | 95,132원 | 인접 날짜 확인(이 구간 날짜 아님) | 침대 2개(보장): 2 single beds | 70% | 탁심 광장 1,000m 이내(직선 541m) — 사용자 요청: 탁심 광장보다 조금 떨어진 곳; 다른 날짜(인접 구간)에 조회한 가격 — 이 구간 날짜로 재확인 필요(연말은 더 비쌀 수 있음); 해당 날짜 재고 미확인 |
| [Center Port Hotel Karakoy](https://www.trip.com/hotels/istanbul-hotel-detail-126893100/center-port-hotel-karakoy/) | 통과(근거 부족) | 66.3 | 85,781원 | 참고용(날짜 미반영) | 미확인 | 52% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Fama Karaköy](https://www.trip.com/hotels/istanbul-hotel-detail-81136764/fama-karaky/) | 통과(근거 부족) | 66.5 | 93,699원 | 참고용(날짜 미반영) | 미확인 | 59% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Galata Guest Teori](https://www.trip.com/hotels/istanbul-hotel-detail-125225482/galata-guest-teori/) | 통과(근거 부족) | 65.4 | 108,215원 | 참고용(날짜 미반영) | 미확인 | 50% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Galata Rasso Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-96211325/galata-rasso-hotel/) | 통과(근거 부족) | 65.9 | 63,346원 | 참고용(날짜 미반영) | 미확인 | 59% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Galata Times Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-38425752/galata-times-boutique-hotel/) | 통과(근거 부족) | 68.4 | 108,215원 | 참고용(날짜 미반영) | 미확인 | 56% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Galatahan Hotel Istanbul Karakoy](https://www.trip.com/hotels/istanbul-hotel-detail-48637544/galatahan-hotel-istanbul-karakoy/) | 통과 | 63.1 | 55,427원 | 참고용(날짜 미반영) | 미확인 | 68% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Germir Palas Hotel - Special Class](https://www.trip.com/hotels/istanbul-hotel-detail-2496349/germir-palas-hotel-special-class/) | 탈락 | 65.4 | 120,641원 | 인접 날짜 확인(이 구간 날짜 아님) | 침대 2개(보장): 2 single beds | 66% | 탁심 광장 1,000m 이내(직선 211m) — 사용자 요청: 탁심 광장보다 조금 떨어진 곳; 다른 날짜(인접 구간)에 조회한 가격 — 이 구간 날짜로 재확인 필요(연말은 더 비쌀 수 있음); 해당 날짜 재고 미확인; 최근 후기 단발 문제(자동 탐지): 빈대·벌레 1건 |
| [Holiday Inn ISTANBUL - OLD CITY by IHG](https://www.trip.com/hotels/istanbul-hotel-detail-744504/holiday-inn-istanbul-old-city-by-ihg/) | 탈락 | 67.3 | 128,989원 | 인접 날짜 확인(이 구간 날짜 아님) | 침대 2개(보장): 2 single beds | 62% | 선호 지역(카라쾨이·갈라타·시시하네·토파네 등) 밖 — 사용자 요청: 탁심 광장보다 조금 떨어진 곳; 다른 날짜(인접 구간)에 조회한 가격 — 이 구간 날짜로 재확인 필요(연말은 더 비쌀 수 있음); 해당 날짜 재고 미확인 |
| [Hotel des Arts Galata](https://www.trip.com/hotels/istanbul-hotel-detail-47591530/hotel-des-arts-istanbul/) | 통과(근거 부족) | 68.0 | 80,502원 | 참고용(날짜 미반영) | 미확인 | 56% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Lampa Design Hotel-Special Category](https://www.trip.com/hotels/istanbul-hotel-detail-5218445/lampa-design-hotel/) | 탈락 | 70.0 | 69,944원 | 참고용(날짜 미반영) | 미확인 | 64% | 선호 지역(카라쾨이·갈라타·시시하네·토파네 등) 밖 — 사용자 요청: 탁심 광장보다 조금 떨어진 곳; 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Meroddi Barnathan Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-92672715/meroddi-barnathan-hotel/) | 통과 | 66.6 | 114,814원 | 참고용(날짜 미반영) | 미확인 | 65% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Midtown Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-744516/midtown-hotel/) | 탈락 | 66.2 | 미확인 | 미확인 | 침대 2개(보장) | 53% | 예산 초과(인접 날짜 가격 기준): 1박 216,576원 > 상한 150,000원; 탁심 광장 1,000m 이내(직선 225m) — 사용자 요청: 탁심 광장보다 조금 떨어진 곳; 해당 날짜 재고 미확인; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요; 근거 충족률 53% < 60% — 최종 추천 제외 |
| [Mint Residence Taksim](https://www.trip.com/hotels/istanbul-hotel-detail-3929075/mint-residence-taksim/) | 탈락 | 67.3 | 34,551원 | 참고용(날짜 미반영) | 미확인 | 71% | 탁심 광장 1,000m 이내(직선 423m) — 사용자 요청: 탁심 광장보다 조금 떨어진 곳; 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Nabu Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-9032226/nabu-hotel/) | 통과 | 67.4 | 92,379원 | 참고용(날짜 미반영) | 미확인 | 60% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Ramada Plaza by Wyndham Istanbul City Center](https://www.trip.com/hotels/istanbul-hotel-detail-744510/ramada-plaza-by-wyndham-istanbul-city-center/) | 탈락 | 64.2 | 미확인 | 미확인 | 침대 2개(보장) | 50% | 예산 초과(인접 날짜 가격 기준): 1박 157,362원 > 상한 150,000원; 선호 지역(카라쾨이·갈라타·시시하네·토파네 등) 밖 — 사용자 요청: 탁심 광장보다 조금 떨어진 곳; 해당 날짜 재고 미확인; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요; 근거 충족률 50% < 60% — 최종 추천 제외 |
| [Sahinler Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-7196170/sahinler-hotel/) | 탈락 | 64.1 | 78,765원 | 인접 날짜 확인(이 구간 날짜 아님) | 침대 2개(보장): 2 single beds | 54% | 선호 지역(카라쾨이·갈라타·시시하네·토파네 등) 밖 — 사용자 요청: 탁심 광장보다 조금 떨어진 곳; 다른 날짜(인접 구간)에 조회한 가격 — 이 구간 날짜로 재확인 필요(연말은 더 비쌀 수 있음); 해당 날짜 재고 미확인; 근거 충족률 54% < 60% — 최종 추천 제외 |
| [Taksim Bosphorus Hotel](https://www.trip.com/hotels/istanbul-hotel-detail-115059721/taksim-bosphorus-hotel/) | 탈락 | 66.3 | 66,918원 | 참고용(날짜 미반영) | 미확인 | 55% | 탁심 광장 1,000m 이내(직선 282m) — 사용자 요청: 탁심 광장보다 조금 떨어진 곳; 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Taxim Lounge Hotel Special Category](https://www.trip.com/hotels/istanbul-hotel-detail-2509821/taxim-lounge-hotel-special-category/) | 탈락 | 65.2 | 81,189원 | 인접 날짜 확인(이 구간 날짜 아님) | 침대 1개: 1 double bed | 66% | 탁심 광장 1,000m 이내(직선 422m) — 사용자 요청: 탁심 광장보다 조금 떨어진 곳; 다른 날짜(인접 구간)에 조회한 가격 — 이 구간 날짜로 재확인 필요(연말은 더 비쌀 수 있음); 해당 날짜 재고 미확인; 트윈 객실 유형 있음 — 해당 객실의 날짜별 가격·예약 옵션 침대 문구 확인 필요 |
| [The Tram Karakoy](https://www.trip.com/hotels/istanbul-hotel-detail-133396038/the-tram-karakoy/) | 통과(근거 부족) | 64.6 | 92,379원 | 참고용(날짜 미반영) | 미확인 | 52% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [Walton Hotels Galata](https://www.trip.com/hotels/istanbul-hotel-detail-4971192/walton-hotels-galata/) | 통과 | 71.9 | 43,550원 | 참고용(날짜 미반영) | 미확인 | 65% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |
| [World House Boutique Hotel Galata](https://www.trip.com/hotels/istanbul-hotel-detail-68261094/world-house-boutique-hotel-galata/) | 통과(근거 부족) | 68.5 | 131,970원 | 참고용(날짜 미반영) | 미확인 | 56% | 객실 미지정 가격(침대 구성 미확인); 날짜 미반영 참고 가격 — 예약 전 날짜 넣어 재확인; 해당 날짜 재고 미확인 |

<details><summary>수집한 후보 46곳 (심층 평가 전 목록)</summary>

| 숙소 | 지역 | 평점(플랫폼, 후기 수) | 참고 가격 | 심층 평가 | 메모 |
|---|---|---|---|---|---|
| The Wilson Galata Hotel | Karakoy | 7.9 (trip.com, 103건) | USD 36 참고가 | 아니오 | 평점 7.9·트윈 객실 유형 없음 |
| Galata Guest Teori | Karakoy | 9.1 (trip.com, 145건) | USD 82 참고가 | 예 |  |
| Center Port Hotel Karakoy | Karakoy | 9.4 (trip.com, 22건) | USD 65 참고가 | 예 |  |
| The Tram Karakoy | Karakoy | 8.7 (trip.com, 32건) | USD 70 참고가 | 예 |  |
| The Galata Istanbul Hotel - MGallery | Karakoy | 8.6 (trip.com, 61건) | USD 121 참고가 | 아니오 | 예산 초과 가능성 큼(참고가 US$121 ≈ 159,684원) |
| Twins Rooms | Karakoy | 0 (trip.com, 0건) | 미확인 | 아니오 | Trip.com 평점·객실 정보 없음 |
| Duo Galata Hotel | Karakoy | 8.5 (trip.com, 48건) | USD 42 참고가 | 아니오 | 트윈 객실 유형 없음 |
| 10 Karakoy Istanbul | Karakoy | 9.0 (trip.com, 187건) | USD 95 참고가 | 예 |  |
| Galata Times Hotel | Taksim | 9.1 (trip.com, 112건) | USD 82 참고가 | 예 |  |
| Meroddi La Porta Hotel | Karakoy | 8.8 (trip.com, 70건) | USD 56 참고가 | 아니오 | 트윈 객실 유형 없음(더블만) |
| Hotel des Arts Galata | Karakoy | 9.3 (trip.com, 41건) | USD 61 참고가 | 예 |  |
| Galatahan Hotel Istanbul Karakoy | Karakoy | 8.3 (trip.com, 234건) | USD 42 참고가 | 예 |  |
| Walton Hotels Galata | Karakoy | 9.1 (trip.com, 115건) | USD 33 참고가 | 예 |  |
| Galata's Hotel | Karakoy | 8.9 (trip.com, 116건) | USD 136 참고가 | 아니오 | 예산 초과(참고가 US$136 ≈ 179,479원) |
| Lampa Design Hotel-Special Category | Şişli(카라쾨이·갈라타 아님) | 9.2 (trip.com, 42건) | USD 53 참고가 | 예 |  |
| Rhythm Hotel | Fatih | 9.2 (trip.com, 36건) | USD 26 참고가 | 아니오 | 파티흐(구시가지) — 카라쾨이·갈라타 아님 |
| World House Boutique Hotel Galata | Karakoy | 9.5 (trip.com, 105건) | USD 100 참고가 | 예 |  |
| Fama Karaköy | Karakoy | 9.2 (trip.com, 41건) | USD 71 참고가 | 예 |  |
| Ecole St. Pierre Hotel | Karakoy | 9.5 (trip.com, 77건) | USD 284 참고가 | 아니오 | 예산 초과(참고가 US$284 ≈ 374,795원) |
| Nabu Hotel | Karakoy | 9.0 (trip.com, 97건) | USD 70 참고가 | 예 |  |
| Depiero Hotel Karakoy | Karakoy | 6.8 (trip.com, 15건) | USD 44 참고가 | 아니오 | 평점 6.8(15건) |
| Meroddi Barnathan Hotel | Karakoy | 9.1 (trip.com, 199건) | USD 87 참고가 | 예 |  |
| Galata Rasso Hotel | Karakoy | 8.9 (trip.com, 80건) | USD 48 참고가 | 예 |  |
| Akka Hotels Lush | Taksim | 9.0 (trip.com, 167건) | KRW 110,008 참고가 | 예 | 탁심 지역 — D는 탁심 광장 1km 이내 제외(사용자 요청). 표시 객실 1 queen bed 1박 97,052원(12/26~28 날짜 가격); 트윈 2 single beds 1박 112,833원(12/26~28 날짜 가격) — D 날짜 아님 |
| Akka Suites Taksim-Special Class | Taksim | 9.3 (trip.com, 293건) | KRW 76,450 참고가 | 예 | 탁심 지역 — D는 탁심 광장 1km 이내 제외(사용자 요청). 표시 객실 1 queen bed 1박 93,402원(12/26~28 날짜 가격); 트윈 2 single beds 1박 95,132원(12/26~28 날짜 가격) — D 날짜 아님 |
| Germir Palas Hotel - Special Class | Taksim | 9.0 (trip.com, 356건) | KRW 76,251 참고가 | 예 | 탁심 지역 — D는 탁심 광장 1km 이내 제외(사용자 요청). 트윈 2 single beds 1박 120,641원(12/26~28 날짜 가격) — D 날짜 아님 |
| Holiday Inn ISTANBUL - OLD CITY by IHG | Laleli | 8.8 (trip.com, 117건) | KRW 78,634 참고가 | 예 | 트윈 2 single beds 1박 128,989원(12/26~28 날짜 가격) — D 날짜 아님 |
| Midtown Hotel | Taksim | 9.3 (trip.com, 222건) | KRW 95,115 참고가 | 예 | 탁심 지역 — D는 탁심 광장 1km 이내 제외(사용자 요청). 트윈 2 single beds 1박 216,576원(12/26~28 날짜 가격) — D 날짜 아님 |
| Mint Residence Taksim | Taksim | 9.0 (trip.com, 197건) | KRW 34,551 참고가 | 예 | 탁심 지역 — D는 탁심 광장 1km 이내 제외(사용자 요청). |
| Ramada Plaza by Wyndham Istanbul City Center | Nisantasi | 8.8 (trip.com, 274건) | KRW 97,101 참고가 | 예 | 표시 객실 2 single beds 1박 157,362원(12/26~28 날짜 가격); 트윈 2 single beds 1박 157,362원(12/26~28 날짜 가격) — D 날짜 아님 |
| Sahinler Hotel | Laleli | 8.3 (trip.com, 43건) | KRW 29,984 참고가 | 예 | 트윈 2 single beds 1박 78,765원(12/26~28 날짜 가격) — D 날짜 아님 |
| Taksim Bosphorus Hotel | Taksim | 9.0 (trip.com, 44건) | KRW 66,918 참고가 | 예 | 탁심 지역 — D는 탁심 광장 1km 이내 제외(사용자 요청). |
| Taxim Lounge Hotel Special Category | Taksim | 9.2 (trip.com, 151건) | KRW 53,217 참고가 | 예 | 탁심 지역 — D는 탁심 광장 1km 이내 제외(사용자 요청). 표시 객실 1 double bed 1박 81,189원(12/26~28 날짜 가격) — D 날짜 아님 |
| Swissotel the Bosphorus Istanbul | Taksim · Besiktas | 9.1 (trip.com, 224건) | 표시 객실 1 king bed 1박 408,330원(12/26~28 날짜 가격) | 아니오 | 탁심 지역 — D는 탁심 광장 1km 이내 제외(사용자 요청). 예산 초과 — D 날짜 아님 |
| Moxy Istanbul Taksim | Taksim · Near Istiklal Avenue | 9.1 (trip.com, 313건) | 표시 객실 1 queen bed 1박 178,992원(12/26~28 날짜 가격) | 아니오 | 탁심 지역 — D는 탁심 광장 1km 이내 제외(사용자 요청). 예산 초과 — D 날짜 아님 |
| Aliée Istanbul - A Paris Society Collection Hotel | Golden Horn · Near Galata Tower | 9.6 (trip.com, 58건) | 표시 객실 1 queen bed 1박 1,082,880원(12/26~28 날짜 가격) | 아니오 | 예산 초과 — D 날짜 아님 |
| Sirkeci Mansion | Sirkeci · Near Hagia Sophia | 9.6 (trip.com, 145건) | 표시 객실 1 double bed 1박 213,202원(12/26~28 날짜 가격) | 아니오 | 예산 초과 — D 날짜 아님 |
| Actuel Life Hotel | Taksim · Near Istanbul Congress Center | 8.5 (trip.com, 126건) | 표시 객실 1 queen bed 1박 65,958원(12/26~28 날짜 가격) | 아니오 | 탁심 지역 — D는 탁심 광장 1km 이내 제외(사용자 요청). 날짜 가격은 예산 안 — 시간 제약으로 심층 평가 안 함 — D 날짜 아님 |
| Budak Residence | Taksim · Near Istiklal Avenue | 7.2 (trip.com, 474건) | 표시 객실 1 double bed 1박 35,576원(12/26~28 날짜 가격) | 아니오 | 탁심 지역 — D는 탁심 광장 1km 이내 제외(사용자 요청). 평점 7점대·후기 확인 필요 — D 날짜 아님 |
| Marmaray Hotel | Fatih · Old City Sultanahmet | 7.4 (trip.com, 16건) | 표시 객실 2 single beds or 1 double bed 1박 76,159원(12/26~28 날짜 가격) | 아니오 | 평점 7점대·후기 확인 필요 — D 날짜 아님 |
| Hotel Genova Istanbul Old City | Laleli · Old City Sultanahmet | 8.7 (trip.com, 49건) | 표시 객실 1 double bed or 2 single beds 1박 67,941원(12/26~28 날짜 가격) | 아니오 | 날짜 가격은 예산 안 — 시간 제약으로 심층 평가 안 함 — D 날짜 아님 |
| Heaven Inn Hotel-İstanbul Airport | Near İlyas Bozkir Parki · Çardaktepe Merkez Cami | 8.3 (trip.com, 161건) | 트윈 2 single beds 1박 36,668원(12/26~28 날짜 가격) | 아니오 | 날짜 가격은 예산 안 — 시간 제약으로 심층 평가 안 함 — D 날짜 아님 |
| Hilton Garden Inn Istanbul Atatürk Airport | Bahcelievler · Near Mimar Sinan Metro Station | 8.9 (trip.com, 267건) | 트윈 2 single beds 1박 105,836원(12/26~28 날짜 가격) | 아니오 | 공항(아타튀르크) 쪽·IST와 멂 — D 날짜 아님 |
| Mercure Istanbul Sirkeci | Near Historic Areas of Istanbul · Fatih | 9.2 (trip.com, 190건) | 트윈 2 single beds 1박 160,078원(12/26~28 날짜 가격) | 아니오 | 예산 초과 — D 날짜 아님 |
| Abir Hotel | Laleli · Near Vezneciler Metro Station | 10.0 (trip.com, 1건) | 트윈 2 single beds 1박 128,262원(12/26~28 날짜 가격) | 아니오 | 후기 1건뿐 — D 날짜 아님 |
| Conrad Istanbul Bosphorus | Besiktas · Near Besiktas Square | 8.8 (trip.com, 194건) | 트윈 2 single beds 1박 256,478원(12/26~28 날짜 가격) | 아니오 | 예산 초과 — D 날짜 아님 |

</details>

## 전체 숙박비 합계 (A~D)

| 조합 | 총액 | 1인당 | 가격 근거 |
|---|---|---|---|
| 모두 1순위 | 241,282원 | 120,641원 | 날짜 확인 · 미포함 구간: B, C, D(추천 없음 또는 가격 미확인) |
| 1순위 + 빈 구간 잠정 1위 | 628,839원 | 314,420원 | 참고 — 추천 없는 구간에 잠정 1위(날짜 조회 전)를 넣은 값: B=Anatolian Houses Cave Hotel & Spa(잠정 1위, 충족률 57%, 참고용(날짜 미반영)); C=Zümrüt Palas Otel(잠정 1위, 충족률 59%, 참고용(날짜 미반영)); D=Walton Hotels Galata(잠정 1위, 충족률 65%, 참고용(날짜 미반영)) |
| 모두 2순위 | 162,378원 | 81,189원 | 날짜 확인 · 미포함 구간: B, C, D(추천 없음 또는 가격 미확인) |
