#!/usr/bin/env python3
"""Render an edit from an edit list (edl.json) with ffmpeg — the user's own clips and photos.

  python3 edit_render.py edl.json            # full render
  python3 edit_render.py edl.json --draft    # fast low-res preview

edl.json (paths are relative to the edl file):
{
  "format": "9:16",            // 9:16 | 16:9 | 1:1 | 4:5
  "fit": "crop",               // crop (fill) | blur (whole frame on blurred background)
  "fps": 30,
  "out": "out/reel.mp4",
  "items": [
    {"src": "trip/IMG_0101.MOV", "in": 3.2, "out": 5.0},
    {"src": "trip/IMG_0102.MOV", "in": 0, "out": 2.4, "speed": 1.5, "mute": true,
     "text": "وصلنا 🏔️", "text_pos": "top", "fit": "blur", "focus": 0.3},
    {"src": "trip/photo.jpg", "dur": 2.0, "move": "zoom"}       // photos: zoom | pan | none
  ],
  "music": "music.mp3", "music_vol": 0.25, "duck": true, "music_start": 0,
  "subs": "subs.srt",          // optional, burned as styled captions
  "lufs": -14,
  "fade": 0.4                  // fade in/out at start and end, seconds
}

Text and captions are drawn with headless Chrome (proper Arabic shaping, emoji),
so no special ffmpeg build is needed.
"""
import json, os, re, shutil, subprocess, sys, tempfile, html, platform

SIZES = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}
PHOTO = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".dng"}
FONT = "-apple-system,'SF Arabic','Geeza Pro','Noto Sans Arabic','Noto Naskh Arabic','Segoe UI',Tahoma,'Apple Color Emoji','Noto Color Emoji',sans-serif"


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"✗ {' '.join(cmd[:6])} …\n{r.stderr[-1500:]}")
    return r.stdout


def chrome():
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    if platform.system() == "Darwin":
        for p in ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  "/Applications/Chromium.app/Contents/MacOS/Chromium",
                  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                  "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"]:
            if os.path.exists(p):
                return p
    if platform.system() == "Windows":
        for base in [os.environ.get("PROGRAMFILES", ""), os.environ.get("PROGRAMFILES(X86)", ""), os.environ.get("LOCALAPPDATA", "")]:
            p = os.path.join(base, "Google", "Chrome", "Application", "chrome.exe")
            if os.path.exists(p):
                return p
    for n in ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"]:
        if shutil.which(n):
            return shutil.which(n)
    return None


