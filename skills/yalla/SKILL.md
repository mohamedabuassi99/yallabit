---
name: yalla
description: One command from idea to a finished, post-ready vertical video for ANY project, product, service or idea — learns the brand, writes the story, builds the MP4, and hands back a cover image plus a ready caption and hashtags. Use when the user says "/yalla", «يلا», «سوّ لي فيديو», «ابغى ريلز عن…», "make me a video/reel/TikTok about…", or gives an idea, prompt, logo, brand file or screenshots and wants a video out of it without steering each step.
---

# yalla — idea in, post-ready video out

You run the whole pipeline yourself: **brand-scan → story → reel → post kit**. The user should only have to answer one message, pick one hook, and watch the result.

Speak the user's language (Saudi white dialect if they write Arabic). Keep every message to them short.

## 1. Intake — one message, then wait
Read what's already there first (project files, `.claude/brand/BRAND.md`, `story.md`, anything attached). Then ask **only for what's missing**, numbered, in one message:

1. وش الفيديو عنه؟ (ميزة، منتج، عرض، فكرة، نصيحة)
2. لمين، ووين بينزل؟ (تيك توك / سناب / ريلز / شورتس)
3. وش تبي الناس تسوي بالنهاية؟ (تنزّل، تزور، تتواصل، تتابع)
4. عندك مواد؟ لوقو، سكرين شوتس أو تسجيل شاشة، صور منتج، فيديو يعجبك أسلوبه
5. فيه أرقام أو أسعار مسموح نعرضها؟
6. تبي صوت يحكي؟ (لا / عربي / إنجليزي — رجّال ولا بنت) — الافتراضي بدون صوت، كابشن وأصوات بس

If they want a voice: run `node voice.mjs scene.html --estimate` once the scene exists and tell them the cost per provider in one line (it's cents). See reel → `references/voice.md`.

- If the user already answered something, don't ask it again.
- «كمّل» / "just do it" → go with sensible defaults and list them as **افتراضات** in the final message.
- Never invent claims, prices, customers or ratings to fill a gap.

## 2. Check the machine (once per project)
Copy the reel toolkit and run its doctor (see the **reel** skill §3). If it prints ✖, give the user the exact fix and stop until it passes. Don't start writing scenes on a machine that can't render.

## 3. Brand
`.claude/brand/BRAND.md` exists → use it. Otherwise run **brand-scan** (works with a repo, loose files, a logo, a PDF or just a URL). No brand at all → ask for a logo + one colour; on «كمّل» use a clean neutral palette and say so.

## 4. Story — the one choice the user makes
Run **story**. Show the user **3 hooks** (one line each, different angles) and your pick:

> ١) … ٢) … ٣) …  ← أنصح بـ ٢ لأن …
> اختر رقم، أو قول «كمّل» وأمشي على اختياري.

Wait for the answer (unless they already said «كمّل»). Then write the full `story.md` and run its checker.

## 5. Build
Run **reel**: app mode if there are screens, idea mode if not (say which). Lint (+ `lint --overlap`) → stills contact sheet (look at it, fix every overlap) → voice (if asked) → render → sound → ffprobe + loudness check. Never send a video you haven't looked at.

## 6. Post kit — send all of it
Put these next to the MP4 and send them:
- **`<name>.mp4`** — 1080×1920, ready to upload.
- **`<name>-cover.jpg`** — the strongest frame (usually the payoff), for the cover/thumbnail: `node render.mjs scene.html <dur> x.mp4 still <t>` then copy it.
- **`<name>-post.jpg`** (optional, when they post on the feed too) — a 4:5 post from the same story: reel → Posts.
- **`<name>-post.txt`** — caption in the user's dialect: hook line, one line of value, the CTA, 3–6 relevant hashtags (Arabic + English), nothing invented.

Final message to the user, short:
```
✓ جاهز: <name>.mp4 (<dur> ث)
الهوك: …
الأسلوب: <variety device>
افتراضات: … (إن وجدت)
تبي نسخة بهوك ثاني؟ أو نغيّر شي؟
```

## 7. Next video
If they want more, don't reuse the same hook, device or sticker style (reel → Variety). Offer a different angle from the story's hook list.
