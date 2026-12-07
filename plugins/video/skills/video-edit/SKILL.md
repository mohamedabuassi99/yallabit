---
name: video-edit
description: Edit the user's OWN footage and photos (a trip, an event, a day, a product shoot, a vlog) into finished content — a short reel/TikTok/Short (9:16), a long YouTube/vlog edit (16:9) with chapters, a highlights cut, story slides, a recap, plus cover/thumbnail and captions — cut with ffmpeg on the user's machine. Scans the folder first, picks the best moments itself, writes the voice-over/captions itself, asks for a reference video or link to match a style. Use when the user says "عندي فيديوهات من رحلتي", "سوّلي مونتاج", "قصّ لي ريل من هالمقاطع", "vlog", "edit my footage", "make a reel from these clips", "فيديو طويل لليوتيوب", "highlights", or points at a folder of clips/photos.
---

# video-edit

The user filmed; you edit. They give a folder. You watch it, choose, cut, and hand back finished files. **You make the creative calls** (best moments, order, hook, captions, music cut points). Never ask them to pick timestamps or write captions.

Tools live in `${CLAUDE_PLUGIN_ROOT}/tools/`:

| tool | does |
|---|---|
| `footage_scan.py <folder> --out <dir>` | inventory: every clip/photo, length, orientation, shot time, GPS, audio, a 4-frame strip per clip |
| `ref_study.py <file-or-link> --out <dir>` | studies a reference: pace, shot length, hook, frames |
| `edit_render.py edl.json [--draft]` | renders an edit list: trims, speed, reframe 9:16/16:9/1:1/4:5, photos with zoom/pan, Arabic/English text, SRT captions, music with ducking, −14 LUFS |

Needs ffmpeg (`brew install ffmpeg` / `winget install ffmpeg`). Text needs Chrome/Edge. If something is missing, say the one install line and continue.

## 1. Ask once (one numbered message, then work)

Skip anything already answered.

1. **Folder**: where are the clips and photos?
2. **What to make**: reel · long video · highlights · story slides · all of them. "Not sure" means all of them.
3. **Platform**: TikTok / Reels / Shorts / YouTube / Snap.
4. **Reference (always ask)**: "Got a video whose style you like? Send the file or a YouTube/TikTok/Instagram link." Study it with `ref_study.py`. If they have none, pick a style yourself and say which.
5. **Voice**: captions only · voice-over (they record it, or a TTS voice if connected) · their own talking from the clips. Plus the dialect or language (word lists: `${CLAUDE_PLUGIN_ROOT}/skills/story/references/dialects/`).
6. **Music**: their file, or none. Never download copyrighted songs. Tell them to add trending audio inside the app when posting.
7. Anything that must or must not appear (faces, people, places, a sponsor).

