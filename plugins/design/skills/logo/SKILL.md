---
name: logo
description: Design a logo from brief to final files for any project — asks for references (logos you like or hate, links or images), writes a short brief, gives 3 different directions as clean SVG, tests them small (16 px), one-colour and on dark, refines the chosen one, and exports SVG + PNG sizes + favicon + app icon. Use when the user asks for a logo, شعار, لوقو, wordmark, icon, favicon, app icon, or a logo redesign.
---

# logo

You design the logo yourself and hand back real files. Never just describe ideas.

## 1. Ask once (numbered, only what's missing)
1. The name exactly as written (Arabic, English, or both) and what the project does.
2. Who it's for and 3 words for the feel (e.g. هادي، فخم، شبابي).
3. **References** (always ask): «ارسل لوقوهات تعجبك وحدة أو ثنتين ما تعجبك — صور أو روابط — وقول ليش».
4. Colours to use or avoid. Where it will live (app icon, sign, social, print).
On «كمّل»: decide, list it as **افتراضات**. Open every reference image and write one line per reference: what to take (weight, geometry, mood), never the shape itself.

## 2. Brief (5 lines in `logo/brief.md`)
Name · audience · feel · must-work-at (16 px favicon, app icon, sign) · what to avoid (the references they hate, competitors' look).

## 3. Three directions, different on purpose
Each a different mark type: **wordmark** (custom lettering), **monogram/lettermark**, **symbol + wordmark**. For Arabic names consider a lettering mark built from the letters' real shapes.
Build each as hand-written SVG on a 512 grid: simple geometry, consistent stroke/curve logic, no text fonts left as `<text>` in final files (convert to paths or draw the letters), no gradients unless asked, 2 colours max.

## 4. Test before showing
Make `logo/sheet.html` showing each direction at 16, 32, 64, 256 px, on white, on the brand dark, and in one colour (black and white). Render it with headless Chrome:
`"<chrome>" --headless=new --screenshot=logo/sheet.png --window-size=1600,1200 logo/sheet.html`
Look at it. Anything that turns to mush at 16 px or needs colour to work → fix or drop.

## 5. Present, pick, refine
Show the sheet with one line per direction (idea + why it fits) and your pick. After the user picks: optical fixes (overshoot on round shapes, even visual weight, spacing between mark and word), then re-test.

## 6. Export (`logo/final/`)
- SVG: full, mark only, one-colour, reversed (for dark).
- PNG (transparent, via Chrome screenshot with `--default-background-color=00000000`): 16, 32, 180, 192, 512, 1024.
- `favicon.ico`: `ffmpeg -i icon-32.png favicon.ico` · app icon 1024 with no transparency and safe padding.
- A one-page `guide.md`: colours (hex), clear space, minimum size, do / don't.

## Rules
- Original work. Never copy or lightly change an existing brand's logo; check it doesn't look like a famous one.
- No stock icons as the main mark.
- Reply in the user's language, short, result first.
