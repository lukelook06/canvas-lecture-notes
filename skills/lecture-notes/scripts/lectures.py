#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["av<17", "mlx-whisper", "httpx", "numpy", "pillow"]
# ///
"""Transcribe course videos and collect slide sheets.

Three sources:
  files   local video/audio files or folders (any school, any platform)
  canvas  video/audio files uploaded to a Canvas course (CANVAS_BASE_URL, CANVAS_API_TOKEN)
  skku    SKKU iCampus lecture videos through a running `icampus serve` (cwon-z/skku-icampus-mcp)
"""
import argparse
import os
import re
import sys
import time
from pathlib import Path

import httpx

HOME = Path(os.environ.get("ICAMPUS_HOME", "~/skku-icampus-mcp")).expanduser()
URL = os.environ.get("ICAMPUS_MCP_API_URL", "http://127.0.0.1:9013")
MODEL = "mlx-community/whisper-large-v3-turbo"
MEDIA = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v", ".mp3", ".m4a", ".wav", ".aac"}


def client():
    token = os.environ.get("ICAMPUS_MCP_API_TOKEN")
    env = HOME / ".env"
    if not token and env.exists():
        found = re.search(r"^ICAMPUS_MCP_API_TOKEN=(.+)$", env.read_text(), re.M)
        token = found.group(1).strip().strip("\"'") if found else None
    if not token:
        sys.exit(f"ICAMPUS_MCP_API_TOKEN not found (env or {env})")
    return httpx.Client(base_url=f"{URL}/api/v1", headers={"Authorization": f"Bearer {token}"}, timeout=120)


def parse_weeks(text):
    weeks = set()
    for part in text.split(","):
        a, _, b = part.partition("-")
        weeks.update(range(int(a), int(b or a) + 1))
    return weeks


def select(api, course, weeks):
    res = api.get("/lectures", params={"limit": 500})
    res.raise_for_status()
    body = res.json()
    if body.get("truncated"):
        print("warning: lecture list truncated at 500", file=sys.stderr)
    squash = lambda s: re.sub(r"\s", "", s or "")
    found = [x for x in body["items"]
             if x.get("video")
             and (not course or squash(course) in squash(x["course"]))
             and (not weeks or x["week_no"] in weeks)]
    return sorted(found, key=lambda x: (x["course"], x["week_no"] or 0, x["title"]))


def local_items(paths):
    found = []
    for raw in paths:
        path = Path(raw).expanduser()
        if not path.exists():
            sys.exit(f"not found: {path}")
        files = sorted(path.rglob("*")) if path.is_dir() else [path]
        found += [{"item_id": str(f.resolve()), "title": f.stem, "week_no": None, "path": f}
                  for f in files if f.suffix.lower() in MEDIA and not f.name.startswith(".")]
    return found


def canvas_client():
    base, token = os.environ.get("CANVAS_BASE_URL", "").rstrip("/"), os.environ.get("CANVAS_API_TOKEN")
    if not base or not token:
        sys.exit("set CANVAS_BASE_URL (e.g. https://canvas.school.edu) and CANVAS_API_TOKEN")
    url = httpx.URL(base)
    if url.scheme != "https" and url.host not in ("127.0.0.1", "localhost"):
        sys.exit("CANVAS_BASE_URL must use https")
    return httpx.Client(base_url=base, headers={"Authorization": f"Bearer {token}"}, timeout=120,
                        follow_redirects=True)


def paged(api, url, params=None):
    while url:
        res = api.get(url, params=params)
        res.raise_for_status()
        yield from res.json()
        url, params = res.links.get("next", {}).get("url"), None
        if url and httpx.URL(url).host != api.base_url.host:
            raise RuntimeError("next page points to another host")


