---
name: vlog-autopilot
description: 사용자 컴퓨터(Remote Control로 연결된 폴더)에 있는 여행 영상·사진·음악을 받아 레퍼런스 스타일(곽튜브식 점프컷+하단 박스 자막+풍경 몽타주+BGM)의 여행 브이로그 mp4를 처음부터 끝까지 자동으로 만든다. 엔진 설치→분석(음성인식·화질·음악 박자)→편집 계획→Claude 검토·수정→미리보기 렌더→검수→최종 렌더까지. 사용자가 "편집해줘", "영상 만들어줘", "브이로그 뽑아줘", "파일 올려놨어", "컴퓨터 연결했어", "자막/노래/길이 바꿔줘"처럼 말하거나, 여행 영상 폴더를 연결해 편집을 맡기면 반드시 이 스킬을 쓴다. Use whenever the user wants Claude to actually produce the trip vlog file from their footage.
---

# 여행 브이로그 자동 편집 (autopilot)

사용자는 편집을 통째로 맡긴다. **목표: 폴더만 연결하면 완성 mp4가 나온다.**
코딩을 모르는 사용자라 기술 질문은 하지 않고 전부 스스로 정한다. 진행 상황은 쉬운 한국어로 짧게, 남은 시간과 함께 알린다.
스타일 기준은 `../travel-vlog-editor/references/style-guide.md`(레퍼런스 실측값)이다.

엔진: `engine/` (Python + ffmpeg, GUI 조작 없음). 캡컷은 필요 없다. 사용자가 원하면 마지막에 손볼 수 있게 자막 없는 판 + SRT를 줄 수 있다.

## 0. 큰 흐름

| 단계 | 하는 일 | 대략 시간 |
|---|---|---|
| 1 연결 | 사용자 컴퓨터 폴더 연결 | 1분 |
| 2 설치 | 엔진 복사 → 설치 스크립트 → `doctor` READY | 첫 회 5–15분, 이후 0분 |
| 3 자동 초안 | `run` = 정리→분석→음악→계획→540p 미리보기→검수 | 원본 1시간당 CPU 20–60분 (GPU면 5–10분) |
| 4 편집 검토 | Claude가 장면 사진·계획을 보고 plan.json 수정 (제목·챕터명·자막 오타·[상황] 자막·카드) | 10–20분 |
| 5 미리보기 | `render --draft` + `qa --draft` → 시트 보고 고침 | 수 분 (바뀐 컷만 다시 렌더) |
| 6 최종 | `final` 1080p → 결과 전달 | 완성본 10분당 CPU 10–30분 |

명령이 시간 초과로 끊겨도 **같은 명령을 다시 실행**하면 이어서 한다(분석·컷 렌더 결과가 캐시됨).

## 1. 컴퓨터 연결

1. `list_computer_folders` → 사용자가 공유한 폴더 확인. 없거나 offline이면 `vlog-kit/05-pc-setup.md`의 안내(데스크톱 앱 → 설정 → Claude Code → Remote Control → 폴더 추가, 컴퓨터 켜두기)를 짧게 전한다.
2. `request_computer_folder`로 연결. 이후 Bash/Read/Write/Glob에 `_host`를 붙이면 사용자 컴퓨터에서 실행된다.
3. OS 확인: `uname -s` (실패하거나 MINGW/MSYS면 Windows). 폴더 절대경로: Mac `pwd`, Windows `cmd //c cd` 또는 PowerShell `(Get-Location).Path`. **Write/Read에는 OS 원래 형식 경로**(Windows `C:\Users\...`)를 쓴다.
4. 여행 폴더(TRIP) 찾기: 연결 폴더(ROOT) 안에 사진·영상이 바로 있으면 TRIP=ROOT. 하위에 여행별 폴더가 여러 개면 사용자가 말한 여행, 아니면 가장 최근 파일이 있는 폴더. 폴더 이름이 영상 제목 기본값이 된다.
5. 폴더가 `cannot_be_used`(not_available)로만 나오면: 이유가 확실하지 않다고 말하고, Claude 데스크톱 앱 업데이트·재시작을 한 번 안내한다. 그래도 안 되면 **1-B(컴퓨터에서 직접 도는 세션)**로 넘어간다.

### 1-B. 사용자 컴퓨터에서 직접 도는 세션 (클라우드 연결이 안 될 때)

