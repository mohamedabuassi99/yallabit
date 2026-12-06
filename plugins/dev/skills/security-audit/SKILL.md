---
name: security-audit
description: Audit a codebase for security vulnerabilities in any stack (web, API, mobile, Firebase/Supabase) — dependency CVEs, injection, broken auth and access control, XSS, CSRF, SSRF, unsafe uploads, secrets, weak crypto, bad CORS/headers, exposed rules — and report each finding with severity, file:line, impact and the fix, then fix on request. Use when the user says "افحص الثغرات", "security check", "audit", "هل الكود آمن", "vulnerabilities", or before a launch.
---

# security-audit

Find real problems, prove them from the code, and say how to fix them. Read-only until the user says «صلّحها».

## 1. Map the project
Stack, entry points (routes, controllers, API handlers, cloud functions), auth method, database, where user input comes in, where files are stored. Write it as 5 lines before you start.

## 2. Run what's available (read-only, skip what's missing and say so)
- Deps: `npm audit --omit=dev` / `pnpm audit` · `pip-audit` · `composer audit` · `bundle audit` · `govulncheck ./...` · `cargo audit` · `osv-scanner -r .`
- Secrets: the **secret-guard** skill with `--all`.
- Static: `semgrep --config auto` if installed.
Scanners are leads, not findings. Confirm each one in the code.

## 3. Read the code for these (most damage first)
1. **Access control:** can user A read or change user B's data (IDs in URLs/bodies without owner checks)? Admin routes without a role check? Firebase/Supabase rules or RLS that allow `true`?
2. **Auth:** password hashing (bcrypt/argon2 only), session/JWT expiry and verification (`alg: none`, missing signature check), reset tokens, rate limits on login/OTP.
3. **Injection:** SQL/NoSQL built with string concat, shell commands with input, `eval`, template injection, unsafe deserialization.
4. **XSS:** raw HTML output (`dangerouslySetInnerHTML`, `v-html`, `{!! !!}`, `|safe`), unescaped user content.
5. **SSRF / open redirect / path traversal:** server fetching user URLs, redirects to user input, file paths from input.
6. **Uploads:** type check by content, size limits, stored outside web root, no executable types.
7. **Config:** CORS `*` with credentials, missing security headers, debug on in prod, verbose errors, CSRF on cookie auth.
8. **Data:** PII or tokens in logs, weak crypto (MD5/SHA1 for passwords, ECB, hard-coded keys), HTTP not HTTPS.
9. **Mobile:** secrets in the app bundle, cleartext traffic, exported Android components, insecure local storage.

## 4. Report (`security-report.md` + short reply)
First line: «⛔ X خطيرة · ⚠️ Y متوسطة · ℹ️ Z بسيطة» (or «✅ ما لقيت شي خطير»).
Each finding: **severity** (Critical / High / Medium / Low) · `file:line` · what's wrong · impact in one sentence (who can do what) · the fix (code snippet). Order by severity. Mark false positives from scanners as such.

## 5. Fix (only after a yes)
Smallest safe change per finding, add a test that proves it's closed, rerun the scanners. Don't change unrelated code.

## Rules
- Never attack live systems, send exploit payloads to real servers, or brute-force anything. Code review and local tests only.
- Never print full secrets (first 4 chars max).
- Don't rotate keys or rewrite git history yourself: tell the user the steps.
- Say plainly what you didn't check.
