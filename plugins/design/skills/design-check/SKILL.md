---
name: design-check
description: Critique and fix any design — a post, slide, logo, poster, web page, app screen, Figma export or screenshot — for readability, contrast, hierarchy, spacing, alignment, Arabic/RTL correctness, brand consistency and platform safe zones, with a scored report and concrete fixes (and fixed files when the design is HTML/SVG). Use when the user says "شيك على التصميم", "وش رايك بالتصميم", "review my design", "is this readable", "ليش شكله مو مرتب", "design feedback", or before posting/publishing visuals.
---

# design-check

Look hard, then be specific. "Spacing feels off" is useless; "headline sits 24 px from the edge while body sits 80 px, so align both to 80" is the standard.

## 1. Get it

- Images or screenshots: Read them directly.
- HTML/SVG: render with `python3 ${CLAUDE_PLUGIN_ROOT}/tools/shot.py <file>` and read the PNG.
- Web page: screenshot it at mobile (390 px) and desktop (1440 px) widths with headless Chrome or the browser tool.
- Ask once, only if unknown: what it is for, who it is for, where it will be shown, and the brand. Check `.claude/brand/BRAND.md` if it exists.

## 2. Check (in this order)

1. **Purpose in 3 seconds**: can you say what it is and what to do next? Name the focal point. If there are two, that is a problem.
2. **Readability and contrast**: sample the text and background colours (from code, or estimate from pixels), then run `python3 ${CLAUDE_PLUGIN_ROOT}/tools/contrast.py <fg> <bg>`. Small text needs ≥ 4.5:1; large or bold needs ≥ 3:1. Minimum sizes: posts ≥ 28 px at 1080 width; mobile UI ≥ 14–16 px; thumbnails readable at 160 px wide.
3. **Hierarchy**: are there 2–3 clear levels? Is the headline at least 2× the body? Is the weight contrast real?
4. **Spacing and alignment**: is there one margin value and a spacing scale (4/8-based)? Do edges line up? Are related things grouped (proximity)? Is there enough breathing room?
5. **Type**: ≤ 2 families, body line length of 45–75 characters (Latin) or 35–60 (Arabic), line-height 1.4–1.6 for body, no widows on headlines.
6. **Arabic / RTL**: right-aligned, mirrored layout (arrows, progress, icons with direction), no letter-spacing, Arabic-capable font (no broken letters or missing glyphs), numbers consistent, mixed Arabic/English wrapping correctly.
7. **Colour**: a palette of at most 3–4 roles (background, ink, accent, muted), with the accent used sparingly. Never rely on colour alone (colour-blind safe). Brand colours exact.
8. **Platform fit**: correct size and ratio; story safe zones (top 250 px and bottom 300 px clear at 1080×1920); thumbnail legible small; logo legible at 16/32 px for icons.
9. **Consistency**: across a set (carousel, screens), are the grid, corner radii, icon style and type scale the same?
10. **Content**: typos, dialect consistency, made-up claims, missing CTA, too much text.

## 3. Report

Write `design-review.md`:
- **Score /10** with a one-line verdict.
- **Top 3 fixes** (biggest impact first).
- A full list grouped as 🔴 must fix · 🟡 should fix · 🟢 nice to have. Each item says *where* (element or coordinates), *what is wrong*, and *the exact fix* (value, colour or px).
- What works: keep it short and real.

If the design is HTML, CSS or SVG you can edit, **offer to apply the fixes**. After a yes, edit, re-render, and show before and after side by side:
```bash
ffmpeg -i before.png -i after.png -filter_complex hstack sxs.png
```
Never overwrite the original. Write the result as `*-fixed.*`.
