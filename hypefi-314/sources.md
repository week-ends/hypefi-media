# hypefi-314 남산골한옥마을 — 출처와 사진 기록

초안 상태: 클로드 검수 전

확인 시각: 2026-12-04 22:03~22:05 KST(공식 내용), 사진 API 확인 시각은 아래 표 참고.
공개 범위: 내부 초안. 게시·푸시·외부 발송 없음.

## 사진 먼저 선정한 기록
- 대기열 topics.csv의 304·309·310은 사용자 제외 대상. 308은 READY.md에 발행 준비 기록이 있어 재선정하지 않음.
- 대기열 CSV의 계정·서울 지역·구체적 방문 정보 기준으로 신규 후보 남산골한옥마을을 탐색함.
- 22:03 Wikimedia Commons 검색 API로 2024.4.9 촬영 CC BY 4.0 파일 50개 확인.
- 22:05~22:06 후보 사진 20장을 다운로드·육안 대조한 뒤 장소 사진 10개 확보 조건 통과로 주제 확정. 안내판 사진은 제외.
- 10개 모두 다른 파일·촬영 시각·SHA-256. 같은 사진 반복 없음. 전부 최근 5년 이내 촬영.
- 밤섬 철새조망대는 재선정하지 않음. 304·309·310·311·312·313의 항공·공연·한강버스·서울식물원·서울윈터페스티벌과 장소/방문 목적이 다름.

## 공식 출처

| ID | 공식 페이지 | 확인한 내용 |
|---|---|---|
| S1 | https://www.hanokmaeul.co.kr/notice/?bmode=view&idx=176230088 | 2026.12.31까지 / 기존 09:00~20:00 / 변경 09:00~21:00 / 매주 월요일 휴관, 공휴일 및 대체공휴일 정상 개관 |
| S2 | https://www.hanokmaeul.co.kr/notice/?bmode=view&idx=175995932 | 2026-11-26 공지 / 12월13일까지 연장 / 11월27일14시 예약 오픈 / 12월1일~13일 회차 / 대표자 1명만 예약 |
| S3 | https://www.hanokmaeul.co.kr/event-now/?bmode=view&idx=175630806 | ~2026.12.13 / 화~일16:00~21:00 월요일 휴관 / 30분 단위 총8회차 / 팀당2~4인 / 무료 예약 필수, 잔여 회차 현장 참여 가능 / 전 연령, 중학생 이하 보호자 동반 권장 |
| S4 | https://www.hanokmaeul.co.kr/guide | 입장료 무료 / 전통정원24시간 / 가옥 입구 경사로, 이승업·윤씨가옥은 설치 불가 / 기타 경사로 폭 좁음 / 중구 퇴계로34길28 |

## 주장별 근거와 자체 정리

| 카드 | 주장 / 자체 정리 | 근거 |
|---|---|---|
| 1 | 가옥 12/31·게임 12/13의 서로 다른 마감 | S1·S3 비교 |
| 2 | 동절기 20시→21시, 한 시간 연장 | S1의 전후 시간에서 계산 |
| 3 | 월요일 7·14·21·28일 / 두 종료일 비교 | S1·S3 + Python datetime 달력 대조 |
| 4 | 무료 관람·예약 필수 게임의 조건 구분 | S3·S4 |
| 5 | 관람 마감과 예약 회차를 별도로 확인 | S3, 시작 시각은 추정하지 않음 |
| 6 | 2~4인·5명 이상 팀 분리·대표자 1명 신청 | S2·S3의 인원별 절차 정리 |
| 7 | 전 연령 / 중학생 이하 보호자 동반 권장 구분 | S3, 잔여석은 미확인으로 표시 |
| 8 | 경사로 일반 안내와 가옥별 예외 구분 | S4, 사진 속 계단을 경사로로 설명하지 않음 |
| 9 | 정원 24시간과 가옥 21시를 구분 | S1·S4 |
| 10 | 방문 전 관람 공지·예약 회차 두 가지 재확인 | S1~S4, 문의번호 S4 |

## 페이지 간 차이 처리
- 공식 홈페이지 하단은 동절기 20시로 남아 있지만 최신 연장 공지 S1이 12/31까지 21시라고 명시하므로 S1을 우선함.
- S4의 계절 구분에는 10월이 중복 표기되어 있어 계절 경계 설명을 싣지 않음.
- S3의 “30분 단위 총 8회차”만으로 마지막 시작 시각·플레이 소요시간을 추정하지 않음.
- 예약 버튼은 연결 정보만 확인. 예약 사이트의 잔여석·회차별 현황은 미확인. 예약 또는 신청하지 않음.
- 공식 HTML 보관을 위한 requests 접근은 HTTP 403. 웹 도구로 공식 본문을 직접 읽었으며 확인 발췌는 evidence/verification.json에 저장.

