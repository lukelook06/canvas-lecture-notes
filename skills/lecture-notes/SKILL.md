---
name: lecture-notes
description: Transcribe lecture videos from Canvas-based LMSs (including SKKU iCampus) or downloaded recordings, check them against the slides, and write exam study notes plus a full transcript. Use when the user asks to summarize lectures, transcribe a course, prepare for an exam from videos, or mentions Canvas or iCampus lectures ("강의 정리", "강의 받아쓰기", "시험 대비 요약", "아캠").
argument-hint: "[course name or file/folder path] [week range]"
---

# Lecture notes

Input: `$ARGUMENTS`. If something is missing, show the `list` result and ask. Talk to the user and write the notes in the user's language.

`$SKILL` is the folder containing this file. Requires an Apple Silicon Mac and `uv`.

## 0. Pick the source
| Situation | Source |
|---|---|
| Video or audio files already on disk (any school) | files |
| The instructor uploaded videos to Canvas "Files" | `--source canvas` |
| SKKU iCampus lecture videos | `--source skku` |

The canvas source cannot fetch videos inside external players (Panopto, Kaltura, ...). In that case process files the user downloaded in a way the school allows. Do not work around download restrictions.

- **canvas:** the user creates a token in their Canvas account settings and sets `CANVAS_BASE_URL` and `CANVAS_API_TOKEN` as environment variables. Do not have the token pasted into the chat.
- **skku:** needs [skku-icampus-mcp](https://github.com/cwon-z/skku-icampus-mcp). First time: clone it, then `uv sync`, `uv run playwright install chromium`, `python3 $SKILL/scripts/setup_skku_env.py` (get consent before installing). In that folder (`$ICAMPUS`, default `~/skku-icampus-mcp`) run `uv run icampus serve` in the background, have **the user** sign in with `uv run python $SKILL/scripts/login_brave.py`, then run `uv run icampus sync`.

## 1. Confirm the lectures
```bash
uv run --script $SKILL/scripts/lectures.py list <files or folders>
```
```bash
uv run --script $SKILL/scripts/lectures.py list --source canvas --course "<course>"
```
```bash
uv run --script $SKILL/scripts/lectures.py list --source skku --course "<course>" --weeks 9-15
```

## 2. Transcribe
Replace `list` with `run` and add `--out <folder>`. The default language is Korean; pass `--language en` (or another code) otherwise. It takes a while, so run it in the background. Rerunning skips finished lectures. Output: one `.txt` per lecture, slide sheets `.jpg`, and `full-transcript.txt`. Report failures with their reason.

## 3. Write the notes
Read **all** transcripts, then write `<folder>/study-notes.md`.
- First: exam date, place, allowed materials and format (only what a lecture announcement confirms)
- Traps the instructor explicitly called confusing or frequently tested
- Key points and practice questions per week
- A table of cases with different outcomes (court cases, formulas, ...)
- Textbook pages mentioned in the lectures
- If the exam is close, deliver the notes first and keep verifying afterwards.

## 4. Verify
- Check article numbers, figures and proper names against the slide `.jpg` sheets. Speech recognition often gets them wrong.
- Say which items were checked against slides and which rest on the transcript alone. Mark uncertain items "needs checking"; do not fill them from memory.

## Rules
- Only courses the user is enrolled in, for personal study. Do not share or commit videos, transcripts or notes.
- When done, confirm no downloaded video is left behind.
