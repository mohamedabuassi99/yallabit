---
name: speed
description: Find and fix why an app, website, API or script is slow — measure first (Lighthouse/Web Vitals, bundle size, profiling, slow queries, N+1, missing indexes, heavy images, re-renders, cold starts), fix the biggest wins, and prove it with before/after numbers. Works for web (React/Next/Vue/plain), mobile (Flutter/React Native/native), backends (Node/Python/PHP/Go), databases (Postgres/MySQL/Firestore/Supabase). Use when the user says "التطبيق بطيء", "الموقع ثقيل", "سرّع", "performance", "optimize", "why is this slow", "lighthouse", "تحسين الأداء", or before a launch.
---

# speed

**Measure first, fix second, prove third.** Never "optimise" by guessing. Every claim in the report needs a number before and after.

## 1. Map and pick the target

Find the stack (package.json, pubspec.yaml, requirements, composer, go.mod) and how to run it. Ask once, only if unclear: *what* feels slow (first load, a screen, an endpoint, a build, a script) and on what device or network. Pick 1–3 concrete targets, for example "home page on mobile 4G" or "GET /orders with 500 rows".

## 2. Baseline (save raw numbers in `perf/baseline.md`)

| Kind | Measure with |
|---|---|
| Web page | `npx lighthouse <url> --preset=desktop` and mobile defaults, `--output=json --output-path=perf/lh.json`: LCP, INP/TBT, CLS, transfer size. Without a running URL, build and serve locally |
| JS bundle | the build output sizes; `npx source-map-explorer` or `npx vite-bundle-visualizer` / `@next/bundle-analyzer`; look for moment/lodash/full icon sets/duplicate libs |
| Images/fonts | list assets > 200 KB: `find . -type f \( -name '*.png' -o -name '*.jpg' -o -name '*.gif' -o -name '*.mp4' -o -name '*.ttf' \) -size +200k -not -path '*/node_modules/*'` |
| API | time it 10× with `curl -o /dev/null -s -w '%{time_total}\n' <url>` and take the median; add server timing logs around the handler |
| DB (SQL) | `EXPLAIN ANALYZE` on the slow queries; look for Seq Scan on big tables, missing indexes, sorts on disk. Enable the slow-query log if possible |
| ORM / N+1 | count queries per request (Django debug toolbar / `connection.queries`, Prisma `log: ['query']`, Laravel `DB::listen`, ActiveRecord logs) |
| Firestore/Supabase | reads per screen, listeners never detached, queries without limits, missing composite indexes, fetching whole collections client-side |
| Node/Python CPU | `node --cpu-prof`, `clinic flame`, `py-spy record -o perf/profile.svg -- python app.py`, `python -m cProfile -s cumtime` |
| Flutter | profile mode (`flutter run --profile`), DevTools frame chart; look for rebuilds, `setState` high in the tree, unbounded ListView, large images not resized (`cacheWidth`) |
| React | React Profiler. Look for re-renders from new objects/functions in props, context too broad, lists without keys or virtualization |
| Build/CI | time each step; check caching |

Use only tools that are present or one `npx`/`pip` away. Say the install line for anything missing.

## 3. Find the biggest wins

Rank by *impact ÷ effort*. Usual suspects:
- **Web**:
  - unoptimised hero image (→ WebP/AVIF, `srcset`, width/height, `fetchpriority=high`, lazy-load the rest)
  - render-blocking fonts/CSS/JS (→ `font-display:swap`, preload one font, defer scripts)
  - giant bundles (→ route-level code splitting, dynamic import, tree-shakable imports, drop unused libs)
  - third-party tags
  - no caching or compression (→ Cache-Control immutable for hashed assets, gzip/brotli)
  - layout shift from images or ads without size
- **API/DB**:
  - N+1 (→ eager loading / joins / batching)
  - missing index (→ index matching WHERE + ORDER BY)
  - `SELECT *` on wide rows
  - no pagination
  - repeated identical work (→ cache with a clear TTL)
  - sequential awaits that could run in parallel
  - chatty calls in loops
- **Mobile**:
  - images decoded at full size
  - work on the main/UI thread
  - rebuilding whole trees
  - too many listeners
  - big JSON parsing on the UI thread (→ isolate/worker)
- **Scripts**:
  - O(n²) loops over lists (→ dict/set lookups)
  - reading files repeatedly
  - no streaming for big files

## 4. Fix (with a yes)

1. Show the ranked list with the expected gain.
2. Apply fixes only after the user agrees, one at a time, smallest safe change first.
3. Keep behaviour identical. Run the existing tests after each fix.
4. Never trade away correctness or security for speed: caching user-specific data, removing auth checks, or disabling validation are all off limits.

## 5. Prove and report

Re-measure with the **same** method and conditions (median of several runs). Write `perf/report.md`:
- A table: target · metric · before · after · change.
- What changed, with file:line references.
- What's left, ranked.
- Notes on how to keep it fast: a bundle-size budget, a Lighthouse CI threshold, an index checklist.