## 2. Watch the footage (before any cut)

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/tools/footage_scan.py "<folder>" --out edit/scan
```

Read `edit/scan/inventory.md`, then **look at every strip in `edit/scan/thumbs/`** with the Read tool. For promising clips, pull more frames:

```bash
ffmpeg -v error -i clip.mov -vf "fps=2,scale=320:-2,tile=6x4" -frames:v 1 edit/scan/clip-detail.jpg
```

Also find where people speak and where it is quiet:

```bash
ffmpeg -i clip.mov -af silencedetect=noise=-35dB:d=0.6 -f null - 2>&1 | grep silence_
```

Write `edit/log.md`, one line per usable moment: `file · in–out · what happens · score 1–5 · tags (wow, people, food, transit, sunset, funny, talk)`. Drop the shaky, the blurry, the blocked and the duplicates. This log is your raw material.

## 3. Find the story (you write it)

Group the moments by day or place, using the shot time and GPS from the scan. Then choose a spine:
- **journey**: leave → arrive → explore → peak moment → wind down
- **list**: "5 things in X"
- **contrast**: expectation vs reality
- **one feeling**: calm, chaos or food

Write `edit/plan.md` with:
- **Hook (first 1–2 s)**: the single best visual, or a question or surprise caption. Never a logo, a title card or "hi guys".
- The order of moments, each with its purpose.
- Captions or voice-over lines, written by you, in the user's dialect.
- Ending: a payoff shot plus a soft CTA (follow / part 2 / location in caption).

Use the story skill's rules for hooks and voice-over when narration is needed.

## 4. Cut: write `edit/<name>.edl.json`, render a draft, look, fix, render final

The format is in `edit_render.py --help`. Rules by output:

**Reel / TikTok / Short (9:16, 15–45 s)**
- Shots of 0.6–2.0 s; the hook shot is ≤ 1.5 s. Match the reference pace if there is one.
- `fit: crop` for vertical clips. For horizontal clips use `focus` (0 to 1) to keep the subject, or `fit: blur` when the whole frame matters.
- Speed 1.5–3× for walking and transit; 1× for faces and the peak moment.
- Text ≤ 7 words per caption, inside the safe zone (the tool places it).
- End on the strongest or calmest shot. Loop-friendly is best: the last shot flows into the first.

**Long video / vlog / YouTube (16:9, 4–20 min)**
- Cold open: 10–20 s of the best moments or a question, then the title.
- Chapters per place or day, each opening with an establishing shot (wide or drone) and ending on a moment.
- Keep real speech. Cut silences longer than 0.6 s and false starts, using the `silencedetect` output.
- Insert B-roll over long talking parts.
- Write `edit/chapters.txt` (`0:00 Intro …`) for the YouTube description.
- Render chapter by chapter, each as its own EDL, then join the parts: concat with `-c copy` works because all parts share the same format.

**Highlights / recap (30–90 s, any ratio)**: the top-scored moments only, in time order, with one music bed.

**Story slides (Instagram/Snap stories, 9:16)**
- 5–10 slides of 3–5 s each.
- Video slides go through `edit_render.py`, one slide per item.
- For photo-only stories or carousels use the **post** skill in the design pack.

Always:
1. `--draft` first.
2. Make a contact sheet of the draft:
   ```bash
   ffmpeg -v error -i out.mp4 -vf "fps=1,scale=240:-2,tile=8x4" -frames:v 1 sheet.jpg
   ```
3. Look at the sheet: wrong crops, cut-off heads, text over faces, repeated shots.
4. Fix and re-render.
5. Then render final.

## 5. Captions, covers, exports

- **Captions from speech**:
  - If `whisper` is installed:
    ```bash
    whisper clip.wav --language ar --output_format srt
    ```
  - Otherwise use an ElevenLabs speech-to-text connector if one is connected.
  - Otherwise write the captions yourself from what you heard in the plan, or ask for an SRT.
  - Fix dialect spelling by hand. Then set `"subs"` in the EDL.
- **Cover / thumbnail**: pick the sharpest emotional frame (`-ss T -frames:v 1`). For a YouTube thumbnail (1280×720), use the post skill to add 2–4 big words.
- **Exports**:

  | platform | file |
  |---|---|
  | Reels/TikTok/Shorts | 1080×1920 H.264 + AAC, ≤ 60 s for Shorts |
  | YouTube | 1920×1080 (or 4K if the source is 4K) |
  | WhatsApp/Snap | add a small copy: `-vf scale=720:-2 -crf 26` |

  More recipes (stabilise, colour, LUT, aspect versions, GIF, compression) are in `references/recipes.md`.

## 6. Hand over

Put these in `edit/out/`:
- the files
- `cover.jpg`
- `caption.txt`: post text in their dialect, 3–6 relevant hashtags, location tag
- `chapters.txt` for long videos

Show the contact sheet. Say in 2 lines what you made and the choices you took (hook, music, pace). Offer one alternative cut, for example "a calmer version" or "a version for YouTube".

## Hard rules

- The user's footage only. Never use other people's clips or copyrighted songs. Never claim a reference video is theirs.
- Never ask for timestamps, a shot list or captions; you choose and write them.
- Blur faces of strangers or kids when the user asks or when the place is private: `boxblur` on a crop region (see recipes).
- Don't delete or overwrite their originals. Write everything under `edit/`.
- Big folders (more than 50 clips): scan everything, but look closely only at clips that score well in the strips.
