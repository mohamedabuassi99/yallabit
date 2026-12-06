#!/usr/bin/env python3
"""brand-scan: read a project's own brand (name, logo, colours, fonts, language,
existing marketing notes) from its files. No dependencies, read-only.

    python3 brand_scan.py PATH [PATH ...] [--json] [--out DIR]

Several paths are one brand (e.g. the web repo and the mobile app repo).
With --out it writes DIR/brand.json and DIR/BRAND.md (a draft to confirm).
It never prints secrets: from .env files it reads APP_NAME and nothing else.
"""
import argparse, colorsys, json, os, re, struct, sys
from collections import Counter, defaultdict

SKIP_DIRS = {
    ".git", "node_modules", "vendor", "build", "dist", "out", "output", ".next",
    ".nuxt", ".dart_tool", "Pods", ".gradle", ".idea", ".vscode", "coverage",
    "storage", "releases", "tmp", "cache", ".cache", "__pycache__", ".venv",
    "venv", "DerivedData", "ephemeral", ".symlinks", "bootstrap",
}
# user uploads, not the brand (e.g. customers' logos)
SKIP_PATH_PARTS = ("public/storage", "uploads", "/media/", "fixtures", "test/goldens")
TEXT_EXT = {".css", ".scss", ".sass", ".less", ".js", ".mjs", ".cjs", ".ts", ".tsx",
            ".jsx", ".vue", ".svelte", ".html", ".blade.php", ".dart", ".xml",
            ".json", ".yaml", ".yml", ".swift", ".kt", ".plist", ".arb", ".md"}
IMG_EXT = {".svg", ".png", ".webp", ".jpg", ".jpeg"}
FONT_EXT = {".ttf", ".otf", ".woff", ".woff2"}
MAX_BYTES = 600_000
# framework defaults that are not the project's brand
FRAMEWORK_DEFAULTS = {"#ff2d20", "#f53003", "#6200ee", "#3700b3", "#03dac6", "#018786",
                      "#2196f3", "#0175c2", "#13b9fd", "#02569b", "#f05340", "#1b1b18"}

HEX = re.compile(r"(?<![\w&])#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-fA-F\w])")
DART = re.compile(r"Color\(\s*0x([0-9a-fA-F]{2})([0-9a-fA-F]{6})\s*\)")
CSS_VAR = re.compile(r"--([\w-]+)\s*:\s*(#[0-9a-fA-F]{3,6})\b")
DART_NAMED = re.compile(r"(?:static\s+)?const\s+(?:Color\s+)?(\w+)\s*=\s*Color\(\s*0x[0-9a-fA-F]{2}([0-9a-fA-F]{6})")
KEY_HEX = re.compile(r"[\"']?([A-Za-z][\w-]{1,30})[\"']?\s*:\s*[\"'](#[0-9a-fA-F]{6})[\"']")
FONT_FAMILY = re.compile(r"font-family\s*:\s*([^;}{]+)", re.I)
GFONT = re.compile(r"fonts\.googleapis\.com/css2?\?family=([^\"'&)\s]+)")
ARABIC = re.compile(r"[؀-ۿ]")
BRANDY = re.compile(r"brand|primary|accent|secondary|main|navy|gold|bronze|theme", re.I)
GENERIC_FONTS = {"sans-serif", "serif", "monospace", "system-ui", "inherit", "initial",
                 "-apple-system", "blinkmacsystemfont", "ui-sans-serif", "ui-serif",
                 "ui-monospace", "cursive", "emoji", "var", "arial", "helvetica",
                 "helvetica neue", "segoe ui", "roboto", "apple color emoji",
                 "segoe ui emoji", "segoe ui symbol", "noto color emoji", "times new roman"}


def walk(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS and not d.startswith(".") or d in (".claude",)]
        rel = os.path.relpath(dp, root).replace(os.sep, "/")
        if any(p.strip("/") in rel for p in SKIP_PATH_PARTS):
            continue
        for fn in fns:
            yield os.path.join(dp, fn)


def read(path, limit=MAX_BYTES):
    try:
        if os.path.getsize(path) > limit:
            return ""
        with open(path, encoding="utf-8", errors="ignore") as f:
            return f.read()
    except OSError:
        return ""


def ext_of(path):
    p = path.lower()
    return ".blade.php" if p.endswith(".blade.php") else os.path.splitext(p)[1]


def norm_hex(h):
    h = h.lstrip("#").lower()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h


