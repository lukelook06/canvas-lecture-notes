# canvas-lecture-notes

[![English](https://img.shields.io/badge/lang-English-blue)](README.md) [![한국어](https://img.shields.io/badge/lang-%ED%95%9C%EA%B5%AD%EC%96%B4-red)](README.ko.md)

A Claude Code skill that transcribes lecture videos or recordings, checks them against the slides, and writes **exam study notes**. Made for students on Canvas-based LMSs (including SKKU iCampus).

Output: a transcript per lecture (`.txt`), slide contact sheets (`.jpg`), `full-transcript.txt` and `study-notes.md`.

## 1. Requirements
| Requirement | Check or install |
|---|---|
| Apple Silicon Mac (M1 or later) | Other computers are not supported |
| [Claude Code](https://claude.com/claude-code) | `claude --version` |
| [uv](https://docs.astral.sh/uv/) | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| Disk space and internet | The speech model (over 1 GB) is downloaded on first run |

## 2. Install
Run one line at a time inside Claude Code.

```
/plugin marketplace add lukelook06/canvas-lecture-notes
```
```
/plugin install canvas-lecture-notes@canvas-lecture-notes
```
Restart Claude Code and the `/canvas-lecture-notes:lecture-notes` command is available.

## 3. What you provide
Pick one source.

| Source | You provide | When to use |
|---|---|---|
| **A. Files** | A path to video or audio files, or a folder | Simplest, works with any school |
| **B. Canvas** | Canvas URL, your own API token, course name | The instructor uploaded videos to the course "Files" |
| **C. SKKU iCampus** | Course name, weeks, and you sign in yourself | iCampus lecture videos |

Optional, for better notes: exam scope, exam format (true/false, essay, ...), lecture language.
**Never paste passwords or tokens into the chat.**

### A. Files
No setup. Supported: mp4, mov, mkv, webm, avi, m4v, mp3, m4a, wav, aac

```
/canvas-lecture-notes:lecture-notes ~/Movies/lectures (lectures are in English)
```
The recognition language defaults to Korean, so say which language your lectures are in.

### B. Canvas
1. In Canvas, go to **Account → Settings → New Access Token**. If your school disabled this, use A.
2. Set the variables in a terminal and start Claude Code **from the same terminal**. After the second line, paste the token and press Enter (it stays hidden).

```bash
export CANVAS_BASE_URL=https://canvas.yourschool.edu
```
```bash
read -s CANVAS_API_TOKEN && export CANVAS_API_TOKEN
```
```bash
claude
```
3. Run:

```
/canvas-lecture-notes:lecture-notes "Course name"
```

Videos inside external players such as Panopto or Kaltura cannot be fetched.

### C. SKKU iCampus
Needs [cwon-z/skku-icampus-mcp](https://github.com/cwon-z/skku-icampus-mcp) and the [Brave browser](https://brave.com). In a terminal:

```bash
git clone https://github.com/cwon-z/skku-icampus-mcp ~/skku-icampus-mcp
```
```bash
cd ~/skku-icampus-mcp && uv sync && uv run playwright install chromium
```

Then in Claude Code:

```
/canvas-lecture-notes:lecture-notes "Course name" 9-15
```

Claude creates the settings file (`.env`) and starts the server. When it gives you the **login command, run it yourself** and sign in with your university ID in the window that opens. Your password is not stored; only the signed-in session stays on your Mac.

## 4. Speed
On one M-series Mac, a video of about 12 minutes took just over a minute. Model download and note writing are extra, and speed varies by machine.

## 5. What has been tested
- Tested: install from GitHub, the files source through to study notes, SKKU iCampus transcription
- **Not tested against a real Canvas server** (source B)

## Notes
- Use it only for courses you are enrolled in, for personal study. Do not share videos, transcripts or notes.
- Source C can fetch videos even when the instructor disabled downloading. Check your school's rules and copyright first.
- Speech recognition and notes can be wrong. Verify article numbers, figures and names against your textbook.
- Not an official tool of any school, Canvas, or the upstream project.