def text_png(text, w, h, pos, path, tmp, kind="title"):
    """Transparent full-frame PNG with the text placed in the platform safe zone."""
    ch = chrome()
    if not ch:
        print("! Chrome not found — skipping text overlays (set CHROME=/path/to/chrome)")
        return False
    vert = h > w
    top = {"top": "14%" if vert else "8%", "center": "45%", "bottom": "66%" if vert else "78%"}[pos]
    size = int(w * (0.072 if kind == "title" else 0.05))
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{w}px;height:{h}px;background:transparent;overflow:hidden}}
.t{{position:absolute;left:7%;right:7%;top:{top};text-align:center;font-family:{FONT};
font-size:{size}px;font-weight:800;line-height:1.25;color:#fff}}
.t span{{background:rgba(0,0,0,.55);padding:.12em .45em;border-radius:.35em;
-webkit-box-decoration-break:clone;box-decoration-break:clone}}
</style></head><body><div class="t" dir="auto"><span>{html.escape(text).replace(chr(10), '<br>')}</span></div></body></html>"""
    hp = os.path.join(tmp, os.path.basename(path) + ".html")
    open(hp, "w", encoding="utf-8").write(page)
    subprocess.run([ch, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                    f"--user-data-dir={os.path.join(tmp, 'chrome')}",
                    "--default-background-color=00000000", f"--window-size={w},{h}",
                    f"--screenshot={path}", "file://" + hp], capture_output=True, timeout=60)
    return os.path.exists(path)


def has_audio(src):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    return bool(out.strip())


def atempo(speed):
    parts, s = [], speed
    while s > 2.0:
        parts.append("atempo=2.0"); s /= 2.0
    while s < 0.5:
        parts.append("atempo=0.5"); s /= 0.5
    parts.append(f"atempo={s:.4f}")
    return ",".join(parts)


def fit_chain(fit, W, H, focus=0.5):
    """focus: 0 = keep left/top, 0.5 = centre, 1 = right/bottom (for crop)."""
    if fit == "blur":
        return (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                f"gblur=sigma=40,eq=brightness=-0.12[bg];[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];"
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2")
    return (f"scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H}:(iw-{W})*{focus}:(ih-{H})*{focus}")


def segment(it, i, base, cfg, W, H, tmp, draft):
    src = os.path.join(base, it["src"])
    if not os.path.exists(src):
        sys.exit(f"✗ missing {src}")
    fps = cfg.get("fps", 30)
    out = os.path.join(tmp, f"seg{i:03d}.mp4")
    fit = it.get("fit", cfg.get("fit", "crop"))
    focus = float(it.get("focus", 0.5))
    photo = os.path.splitext(src)[1].lower() in PHOTO
    inputs, vf, af = [], "", ""
    if photo:
        dur = float(it.get("dur", 2.0))
        inputs = ["-loop", "1", "-t", f"{dur}", "-i", src]
        move = it.get("move", "zoom")
        BW, BH = int(W * 1.12) // 2 * 2, int(H * 1.12) // 2 * 2
        vf = fit_chain(fit, BW, BH, focus) + f",fps={fps}"
        if move == "zoom":
            vf += (f",scale=w='trunc({W}*(1.0+0.1*t/{dur})/2)*2':h='trunc({H}*(1.0+0.1*t/{dur})/2)*2':eval=frame"
                   f",crop={W}:{H}")
        elif move == "pan":
            vf += f",crop={W}:{H}:x='({BW}-{W})*t/{dur}':y='({BH}-{H})/2'"
        else:
            vf += f",crop={W}:{H}"
        speed, aud = 1.0, False
    else:
        a, b = float(it.get("in", 0)), it.get("out")
        speed = float(it.get("speed", 1.0))
        inputs = ["-ss", f"{a}"] + (["-t", f"{float(b) - a}"] if b is not None else []) + ["-i", src]
        vf = fit_chain(fit, W, H, focus) + f",setpts=PTS/{speed},fps={fps}"
        aud = has_audio(src) and not it.get("mute")
        dur = None
    if it.get("text"):
        png = os.path.join(tmp, f"txt{i:03d}.png")
        if text_png(it["text"], W, H, it.get("text_pos", "top"), png, tmp):
            inputs += ["-i", png]
            vf = f"[0:v]{vf}[v0];[v0][1:v]overlay=0:0"
        else:
            vf = f"[0:v]{vf}"
    else:
        vf = f"[0:v]{vf}"
    vf += ",format=yuv420p,setsar=1[v]"
    if aud:
        af = f"[0:a]{atempo(speed) if speed != 1 else 'anull'},aresample=48000,aformat=channel_layouts=stereo,volume={it.get('vol', 1.0)}[a]"
        amap = ["-map", "[a]"]
        fc = vf + ";" + af
        extra = []
    else:
        fc = vf
        extra = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        amap = ["-map", f"{len([x for x in inputs if x == '-i'])}:a", "-shortest"]
    enc = ["-c:v", "libx264", "-preset", "ultrafast" if draft else "medium", "-crf", "28" if draft else "18",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    run(["ffmpeg", "-v", "error", "-y"] + inputs + extra + ["-filter_complex", fc, "-map", "[v]"] + amap + enc + [out])
    return out


def srt_cues(path):
    txt = open(path, encoding="utf-8-sig").read()
    cues = []
    for block in re.split(r"\n\s*\n", txt.strip()):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", block)
        if not m:
            continue
        g = list(map(int, m.groups()))
        a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        b = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        body = block[m.end():].strip()
        if body:
            cues.append((a, b, body))
    return cues


def probe_dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args or "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__); return
    for t in ("ffmpeg", "ffprobe"):
        if not shutil.which(t):
            sys.exit(f"✗ {t} not found — install: brew install ffmpeg  (Windows: winget install ffmpeg)")
    draft = "--draft" in sys.argv
    edl = os.path.abspath(args[0]); base = os.path.dirname(edl)
    cfg = json.load(open(edl, encoding="utf-8"))
    W, H = SIZES[cfg.get("format", "9:16")]
    if draft:
        W, H = W // 2 // 2 * 2, H // 2 // 2 * 2
    out = os.path.join(base, cfg.get("out", "out/edit.mp4"))
    if draft:
        out = re.sub(r"(\.\w+)$", r"-draft\1", out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="yalla-edit-")
    try:
        segs = []
        for i, it in enumerate(cfg["items"]):
            segs.append(segment(it, i, base, cfg, W, H, tmp, draft))
            print(f"  ✓ {i + 1}/{len(cfg['items'])} {it['src']}")
        lst = os.path.join(tmp, "list.txt")
        open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
        joined = os.path.join(tmp, "joined.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
        total = probe_dur(joined)

        inputs, fc, vlab, alab, n = ["-i", joined], [], "0:v", "0:a", 1
        # captions from SRT
        if cfg.get("subs"):
            for k, (a, b, body) in enumerate(srt_cues(os.path.join(base, cfg["subs"]))):
                png = os.path.join(tmp, f"sub{k:03d}.png")
                if not text_png(body, W, H, cfg.get("subs_pos", "bottom"), png, tmp, kind="sub"):
                    break
                inputs += ["-i", png]
                fc.append(f"[{vlab}][{n}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[s{k}]")
                vlab, n = f"s{k}", n + 1
        fade = float(cfg.get("fade", 0.4))
        if fade:
            fc.append(f"[{vlab}]fade=t=in:d={fade},fade=t=out:st={max(total - fade, 0):.3f}:d={fade}[vf]")
            vlab = "vf"
        # music bed
        if cfg.get("music"):
            inputs += ["-ss", str(cfg.get("music_start", 0)), "-i", os.path.join(base, cfg["music"])]
            m = n
            fc.append(f"[{m}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                      f"volume={cfg.get('music_vol', 0.25)},afade=t=out:st={max(total - 1.5, 0):.3f}:d=1.5[mu]")
            if cfg.get("duck", True):
                fc.append(f"[0:a]asplit[v1][v2];[mu][v1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md];"
                          f"[v2][md]amix=inputs=2:duration=first:normalize=0[mx]")
            else:
                fc.append(f"[0:a][mu]amix=inputs=2:duration=first:normalize=0[mx]")
            alab = "mx"
        lufs = cfg.get("lufs", -14)
        fc.append(f"[{alab}]loudnorm=I={lufs}:TP=-1.5:LRA=11,aresample=48000"
                  + (f",afade=t=in:d={fade},afade=t=out:st={max(total - fade, 0):.3f}:d={fade}" if fade else "") + "[af]")
        vmap = f"[{vlab}]" if vlab != "0:v" else "0:v"
        run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", vmap, "-map", "[af]",
             "-c:v", "libx264", "-preset", "ultrafast" if draft else "slow", "-crf", "28" if draft else "19",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
        mb = os.path.getsize(out) / 1e6
        print(f"✓ {out}  ({total:.1f}s · {W}×{H} · {mb:.1f} MB)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
