#!/usr/bin/env python3
"""ref_study.py: study a reference video (a file, or a YouTube/TikTok/Instagram link).

Gives you what you need to copy a video's *rhythm*, never its content:
  - length, size, fps
  - every cut (scene change) with its time, average shot length, cuts per 10 s
  - hook.jpg   : the first 3 seconds, one frame every 0.5 s
  - shots.jpg  : one frame per shot (up to 24), in order
  - report.md  : all of the above in one file

Usage:
  python3 ref_study.py <file-or-url> [--out DIR] [--threshold 0.3]

Links need yt-dlp (brew install yt-dlp / pip install yt-dlp). Without it, ask the
user to send the file itself. Needs ffmpeg + ffprobe. Dependency-free otherwise.
Use the download only to study it; never reuse its footage, music or words.
"""
import json
import os
import re
import shutil
import subprocess
import sys


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def die(msg, code=2):
    print(msg)
    sys.exit(code)


def fetch(url, out):
    if not shutil.which("yt-dlp"):
        die("✖ yt-dlp مو مركّب. ركّبه: brew install yt-dlp (أو pip install yt-dlp)\n"
            "  أو اطلب من المستخدم يرسل ملف الفيديو نفسه.\n"
            "✖ yt-dlp is not installed. Install it, or ask the user for the video file.")
    target = os.path.join(out, "ref.%(ext)s")
    r = run(["yt-dlp", "-q", "--no-playlist", "-f", "bv*[height<=720]+ba/b[height<=720]/b",
             "--merge-output-format", "mp4", "-o", target, url])
    if r.returncode != 0:
        die("✖ ما قدرت أنزّل الرابط (خاص، محذوف، أو يحتاج تسجيل دخول). اطلب الملف نفسه.\n" + r.stderr[-400:])
    for f in os.listdir(out):
        if f.startswith("ref."):
            return os.path.join(out, f)
    die("✖ التحميل ما طلّع ملف.")


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path])
    if r.returncode != 0:
        die("✖ ffprobe ما قدر يقرأ الملف: " + r.stderr[-300:])
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s.get("codec_type") == "video"), None)
    if not v:
        die("✖ الملف ما فيه فيديو.")
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    fps = float(num) / float(den) if float(den) else 0
    return dict(dur=float(d["format"].get("duration", 0)), w=v["width"], h=v["height"], fps=fps,
                audio=any(s.get("codec_type") == "audio" for s in d["streams"]))


def cuts(path, thr):
    r = run(["ffmpeg", "-hide_banner", "-i", path, "-an", "-vf",
             f"select='gt(scene,{thr})',showinfo", "-f", "null", "-"])
    return [float(m) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def sheet(path, times, out_png, cols, width=270):
    if not times:
        return False
    tmp = out_png + ".d"
    os.makedirs(tmp, exist_ok=True)
    for i, t in enumerate(times):
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
             "-vf", f"scale={width}:-2,drawtext=text='{t:.1f}s':x=8:y=8:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6",
             os.path.join(tmp, f"{i:03d}.png")])
    frames = sorted(f for f in os.listdir(tmp) if f.endswith(".png"))
    if not frames:
        # drawtext may be missing from this ffmpeg build: retry without labels
        for i, t in enumerate(times):
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
                 "-vf", f"scale={width}:-2", os.path.join(tmp, f"{i:03d}.png")])
        frames = sorted(f for f in os.listdir(tmp) if f.endswith(".png"))
    if not frames:
        return False
    rows = (len(frames) + cols - 1) // cols
    run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(tmp, "%03d.png"),
         "-vf", f"tile={cols}x{rows}:padding=6:color=white", "-frames:v", "1", "-q:v", "3", out_png])
    shutil.rmtree(tmp, ignore_errors=True)
    return os.path.exists(out_png)


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    src = args[0]
    out = args[args.index("--out") + 1] if "--out" in args else "ref-study"
    thr = float(args[args.index("--threshold") + 1]) if "--threshold" in args else 0.3
    os.makedirs(out, exist_ok=True)
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            die(f"✖ {tool} مو مركّب (brew install ffmpeg / sudo apt install ffmpeg / winget install ffmpeg)")

    path = fetch(src, out) if re.match(r"https?://", src) else src
    if not os.path.exists(path):
        die(f"✖ الملف مو موجود: {path}")
    info = probe(path)
    dur = info["dur"]
    c = [t for t in cuts(path, thr) if 0.2 < t < dur - 0.1]
    bounds = [0.0] + c + [dur]
    shots = [b - a for a, b in zip(bounds, bounds[1:]) if b - a > 0.05]
    avg = sum(shots) / len(shots) if shots else dur
    per10 = len(c) / dur * 10 if dur else 0
    hook_cuts = [t for t in c if t <= 3]

    mids = [(a + b) / 2 for a, b in zip(bounds, bounds[1:])]
    if len(mids) > 24:
        step = len(mids) / 24
        mids = [mids[int(i * step)] for i in range(24)]
    sheet(path, [x * 0.5 for x in range(7) if x * 0.5 < dur], os.path.join(out, "hook.jpg"), cols=7)
    sheet(path, mids, os.path.join(out, "shots.jpg"), cols=6)

    pace = "سريع جداً" if avg < 1.2 else "سريع" if avg < 2.2 else "متوسط" if avg < 4 else "هادي"
    shape = "عمودي 9:16" if info["h"] > info["w"] else "أفقي 16:9" if info["w"] > info["h"] else "مربع"
    lines = [
        "# دراسة فيديو مرجعي",
        f"- المصدر: {src}",
        f"- الطول: {dur:.1f} ث · {info['w']}×{info['h']} ({shape}) · {info['fps']:.0f} fps · صوت: {'نعم' if info['audio'] else 'لا'}",
        f"- القطعات: {len(c)} · متوسط اللقطة {avg:.1f} ث · {per10:.1f} قطعة كل 10 ث → الإيقاع: **{pace}**",
        f"- أول 3 ثواني: {len(hook_cuts)} قطعة" + (" (هوك سريع)" if len(hook_cuts) >= 2 else ""),
        f"- أطول لقطة: {max(shots):.1f} ث" if shots else "",
        "",
        "## أوقات القطعات (ث)",
        ", ".join(f"{t:.1f}" for t in c) or "ما فيه قطعات واضحة (لقطة وحدة أو مونتاج ناعم)",
        "",
        "## افتح الصور وشوف بنفسك",
        "- `hook.jpg`: أول 3 ثواني (وش يتحرك، وش مكتوب، وين الوجه/المنتج)",
        "- `shots.jpg`: لقطة من كل مشهد (الألوان، مكان النص، نوع اللقطات)",
        "",
        "## اكتب بعد ما تشوف (هذا شغلك مو شغل السكربت)",
        "- نوع الهوك: ألم / نتيجة / سؤال / صدمة / وعد",
        "- الكابشن: حجم الخط، مكانه، كم كلمة بالسطر، يتحرك ولا ثابت",
        "- الحركات: zoom، whip، split، ستيكرات، أصوات",
        "- القصة: كيف تبدأ، وين الذروة، كيف تخلص (CTA؟ loop؟)",
        "",
        "> ناخذ الإيقاع والأسلوب بس. لا نصوص، لا لقطات، لا موسيقى، ولا شخصيات من الفيديو.",
    ]
    rep = os.path.join(out, "report.md")
    open(rep, "w", encoding="utf-8").write("\n".join(l for l in lines if l is not None) + "\n")
    print("\n".join(lines[:6]))
    print(f"✓ {rep} · hook.jpg · shots.jpg في {out}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
