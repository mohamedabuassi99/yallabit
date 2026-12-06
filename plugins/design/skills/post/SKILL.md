---
name: post
description: Design finished social posts as image files — single posts, carousels, Instagram/Snap photo stories, quote cards, announcements, offers, menus, travel/trip posts, YouTube thumbnails, LinkedIn/X images — from the user's own photos or from a brand, with the caption and hashtags written for them. Arabic (RTL) or English. Asks for reference posts to match a style. Use when the user says "سوّ لي بوست", "بوستات", "كاروسيل", "ستوري صور", "تصميم إعلان", "post for Instagram", "carousel", "thumbnail", "اعمل ستوريات من صور رحلتي", or wants a set of posts for a page, service, shop, website or trip.
---

# post

You design and write. The user brings the topic, and maybe photos. You hand back ready-to-post images plus the caption. Never ask them to write the text or to pick fonts and colours unless they want to.

Tools in `${CLAUDE_PLUGIN_ROOT}/tools/`:
- `shot.py <folder-or-files> [--jpg]`: renders each HTML design to PNG (and JPEG), plus `sheet.jpg` of all slides.
- `contrast.py <text-colour> <bg-colour>`: checks that text is readable.
- Template: `${CLAUDE_PLUGIN_ROOT}/skills/post/templates/slide.html` (photo background, shade, kicker, headline, line, tag, counter, RTL).

## 1. Ask once (one numbered message; skip what's known)

1. **What**: single post, carousel (how many slides), stories, thumbnail, or a batch for the week.
2. **For whom**: their page or brand, a service, a shop, a website, a trip. If a project folder is open, run **brand-scan** first and use `.claude/brand/BRAND.md` for colours, fonts and logo.
3. **Platform**: Instagram, TikTok, Snap, X, LinkedIn, Facebook, YouTube. This sets the size.
4. **Photos**: a folder of their photos, or none. With none, design with type, colour, shapes and icons. You can use an image-generation tool only if one is connected and they agree.
5. **Reference (always ask)**: "Send 1–3 posts or accounts whose style you like (screenshots or links)." Look at them and note layout, type weight, colour mood and text amount. Never copy them.
6. **Language and dialect**, plus any facts that must appear (price, date, address, offer, handle).

## 2. Pick photos (if they gave a folder)

1. Run `python3 ${CLAUDE_PLUGIN_ROOT}/../video/tools/footage_scan.py <folder> --out post/scan` if the video pack is installed. Otherwise list the folder and Read the photos directly; for big folders, make a contact sheet first:
   ```bash
   ffmpeg -pattern_type glob -i '*.jpg' -vf "scale=300:-2,tile=6x5" -frames:v 1 sheet.jpg
   ```
2. Choose sharp, well-lit images with a clear subject and space for text.
3. Video clips can give stills:
   ```bash
   ffmpeg -ss T -i clip.mov -frames:v 1 -q:v 2 still.jpg
   ```
4. Convert HEIC to JPEG before using:
   ```bash
   sips -s format jpeg x.HEIC --out x.jpg
   ```
5. Copy the chosen photos to `post/photos/`. Never edit the originals.

## 3. Write first, then design

Write `post/copy.md` with the text on each slide and the caption.

**Carousel spine** (5–10 slides):
1. Hook slide: a promise or a question, ≤ 8 words.
2. One idea per slide.
3. Last slide: a summary or a CTA (save, share, follow, book, visit link).

Ideas by user type:

| user | ideas |
|---|---|
| Traveller | "5 places in X", "cost of 3 days in X", "where we ate", before/after, a day hour-by-hour, tips nobody tells you |
| Service / shop | offer, before/after, how it works in 3 steps, FAQ, testimonial (only real ones the user gives), behind the scenes |
| Website / app | a feature per slide, problem → fix, launch / update |
| Creator | story in slides, opinion, list, mini-guide |

**Text rules**
- Headline ≤ 8 words; body ≤ 2 short lines.
- Their dialect, plain words, no hype words.
- Never invent prices, reviews, numbers or claims.

**Caption**
- First line = hook.
- 2–5 short lines.
- CTA.
- 3–8 specific hashtags (place, niche); no spam lists.
- Location tag suggestion.

## 4. Design

Copy the template to `post/slides/01.html … NN.html`. Set `<meta name="size">` and `--W/--H` for the platform:

| Use | Size |
|---|---|
| Instagram/Facebook feed (best) | 1080×1350 (4:5) |
| Square | 1080×1080 |
| Story / Reel cover / Snap / TikTok photo | 1080×1920. Keep text out of the top 250 px and the bottom 300 px |
| X | 1600×900 |
| LinkedIn | 1200×1500 portrait or 1200×627 link |
| YouTube thumbnail | 1280×720. 2–4 huge words, a face or the subject big, high contrast |

Rules:
- **One system per set**: the same grid, type scale, colours and corner, so the carousel reads as one piece. Vary only the layout rhythm (photo full, split, text-only).
- **Text on photos** needs a shade or a solid block. Check it with `contrast.py`: 4.5:1 for small text, 3:1 for big headlines.
- **Arabic**: `dir="rtl"`, Arabic-capable fonts, line-height ≥ 1.4 for body, no letter-spacing on Arabic. Numbers can stay Western digits unless the brand uses Arabic-Indic.
- **Hierarchy**: one focal point per slide. The headline is at least 2× the body size. Leave generous padding (≥ 80 px).
- **Brand**: use the brand's logo, colours and font when they exist. For personal or trip pages, take colour from the photos (warm sand, sea blue, night city).
- **Icons** are simple inline SVG or emoji. No clip-art.
- **Carousel continuity** (optional): a shape or line that crosses slide edges, so swiping feels connected.

Render:
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/tools/shot.py post/slides --jpg
```

Then **look at `post/slides/sheet.jpg` and every slide** with Read. Fix:
- cut-off text or bad wraps
- text over faces
- low contrast
- inconsistent margins
- story text inside the unsafe zones

Re-render after fixing.

## 5. Hand over

`post/slides/*.jpg` (upload these), `copy.md` with the caption, and the sheet. Say in 2 lines what style you chose and why. Offer one variation (a light version, or a different hook).

**Batch / content calendar:** when asked for a week or month of posts, write `post/calendar.md` with a table (day · format · topic · hook · CTA), then build each post. Mix formats: carousel, single, story, reel cover. Reels themselves come from the **video-edit** skill (own footage) or the **reel** skill (product promo) in the video pack.

## Hard rules

- Never ask the user to write the copy or design it themselves.
- Real facts only. If a price, date or claim is missing, leave a clear `[السعر]` placeholder and say so.
- No copyrighted characters, logos of other brands, or other people's photos.
- Kids-safe and respectful. No fake testimonials or fake numbers.
