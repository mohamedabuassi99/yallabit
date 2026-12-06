---
name: bug-hunt
description: Find and fix bugs properly — reproduce, locate the root cause, write a failing test, make the smallest fix, verify nothing else broke — or hunt proactively for likely bugs in a file, diff, PR or whole project (null/undefined paths, off-by-one, async races, unhandled errors, wrong dates/timezones, RTL/locale bugs, state bugs, money rounding). Use when the user says "فيه باق", "خربان", "ما يشتغل", "طلع لي error", "crash", "fix this bug", "why does X happen", "دور على مشاكل بالكود", "review my code for bugs", or pastes an error/stack trace.
---

# bug-hunt

Two modes. Pick from the request; don't ask.

- **Fix mode**: there is a symptom (an error, a crash, wrong output). Reproduce it, find the root cause, fix it, prove the fix.
- **Hunt mode**: "check my code". Scan a diff, file or project for likely bugs and report them, ranked.

## Fix mode

1. **Understand the symptom.** Read the error and stack trace fully. If details are missing, ask once: steps, expected vs actual, environment (device/browser/OS, version), and since when. Check `git log -p --since` around the affected files for recent changes (`git bisect` if it worked before).
2. **Reproduce.** Get the failure to happen on demand: a test, a script, a curl, or a minimal input. If you can't reproduce it, add targeted logging and say what to capture. Don't guess-fix.
3. **Find the root cause, not the line that crashed.** Trace the bad value back to where it was created. Ask *why* until you reach a decision in the code (a missing check, a wrong assumption, a race). Search for the same pattern elsewhere (`grep`).
4. **Write a failing test first** in the project's test framework. If there are no tests, write a tiny script that asserts the behaviour. Watch it fail.
5. **Make the smallest fix** that makes the test pass. No unrelated refactors, renames or formatting.
6. **Verify:**
   - the new test passes
   - the full test suite, linter and type-check pass
   - the original reproduction works
   - you check edge cases nearby (empty, null, large, unicode or Arabic text, timezone, offline)
7. **Report in a few lines:**
   - cause (one sentence)
   - fix (file:line)
   - test added
   - other places with the same pattern (fixed or listed)

## Hunt mode

Scope: the current diff (`git diff`, `git diff main...`), the files named, or the whole project (start with the core flows: auth, payments, data writes, sync).

Look for:
- **Null / empty**: optional values used without a check, `!` / `as` forcing, empty lists indexed `[0]`, `.first` on empty.
- **Async**:
  - missing `await`
  - unhandled promise rejections
  - setState/updates after unmount or dispose
  - races between two requests (stale response wins)
  - listeners and subscriptions never cancelled
  - double submit
- **Logic**:
  - off-by-one
  - wrong comparison (`=` vs `==`, `<` vs `<=`)
  - inverted condition
  - fallthrough
  - shadowed variables
  - mutation of shared objects or default arguments
- **Errors**: swallowed exceptions, `catch` that hides failure from the user, missing error states in the UI, retries without limits.
- **Data**:
  - money as float (→ integer minor units or decimal)
  - rounding/splitting that loses cents
  - integer overflow
  - timezone/DST bugs (store UTC, display local)
  - date-only values shifting a day
  - locale number/date parsing
  - Arabic/RTL text breaking layout or search (normalise أ/إ/آ/ا, ة/ه, ى/ي and diacritics when matching)
- **State**: cache not invalidated, optimistic updates never rolled back, stale closures, duplicated sources of truth.
- **Contracts**: API field renamed or nullable, pagination ignored, enum value not handled (`default` missing), schema/rules mismatch (Firestore/Supabase rules vs client writes).
- **Platform**: permissions denied paths, offline, background/resume, small screens, keyboard covering inputs, back-button flows.

Write `bug-report.md`:

| # | severity | file:line | what breaks (a concrete scenario) | fix |
|---|---|---|---|---|

Severity levels: 🔴 crash/data loss/wrong money · 🟠 wrong behaviour · 🟡 edge case. Only report what you can explain with a concrete failing scenario, and say how sure you are. Offer to fix: on a yes, apply fixes using Fix mode steps 4–7, one at a time.

## Rules

- Never "fix" by deleting the check that fails, skipping tests, or catching and ignoring the error.
- Don't change behaviour beyond the bug without asking.
- Don't run destructive commands (migrations on real data, deleting records, force-push) to reproduce. Use local or test data.
- Security bugs found on the way: report them, and suggest the **security-audit** skill.