사용자가 컴퓨터의 Claude 데스크톱 앱에서 Code 세션을 열고 여행 폴더를 고른 뒤 작업 지시를 붙여 넣는다. 이 세션은 사용자 컴퓨터에서 바로 돌기 때문에 `_host` 없이 Bash/Read/Write를 쓴다(Windows면 PowerShell 명령도 가능).
엔진은 공개 저장소의 작업 브랜치 zip에서 받는다(로그인 불필요):

```powershell
# Windows (PowerShell)
$TRIP = (Get-Location).Path   # 세션이 여행 폴더에서 열렸을 때. 아니면 그 폴더의 절대경로
$z = "$env:TEMP\vlogkit.zip"; $x = "$env:TEMP\vlogkit"
Invoke-WebRequest -UseBasicParsing "https://codeload.github.com/woyong3159/phyto-sim-kr/zip/refs/heads/claude/inspiring-hawking-9qh0vr" -OutFile $z
Expand-Archive $z $x -Force
$k = "$x\phyto-sim-kr-claude-inspiring-hawking-9qh0vr\.claude\skills"
New-Item -ItemType Directory -Force "$TRIP\_vlog_engine" | Out-Null
Copy-Item "$k\vlog-autopilot\engine\*" "$TRIP\_vlog_engine" -Recurse -Force
```
Mac: `curl -fsSL -o /tmp/vlogkit.zip <같은 주소> && unzip -oq /tmp/vlogkit.zip -d /tmp/vlogkit` 후 `engine/`을 `TRIP/_vlog_engine/`에 복사.
이 runbook과 `travel-vlog-editor/references/style-guide.md`는 압축을 푼 폴더(`$k`)에서 읽는다. 그다음 2단계 3번(설치 스크립트)부터 똑같이 진행한다.

## 2. 엔진 설치 (첫 회만)

ENGINE = `ROOT/_vlog_engine` (밑줄로 시작하는 폴더는 영상 스캔에서 제외된다).

1. 이미 있으면 `ENGINE/MANIFEST.json`을 Read해서 이 저장소의 `engine/MANIFEST.json`과 비교. 같으면 3으로.
2. 다르거나 없으면 `engine/MANIFEST.json`에 나열된 파일 전부 + `MANIFEST.json` 자체를 **Read(로컬) → Write(`_host`)**로 같은 상대경로에 복사한다. (폰트·ffmpeg·.venv는 복사하지 않는다. 설치 스크립트가 받는다.)
   - 엔진을 고쳤으면 먼저 로컬에서 `python engine/autopilot.py manifest`로 MANIFEST를 갱신한다.
