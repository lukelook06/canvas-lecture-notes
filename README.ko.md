# canvas-lecture-notes

[![English](https://img.shields.io/badge/lang-English-blue)](README.md) [![한국어](https://img.shields.io/badge/lang-%ED%95%9C%EA%B5%AD%EC%96%B4-red)](README.ko.md)

강의 영상이나 녹음을 받아쓰고, 슬라이드와 대조해 **시험 대비 정리본**을 만드는 Claude Code 스킬입니다. Canvas 기반 LMS(아이캠퍼스 등)를 쓰는 학생을 위한 도구입니다.

만들어 주는 것: 강의별 받아쓰기(`.txt`), 슬라이드 모음(`.jpg`), `full-transcript.txt`, `study-notes.md`

## 1. 준비물
| 필요한 것 | 확인·설치 |
|---|---|
| Apple Silicon Mac (M1 이후) | 다른 컴퓨터에서는 동작하지 않습니다 |
| [Claude Code](https://claude.com/claude-code) | `claude --version` |
| [uv](https://docs.astral.sh/uv/) | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| 여유 공간과 인터넷 | 처음 실행할 때 음성인식 모델(1GB 이상)을 내려받습니다 |

## 2. 설치
Claude Code 안에서 한 줄씩 실행합니다.

```
/plugin marketplace add lukelook06/canvas-lecture-notes
```
```
/plugin install canvas-lecture-notes@canvas-lecture-notes
```
Claude Code를 다시 시작하면 `/canvas-lecture-notes:lecture-notes` 명령이 생깁니다.

## 3. 사용자가 제공해야 하는 것
먼저 가져올 방법 하나를 고릅니다.

| 방법 | 제공할 것 | 이럴 때 |
|---|---|---|
| **A. 파일** | 영상·녹음 파일이나 폴더 경로 | 가장 간단합니다. 학교와 상관없습니다 |
| **B. Canvas** | Canvas 주소, 본인의 API 토큰, 과목명 | 교수님이 영상을 과목 "파일"에 올린 경우 |
| **C. 성균관대 아이캠퍼스** | 과목명, 주차, 본인이 직접 로그인 | 아이캠퍼스 강의 영상 |

공통으로 알려주면 결과가 좋아지는 것: 시험 범위, 시험 형식(OX, 서술형 등), 강의 언어.
**비밀번호와 토큰은 대화창에 붙여넣지 마세요.**

### A. 파일
추가 설정이 없습니다. 지원 형식: mp4, mov, mkv, webm, avi, m4v, mp3, m4a, wav, aac

```
/canvas-lecture-notes:lecture-notes ~/Movies/강의폴더
```

### B. Canvas
1. Canvas에서 **계정 → 설정 → 새 액세스 토큰**으로 토큰을 만듭니다. 학교가 막아 두었으면 A를 쓰세요.
2. 터미널에서 설정하고 **같은 터미널에서** Claude Code를 켭니다. (두 번째 줄을 실행한 뒤 토큰을 붙여넣고 Enter. 화면에 보이지 않습니다.)

```bash
export CANVAS_BASE_URL=https://canvas.내학교.ac.kr
```
```bash
read -s CANVAS_API_TOKEN && export CANVAS_API_TOKEN
```
```bash
claude
```
3. 실행합니다.

```
/canvas-lecture-notes:lecture-notes 과목명
```

Panopto, Kaltura 같은 외부 플레이어의 영상은 가져오지 못합니다.

### C. 성균관대 아이캠퍼스
[cwon-z/skku-icampus-mcp](https://github.com/cwon-z/skku-icampus-mcp)와 [Brave 브라우저](https://brave.com)가 필요합니다. 터미널에서:

```bash
git clone https://github.com/cwon-z/skku-icampus-mcp ~/skku-icampus-mcp
```
```bash
cd ~/skku-icampus-mcp && uv sync && uv run playwright install chromium
```

그다음 Claude Code에서 실행합니다.

```
/canvas-lecture-notes:lecture-notes 과목명 9-15
```

Claude가 설정 파일(`.env`)을 만들고 서버를 켠 뒤, **로그인 명령을 알려주면 직접 실행해** 열리는 창에서 킹고ID로 로그인하세요. 비밀번호는 저장하지 않고 로그인 상태만 이 Mac에 남습니다.

## 4. 걸리는 시간
M 시리즈 Mac 한 대에서 약 12분짜리 영상이 1분 남짓 걸렸습니다. 모델 내려받기와 정리본 작성 시간은 별도이고, 컴퓨터마다 다릅니다.

## 5. 시험한 범위
- 시험함: GitHub에서 설치, 파일 방식으로 정리본까지 생성, 아이캠퍼스 강의 받아쓰기
- **실제 Canvas 서버에서는 시험하지 않았습니다** (B 방식)

## 주의
- 본인이 수강 중인 강의를 개인 학습에만 쓰고, 영상·받아쓰기·정리본은 공유하지 마세요.
- C 방식은 교수자가 다운로드를 막은 영상도 받아질 수 있습니다. 학교 규정과 저작권을 먼저 확인하세요.
- 음성인식과 정리본은 틀릴 수 있습니다. 조문·숫자·이름은 교재로 확인하세요.
- 학교, Canvas, 원 프로젝트의 공식 도구가 아닙니다.
