---
name: secret-guard
description: Catch API keys, tokens, passwords, private keys and .env/keystore files before they get committed or pushed — in any language or framework. Shows only the first 4 characters of anything it finds. Use before a commit or push, when the user says "افحص الأسرار", "في مفاتيح مكشوفة؟", "secret scan", "check for leaked keys", or when another skill (like commit) asks for a check.
---

# secret-guard

Catches any secret before it leaves your machine.

## Run it
```bash
python3 "<this skill>/scripts/scan.py"          # staged changes (before a commit)
python3 "<this skill>/scripts/scan.py" --all    # every tracked file in the repo
```
- Add `--en` if the user writes in English.
- Add `-C <path>` to scan another repo.
- Exit code: `0` = clean, `1` = found something, `2` = not a git repo.
- It needs no packages and changes nothing.

## What it catches
- Known keys and tokens: AWS, GitHub, Anthropic, OpenAI, Stripe live, Google, Slack, SendGrid, Twilio, FCM, JWT, Laravel `APP_KEY`, private keys, and database URLs with a password.
- A password, token or secret written straight into the code. Placeholders and `env()` calls are skipped.
- Files that must not be in git: `.env` (not `.env.example`), `*.pem`, `*.p12`, `*.jks`, `*.keystore`, `key.properties`, `id_rsa`, `service-account*.json`, `.npmrc`.
  - `google-services.json` and `GoogleService-Info.plist` show up as a softer note, because they are usually public client config.

## Reply to the user
1. **First line = the result:** «✅ ما لقيت أسرار» or «⛔ لقيت 2 شي لازم تشوفه».
2. The list: `file:line — what it is — first 4 characters••••`.
3. **What to do**, in short steps:
   - Move the value to `.env` and make sure `.env` is in `.gitignore`.
   - `git restore --staged <file>` to pull it out of the staging area.
   - **If it was ever pushed: change the key now. Deleting it from git is not enough**, because it's still in the history and maybe in someone's copy.
4. **Never print a full secret.** Not in the reply, a commit message or a file. Don't open a file just to show the secret.

## Stay inside the line
- Don't change files, rewrite history (`filter-repo`, `push --force`) or rotate keys yourself. Explain the step and let the user do it or say «سوّها».
- A false alarm (test data, an example)? Say it's a false alarm and why in one line. Don't hide it.
- Reply in the user's language. Arabic = Saudi white dialect, short, verb first.
