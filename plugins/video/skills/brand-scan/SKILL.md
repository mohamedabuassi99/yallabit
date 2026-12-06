---
name: brand-scan
description: Learn any project's brand from its own files — name (Arabic and English), logo files, colours, fonts, language/RTL, and the project's own notes on tone and allowed claims — and save it as .claude/brand/BRAND.md so every other skill (videos, posts, README, store text) matches that project automatically. Use when the user says "تعرّف على البراند", "خذ ستايل المشروع", "brand scan", or before making any video, post, design or marketing text for a project that has no .claude/brand/BRAND.md yet.
---

# brand-scan

Reads the project. Writes one file: `.claude/brand/BRAND.md`.
After that, any skill making content for this project reads that file first. No one has to explain the brand again.

## Works with or without a repo
The "project" can be a repo, or just what the user hands you: a logo file, a brand-guide PDF, screenshots, a website, a few lines of prompt.
- Repo → scan it (steps below).
- Loose files → open each one and read it yourself. For colours in an image, look at it, then confirm with
  `ffmpeg -v error -i logo.png -vf "palettegen=max_colors=6:reserve_transparent=1" -y pal.png` and read the swatches.
- Both → the user's files win over what the repo guesses.

## Ask, don't guess
After the scan, list what's still missing and **ask for it in one message** — don't invent a brand. Typical gaps:

| Missing | Ask for |
|---|---|
| Logo, or no version for dark backgrounds | «ارسل لي اللوقو (SVG أو PNG شفاف) — وإذا عندك نسخة للخلفية الغامقة» |
| Colours unclear (only defaults / framework colours found) | «وش ألوان البراند؟ كود الألوان أو صورة من التصميم» |
| Fonts not in the repo | «تستخدمون خط معيّن؟ ارسل ملف الخط أو اسمه» |
| No tone or audience notes | «مين الجمهور؟ وتبون الكلام سعودي، خليجي عام، ولا إنجليزي؟» |
| No allowed claims | «فيه أرقام أو ادعاءات مسموح نقولها؟ (عدد مستخدمين، توفير…)» |
| No examples of their style | «عندك منشورات أو فيديوهات سابقة تعجبك أو تمثّلكم؟ ارسل رابط أو ملف» |

Ask only what you couldn't find. Write what you got as soon as you have it; mark the rest `<ناقص — سألنا>` in BRAND.md so the next skill sees it.
If the user says «كمّل بدون» → use neutral defaults and write them under **افتراضات** in BRAND.md.

## When BRAND.md already exists
Read it and use it. Run the scan again only if the user asks, or the logo or colours changed.

## Steps

1. **Find the project's folders.** Usually just the current repo. If the product has a second repo (mobile app next to web), ask once or look next to it (`../<name>_app`, `../<name>-mobile`). Several folders = one brand.

2. **Run the scanner** (read-only, no packages needed):
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT:-<this skill's folder>/../..}/skills/brand-scan/scripts/brand_scan.py" <folder> [<folder2>] --out <scratchpad>/brand
   ```
   It gives a draft: name candidates, colours ranked by use, fonts, logo files ranked, Arabic/RTL, and the project files that talk about tone, video, marketing or claims.
   - It skips uploads (`storage/`, `uploads/`), builds and `node_modules`. It never reads `.env` except `APP_NAME`.

3. **Check the draft yourself. The scanner guesses; you decide.**
   - **Open the top 3–4 logos** and look at them. Pick one for light backgrounds and one for dark. If there's no reversed version, say so.
   - **Read every file under «ملفات لازم تنقرأ».** If the project already wrote down its colours, tone or claims, **they win over the scanner's ranking.**
   - Colours: primary = the colour of the logo and main buttons. Secondary/accent = the second colour in the logo. Also note which accent works on the dark primary (often a lighter shade).
   - Fonts: Arabic display font, Arabic body font, Latin font. Note where the font files are.
   - **Other images** (the scanner lists them under «صور غير مؤكدة»): anything that isn't the logo or an app screenshot — photos, hero images, illustrations. They may be stock or someone else's. Keep them in BRAND.md under «صور غير مؤكدة» and ask the user **«هالصورة لكم ولا ستوك؟»** before any video or post uses one. Move the confirmed ones to «صور معتمدة».

4. **Write `.claude/brand/BRAND.md`** in the project, using the template below. Copy the chosen logos into `.claude/brand/` only if the user agrees. Otherwise put their paths.

5. **Tell the user in 3 lines:** the name, the 2–3 colours, and the logo picked. Then ask for every gap (see «Ask, don't guess»).

## BRAND.md template

```markdown
# <الاسم بالعربي> · <English name>
<سطر واحد: وش المنتج ولمين>

## Logo
- Light bg: `<path>`   - Dark bg: `<path>`   - Icon/square: `<path>`

## Colours
| Role | Hex | Use |
|---|---|---|
| primary | #… | backgrounds, buttons |
| accent | #… | one word or one highlight per screen |
| accent-on-dark | #… | accent over the primary |
| text / bg | #… / #… | |

## Type
- Arabic display: … · Arabic body: … · Latin: … (files: `<path>`)

## Voice
- Dialect, audience, tone (from the project's own notes)
- Words they use / words they avoid

## Voice-over (optional, filled when the user picks one)
- Provider + voice: e.g. `azure ar-SA-HamedNeural` · dialect · energy

## Images
- صور معتمدة: `<path>` (لهم، مؤكد)
- صور غير مؤكدة: `<path>` — اسأل «هالصورة لكم ولا ستوك؟» قبل الاستخدام

## Claims — allowed only (copied from the project's files, with the file name)
- …

## Never
- Things the project's notes forbid (fees, invented numbers, customer names…)

## Sources
- The project files this came from
```

## Rules
- **Only what the project says.** Don't invent claims, numbers, taglines or customers. If the project's notes don't give allowed claims, write «ما فيه ادعاءات معتمدة — لا تذكر أرقام».
- **Don't change project files.** The only file you write is `.claude/brand/BRAND.md` (and logo copies if the user agrees).
- **Mask anything personal** you find (names, phones). It doesn't belong in BRAND.md.
- Reply in the user's language. Arabic = Saudi white dialect, short, result first.
