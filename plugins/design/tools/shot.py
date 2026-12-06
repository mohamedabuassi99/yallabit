#!/usr/bin/env python3
"""Render HTML designs to images with headless Chrome/Edge.

  python3 shot.py post/slide-1.html [more.html ...] [--jpg] [--out DIR]
  python3 shot.py post/                     # every .html in the folder

Size comes from <meta name="size" content="1080x1350"> in each file (default 1080x1350).
PNG keeps transparency; --jpg also writes a JPEG (smaller, for posting).
Then a contact sheet  <out>/sheet.jpg  is made when ffmpeg is available.
"""
import glob, os, platform, re, shutil, subprocess, sys, tempfile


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
            for sub in (("Google", "Chrome", "Application", "chrome.exe"), ("Microsoft", "Edge", "Application", "msedge.exe")):
                p = os.path.join(base, *sub)
                if os.path.exists(p):
                    return p
    for n in ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"]:
        if shutil.which(n):
            return shutil.which(n)
    sys.exit("✗ Chrome/Edge not found — install Google Chrome, or set CHROME=/path/to/chrome")


def main():
    a = sys.argv[1:]
    if not a or "-h" in a or "--help" in a:
        print(__doc__); return
    jpg = "--jpg" in a
    out = a[a.index("--out") + 1] if "--out" in a else None
    files = []
    skip = {a[a.index("--out") + 1]} if "--out" in a else set()
    for x in a:
        if x.startswith("--") or x in skip:
            continue
        files += sorted(glob.glob(os.path.join(x, "*.html"))) if os.path.isdir(x) else [x]
    if not files:
        sys.exit("✗ no .html files")
    ch, prof = chrome(), tempfile.mkdtemp(prefix="yalla-shot-")
    made = []
    try:
        for f in files:
            src = open(f, encoding="utf-8").read()
            m = re.search(r'name=["\']size["\']\s+content=["\'](\d+)x(\d+)', src)
            w, h = (int(m.group(1)), int(m.group(2))) if m else (1080, 1350)
            d = out or os.path.dirname(os.path.abspath(f))
            os.makedirs(d, exist_ok=True)
            png = os.path.join(d, os.path.splitext(os.path.basename(f))[0] + ".png")
            subprocess.run([ch, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                            f"--user-data-dir={prof}", "--force-device-scale-factor=1",
                            "--default-background-color=00000000", "--virtual-time-budget=3000",
                            f"--window-size={w},{h}", f"--screenshot={png}", "file://" + os.path.abspath(f)],
                           capture_output=True, timeout=90)
            if not os.path.exists(png):
                print(f"✗ {f}"); continue
            made.append(png)
            msg = f"✓ {png}  {w}×{h}"
            if jpg and shutil.which("ffmpeg"):
                j = png[:-4] + ".jpg"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-q:v", "2", j])
                msg += "  + .jpg"
            print(msg)
        if len(made) > 1 and shutil.which("ffmpeg"):
            d = os.path.dirname(made[0])
            for k, p in enumerate(made):
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf",
                                "scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:(ow-iw)/2:(oh-ih)/2:color=0x222222",
                                os.path.join(prof, f"t{k:03d}.png")])
            cols = min(len(made), 5)
            rows = (len(made) + cols - 1) // cols
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(prof, "t%03d.png"),
                            "-vf", f"tile={cols}x{rows}:padding=8:color=0x111111", "-frames:v", "1",
                            os.path.join(d, "sheet.jpg")])
            print(f"✓ {os.path.join(d, 'sheet.jpg')}")
    finally:
        shutil.rmtree(prof, ignore_errors=True)


if __name__ == "__main__":
    main()
