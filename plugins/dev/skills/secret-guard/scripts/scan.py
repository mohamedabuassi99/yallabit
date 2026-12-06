#!/usr/bin/env python3
"""secret-guard: find keys, tokens and passwords before they leave your machine.
No dependencies. Never prints a full secret: first 4 chars + ••••.

    python3 scan.py            # what's staged (git diff --cached)  ← before a commit
    python3 scan.py --all      # every tracked file in the repo
    python3 scan.py --en       # English output
Exit code: 0 clean · 1 found something · 2 not a git repo / error.
"""
import argparse, math, os, re, subprocess, sys

LANG = "ar"
RULES = [
    ("AWS access key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})\b")),
    ("Anthropic key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    ("OpenAI key", re.compile(r"\bsk-(proj-)?[A-Za-z0-9_-]{32,}")),
    ("Live payment secret key (Stripe/Moyasar)", re.compile(r"\b(sk|rk)_live_[A-Za-z0-9]{20,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Slack token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}")),
    ("Private key", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY")),
    ("Laravel APP_KEY", re.compile(r"\bAPP_KEY\s*=\s*base64:[A-Za-z0-9+/=]{30,}")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("Firebase/FCM server key", re.compile(r"\bAAAA[A-Za-z0-9_-]{7}:[A-Za-z0-9_-]{140}")),
    ("Twilio key", re.compile(r"\bSK[0-9a-f]{32}\b")),
    ("SendGrid key", re.compile(r"\bSG\.[A-Za-z0-9_-]{22}\.[A-Za-z0-9_-]{43}\b")),
    ("DB URL with password", re.compile(r"\b(postgres(ql)?|mysql|mongodb(\+srv)?|redis|amqp)://[^\s:/@]+:[^\s@/]{4,}@")),
]
ASSIGN = re.compile(
    r"""(?ix)\b([\w.-]*(password|passwd|pwd|secret|token|api[_-]?key|apikey|private[_-]?key|client[_-]?secret|access[_-]?key)[\w.-]*)
        \s*(?:[:=]|=>)\s*(["']?)([^\s"'`,;)]{8,})""")
CONFIG_EXT = re.compile(r"(^|/)\.env|\.(ini|cfg|conf|properties|ya?ml|toml|txt|md|sql|json|xml|plist)$", re.I)
CODE_EXPR = re.compile(r"^[:!@_$&*\[(]|::|->|\(|\)|^[A-Z]\w*\.|^\w+\[")
KNOWN_EXAMPLES = ("wJalrXUtnFEMI", "AKIAIOSFODNN7EXAMPLE", "sk_live_xxx", "sk_live_...", "_abc123", "_abc1",
                  "1234567890abcdef", "EXAMPLE")
# keys that are public by design in mobile apps, but must be restricted in the console
SOFT_KEY_FILES = re.compile(r"(AndroidManifest\.xml|Info\.plist|AppDelegate\.(swift|m)|google-services\.json|GoogleService-Info\.plist|firebase_options\.dart|index\.html)$")
PLACEHOLDER = re.compile(
    r"(?i)^(\$|\{\{|\$\{|<|%|env\(|process\.env|getenv|os\.environ|config\(|null|none|true|false|"
    r"x{4,}|\*{4,}|changeme|change_me|your[_-]|example|dummy|test|secret$|password$|placeholder|redacted|"
    r"todo|fixme|sample|\.\.\.|•)")
BAD_FILES = re.compile(
    r"(^|/)(\.env(\.(?!example|sample|template|dist|testing)[\w.-]+)?|id_rsa|id_ed25519|id_ecdsa|"
    r"[^/]+\.(pem|p12|pfx|jks|keystore|ppk)|key\.properties|google-services\.json|GoogleService-Info\.plist|"
    r"credentials\.json|service[-_]account[^/]*\.json|\.npmrc|\.pypirc|\.netrc)$")
# public-by-design client configs: worth a look, not a block
SOFT_FILES = re.compile(r"(google-services\.json|GoogleService-Info\.plist)$")
SKIP = re.compile(r"(^|/)(node_modules|vendor|\.git|build|dist|Pods|\.dart_tool)/|\.(lock|min\.js|map|svg|png|jpe?g|webp|gif|pdf|ttf|woff2?|mp4|ogg|wav)$")

T = {
    "ar": {
        "clean": "✅ ما لقيت أسرار. تقدر تكمل.",
        "found": "⛔ لقيت {n} شي لازم تشوفه:",
        "file": "ملف حساس متتبَّع في git",
        "soft": "ملف إعدادات عامة (عادي غالباً، بس تأكد إنه مو للإنتاج بصلاحيات)",
        "assign": "قيمة سرّية مكتوبة في الكود",
        "softkey": " — مفتاح تطبيق عام، تأكد إنه مقيّد في Google Cloud",
        "warn": "⚠️ ما فيه أسرار خطيرة. بس فيه {n} شي يستاهل نظرة:",
        "next": [
            "وش تسوي:",
            "1. طلّع القيمة لملف .env (وتأكد .env في .gitignore).",
            "2. شيل الملف من الـ staging:  git restore --staged <file>",
            "3. لو السر انرفع قبل: غيّره الحين. الحذف من git ما يكفي.",
        ],
        "notgit": "⛔ هذا مو git repo.",
        "nostaged": "ما فيه شي staged. جرّب --all عشان أفحص كل الملفات.",
    },
    "en": {
        "clean": "✅ No secrets found. You're good.",
        "found": "⛔ Found {n} thing(s) to check:",
        "file": "sensitive file tracked by git",
        "soft": "public client config (usually fine; make sure it's not a privileged prod file)",
        "assign": "hard-coded secret value",
        "softkey": " — public app key, make sure it's restricted in Google Cloud",
        "warn": "⚠️ No serious secrets. {n} thing(s) worth a look:",
        "next": [
            "What to do:",
            "1. Move the value to .env (and make sure .env is in .gitignore).",
            "2. Unstage the file:  git restore --staged <file>",
            "3. If it was ever pushed: rotate it now. Deleting it from git is not enough.",
        ],
        "notgit": "⛔ Not a git repo.",
        "nostaged": "Nothing staged. Use --all to scan every tracked file.",
    },
}


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, errors="ignore")


def mask(s):
    s = s.strip()
    return (s[:4] if len(s) > 8 else s[:2]) + "••••"


def entropy(s):
    if not s:
        return 0
    from collections import Counter
    n = len(s)
    return -sum(c / n * math.log2(c / n) for c in Counter(s).values())


def check_line(path, lineno, line, hits):
    if len(line) > 2000:
        line = line[:2000]
    found = False
    for name, rx in RULES:
        m = rx.search(line)
        if m:
            if any(k in m.group(0) for k in KNOWN_EXAMPLES):
                continue
            soft = name == "Google API key" and SOFT_KEY_FILES.search(path)
            hits.append((path, lineno, name + (T[LANG]["softkey"] if soft else ""),
                         mask(m.group(0)), "soft" if soft else "hard"))
            found = True
    if found:
        return
    m = ASSIGN.search(line)
    if m:
        quoted, val = m.group(3), m.group(4)
        if not quoted and not CONFIG_EXT.search(path):
            return                      # in code, only string literals count
        if re.match(r"^https?://[^@\s]+$", val) or re.fullmatch(r"[a-z][a-z_.-]*", val):
            return                      # a plain URL or a key *name* like 'auth_token'
        if CODE_EXPR.search(val) or any(k in val for k in KNOWN_EXAMPLES):
            return
        if PLACEHOLDER.search(val) or re.fullmatch(r"[\w.]+\(.*", val) or re.fullmatch(r"[a-z_]+(\.[a-z_]+)+", val):
            return
        if entropy(val) < 3.0 and not re.search(r"\d", val):
            return
        if re.search(r"(test|spec|fixture|mock|example)", path, re.I):
            return
        hits.append((path, lineno, m.group(1), mask(val), "assign"))


def staged(hits, files):
    out = git("diff", "--cached", "--name-only", "--diff-filter=ACMR").stdout.split()
    for f in out:
        files.append(f)
    diff = git("diff", "--cached", "-U0", "--diff-filter=ACMR", "--no-color").stdout
    path, lineno = None, 0
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            lineno = int(m.group(1)) if m else 0
        elif line.startswith("+") and path and not SKIP.search(path):
            check_line(path, lineno, line[1:], hits)
            lineno += 1


def tracked(hits, files):
    for f in git("ls-files").stdout.splitlines():
        files.append(f)
        if SKIP.search(f) or BAD_FILES.search(f) or not os.path.isfile(f):
            continue
        try:
            if os.path.getsize(f) > 1_000_000:
                continue
            with open(f, encoding="utf-8", errors="ignore") as fh:
                for i, line in enumerate(fh, 1):
                    check_line(f, i, line, hits)
        except OSError:
            pass


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all", action="store_true", help="scan every tracked file, not just staged changes")
    ap.add_argument("--en", action="store_true", help="English output")
    ap.add_argument("-C", dest="repo", help="run in this repo")
    a = ap.parse_args()
    global LANG
    LANG = "en" if a.en else "ar"
    t = T[LANG]
    if a.repo:
        os.chdir(os.path.expanduser(a.repo))
    if git("rev-parse", "--is-inside-work-tree").returncode != 0:
        print(t["notgit"]); return 2
    os.chdir(git("rev-parse", "--show-toplevel").stdout.strip())

    hits, files = [], []
    (tracked if a.all else staged)(hits, files)
    if not a.all and not files:
        print(t["nostaged"]); return 0

    for f in files:
        if BAD_FILES.search(f):
            hits.append((f, 0, t["soft"] if SOFT_FILES.search(f) else t["file"], "", "soft" if SOFT_FILES.search(f) else "file"))

    if not hits:
        print(t["clean"]); return 0
    serious = [h for h in hits if h[4] != "soft"]
    print((t["found"] if serious else t["warn"]).format(n=len(hits)))
    for path, ln, what, shown, kind in sorted(hits, key=lambda h: (h[4] == "soft", h[0], h[1])):
        where = f"{path}:{ln}" if ln else path
        label = t["assign"] + f" ({what})" if kind == "assign" else what
        print(f"  • {where}  —  {label}" + (f"  `{shown}`" if shown else ""))
    if serious:
        print()
        print("\n".join(t["next"]))
    return 1 if serious else 0


if __name__ == "__main__":
    sys.exit(main())
