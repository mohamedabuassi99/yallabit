# Sound design for app promos (SFX only — the user rejected music)

## Principles from pro sound designers
- **One sound per meaning.** A tap is always the same click, success always the same chime. The ear learns it in context (Google's earcon guidance). Never put a whoosh on every cut "because".
- **Restraint beats layering on phone speakers.** Too many layers = mush. Silence is a design choice — leave gaps so the important hits land.
- **Hierarchy by length:** frequent sounds (taps, ticks) are the shortest and quietest; hero moments (payment success, end card) may be longer and fuller.
- **Sync to the frame.** Transients land on the visual within ~1–2 frames (≤ 40 ms). A whoosh *leads* the cut (starts ~0.15 s before) and resolves on it.
- **Match the motion:** fast swipe → short airy whoosh; zoom reveal → low soft pop/hit; character pop-in → playful boing; notification → two-note ding.
- **Whoosh → impact** for the big reveal only (e.g. end card), not routine cuts.
- **For a hero hit, layer three bands:** sub (body), mid (punch), high transient (click/air) — then cut back to single sounds everywhere else.
- **Do the sound pass last**, after picture lock, watching the video.
- Sources: [Material — applying sound to UI](https://m2.material.io/design/sound/applying-sound-to-ui.html) · [Google earcons](https://developers.google.com/assistant/conversation-design/earcons) · [Ableton — high-impact trailer sounds](https://www.ableton.com/en/blog/learn-how-to-make-high-impact-sounds-for-movies-and-trailers/) · [Artlist — sound design tips](https://artlist.io/blog/tips-that-will-take-your-sound-design-to-the-next-level/) · [Epidemic — finding SFX](https://www.epidemicsound.com/blog/sound-effects-where-to-find-them)

## Our cue map (synth.mjs does this automatically)
| on screen | sound | level |
|---|---|---|
| tap | click (short, dry) | low |
| sticker / pop card | pop | low |
| character | boing (panned L/R) | low |
| push notification | ding (2 notes) | mid |
| payment ✓ | success (4-note rising) | hero |
| confetti | sparkle | low |
| scene cut / end card | whoosh, 0.16 s early | low-mid |
| kinetic caption | tick | very low |

## Loudness
- Platforms (TikTok/Reels/Shorts/Snap) publish no official spec; the safe target is **−14 LUFS integrated, −1 dBTP true peak**. Some mixers push −10 to −12 for punch.
- Our default mix peaks at −4 dBFS and is quiet (~−23 LUFS) on purpose (soft SFX). For posting, render with `LUFS=-14 node synth.mjs …`; it does a two-pass linear loudnorm (no pumping).
- Verify: `ffmpeg -i final.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12`.
- Sources: [Forasoft — LUFS per platform 2026](https://www.forasoft.com/learn/audio-for-video/articles-audio/lufs-targets-per-platform-2026) · [dev.to — mastering for Reels/TikTok/Shorts](https://dev.to/arthurvalle1_a2586dd2b4bc/mastering-for-reels-tiktok-and-youtube-shorts-the-lufs-14-standard-2ck5)

## Quality bar before sending
- Listen once on a phone speaker level (no harsh highs, nothing buzzy).
- No two cues within 80 ms unless intentional.
- Hero moment is clearly the loudest event.