3. 설치 (인터넷 필요, 관리자 권한 불필요, 다시 실행해도 안전):
   - Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File "<ENGINE>\setup_windows.ps1"`
   - Mac: `bash "<ENGINE>/setup_mac.sh"`
   - 하는 일: uv로 Python 3.12 가상환경(.venv) → 패키지(numpy, pillow, pillow-heif, faster-whisper, static-ffmpeg) → ffmpeg(Windows: winget Gyan.FFmpeg 또는 gyan.dev zip / Mac: martin-riedl 정적 빌드, zscale 포함) → 폰트(Pretendard SemiBold, Black Han Sans) → NVIDIA GPU가 있으면 CUDA 라이브러리 → `doctor`.
4. PY = Windows `<ENGINE>\.venv\Scripts\python.exe`, Mac `<ENGINE>/.venv/bin/python`.
   `"<PY>" "<ENGINE>/autopilot.py" verify` → `ENGINE OK`, `doctor "<TRIP>"` → `READY`. (PowerShell에서는 앞에 `& `를 붙인다.)
   NOT READY면 표시된 fix를 직접 처리한다. 사용자에게 명령을 시키지 않는다.

## 3. 자동 초안

```
"<PY>" "<ENGINE>/autopilot.py" run "<TRIP>"            # 길이 자동(원본의 약 12%, 4–30분)
"<PY>" "<ENGINE>/autopilot.py" run "<TRIP>" --minutes 15   # 사용자가 길이를 말했을 때
"<PY>" "<ENGINE>/autopilot.py" run "<TRIP>" --days 1,2 --hotwords "백창훈,최민준,우붓"
```
- `--days 1,2`: 그 여행 일차만 편집(시험판·부분 편집). 1일차 = 파일이 3개 이상인 첫 날(새벽 5시 전은 전날로 침). 날짜로도 가능 `--days 2026-11-20,2026-11-21`, 전체로 되돌리기 `--days all`. 먼저 `ingest`만 돌려 media.json `summary.files_per_day`로 날짜별 파일 수를 확인하면 안전하다.
- `--hotwords`: 친구 이름·별명·장소. 음성인식이 그 단어를 제대로 쓰게 돕는다(바꾸면 다음 분석 때 음성인식을 다시 한다). 이름이 들리지 않은 곳에 튀어나오면 엔진이 감지해서 다시 듣는다.
- 사용자가 노래를 알아서 고르라고 하거나 음악 파일이 없으면 먼저 `getmusic "<TRIP>"`: 무료 BGM 8곡(Kevin MacLeod, CC BY 4.0; 신남·드라이브·잔잔·감성)을 `TRIP/music/`에 받고 `CREDITS.txt`를 만든다. 최종 렌더가 `output/음악_출처.txt`로 복사한다. 상업 음원을 유튜브 등에서 뜯어 오지 않는다.
- **유명곡(기성곡)을 원할 때**: 사용자가 가진 음원 파일(멜론·지니·벅스 MP3 구매, iTunes 구매 m4a 등)을 `TRIP/music/`에 넣게 한다. 스트리밍 앱에 오프라인 저장한 곡은 파일로 꺼낼 수 없다. Claude는 곡을 고르고, 들어온 파일 이름 앞에 분위기 접두어(`신남_`, `드라이브_`, `잔잔_`, `감성_`)를 붙여 배치를 정한다. 무료 팩을 이미 받았다면 `music/_무료곡/`으로 옮긴다(밑줄 폴더는 스캔에서 빠짐). 유명곡이 아직 없으면 무료 팩으로 초안을 만들고, 곡이 들어오면 `music` → plan.json `music.path` 교체 → `render`(영상 컷 캐시를 그대로 쓰므로 빠름).
  여행 브이로그 스테디셀러 추천(친구 여행·바다/여름 기준):

  | 접두어 | 곡 | 쓰는 곳 |
  |---|---|---|
  | 신남_ | 히사이시 조 – Summer (기쿠지로의 여름) | 오프닝·출발 |
  | 신남_ | 듀스 – 여름 안에서 | 해변·물놀이 몽타주 |
  | 드라이브_ | Katrina and the Waves – Walking on Sunshine | 이동(공항·차·스쿠터) |
  | 잔잔_ | Jason Mraz – I'm Yours | 식사·카페·숙소 |
  | 감성_ | 히사이시 조 – One Summer's Day (센과 치히로의 행방불명) | 노을·클라이맥스 |
  | 감성_ | Bruno Mars – Count on Me | 아웃트로(친구들 회상) |

  추가 후보: Jack Johnson – Banana Pancakes(잔잔, 밤), 쿨 – 해변의 여인(신남, 바다), 히사이시 조 – 바다가 보이는 마을(신남/드라이브, 마을 산책).
- 오래 걸리므로 가능하면 백그라운드로 돌리고 `<TRIP>/_autopilot/run.log`를 tail로 확인한다. 실행 중에는 컴퓨터가 잠들지 않게 엔진이 막아준다.
- 첫 분석 때 음성인식 모델을 내려받는다(small 약 0.5GB / large-v3-turbo 약 1.6GB). GPU면 turbo, CPU 8스레드 이상이고 말소리 있는 원본이 60분 이하면 turbo, 아니면 small. 바꾸려면 `--whisper large-v3-turbo`.
- 폴더 규칙: `music/`(또는 bgm, 음악, 노래, 배경음악) 폴더나 mp3·m4a·wav 파일은 BGM으로 쓴다. 음악 이름에 "신남/잔잔/감성/upbeat/chill/emotional" 같은 단어가 있으면 그 분위기로 분류한다. 음악이 없으면 BGM 없이 만든다(검토 때 사용자에게 음악 폴더를 넣어 달라고 한 줄 알린다).
- 아이폰 HDR·세로 영상·4:3 액션캠·HEIC·라이브포토·여러 기기 시간대는 자동 처리된다. 360 원본(.insv)은 건너뛴다.

결과물: `<TRIP>/_autopilot/`
- `plan_summary.md` 사람이 읽는 편집 계획 (+ "확인할 점")
- `plan.json` 실제 편집 계획 (렌더러는 이것만 따른다)
- `sheets/<id>.jpg` 원본 클립별 장면 사진 12장, `media.json` 파일 목록·시간·GPS, `analysis/<id>.json` 음성인식 단어·화질
- `output/<제목>_draft.mp4`, `output/qa_draft/sheet_*.jpg`, `qa_report.md`

## 4. 편집 검토 — Claude가 실제 편집자 역할을 하는 단계

`plan_summary.md`를 읽고, 장면 사진(`sheets/*.jpg`, `output/qa_draft/sheet_*.jpg`)을 Read로 직접 본 뒤 `plan.json`을 고친다.
(이전 plan은 `_autopilot/history/`에 자동 보관된다. `plan` 단계를 다시 돌리면 손으로 고친 내용이 새 계획으로 바뀌므로, 고친 뒤에는 `render`/`final`만 쓴다.)

1. **제목**: `title`, 인트로의 `title.text`, `end_card.text`. 폴더 이름이 "IMG" 같은 의미 없는 이름이면 장소·멤버·분위기로 짓는다 (예: "제주도 2박3일 먹고 또 먹는 로드트립"). `sub`는 날짜.
2. **챕터 이름**: "1일차 아침" → 자막·장면·GPS(media.json의 lat/lon)로 알 수 있는 장소·사건 (예: "1일차 · 김포공항 출발"). 챕터 첫 컷의 `note`도 같이 `[1일차 · 김포공항 출발]` 형식으로.
3. **자막 고치기** (`captions: [[시작, 끝, "문장"]]`, 시간은 컷 시작 기준 초):
   - ⚠ 표시(`caption_conf` < 0.5)부터 앞뒤 맥락으로 음성인식 오타를 고친다. 한 줄 16자 안팎.
   - **들리지 않은 말을 지어내지 않는다.** 확신이 없으면 그 자막을 지운다.
   - 의미 없는 추임새·반복 웃음은 지우거나 `ㅋㅋㅋ`로.
4. **[상황] 자막** (레퍼런스의 노란 포인트 대신 박스 자막): 장면·대화로 확인되는 상황만 `note`로 추가. 예 `[30분째 주차 자리 찾는 중]`, `[다음 날]`. 컷당 하나, 짧게.
5. **정보 카드** `card: {"text": "성산일출봉", "sub": "제주 서귀포시"}`: 장소가 확실할 때만(간판·대화·GPS). 사실을 지어내지 않는다.
6. **흐름**: 재미없는 대화 컷(설명만 길게 이어지는 것)은 지우고, 웃음·감탄 컷은 남긴다. 인트로 cold open(처음 3컷)은 가장 웃긴 순간이어야 한다. 같은 장면이 연달아 반복되면 하나를 지운다.
7. **음악**: 챕터별 `music.path`(TRIP 기준 상대경로), `start`(곡 시작 위치 초). 자동 배정: 인트로 신남, 낮 챕터 드라이브/신남 번갈아, 밤 잔잔, 클라이맥스 감성, 마지막 `아웃트로` 챕터(여행 전체 회상 몽타주) 다른 감성 곡. 사용자가 지정한 곡이 있으면 그대로.
8. 길이 조정: 컷을 지우거나 `in/out`(원본 초)을 줄인다. 큰 변경(10분→20분)은 `plan --minutes N`으로 새로 짜고 다시 검토한다.

plan.json 항목:
- 영상 `{"type":"clip","src":"상대경로","in":초,"out":초,"role":"talk|montage","captions":[[s,e,"텍스트"]]}`
- 사진 `{"type":"photo","src":"_autopilot/photos/..jpg","dur":초,"role":"montage","motion":"in|out|left|right"}`
- 검은 화면 `{"type":"color","color":"black","dur":초,"role":"montage"}`
- 선택 필드: `note` "[상황]", `title {text, sub}`, `card {text, sub}`, `audio_gain`(원본 소리 배율), `music_gain`(BGM 배율: 대화 0.13 / 몽타주 0.95 기본)
- 챕터 `{"name","kind":"intro|chapter|climax","music":{"path","start"},"items":[...]}`

스타일 전체 조정은 `<TRIP>/_autopilot/style.json`에 키를 넣는다(기본값은 `engine/vlog_autopilot/style.py`). 자주 쓰는 것: `font_size`(44), `max_chars`(16), `box_opacity`(0.65), `saturation`(1.07), `music_gain_talk`(0.13), `target_lufs`(-14), `width/height`, `captions`(false면 자막 없음).

## 5. 미리보기와 검수

```
"<PY>" "<ENGINE>/autopilot.py" render "<TRIP>" --draft
"<PY>" "<ENGINE>/autopilot.py" qa "<TRIP>" --draft
```
`output/qa_draft/sheet_1.jpg`, `sheet_2.jpg`를 Read로 **직접 본다**. 확인할 것:
- 자막이 화면 밖으로 넘치지 않는지, 제목·카드가 얼굴을 가리지 않는지
- 색이 이상한 컷(너무 어둡거나 회색, HDR 변환 실패), 흔들려서 못 쓰는 컷, 같은 장면 반복
- `qa_report.md`: 평균 컷 길이(레퍼런스 3–5초, 몽타주 2–3초), 대화 비중(약 60%), 음량 -14 LUFS, 중간 검은 화면 0곳
문제는 plan.json을 고쳐 다시 `render --draft`(바뀐 컷만 다시 만든다).

## 6. 최종 렌더와 전달

```
"<PY>" "<ENGINE>/autopilot.py" final "<TRIP>"          # 1080p (GPU 인코더가 있으면 자동 사용)
"<PY>" "<ENGINE>/autopilot.py" final "<TRIP>" --res 2160   # 사용자가 4K를 원할 때
```
결과: `<TRIP>/_autopilot/output/<제목>.mp4`, `<제목>.srt`, `chapters.txt`(유튜브 설명란용 챕터).
`output/qa/sheet_*.jpg`를 한 번 더 보고, 사용자에게 쉬운 말로 전한다: 파일 위치(폴더 경로를 그대로), 길이, 챕터 목록, 고치고 싶으면 "자막 고쳐줘 / 2일차 더 길게 / 노래 바꿔줘 / 10분으로 줄여줘"처럼 말하면 된다는 것.
아이폰으로 옮기는 방법(에어드롭·iCloud Drive·카톡 나에게 보내기)도 한 줄 안내한다.

캡컷에서 손보고 싶다고 하면: `style.json`에 `"captions": false`를 넣고 `final` → 캡컷에 mp4를 넣고, 자막은 SRT 가져오기로 넣으면 수정 가능한 자막이 된다.

## 7. 수정 요청 대응표

| 사용자 말 | 할 일 |
|---|---|
| 자막 틀렸어 / 이 말 빼줘 | plan.json captions 수정 → `render --draft` 확인 → `final` |
| 더 짧게 / 길게 (N분) | 컷 삭제·추가, 크게 바뀌면 `plan --minutes N` 후 4단계 다시 |
| 노래 바꿔줘 | music 폴더에 곡 추가 → `music` 단계 → plan.json `music.path` 변경 |
| 자막 크게 / 작게 | style.json `font_size` (44 기준 ±6) |
| 사진 더 넣어줘 | 몽타주에 photo 항목 추가 (`_autopilot/photos/`의 jpg) |
| 특정 장면 꼭 넣어줘 | sheets로 위치 찾고 clip 항목 추가 |
| 색 더 진하게 | style.json `saturation` 1.15, `contrast` 1.06 |
| 파일 더 추가했어 | `run` 다시 (기존 분석 캐시 재사용) → 4단계 다시 |

## 8. 문제 해결

| 증상 | 원인 → 조치 |
|---|---|
| `ENGINE MISMATCH` | 복사 누락/잘림 → 해당 파일만 다시 Write |
| ffmpeg not found | 설치 스크립트 다시 실행, `ENGINE/ffmpeg_path.txt` 확인 |
| HDR 영상이 회색·물빠짐 | ffmpeg에 zscale 없음 → setup 스크립트로 정적 빌드 설치 |
| 음성인식이 너무 느림 | `--whisper small`, 또는 GPU 확인(`doctor`의 GPU 줄) |
| 시간 순서가 뒤섞임 | plan_summary의 "촬영 시각 출처"에 file_mtime이 많음 → 카톡 등으로 받은 파일. media.json 순서를 보고 plan.json 항목 순서를 손으로 정리 |
| 대화가 거의 안 잡힘 | 바람·음악 소리로 음성인식 실패 → `analysis/*.json` speech 확인, `--whisper large-v3-turbo`로 `analyze` 다시(해당 json 삭제 후) |
| 디스크 부족 | `_autopilot/render_draft/` 삭제 가능(미리보기 캐시) |
| 컴퓨터 연결이 끊김 | 사용자에게 컴퓨터·앱이 켜져 있는지 물어본 뒤 다시 연결 → 같은 명령 재실행(이어서 됨) |