## 사진 라이선스 표

모든 사진: Mobius6, 직접 촬영 작품(Own work), Wikimedia Commons 파일 메타데이터의 CC BY 4.0 확인.
라이선스: https://creativecommons.org/licenses/by/4.0/
사용 방식: 4:5로 자르기, 크기 조정, 어두운 막과 글자 추가. 각 카드와 캡션에 작가·라이선스·변형 및 촬영일 명시. 캡션에 사진 10개 각각의 Commons 원본 페이지 링크 수록.
봄 낮에 촬영한 장소 설명 사진이며 2026년 겨울·야간 행사 현장 사진이 아님.

| 장 | 파일 / 출처 URL | 촬영일시 | 라이선스 | 다운로드 크기 | 확인 시각 |
|---|---|---|---|---|---|
| 1 | [Namsangol Hanok Village 20240409 091.jpg](https://commons.wikimedia.org/wiki/File:Namsangol_Hanok_Village_20240409_091.jpg) | 2024-04-09 13:41:05 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) | 1920×1280 | 2026-12-04T22:05:59+09:00 |
| 2 | [Namsangol Hanok Village 20240409 051.jpg](https://commons.wikimedia.org/wiki/File:Namsangol_Hanok_Village_20240409_051.jpg) | 2024-04-09 12:52:29 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) | 1920×1463 | 2026-12-04T22:05:59+09:00 |
| 3 | [Namsangol Hanok Village 20240409 042.jpg](https://commons.wikimedia.org/wiki/File:Namsangol_Hanok_Village_20240409_042.jpg) | 2024-04-09 12:46:43 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) | 1920×1280 | 2026-12-04T22:05:59+09:00 |
| 4 | [Namsangol Hanok Village 20240409 023.jpg](https://commons.wikimedia.org/wiki/File:Namsangol_Hanok_Village_20240409_023.jpg) | 2024-04-09 12:38:14 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) | 1920×1280 | 2026-12-04T22:05:59+09:00 |
| 5 | [Namsangol Hanok Village 20240409 032.jpg](https://commons.wikimedia.org/wiki/File:Namsangol_Hanok_Village_20240409_032.jpg) | 2024-04-09 12:43:05 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) | 1920×1280 | 2026-12-04T22:05:59+09:00 |
| 6 | [Namsangol Hanok Village 20240409 016.jpg](https://commons.wikimedia.org/wiki/File:Namsangol_Hanok_Village_20240409_016.jpg) | 2024-04-09 12:34:43 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) | 1920×1280 | 2026-12-04T22:05:59+09:00 |
| 7 | [Namsangol Hanok Village 20240409 020.jpg](https://commons.wikimedia.org/wiki/File:Namsangol_Hanok_Village_20240409_020.jpg) | 2024-04-09 12:36:52 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) | 1920×1312 | 2026-12-04T22:05:59+09:00 |
| 8 | [Namsangol Hanok Village 20240409 012.jpg](https://commons.wikimedia.org/wiki/File:Namsangol_Hanok_Village_20240409_012.jpg) | 2024-04-09 12:33:24 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) | 1920×1280 | 2026-12-04T22:05:59+09:00 |
| 9 | [Namsangol Hanok Village 20240409 055.jpg](https://commons.wikimedia.org/wiki/File:Namsangol_Hanok_Village_20240409_055.jpg) | 2024-04-09 12:57:06 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) | 1920×1280 | 2026-12-04T22:05:59+09:00 |
| 10 | [Namsangol Hanok Village 20240409 065.jpg](https://commons.wikimedia.org/wiki/File:Namsangol_Hanok_Village_20240409_065.jpg) | 2024-04-09 13:07:25 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0) | 1920×1280 | 2026-12-04T22:05:59+09:00 |

## 재현 자료
- photos/manifest.json: 파일별 URL·촬영일·픽셀·SHA-256
- evidence/photos-api.json: 라이선스와 촬영일 API 응답
- evidence/thumbnails-api.json: 내려받은 고해상도 썸네일 주소(1920px 요청)
- cards.json, render.py: 카드 문구·자체 렌더 코드
- evidence/layout.json: 글자 경계 검사 결과
- evidence/preflight.txt: 자동 검사 결과(최종 확인 기록 별도)
- assets/NotoSerifKR-Regular.otf: 313 제작에 쓰인 동일 글꼴 복사본. 로컬 렌더용이며 외부 배포하지 않음.
