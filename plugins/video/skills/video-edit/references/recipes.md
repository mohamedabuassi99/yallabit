# ffmpeg recipes

Short recipes for what `edit_render.py` does not cover. Replace `in.mp4` and `out.mp4` with your files.

## Look and clean

```bash
# Stabilise shaky handheld (needs a build with vidstab; check: ffmpeg -filters | grep vidstab)
ffmpeg -i in.mp4 -vf vidstabdetect=result=t.trf -f null -
ffmpeg -i in.mp4 -vf vidstabtransform=input=t.trf:smoothing=20,unsharp out.mp4
# no vidstab → a light crop-zoom hides small shake:
ffmpeg -i in.mp4 -vf "scale=iw*1.08:-2,crop=iw/1.08:ih/1.08" out.mp4

# Warm, a bit more punch (travel look)
ffmpeg -i in.mp4 -vf "eq=contrast=1.06:saturation=1.15:gamma=0.98,colorbalance=rs=.04:bs=-.04" out.mp4

# Apply a .cube LUT
ffmpeg -i in.mp4 -vf "lut3d=file=look.cube" out.mp4

# iPhone HDR (HLG/Dolby Vision) looks grey/washed → tone-map to SDR (needs zscale; else just add contrast)
ffmpeg -i in.mov -vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" out.mp4

# Blur a face/plate region (x,y,w,h) for a time range
ffmpeg -i in.mp4 -filter_complex "[0:v]crop=200:200:600:400,boxblur=20[b];[0:v][b]overlay=600:400:enable='between(t,2,5)'" out.mp4
```

## Time

```bash
# Slow motion from 60/120 fps footage (play at 30 fps)
ffmpeg -i in.mov -vf "setpts=PTS*2,fps=30" -an out.mp4
# Timelapse 8×
ffmpeg -i in.mp4 -vf "setpts=PTS/8,fps=30" -an out.mp4
# Reverse (short clips only)
ffmpeg -i in.mp4 -vf reverse -af areverse out.mp4
# Freeze frame for 1 s at the end
ffmpeg -i in.mp4 -vf "tpad=stop_mode=clone:stop_duration=1" out.mp4
```

## Sound

```bash
# Find speech gaps to cut (long videos)
ffmpeg -i in.mp4 -af silencedetect=noise=-35dB:d=0.6 -f null - 2>&1 | grep silence_
# Reduce wind/hum on voice
ffmpeg -i in.mp4 -af "highpass=f=90,afftdn=nf=-25,loudnorm=I=-16" -c:v copy out.mp4
# Extract voice for transcription
ffmpeg -i in.mp4 -vn -ac 1 -ar 16000 voice.wav
# Find beats in music roughly (onsets) — cut on these times
ffmpeg -i music.mp3 -af "silencedetect=noise=-30dB:d=0.05" -f null - 2>&1 | grep silence_end
```

## Shape and size

```bash
# 16:9 → 9:16 crop keeping the left third (focus) — or use "focus" in the EDL
ffmpeg -i in.mp4 -vf "scale=-2:1920,crop=1080:1920:(iw-1080)*0.33:0" out.mp4
# 9:16 → 16:9 with blurred sides
ffmpeg -i in.mp4 -filter_complex "[0:v]split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,gblur=sigma=40[bg];[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0" out.mp4
# Join parts with the same format
printf "file 'a.mp4'\nfile 'b.mp4'\n" > list.txt && ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4
# Crossfade two clips (0.5 s) — re-encodes
ffmpeg -i a.mp4 -i b.mp4 -filter_complex "[0:v][1:v]xfade=transition=fade:duration=0.5:offset=4.5[v];[0:a][1:a]acrossfade=d=0.5[a]" -map "[v]" -map "[a]" out.mp4
```

## Export

```bash
# WhatsApp / small share
ffmpeg -i in.mp4 -vf scale=720:-2 -c:v libx264 -crf 26 -preset slow -c:a aac -b:a 128k -movflags +faststart small.mp4
# Fit under a size limit (e.g. 15 MB for a 30 s video): bitrate ≈ 15*8000/30 − 128 ≈ 3800k
ffmpeg -i in.mp4 -c:v libx264 -b:v 3800k -maxrate 4000k -bufsize 8000k -c:a aac -b:a 128k out.mp4
# GIF preview
ffmpeg -i in.mp4 -vf "fps=12,scale=480:-2:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" out.gif
# Cover frame at 3.2 s
ffmpeg -ss 3.2 -i in.mp4 -frames:v 1 -q:v 2 cover.jpg
# Photos from HEIC (macOS)
sips -s format jpeg IMG.HEIC --out IMG.jpg
```

## Platform cheat sheet

| Platform | Ratio | Size | Length | Notes |
|---|---|---|---|---|
| Reels | 9:16 | 1080×1920 | ≤ 90 s works best | keep text out of the bottom 20 % and the right edge |
| TikTok | 9:16 | 1080×1920 | 15–60 s | hook in 1 s |
| Shorts | 9:16 | 1080×1920 | ≤ 60 s | loop-friendly ending |
| Snap Spotlight | 9:16 | 1080×1920 | 5–60 s | |
| YouTube | 16:9 | 1920×1080 / 3840×2160 | any | chapters in description, 1280×720 thumbnail |
| IG feed video | 4:5 | 1080×1350 | ≤ 60 s | |
| X | 16:9 or 1:1 | 1920×1080 | ≤ 2:20 | |