def canvas_items(api, course):
    squash = lambda s: re.sub(r"\s", "", s or "").lower()
    courses = [c for c in paged(api, "/api/v1/courses", {"enrollment_state": "active", "per_page": 100})
               if c.get("name") and (not course or squash(course) in squash(c["name"]))]
    found = []
    for c in courses:
        try:
            files = list(paged(api, f"/api/v1/courses/{c['id']}/files",
                               {"content_types[]": ["video", "audio"], "per_page": 100}))
        except httpx.HTTPStatusError as exc:  # many courses hide the Files tab from students
            print(f"warning: {c['name']}: files not readable ({exc.response.status_code})", file=sys.stderr)
            continue
        found += [{"item_id": str(f["id"]), "title": Path(f["display_name"]).stem, "week_no": None,
                   "course": c["name"], "url": f["url"], "suffix": Path(f["display_name"]).suffix or ".mp4"}
                  for f in files if f.get("url")]
    return sorted(found, key=lambda x: (x["course"], x["title"]))


def download(api, url, path):
    with api.stream("GET", url) as res, open(path, "wb") as out:
        res.raise_for_status()
        for chunk in res.iter_bytes():
            out.write(chunk)


def safe_name(item, used):
    name = re.sub(r'[\\/:*?"<>|,\s]+', "_", item["title"]).strip("_.")[:60] or item["item_id"]
    if item.get("week_no"):
        name = f"wk{item['week_no']:02d}_{name}"
    return f"{name}_{item['item_id']}" if name in used else name


def load_audio(path):
    import av
    import numpy as np
    resampler = av.AudioResampler(format="flt", layout="mono", rate=16000)
    chunks = []
    with av.open(str(path)) as video:
        for frame in video.decode(audio=0):
            chunks += [x.to_ndarray().ravel() for x in resampler.resample(frame)]
    chunks += [x.to_ndarray().ravel() for x in resampler.resample(None)]
    return np.concatenate(chunks)


def change_tempo(audio, speed):
    import av
    import av.filter
    import numpy as np
    if speed == 1:
        return audio
    graph = av.filter.Graph()
    src = graph.add_abuffer(format="flt", sample_rate=16000, layout="mono")
    tempo = graph.add("atempo", str(speed))
    fmt = graph.add("aformat", "sample_fmts=flt:sample_rates=16000:channel_layouts=mono")
    sink = graph.add("abuffersink")
    src.link_to(tempo)
    tempo.link_to(fmt)
    fmt.link_to(sink)
    graph.configure()
    frame = av.AudioFrame.from_ndarray(audio[None, :], format="flt", layout="mono")
    frame.sample_rate = 16000
    graph.push(frame)
    graph.push(None)
    out = []
    while True:
        try:
            out.append(graph.pull().to_ndarray().ravel())
        except (av.error.EOFError, av.error.BlockingIOError):
            return np.concatenate(out)


def transcribe(path, speed, language):
    import mlx_whisper
    result = mlx_whisper.transcribe(change_tempo(load_audio(path), speed), path_or_hf_repo=MODEL,
                                    language=language, condition_on_previous_text=False)
    lines = []
    for seg in result["segments"]:
        sec = int(seg["start"] * speed)  # back to the position in the original video
        lines.append(f"[{sec // 60:02d}:{sec % 60:02d}] {seg['text'].strip()}")
    return "\n".join(lines) + "\n"


