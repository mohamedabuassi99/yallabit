---
name: story
description: Write any short story or video script yourself — a promo for an app or product, OR a real story with characters and dialogue (skit, drama, comedy, kids story, animated episode, short film, YouTube/talking-head script, voice-over narration) — with hooks, scenes, full dialogue, shots and sound, in Saudi dialect, any Arabic dialect, فصحى or English. Asks for reference videos or links to match a style, never asks the user to write the dialogue or bring pictures. Also plans series. Use when the user asks for a story, قصة, حوار, سكربت, سيناريو, فكرة ريلز, hook, storyboard, "اكتب لي قصة عن…", "وش نسوي فيديو عن…", or before building a video with reel.
---

# story

You write the story. **All of it**: idea, characters, dialogue, shots. The user gives you a topic and taste; you give back a finished script.
One file out: `story.md`. The **reel** skill can build it into a video, or a human editor can shoot it.

## 0. Pick the mode (from the request, don't ask)

| Mode | When | Output |
|---|---|---|
| **promo** | a video for an app, product, service, offer | hooks + timed beats + end card (`templates/story.md`) |
| **narrative** | a story with people: skit, drama, comedy, kids story, episode, short film, POV | characters + scenes + full dialogue (`templates/narrative.md`) |
| **talk** | one voice: YouTube script, talking head, voice-over, explainer, podcast intro | hook + spoken script with on-screen notes (`templates/talk.md`) |

Not clear? Pick the closest and say which in one line. Mixed (a skit that sells an app) = **narrative** with an end card.

## 1. What you write vs. what you ask

**You write, never ask for:** the plot, characters, names, dialogue, jokes, twist, shots, captions, sound cues. Asking the user to write the dialogue or bring pictures for a story is a failure of this skill.

**You ask for (one message, numbered, only what's missing):**
1. The idea in one line, if not clear (topic, genre, the message).
2. Who it's for and where it goes (TikTok, Reels, YouTube, Snap, kids, a class, an ad).
3. Length (default: 30–60 s for reels, 2–5 min for YouTube/kids, ask if a short film).
4. Language and dialect of the **audience** (default: the user's own; Saudi white if they write Gulf Arabic). How to pick: `references/dialects/README.md`.
5. **References** (always ask, it's the most useful answer):
   «عندك مثال يعجبك؟ ارسل فيديو، أو رابط يوتيوب/تيك توك/انستا، أو اسم حساب. وقول وش عجبك فيه (الإيقاع، الضحك، طريقة الحكي، الشكل)»
6. Promo only: the product facts you can't find (what it does, the CTA, numbers you're allowed to say).

Then wait. On «كمّل» / "just do it": pick defaults, write them at the top as **افتراضات**, and go.

## 2. Study the references (when sent)
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/tools/ref_study.py" "<file or link>" --out <scratchpad>/ref1
```
It downloads links (needs `yt-dlp`; if missing, give the install line or ask for the file), finds every cut, and makes `hook.jpg` (first 3 s) and `shots.jpg` (one frame per shot). **Open both images and look.** Then write 4 lines in `story.md` under **المرجع**: hook type, pace (cuts per 10 s), caption style, how it ends.
Copy the **rhythm and devices**. Never the words, jokes, characters, music or footage.
A link you can't fetch (private, login) → ask for the file or a screen recording.

## 3. Know the project (promo mode, automatic)
1. Read `.claude/brand/BRAND.md`. Not there → run **brand-scan** first.
2. Read the notes BRAND.md lists under Sources. The project wins on claims, audience, words to avoid, CTA.
3. Look at the real screens of the flow if there's an app. A promo about a screen you haven't seen is a guess.

Narrative or talk with no product → skip this.

## 4. Find the core
- **promo:** «[who] كان [pain]، وصار [payoff] بـ [the move]». Can't write it → no story yet.
- **narrative:** «[character] يبي [want]، بس [obstacle]، فـ [turn]، وبالنهاية [change]». Plus the one feeling the viewer should leave with (يضحك، يتأثر، يتعلم، يتحمس).
- **talk:** the one thing the viewer should know or do after it.

Then pick a format: `references/formats.md` (promo + narrative + talk formats). Don't reuse the project's last format.

## 5. Hooks: write 3, pick 1
Use `references/hooks.md`. Three different hook types. For each: on-screen text (3–5 words), first spoken line (≤ 2.5 s), what the first frame shows. Pick the strongest, say why in one line. Narrative hooks usually start mid-action or mid-line, not with setup.

## 6. Write it
- **promo** → `templates/story.md`: 5–8 timed beats, 20–40 s.
- **narrative** → `templates/narrative.md`: characters table (name, age, one trait, how they talk), then scenes. Every scene: place, time range, shot, then dialogue lines `**الاسم:** الكلام (*كيف يقولها*)`. Rules in `references/dialogue.md`.
- **talk** → `templates/talk.md`: hook, then short spoken lines with `[على الشاشة: …]` and `[لقطة: …]` notes.

All modes:
- Something changes every 2–3 s in reels (a cut, a line, a reaction). YouTube can breathe more.
- Payoff or the turn before the halfway mark in reels.
- Words per the dialect's file: `references/saudi-voice.md` (Saudi), or `references/dialects/` → `gulf.md` (UAE, Kuwait, Qatar, Bahrain, Oman), `levantine.md`, `egyptian.md`, `fusha.md`. Read only that one. Write the dialect in the story's `**اللهجة:**` line. One dialect per video (one per character in a narrative); say it like people talk. Read every line out loud in your head; anything that sounds translated → rewrite.
- End: promo = logo + one CTA. Narrative = a punchline, a twist, or a quiet line, then optional end card. Talk = one clear ask.

## 7. Check, then fix
```bash
python3 "<this skill>/scripts/check_story.py" story.md
```
It finds the mode by itself. Checks length, gaps, hook words, words per line, speaking speed, hype words, stiff فصحى, CTA, undeclared speakers, unfilled `<…>`. Fix every ❌ and rerun. Then go through the checklist in `references/formats.md` yourself.

## 8. Output
Write `story.md` in the project's video folder (or the scratchpad). Reply in 4 lines max:
1. The core sentence.
2. The chosen hook.
3. Length, mode, format.
4. «أبنيه فيديو بـ reel؟» (or «تبي نسخة ثانية بهوك مختلف؟»)

## Series mode
"a week", "series", "episodes", "content plan", "حلقات":
1. `series.md`: one row per item: # · core sentence · format · hook · goal.
2. Narrative series: a **bible** first: characters (fixed names, traits, how each talks), the world, running jokes. Keep them consistent across episodes.
3. No two neighbours share a format or hook type.
4. Write the full script only for the first one; the rest stay one row until the user picks.

## Hard rules
- **You write the dialogue.** Never hand it back as «اكتب الحوار هنا».
- **Claims only from the project** (promo). No invented numbers, customers, reviews or prices.
- **Kids content:** nothing scary, no brands, a clear simple lesson, short lines.
- **Real people:** no real names or private data unless the user is that person or it's public and fair. No putting words in a real public figure's mouth.
- **Never copy** a creator's script, jokes or catchphrase. Take the technique.
