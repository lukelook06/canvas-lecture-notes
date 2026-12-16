# canvas-lecture-notes

강의 영상을 받아쓰고, 슬라이드와 대조해 시험 대비 정리본을 만드는 Claude Code 스킬입니다. Canvas 기반 LMS(아이캠퍼스 등)를 쓰는 학생을 위한 도구입니다.

## 입력 방식
- **files:** 내려받은 영상·녹음 파일이나 폴더 (학교 무관)
- **canvas:** Canvas 과목 "파일"에 올라온 영상·음성 (Canvas API 토큰 필요)
- **skku:** 성균관대 아이캠퍼스 강의 영상 ([cwon-z/skku-icampus-mcp](https://github.com/cwon-z/skku-icampus-mcp) 필요)

Panopto, Kaltura 같은 외부 플레이어의 영상은 canvas 방식으로 가져오지 못합니다.

## 필요한 것
Apple Silicon Mac, [uv](https://docs.astral.sh/uv/), Claude Code

## 설치

    /plugin marketplace add lukelook06/canvas-lecture-notes
    /plugin install canvas-lecture-notes@canvas-lecture-notes

또는 `skills/lecture-notes` 폴더를 `~/.claude/skills/`에 복사합니다.

## 사용

    /lecture-notes ~/Movies/강의폴더
    /lecture-notes 과목명 9-15

## 주의
- 본인이 수강 중인 강의를 개인 학습에만 쓰고, 영상·받아쓰기·정리본은 공유하지 마세요.
- skku 방식은 교수자가 다운로드를 막은 영상도 받아질 수 있습니다. 학교 규정과 저작권을 먼저 확인하세요.
- 학교, Canvas, 원 프로젝트의 공식 도구가 아닙니다. 음성인식 결과는 틀릴 수 있습니다.