def slides(path, base):
    """One frame every 20 s, kept only when the picture changed, 12 to a sheet."""
    import av
    from PIL import Image, ImageChops, ImageDraw, ImageStat
    shots, last = [], None
    with av.open(str(path)) as video:
        if not video.streams.video:
            return 0
        stream = video.streams.video[0]
        for t in range(10, int(video.duration / av.time_base), 20):
            video.seek(int(t / stream.time_base), stream=stream)
            for frame in video.decode(stream):
                if frame.time < t:
                    continue
                image = frame.to_image()
                small = image.convert("L").resize((160, 90))
                if last is None or ImageStat.Stat(ImageChops.difference(small, last)).mean[0] > 2.5:
                    last = small
                    image.thumbnail((640, 640))
                    ImageDraw.Draw(image).text((5, 5), f"{t // 60:02d}:{t % 60:02d}", fill="red")
                    shots.append(image)
                break
    for n in range(0, len(shots), 12):
        group = shots[n:n + 12]
        w, h = group[0].size
        sheet = Image.new("RGB", (w * 3, h * ((len(group) + 2) // 3)), "white")
        for i, image in enumerate(group):
            sheet.paste(image, ((i % 3) * w, (i // 3) * h))
        sheet.save(f"{base}_slides{n // 12 + 1}.jpg", quality=80)
    return len(shots)


def fetch(api, item_id, path, wait=1800):
    deadline = time.time() + wait
    while True:
        res = api.get(f"/videos/{item_id}")
        res.raise_for_status()
        state = res.json()
        if state["state"] == "ready":
            break
        if state["state"] == "failed":
            raise RuntimeError(state.get("error"))
        if time.time() > deadline:
            raise TimeoutError("video download did not finish")
        time.sleep(10)
    with api.stream("GET", f"/videos/{item_id}/content") as res, open(path, "wb") as out:
        res.raise_for_status()
        for chunk in res.iter_bytes():
            out.write(chunk)


def safe_id(item):
    return re.sub(r"[^A-Za-z0-9-]", "", str(item["item_id"]))


def run(get, items, out, speed, language):
    out.mkdir(parents=True, exist_ok=True)
    used, done, failed = set(), [], []
    for item in items:
        name = safe_name(item, used)
        used.add(name)
        text = out / f"{name}.txt"
        own = item.get("path")  # the user's own file: read it, never delete it
        video = own or out / f"_{safe_id(item)}{item.get('suffix', '.mp4')}"
        if text.exists():
            print("skip", name, flush=True)
            done.append((name, text))
            continue
        try:
            start = time.time()
            if not own:
                get(item, video)
            script = transcribe(video, speed, language)
            count = slides(video, out / name)
            text.write_text(script, encoding="utf-8")  # written last: it marks the lecture as finished
            done.append((name, text))
            print("ok", name, f"{count} slides, {round(time.time() - start)}s", flush=True)
        except Exception as exc:
            failed.append(name)
            print("FAIL", name, repr(exc), flush=True)
        finally:
            if not own:
                video.unlink(missing_ok=True)
    whole = "".join(f"\n{'=' * 30}\n{n}\n{'=' * 30}\n{p.read_text(encoding='utf-8')}" for n, p in done)
    (out / "full-transcript.txt").write_text(whole, encoding="utf-8")
    print(f"done {len(done)}, failed {failed}")
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["list", "run"])
    parser.add_argument("--source", choices=["files", "canvas", "skku"], help="default: files if paths are given")
    parser.add_argument("paths", nargs="*", help="local files or folders (source: files)")
    parser.add_argument("--course", help="part of the course name (canvas, skku)")
    parser.add_argument("--weeks", type=parse_weeks, help="e.g. 9-15 or 3,5 (skku only)")
    parser.add_argument("--match", help="only titles containing this text")
    parser.add_argument("--ids", help="comma separated item ids (canvas, skku)")
    parser.add_argument("--out", type=Path, default=Path("lecture-notes-output"))
    parser.add_argument("--speed", type=float, default=1.5, help="audio speed for recognition (default 1.5)")
    parser.add_argument("--language", default="ko")
    args = parser.parse_args()
    source = args.source or ("files" if args.paths else None)
    if not source:
        sys.exit("give file paths, or --source canvas / --source skku")
    if args.weeks and source != "skku":
        sys.exit("--weeks works only with --source skku; use --match for other sources")
    get = None
    if source == "files":
        items = local_items(args.paths)
    elif source == "canvas":
        api = canvas_client()
        items = canvas_items(api, args.course)
        get = lambda item, path: download(api, item["url"], path)
    else:
        api = client()
        items = select(api, args.course, args.weeks)
        get = lambda item, path: fetch(api, item["item_id"], path)
    if args.ids:
        items = [x for x in items if x["item_id"] in args.ids.split(",")]
    if args.match:
        items = [x for x in items if args.match.lower() in x["title"].lower()]
    if not items:
        sys.exit("no matching lectures")
    if args.command == "list":
        for x in items:
            print(x["item_id"], x.get("course", ""), x.get("week", ""), x["title"].strip(), sep="\t")
        print(f"{len(items)} lectures")
        return 0
    if source != "files" and not (args.course or args.ids):
        sys.exit("run needs --course or --ids")
    return run(get, items, args.out, args.speed, args.language)


if __name__ == "__main__":
    sys.exit(main())
