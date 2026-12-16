---
name: lecture-notes
description: Canvas 기반 LMS(아이캠퍼스 등)의 강의 영상이나 내려받은 녹화 파일을 받아쓰고, 슬라이드와 대조해 시험 대비 정리본과 전체 스크립트를 만든다. "강의 정리해줘", "N주차 내용 정리", "강의 받아쓰기", "시험 대비 요약", Canvas나 아캠 강의를 언급할 때 사용한다.
argument-hint: "[과목명 또는 파일/폴더 경로] [주차 범위]"
---

# 강의 정리

입력: `$ARGUMENTS`. 빠진 값이 있으면 `list` 결과를 보여주고 물어본다.

`$SKILL`은 이 파일이 있는 폴더이다. Apple Silicon Mac과 `uv`가 필요하다.

## 0. 가져올 곳 고르기
| 상황 | 방식 |
|---|---|
| 영상·녹음 파일이 이미 있음 (어느 학교든) | files |
| 교수가 Canvas "파일"에 영상을 올림 | `--source canvas` |
| 성균관대 아이캠퍼스 강의 영상 | `--source skku` |

학교마다 영상 플레이어(Panopto, Kaltura 등)가 달라서 canvas 방식은 플레이어에 담긴 영상을 못 가져온다. 그럴 때는 학교가 허용하는 방법으로 사용자가 내려받은 파일을 files 방식으로 처리한다. 다운로드 제한은 우회하지 않는다.

- **canvas:** 사용자가 직접 Canvas 계정 설정에서 토큰을 만들어 `CANVAS_BASE_URL`, `CANVAS_API_TOKEN` 환경변수로 설정한다. 토큰을 대화창에 붙여넣게 하지 않는다.
- **skku:** [skku-icampus-mcp](https://github.com/cwon-z/skku-icampus-mcp)가 필요하다. 처음이면 그 저장소를 내려받아 `uv sync`, `uv run playwright install chromium`, `python3 $SKILL/scripts/setup_skku_env.py` 순서로 준비한다(설치 전에 동의를 받는다). 그 폴더(`$ICAMPUS`, 기본 `~/skku-icampus-mcp`)에서 `uv run icampus serve`를 백그라운드로 켜고, 로그인은 **사용자가 직접** `uv run python $SKILL/scripts/login_brave.py`로 하게 한 뒤 `uv run icampus sync`를 실행한다.

## 1. 대상 확인
```bash
uv run --script $SKILL/scripts/lectures.py list <파일이나 폴더>
```
```bash
uv run --script $SKILL/scripts/lectures.py list --source canvas --course "<과목명>"
```
```bash
uv run --script $SKILL/scripts/lectures.py list --source skku --course "<과목명>" --weeks 9-15
```

## 2. 받아쓰기
`list`를 `run`으로 바꾸고 `--out <출력폴더>`를 붙인다. 강의 언어가 한국어가 아니면 `--language en`처럼 지정한다. 오래 걸리므로 백그라운드로 실행한다. 다시 실행하면 끝난 강의는 건너뛴다. 결과는 강의별 `.txt`, 슬라이드 모음 `.jpg`, `전체스크립트.txt`이다. 실패한 강의는 이유를 그대로 알린다.

## 3. 정리본 작성
받아쓰기를 **전부** 읽은 뒤 `<출력폴더>/시험대비.md`를 만든다.
- 맨 앞: 시험 일시·장소·반입물·형식 (강의 공지에서 확인된 것만)
- 교수가 "헷갈린다, 자주 나온다"고 직접 말한 함정 표
- 주차별 핵심과 OX 또는 예상문제
- 결론이 갈리는 사례(판례, 공식 등)를 모은 표
- 강의에서 말한 교재 쪽수
- 시험이 가까우면 정리본을 먼저 전달하고 검증은 이어서 한다.

## 4. 검증
- 조문 번호, 숫자, 고유명사는 슬라이드 `.jpg`와 대조한다. 음성인식은 자주 틀린다.
- 대조한 것과 받아쓰기에만 근거한 것을 구분해 알린다. 모르는 곳은 "확인 필요"로 남기고 기억으로 채우지 않는다.

## 지킬 것
- 본인이 수강하는 강의만, 개인 학습용으로. 영상, 받아쓰기, 정리본은 공유하거나 커밋하지 않는다.
- 작업이 끝나면 내려받은 영상이 남아 있지 않은지 확인한다.