def hsl(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    return hh, s, l


def is_neutral(h):
    _, s, l = hsl(h)
    return s < 0.12 or l > 0.96 or l < 0.04


def img_size(path):
    try:
        with open(path, "rb") as f:
            head = f.read(64)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        if head[:4] == b"RIFF" and head[8:12] == b"WEBP" and head[12:16] == b"VP8X":
            w = int.from_bytes(head[24:27], "little") + 1
            return w, int.from_bytes(head[27:30], "little") + 1
        if path.lower().endswith(".svg"):
            t = read(path, 300_000)
            m = re.search(r'viewBox="[\d.\s-]*?([\d.]+)\s+([\d.]+)"', t)
            if m:
                return int(float(m.group(1))), int(float(m.group(2)))
    except (OSError, struct.error):
        pass
    return None


def logo_score(rel, size):
    n = rel.lower()
    base = os.path.basename(n)
    s = 0
    if "logo" in base: s += 50
    if "lockup" in base: s += 40
    if "brand" in n: s += 20
    if "appicon" in n or "ic_launcher" in base or "app_icon" in base or "app-icon" in base: s += 25
    if "favicon" in base: s += 10
    if base.endswith(".svg"): s += 15
    if size:
        s += min(max(size) // 64, 15)
    if any(k in n for k in ("partner", "client", "sponsor", "payment", "bank", "store-badge",
                            "app-store", "google-play", "apple", "visa", "mada", "logout",
                            "screenshot", "test")):
        s -= 60
    return s


def variant(rel):
    n = rel.lower()
    for k, v in (("reversed", "reversed (for dark bg)"), ("white", "reversed (for dark bg)"),
                 ("light", "light version"), ("dark", "dark version"), ("full", "full lockup"),
                 ("lockup", "full lockup"), ("mark", "symbol"), ("icon", "icon")):
        if k in os.path.basename(n):
            return v
    return ""


def scan(roots):
    names = defaultdict(set)          # source -> names
    colors = Counter()
    named = defaultdict(set)          # hex -> names
    color_src = defaultdict(set)
    fonts = Counter()
    font_files = set()
    logos = []
    photos = []                       # other images: maybe the brand's, maybe stock — the user has to say
    docs = []
    arabic_hits = 0
    rtl = False

    for root in roots:
        root = os.path.abspath(os.path.expanduser(root))
        tag = os.path.basename(root)
        for path in walk(root):
            rel = tag + "/" + os.path.relpath(path, root).replace(os.sep, "/")
            base = os.path.basename(path)
            ext = ext_of(path)

            # .env: APP_NAME only, never anything else
            if base == ".env" or base.startswith(".env."):
                for line in read(path, 200_000).splitlines():
                    if line.startswith("APP_NAME="):
                        v = line.split("=", 1)[1].strip().strip("\"'")
                        if v and v.lower() not in ("laravel", "app", "${app_name}"):
                            names["APP_NAME"].add(v)
                continue

            if ext in FONT_EXT:
                font_files.add(rel)
                fam = re.split(r"[-_](regular|bold|medium|semibold|light|black|extrabold|thin|\d{3})",
                               os.path.splitext(base)[0], flags=re.I)[0]
                fonts[fam] += 3
                continue

            if ext in IMG_EXT:
                if re.search(r"logo|lockup|brand|appicon|ic_launcher|app[_-]icon|favicon", rel, re.I):
                    size = img_size(path)
                    logos.append({"path": rel, "abs": path, "size": size,
                                  "variant": variant(rel), "score": logo_score(rel, size)})
                elif ext != ".svg" and not re.search(r"screenshot|screens?/|golden|assets/app/|/icons?/|mipmap|drawable|appiconset|\.imageset|test|fixture|placeholder|avatar|flag", rel, re.I):
                    size = img_size(path)
                    if size and min(size) >= 300:
                        photos.append({"path": rel, "size": size})
                continue

            if ext not in TEXT_EXT:
                continue
            text = read(path)
            if not text:
                continue
            low = rel.lower()

            if ext == ".md":
                if re.search(r"brand|claim|marketing|voice|tone|copy|video|story|hook|content|social|reel|design", low) \
                        and not re.search(r"best-practices|/rules/|changelog|node_modules", low):
                    docs.append(rel)
                elif base in ("CLAUDE.md", "AGENTS.md") and low.count("/") == 1:
                    docs.append(rel)
                if base.lower() == "readme.md":
                    m = re.search(r"^#\s+(.+)$", text, re.M)
                    if m:
                        names["README"].add(m.group(1).strip()[:80])
                    arabic_hits += len(ARABIC.findall(text[:5000]))
                continue

            if base == "pubspec.yaml":
                m = re.search(r"^name:\s*(\S+)", text, re.M)
                if m: names["pubspec"].add(m.group(1))
                for fam in re.findall(r"-\s*family:\s*(\S+)", text):
                    fonts[fam] += 10
            elif base in ("package.json", "composer.json"):
                try:
                    j = json.loads(text)
                    if isinstance(j.get("name"), str) and j["name"] not in ("laravel/laravel",):
                        names[base].add(j["name"])
                except ValueError:
                    pass
                continue
            elif base == "Info.plist":
                for key in ("CFBundleDisplayName", "CFBundleName"):
                    m = re.search(rf"<key>{key}</key>\s*<string>([^<$]+)</string>", text)
                    if m: names["iOS"].add(m.group(1).strip())
            elif base == "strings.xml" and "/values" in low:
                m = re.search(r'name="app_name">([^<]+)<', text)
                if m: names["Android" + (" (ar)" if "values-ar" in low else "")].add(m.group(1).strip())
            elif ext == ".arb" or (ext == ".json" and re.search(r"/(lang|locales?|i18n)/", low)):
                if re.search(r"(^|[_/-])ar([_.-]|$)", base.lower()) or "/ar/" in low:
                    arabic_hits += 50
                    for k in ("appName", "app_name", "appTitle", "title"):
                        m = re.search(rf'"{k}"\s*:\s*"([^"]+)"', text)
                        if m: names["ar strings"].add(m.group(1))
                continue
            elif ext == ".json":
                continue

            if 'dir="rtl"' in text or "TextDirection.rtl" in text or "direction: rtl" in text:
                rtl = True
            if ext in (".html", ".blade.php") and arabic_hits < 200:
                arabic_hits += min(len(ARABIC.findall(text)), 20)

            # colours
            is_theme = bool(re.search(r"theme|color|colour|palette|brand|tailwind|tokens|variables|app\.css|style", low))
            weight = 4 if is_theme else 1
            here = Counter(norm_hex(h) for h in HEX.findall(text))
            here.update(norm_hex(h) for a, h in DART.findall(text) if a.lower() == "ff")
            for hx, n in here.items():
                colors[hx] += weight * min(n, 3)   # spread across files beats repeats in one file
                color_src[hx].add(rel)
            for nm, h in CSS_VAR.findall(text):
                hx = norm_hex(h); named[hx].add("--" + nm)
                if BRANDY.search(nm): colors[hx] += 25
            for nm, h in DART_NAMED.findall(text):
                hx = norm_hex(h); named[hx].add(nm)
                if BRANDY.search(nm): colors[hx] += 25
            if "tailwind" in low or ext in (".js", ".ts", ".mjs", ".cjs"):
                for nm, h in KEY_HEX.findall(text):
                    hx = norm_hex(h); named[hx].add(nm)
                    if BRANDY.search(nm): colors[hx] += 15

            # fonts
            for fam_list in FONT_FAMILY.findall(text):
                for f in fam_list.split(","):
                    f = f.strip().strip("\"'").strip()
                    if f and f.lower() not in GENERIC_FONTS and not f.startswith(("var(", "$", "{")) and len(f) < 40:
                        fonts[f] += 2
            for g in GFONT.findall(text):
                for fam in g.split("&family="):
                    fonts[re.sub(r"[:+].*$", "", fam).replace("+", " ")] += 6
            if "fontFamily" in text and ext in (".js", ".ts", ".cjs", ".mjs"):
                for f in re.findall(r"fontFamily\s*:\s*\{[^}]*?\[\s*[\"']([^\"']+)", text, re.S):
                    fonts[f] += 6

    for hx, srcs in color_src.items():
        colors[hx] += 3 * len(srcs)
    brand = [h for h, _ in colors.most_common(80) if not is_neutral(h) and h not in FRAMEWORK_DEFAULTS]
    # merge near-duplicates (same hue/lightness)
    picked = []
    for h in brand:
        hh, s, l = hsl(h)
        if all(abs(hh - hsl(p)[0]) > 0.03 or abs(l - hsl(p)[2]) > 0.08 for p in picked):
            picked.append(h)
        if len(picked) == 8:
            break
    neutrals = [h for h, _ in colors.most_common(40) if is_neutral(h)][:4]

    logos.sort(key=lambda x: -x["score"])
    seen, top_logos = set(), []
    for lg in logos:
        key = os.path.basename(lg["path"]).lower()
        if lg["score"] <= 0 or key in seen:
            continue
        seen.add(key)
        top_logos.append({k: lg[k] for k in ("path", "abs", "size", "variant")})
        if len(top_logos) == 8:
            break

    font_rank = [f for f, _ in fonts.most_common(12)]
    fam_seen, font_out = set(), []
    for f in font_rank:
        k = re.sub(r"[\s_-]", "", f.lower())
        if k not in fam_seen:
            fam_seen.add(k); font_out.append(f)

    all_names = sorted({n for v in names.values() for n in v})
    arabic_name = next((n for n in all_names if ARABIC.search(n)), "")
    return {
        "roots": [os.path.abspath(os.path.expanduser(r)) for r in roots],
        "name": {"candidates": {k: sorted(v) for k, v in names.items()}, "arabic": arabic_name},
        "colors": {
            "brand": [{"hex": h, "names": sorted(named.get(h, []))[:4], "uses": colors[h],
                       "seen_in": sorted(color_src.get(h, []))[:3]} for h in picked],
            "neutrals": neutrals,
        },
        "fonts": font_out[:6],
        "font_files": sorted(font_files)[:12],
        "logos": top_logos,
        "unconfirmed_images": sorted(photos, key=lambda x: -x["size"][0] * x["size"][1])[:20],
        "language": {"arabic": arabic_hits > 30, "rtl": rtl},
        "docs_to_read": sorted(set(docs))[:25],
    }


def to_md(b):
    L = ["# BRAND (مسودة من brand-scan — راجعها قبل لا تعتمدها)", ""]
    ar = b["name"]["arabic"]
    L.append("## الاسم")
    if ar: L.append(f"- بالعربي: **{ar}**")
    for src, vals in b["name"]["candidates"].items():
        L.append(f"- {src}: {', '.join(vals)}")
    L += ["", "## الألوان", "| اللون | الاسم بالكود | استخدامات |", "|---|---|---|"]
    for c in b["colors"]["brand"]:
        L.append(f"| `{c['hex']}` | {', '.join(c['names']) or '—'} | {c['uses']} |")
    if b["colors"]["neutrals"]:
        L.append(f"\nمحايدة: {' · '.join('`'+n+'`' for n in b['colors']['neutrals'])}")
    L += ["", "## الخطوط"] + [f"- {f}" for f in b["fonts"]]
    if b["font_files"]:
        L.append("\nملفات الخطوط: " + ", ".join(f"`{p}`" for p in b["font_files"][:6]))
    L += ["", "## اللوقو (الأعلى = الأرجح)"]
    for lg in b["logos"]:
        sz = f"{lg['size'][0]}×{lg['size'][1]}" if lg["size"] else "?"
        L.append(f"- `{lg['path']}` · {sz}" + (f" · {lg['variant']}" if lg["variant"] else ""))
    if b.get("unconfirmed_images"):
        L += ["", "## صور غير مؤكدة (لا تستخدمها قبل ما تسأل: «هالصورة لكم ولا ستوك؟»)"]
        L += [f"- `{im['path']}` · {im['size'][0]}×{im['size'][1]}" for im in b["unconfirmed_images"]]
    lang = b["language"]
    L += ["", "## اللغة", f"- عربي: {'نعم' if lang['arabic'] else 'لا'} · RTL: {'نعم' if lang['rtl'] else 'لا'}"]
    if b["docs_to_read"]:
        L += ["", "## ملفات لازم تنقرأ (أسلوب، ادعاءات مسموحة، قواعد)"] + [f"- `{d}`" for d in b["docs_to_read"]]
    L += ["", "## تأكيد (يعبّيها Claude بعد ما يشوف اللوقو والملفات)",
          "- الاسم المعتمد: ", "- اللون الأساسي / الثانوي / لون على الخلفية الغامقة: ",
          "- اللوقو للخلفية الفاتحة / الغامقة: ", "- الجمهور: ", "- النبرة: ",
          "- ادعاءات مسموحة (من ملفات المشروع فقط): ", "- ممنوعات: "]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--json", action="store_true", help="print JSON instead of markdown")
    ap.add_argument("--out", help="write brand.json + BRAND.md here")
    a = ap.parse_args()
    for p in a.paths:
        if not os.path.isdir(os.path.expanduser(p)):
            sys.exit(f"⛔ ما لقيت المجلد: {p}")
    b = scan(a.paths)
    md = to_md(b)
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        with open(os.path.join(a.out, "brand.json"), "w", encoding="utf-8") as f:
            json.dump(b, f, ensure_ascii=False, indent=2)
        with open(os.path.join(a.out, "BRAND.md"), "w", encoding="utf-8") as f:
            f.write(md)
        print(f"✅ كتبت {a.out}/brand.json و BRAND.md")
    print(json.dumps(b, ensure_ascii=False, indent=2) if a.json else md)


if __name__ == "__main__":
    main()
