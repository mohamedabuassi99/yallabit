#!/usr/bin/env python3
"""footage_scan.py: list everything a creator shot (videos + photos) so you can plan the edit.

For each file: type, length, size, vertical/horizontal, fps, when it was shot,
GPS if the camera saved it, and (videos) a strip of 4 frames to look at.
Sorted by time shot, so a trip reads in order.

Usage:
  python3 footage_scan.py <folder> [--out DIR]

Writes DIR/inventory.md and DIR/thumbs/<name>.jpg. Changes nothing in <folder>.
Needs ffmpeg + ffprobe. Dependency-free otherwise.
"""
import json
import os
import shutil
import subprocess
import sys

VID = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm", ".mts", ".3gp"}
IMG = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".dng"}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path])
    if r.returncode != 0:
        return None
    return json.loads(r.stdout or "{}")


def info(path, kind):
    d = probe(path) or {}
    fmt = d.get("format", {})
    tags = {k.lower(): v for k, v in (fmt.get("tags") or {}).items()}
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    w, h = v.get("width", 0), v.get("height", 0)
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = abs(int(sd["rotation"]))
    rot = rot or abs(int((v.get("tags") or {}).get("rotate", 0) or 0))
    if rot in (90, 270):
        w, h = h, w
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    fps = float(num) / float(den) if float(den or 0) else 0
    when = (tags.get("com.apple.quicktime.creationdate") or tags.get("creation_time")
            or (v.get("tags") or {}).get("creation_time") or "")
    gps = tags.get("com.apple.quicktime.location.iso6709") or tags.get("location") or ""
    if not when:
        when = "~" + __import__("datetime").datetime.fromtimestamp(os.path.getmtime(path)).isoformat(timespec="seconds")
    return dict(path=path, kind=kind, w=w, h=h, fps=fps,
                dur=float(fmt.get("duration", 0) or 0) if kind == "video" else 0,
                audio=any(s.get("codec_type") == "audio" for s in d.get("streams", [])),
                when=when, gps=gps, mb=os.path.getsize(path) / 1e6)


def strip(path, dur, out):
    tmp = out + ".d"
    os.makedirs(tmp, exist_ok=True)
    for i, f in enumerate((0.1, 0.35, 0.6, 0.85)):
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * f:.2f}", "-i", path, "-frames:v", "1",
             "-vf", "scale=-2:240", os.path.join(tmp, f"{i}.png")])
    n = len([x for x in os.listdir(tmp) if x.endswith(".png")])
    if n:
        run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(tmp, "%d.png"),
             "-vf", f"tile={n}x1:padding=4:color=white", "-frames:v", "1", "-q:v", "4", out])
    shutil.rmtree(tmp, ignore_errors=True)


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    src = a[0]
    out = a[a.index("--out") + 1] if "--out" in a else "footage-scan"
    for t in ("ffmpeg", "ffprobe"):
        if not shutil.which(t):
            print(f"✖ {t} مو مركّب (brew install ffmpeg / sudo apt install ffmpeg / winget install ffmpeg)")
            return 2
    os.makedirs(os.path.join(out, "thumbs"), exist_ok=True)
    items = []
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in sorted(files):
            ext = os.path.splitext(f)[1].lower()
            kind = "video" if ext in VID else "photo" if ext in IMG else None
            if kind:
                items.append(info(os.path.join(root, f), kind))
    if not items:
        print("✖ ما لقيت فيديوهات أو صور في المجلد.")
        return 1
    items.sort(key=lambda x: x["when"].lstrip("~"))

    vids = [x for x in items if x["kind"] == "video"]
    rows = []
    for i, x in enumerate(items, 1):
        name = os.path.relpath(x["path"], src)
        shape = "عمودي" if x["h"] > x["w"] else "أفقي" if x["w"] > x["h"] else "مربع"
        thumb = ""
        if x["kind"] == "video" and x["dur"] > 0:
            tp = os.path.join(out, "thumbs", f"{i:03d}.jpg")
            strip(x["path"], x["dur"], tp)
            thumb = f"thumbs/{i:03d}.jpg" if os.path.exists(tp) else ""
        vid = x["kind"] == "video"
        dur_s = f"{x['dur']:.1f}s" if vid else "-"
        fps_s = f"{x['fps']:.0f}" if vid else "-"
        rows.append(f"| {i} | {name} | {'🎬' if x['kind'] == 'video' else '📷'} | "
                    f"{dur_s} | {x['w']}×{x['h']} {shape} | {fps_s} | "
                    f"{'نعم' if x['audio'] else '-'} | {x['when'][:19]} | {x['gps'] or '-'} | {thumb} |")
    total = sum(x["dur"] for x in vids)
    lines = [
        "# جرد المواد",
        f"- المجلد: {src}",
        f"- {len(vids)} فيديو ({total / 60:.1f} دقيقة) · {len(items) - len(vids)} صورة · "
        f"{sum(x['mb'] for x in items) / 1000:.2f} GB",
        f"- عمودي: {sum(1 for x in items if x['h'] > x['w'])} · أفقي: {sum(1 for x in items if x['w'] > x['h'])}",
        "- الوقت اللي يبدأ بـ ~ = تاريخ الملف مو تاريخ التصوير (غير مؤكد)",
        "",
        "| # | الملف | نوع | طول | مقاس | fps | صوت | وقت التصوير | GPS | صور |",
        "|---|---|---|---|---|---|---|---|---|---|",
        *rows,
        "",
        "## الخطوة الجاية (شغلك)",
        "افتح صور `thumbs/` وعلّم أحلى اللقطات: وش فيها، وين أحلى ثانية، وهل فيها كلام مهم.",
    ]
    p = os.path.join(out, "inventory.md")
    open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines[:4]))
    print(f"✓ {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
