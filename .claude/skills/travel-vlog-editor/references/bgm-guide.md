# BGM 가이드 — 큐시트, 검색어, 볼륨, 생성 프롬프트

레퍼런스 영상의 실제 곡명은 알 수 없다(오디오에 접근 못 함). 아래는 [음악] 태그 위치(측정)와
장르 관행(추론)으로 만든 "같은 느낌" 재현 가이드다. 사용자에게 곡명을 지어내서 말하지 않는다.

## 1. 구간별 큐시트 템플릿

| # | 구간 | 분위기 | BPM | 대화 유무 | 볼륨 | 검색어(영문, 음원 사이트용) |
|---|---|---|---|---|---|---|
| 1 | 오프닝 훅·공항 | 밝음, 설렘, 가벼움 | 100–120 | 대화 있음 | 낮게 | upbeat indie pop travel, ukulele whistle happy, acoustic feel good |
| 2 | 출발/비행/지도 카드 | 경쾌한 전환 | 110–125 | 대화 없음 | 크게 | travel montage upbeat, sunny pop instrumental |
| 3 | 드라이브·이동 | 그루비, 자유로움 | 95–115 | 섞임 | 대화 땐 낮게, 몽타주 땐 크게 | city pop groovy instrumental, funky bass road trip, indie rock driving |
| 4 | 먹방·시장 | 장난스러움, 경쾌 | 90–120 | 대화 많음 | 낮게 | playful jazz, quirky bossa nova, pizzicato comedy light |
| 5 | 관광지 산책 | 산뜻, 여유 | 85–105 | 섞임 | 낮게 | chill acoustic guitar, light indie folk, summer breeze |
| 6 | 숙소·온천·밤 | 편안, 몽글 | 70–90 | 대화 있음 | 낮게 | lofi chill hop, mellow rhodes, cozy evening |
| 7 | 클라이맥스 | 벅참, 점점 쌓임 | 6/8 또는 80–100 | 대화 적음 | 크게 | cinematic emotional build, uplifting post rock, acoustic strings inspiring |
| 8 | 아웃트로 | 따뜻한 여운 | 80–100 | 소감 후 없음 | 소감 땐 낮게 → 끝 10초 크게 | warm acoustic ending, nostalgic indie, sentimental piano |

원칙
- 한 곡을 한 챕터(장소) 동안 쓰고, **장소가 바뀌는 컷에서 곡도 바꾼다**. 곡 전환은 컷과 정확히 맞춘다(크로스페이드 0.5초 이하).
- 보컬 있는 곡은 대화 밑에 깔지 않는다(가사가 대사와 싸움). 보컬 곡은 몽타주에서만.
- 개그 타이밍에 음악을 뚝 끊고 정적 0.5–1초 → 펀치라인. [추론: 장르 관행. 레퍼런스에서 확인은 못 함]

## 2. 볼륨 기준

| 상황 | 기준 |
|---|---|
| 최종 영상 전체 | 유튜브 기준 약 -14 LUFS (유튜브가 더 큰 소리는 줄임) |
| 대화 밑 BGM | 대사보다 15–20dB 작게. 체감 "들릴락 말락". 캡컷이면 BGM 볼륨 약 10–20% |
| 몽타주(대화 없음) | 대사 크기와 비슷하게. 캡컷이면 70–100% |
| 바람·차 소음 | 노이즈 감소(캡컷 '노이즈 감소'/'음성 강조') 켠 뒤 판단 |

## 3. 음원 구하는 곳 (저작권 안전한 순서)

1. **유튜브 오디오 보관함**(YouTube Studio → 오디오 보관함): 무료, 유튜브 업로드에 안전. "저작자 표시 필요" 곡은 설명란에 표기.
2. **구독형 라이브러리**: Epidemic Sound, Artlist (레퍼런스가 쓰는 곳). 월 구독, 채널 등록 시 저작권 신고 해제.
3. **편집 앱 내장 음악**: 캡컷 등. 곡마다 상업적 이용 가능 표시를 확인. 수익화 채널이면 특히 주의.
4. **AI 음악 생성기**: 아래 프롬프트 사용. 서비스 약관에서 상업 이용 가능 여부 확인.
- 하지 말 것: 차 스피커·카페에서 나온 기성곡을 그대로 살리기(자동 저작권 신고), 멜론/유튜브 음원 추출.

## 4. AI 음악 생성 프롬프트 (영문이 결과가 안정적)

- 오프닝: `Bright upbeat indie pop instrumental for a travel vlog opening, ukulele, hand claps, light whistle melody, 115 BPM, carefree and excited, no vocals, loopable, 60 seconds`
- 드라이브: `Groovy city pop instrumental for a road trip driving montage, funky bass, clean electric guitar, soft synth pads, 105 BPM, summer coastline mood, no vocals`
- 먹방: `Playful light jazz instrumental for a food market scene, pizzicato strings, brushed drums, upright bass, quirky and cheerful, 100 BPM, no vocals`
- 숙소/밤: `Lofi chill hop instrumental, mellow rhodes piano, vinyl crackle, relaxed hotel evening after a hot spring, 80 BPM, no vocals`
- 클라이맥스: `Cinematic uplifting instrumental that slowly builds, acoustic guitar to strings and drums, sense of wonder at sea watching dolphins, 90 BPM, big emotional peak at 1:00, no vocals`
- 엔딩: `Warm nostalgic acoustic instrumental for the ending of a friends' trip vlog, gentle piano and guitar, bittersweet and grateful, 85 BPM, natural fade out, no vocals`
