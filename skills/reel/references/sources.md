# Where to get real sound effects (and the licence to check)

Already installed (2026-12-06): Kenney Interface Sounds + UI Audio, CC0, in `toolkit/assets/sfx-library/`; defaults wired in `toolkit/assets/sfx/`. Kenney's site blocks curl — get a signed link via `fetch('https://kenney.nl/download-link/'+hex('assets/<slug>'))` in a browser on kenney.nl.

Drop chosen files into the project as `assets/sfx/<cue>.wav|mp3|ogg|flac` — cue names: `click pop boing ding success sparkle whoosh buzz scratch drip tick`. synth.mjs uses them instead of the synthesized version and level-matches them. **Always ask the user before downloading anything** (say file name, source, size).

| source | licence | good for |
|---|---|---|
| [Kenney.nl](https://kenney.nl/assets/category:Audio) (UI Audio, Interface Sounds, Sci-fi) | **CC0** — free, commercial, no credit | clean UI clicks, pops, confirms — first choice |
| [Sonniss GDC bundle](https://sonniss.com/gameaudiogdc) (yearly, 2026 = 347+ WAV, ~7.5 GB) | royalty-free, commercial OK; **read the year's terms** (2024 banned AI training) | cinematic whooshes, impacts, foley |
| [Freesound](https://freesound.org) | per file — **filter "Creative Commons 0"** | anything specific (Arabic coffee pour, door, crowd) |
| [Pixabay Sound Effects](https://pixabay.com/sound-effects/) | Pixabay Content License, commercial OK | quick general SFX |
| [Mixkit](https://mixkit.co/free-sound-effects/) | Mixkit free licence | UI, transitions |
| [Zapsplat](https://www.zapsplat.com) | free with credit / paid without | big library |
| [Epidemic Sound](https://www.epidemicsound.com/sound-effects/) · [Artlist](https://artlist.io/sfx) | paid subscription | pro-quality, safe for ads |
| BBC Sound Effects | RemArc — **non-commercial only** | don't use for ads |

Background: [Bedroom Producers Blog — Sonniss GDC 2026](https://bedroomproducersblog.com/2026/03/16/sonniss-gdc-2026-bundle/) · [rekkerd.org](https://rekkerd.org/sonniss-releases-gdc-2026-game-audio-bundle/) · [Kenney sci-fi sounds](https://kenney.nl/assets/sci-fi-sounds)

Rules: keep a `assets/sfx/LICENSES.txt` line per file (source URL + licence). No samples with music in them. Trim silence at the start of each file so cues stay in sync (`ffmpeg -i in.wav -af silenceremove=start_periods=1:start_threshold=-50dB out.wav`).
