---
name: commit
description: Write a clear commit message from what is actually staged, in the repo's own style (Conventional Commits, gitmoji, plain, any language), check for secrets first, and commit only after the user OKs it. Use when the user says "commit", "سوّ commit", "اكتب رسالة الكوميت", "رتّب الكوميت", or asks for a commit message.
---

# commit

Ends messages like `fix`, `asdf` and `final2`. Every commit explains itself.

## Steps

1. **Look at what's staged.**
   - Run `git diff --cached --stat` and `git diff --cached`.
   - **Nothing staged?** Show `git status --short` and ask what to include. Don't `git add -A` on your own.
   - **Several unrelated changes?** Suggest splitting them, one commit per idea, and show how.

2. **Check for secrets first.**
   - Run the **secret-guard** skill: `scripts/scan.py` on what's staged.
   - If it finds something (`⛔`), **stop**. Show the result and don't commit.

3. **Follow the repo's style.**
   - Read `git log -20 --format=%s`.
   - Conventional (`feat:`/`fix(scope):`)? gitmoji? Plain? Arabic or English? Do the same.
   - If the repo has no clear style, use Conventional Commits in English.
   - If the repo has a `CONTRIBUTING.md` or a commitlint config, it wins.

4. **Write the message.**
   - **Subject:** 72 characters or fewer, imperative ("add", not "added"), no period. Say what changed for the user or the code, not which file.
   - **Body**, only if the "why" isn't obvious from the subject: one blank line, then 1–3 short lines on **why**. Wrap at 72.
   - Add a ticket or issue number if the branch name or the diff has one (`#123`, `ABC-45`).
   - Never put a secret, password or customer data in the message.

5. **Show it and wait.**
   ```
   feat(auth): lock account after 5 failed logins

   Stops brute-force on the login form. Lock lasts 15 minutes.
   ```
   - Ask «أسوّ commit؟». Commit only after a clear yes.
   - Use `git commit -F -` with a heredoc so quotes and new lines don't break.
   - If a hook blocks the commit, show its output, fix the cause and commit again. **Never use `--no-verify`.**

## Don't
- Don't `push`, `amend`, or change history unless asked.
- Don't write vague subjects: "update", "fix bug", "changes", "wip".
- Don't list files in the subject. The diff already shows them.

## Reply language
Talk to the user in their language (Arabic = Saudi white dialect, short). **The commit message follows the repo**, not the chat.
