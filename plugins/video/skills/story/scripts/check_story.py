#!/usr/bin/env python3
"""check_story.py: lint a story.md written from any story skill template.

Finds the mode itself: promo (beats table), narrative (## الشخصيات + ### scenes
with dialogue), talk (## النص + ### timed sections).
Usage: python3 check_story.py story.md [--en]
The dialect comes from the story's «**اللهجة:**» line (default Saudi).
Exit 0 = no ❌ (warnings allowed), 1 = has ❌, 2 = can't read/parse.
Dependency-free.
"""
import re
import sys

HYPE = ["ثوري", "الأفضل", "أفضل تطبيق", "سيغير حياتك", "سيغيّر حياتك", "لا مثيل", "رهيب جدا", "أقوى تطبيق",
        "الأول في", "رقم 1", "#1", "revolutionary", "best ever", "game changer", "game-changer",
        "life-changing", "life changing"]
STIFF = {
    "قم ب": "ابدأ بالفعل على طول",
    "يمكنك الآن": "احذفها وابدأ بالفعل",
    "بكل سهولة": "بضغطة / على طول",
    "تم إرسال": "وصل / راح",
    "تم ": "قلها بفعل: «وصل»، «خلص»",
    "هل ترغب": "نكمل؟",
    "في هذا الفيديو": "احذفها",
    "سوف ": "بـ / راح",
    "لا تتردد": "احذفها",
    "نتمنى أن": "احذفها",
    "حيث أن": "لأن / عشان",
    "ماذا": "وش",
    "لماذا": "ليش",
    "لا يوجد": "ما فيه",
    "السلام عليكم": "لا تبدأ بتحية",
    "in this video": "cut it",
    "don't hesitate": "cut it",
}
# stiff-word hints that depend on the dialect (the rest of STIFF is the same everywhere)
DIALECT_FIX = {
    "gulf": {"ماذا": "شنو / شو", "لا يوجد": "ما في / ماكو"},
    "levant": {"ماذا": "شو", "لماذا": "ليش", "لا يوجد": "ما في", "سوف ": "رح", "حيث أن": "لأنه / مشان",
               "بكل سهولة": "بكبسة / بسهولة"},
    "egypt": {"ماذا": "إيه", "لماذا": "ليه", "لا يوجد": "مفيش", "سوف ": "هـ (هنوصلك)", "حيث أن": "عشان",
              "بكل سهولة": "بدوسة / من غير تعب", "هل ترغب": "نكمّل؟", "تم ": "قولها بفعل: «وصل»، «خلص»"},
}
# plain MSA words that are fine in فصحى; only the filler phrases are flagged there
FUSHA_OK = {"ماذا", "لماذا", "لا يوجد", "سوف ", "حيث أن", "تم ", "هل ترغب", "السلام عليكم"}
# words that only one dialect family uses; two families in one voice = mixed dialect
MARKERS = {
    "خليجي/سعودي": {"وش", "الحين", "ماكو", "أكو", "وايد", "أبغى", "ابغى"},
    "شامي": {"هلّق", "هلق", "هسّا", "هسا", "بدّي", "بدي", "بدّك", "بدك", "هيك", "هيدا"},
    "مصري": {"دلوقتي", "عايز", "عاوز", "عايزة", "إزاي", "ازاي", "كده", "مفيش", "إيه؟"},
}


def dialect_of(text):
    m = re.search(r"اللهجة:\**\s*([^\n]*)", text)
    d = m.group(1) if m else ""
    if "<" in d or not d.strip():
        return "saudi"
    if "فصحى" in d:
        return "fusha"
    if re.search(r"مصري|egypt", d, re.I):
        return "egypt"
    if re.search(r"شامي|أردني|اردني|فلسطيني|سوري|لبناني|levant", d, re.I):
        return "levant"
    if re.search(r"إمارات|امارات|كويت|قطر|بحرين|عمان|عماني|خليجي", d):
        return "gulf"
    if re.search(r"english|انجليزي|إنجليزي", d, re.I):
        return "en"
    return "saudi"


def stiff_hits(low, dialect):
    out = []
    if dialect == "en":
        return out
    fixes = DIALECT_FIX.get(dialect, {})
    for st, fix in STIFF.items():
        if dialect == "fusha" and st in FUSHA_OK:
            continue
        if st.lower() in low:
            out.append(f"فصحى/حرفي: «{st.strip()}» ← {fixes.get(st, fix)}")
    return out


def mixed(text):
    toks = set(re.sub(r"[^\w؟\u0640-\u065F]+", " ", text).split()) | set(re.findall(r"\S+؟", text))
    toks |= {w[1:] for w in toks if w.startswith("و") and len(w) > 2}
    found = {name: sorted(ws & toks) for name, ws in MARKERS.items() if ws & toks}
    if len(found) < 2:
        return ""
    return " · ".join(f"{k}: {'، '.join(v)}" for k, v in found.items())


GREETING_HOOK = ["السلام", "مرحبا", "أهلا", "هلا", "في هذا", "hello", "hi ", "welcome", "in this video"]
WORDS_PER_SEC = 2.5


def words(s):
    s = re.sub(r"[*/`<>]", " ", s)
    return [w for w in s.split() if re.search(r"\w", w)]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    en = "--en" in sys.argv
    if not args:
        print(__doc__)
        return 2
    try:
        text = open(args[0], encoding="utf-8").read()
    except OSError as e:
        print(f"can't read: {e}")
        return 2

    if re.search(r"^##\s*الشخصيات", text, re.M):
        return check_scripted(text, "narrative")
    if re.search(r"^##\s*النص\s*$", text, re.M):
        return check_scripted(text, "talk")

    bad, warn, ok = [], [], []

    # beats table: rows whose 2nd cell is a time range a-b
    beats = []
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 7:
            continue
        m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)", cells[1])
        if not m:
            continue
        a, b = float(m.group(1)), float(m.group(2))
        beats.append(dict(n=cells[0], a=a, b=b, screen=cells[2], text=cells[3], voice=cells[4],
                          motion=cells[5], sfx=cells[6]))

    if not beats:
        print("❌ ما لقيت جدول المشاهد (عمود الوقت لازم يكون مثل 0-3)." if not en
              else "❌ No beats table found (time column must look like 0-3).")
        return 2

    total = beats[-1]["b"]
    # length
    if total < 15:
        bad.append(f"الطول {total:g}s: قصير مرة (أقل من 15)")
    elif total > 60:
        bad.append(f"الطول {total:g}s: طويل مرة (أكثر من 60)")
    elif total > 40:
        warn.append(f"الطول {total:g}s: فوق 40، تأكد إن القصة تستاهل")
    else:
        ok.append(f"الطول {total:g}s")
    # beat count
    if not 4 <= len(beats) <= 10:
        warn.append(f"{len(beats)} مشاهد، الأفضل 5–8")
    # continuity
    if beats[0]["a"] != 0:
        bad.append("أول مشهد لازم يبدأ من 0")
    for p, q in zip(beats, beats[1:]):
        if abs(q["a"] - p["b"]) > 0.05:
            bad.append(f"مشهد {p['n']}→{q['n']}: فيه فجوة أو تداخل ({p['b']:g} ↔ {q['a']:g})")
    for bt in beats:
        d = bt["b"] - bt["a"]
        if d <= 0:
            bad.append(f"مشهد {bt['n']}: الوقت غلط")
        elif d > 5:
            warn.append(f"مشهد {bt['n']}: {d:g}s بدون تغيير، الأفضل ≤ 4–5")
        if re.search(r"\*[^\s*]+\*", bt["text"]):
            bad.append(f"مشهد {bt['n']}: «{bt['text']}» النجمة قبل الكلمة بس (*كلمة)، مو حولها")
        # on-screen words
        nw = len(words(bt["text"]))
        if nw > 7:
            bad.append(f"مشهد {bt['n']}: «{bt['text']}» {nw} كلمات على الشاشة (الحد 7)")
        # voiceover speed
        vw = len(words(bt["voice"]))
        if d > 0 and vw / d > WORDS_PER_SEC + 0.6:
            bad.append(f"مشهد {bt['n']}: الصوت {vw} كلمة في {d:g}s، سريع مرة (قصّره)")
        # line with too many «و»
        for field in ("text", "voice"):
            if len(re.findall(r"(?:^|\s)و\S", bt[field])) >= 2:
                warn.append(f"مشهد {bt['n']}: «{bt[field]}» فيها أكثر من فكرة، قسّمها")

    # hook
    first = beats[0]
    hw = len(words(first["text"]))
    if hw == 0:
        bad.append("الهوك ما فيه نص على الشاشة")
    elif not 2 <= hw <= 5:
        bad.append(f"نص الهوك «{first['text']}» {hw} كلمات (لازم 3–5)")
    else:
        ok.append(f"الهوك {hw} كلمات")
    if first["b"] > 3.5:
        warn.append(f"الهوك ياخذ {first['b']:g}s، الأفضل ≤ 3")
    low = (first["text"] + " " + first["voice"]).lower()
    if any(g in low for g in GREETING_HOOK):
        bad.append("الهوك يبدأ بتحية أو «في هذا الفيديو»، ابدأ بالألم أو النتيجة")
    if re.search(r"logo|لوقو|شعار", first["screen"] + first["motion"], re.I):
        bad.append("لا تفتح على اللوقو")

    # end card + CTA
    last = beats[-1]
    if not re.search(r"end|نهاية|logo|لوقو", last["screen"] + last["motion"], re.I):
        warn.append("آخر مشهد مو end card")
    cta = re.findall(r"^\s*-\s*CTA\s*:\s*(.+)$", text, re.M)
    if not cta or cta[0].strip().startswith("<"):
        bad.append("ما فيه CTA في قسم النهاية")
    elif re.search(r"\s(و|أو|and|or)\s", cta[0]) and len(words(cta[0])) > 4:
        warn.append(f"الـ CTA «{cta[0].strip()}» شكله أكثر من طلب، خلّه واحد")

    # words: hype + stiff, over captions + voice + post caption
    spoken = " ".join(b["text"] + " " + b["voice"] for b in beats)
    m = re.search(r"##\s*كابشن المنشور\s*\n(.+?)(?:\n##|\Z)", text, re.S)
    if m:
        spoken += " " + m.group(1)
    sl = spoken.lower()
    for h in HYPE:
        if h.lower() in sl:
            bad.append(f"كلمة مبالغة: «{h}»")
    warn += stiff_hits(sl, dialect_of(text))
    mix = mixed(spoken)
    if mix:
        warn.append(f"لهجات مخلوطة ({mix}) — اختار لهجة وحدة للفيديو كله")

    # emojis on screen look cheap — reel has an icon set
    onscreen = " ".join(b["text"] for b in beats)
    emo = re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2705]", onscreen)
    if emo:
        bad.append(f"إيموجي على الشاشة ({' '.join(sorted(set(emo)))}) — شيله، وإذا تبي أيقونة اكتبها بالحركة: «ستيكر + أيقونة bell»")
    if re.search(r"\d\s*(ر\.?\s?س|ريال)", onscreen):
        warn.append("سعر مكتوب «128 ر.س» — بالفيديو ينرسم برمز الريال الرسمي، اكتب الرقم والعملة بس في عمود الحركة")

    # placeholders left
    if re.search(r"<[^>\n]{2,40}>", "\n".join(b["text"] + b["voice"] + b["screen"] for b in beats)):
        bad.append("فيه خانات <…> ما تعبّت في جدول المشاهد")

    return report(bad, warn, ok)


def report(bad, warn, ok):
    if bad:
        print(f"❌ {len(bad)} لازم تنصلح" + (f" · ⚠️ {len(warn)} تستاهل نظرة" if warn else ""))
    elif warn:
        print(f"✅ ما فيه أخطاء · ⚠️ {len(warn)} تستاهل نظرة")
    else:
        print("✅ القصة نظيفة")
    for x in bad:
        print("  ❌", x)
    for x in warn:
        print("  ⚠️", x)
    for x in ok:
        print("  ✓", x)
    return 1 if bad else 0


TIME = r"(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)"
LINE = re.compile(r"^\*\*([^*:]+?):\*\*\s*(.+)$")


def check_scripted(text, mode):
    bad, warn, ok = [], [], []
    fusha = bool(re.search(r"اللهجة:\**\s*.*فصحى", text))
    chars = set()
    if mode == "narrative":
        m = re.search(r"##\s*الشخصيات\s*\n(.+?)(?:\n##\s|\Z)", text, re.S)
        for line in (m.group(1) if m else "").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if line.strip().startswith("|") and cells and cells[0] and not re.match(r"^[-:]+$|^الاسم$", cells[0]):
                chars.add(cells[0])
        if not chars:
            bad.append("جدول الشخصيات فاضي")
        elif any(c.startswith("<") for c in chars):
            bad.append("جدول الشخصيات فيه خانات <…> ما تعبّت")

    # sections: ### headers that contain a time range
    scenes, cur = [], None
    for line in text.splitlines():
        if line.startswith("### "):
            m = re.search(TIME, line)
            cur = dict(title=line[4:].strip(), a=float(m.group(1)), b=float(m.group(2)), lines=[], cap="") if m else None
            if cur:
                scenes.append(cur)
            continue
        if line.startswith("## "):
            cur = None
            continue
        if not cur or not line.strip():
            continue
        lm = LINE.match(line.strip())
        if lm:
            who, said = lm.group(1).strip(), lm.group(2)
            if who in ("اللقطة", "الصوت"):
                continue
            if who == "على الشاشة":
                cur["cap"] = said
                continue
            cur["lines"].append((who, said))
        elif mode == "talk" and not line.strip().startswith(("[", ">", "-", "|")):
            cur["lines"].append(("", line.strip()))

    if not scenes:
        print("❌ ما لقيت مشاهد بوقت (العنوان لازم فيه وقت مثل ### مشهد 1 · البيت · 0-4)")
        return 2

    total = scenes[-1]["b"]
    if total < 8:
        bad.append(f"الطول {total:g}s: قصير مرة")
    elif total > 900:
        warn.append(f"الطول {total:g}s: فوق 15 دقيقة، تأكد إنه مقصود")
    else:
        ok.append(f"الطول {total:g}s · {len(scenes)} مشاهد")
    if scenes[0]["a"] != 0:
        bad.append("أول مشهد لازم يبدأ من 0")
    for p, q in zip(scenes, scenes[1:]):
        if abs(q["a"] - p["b"]) > 0.05:
            bad.append(f"«{p['title']}» → «{q['title']}»: فجوة أو تداخل ({p['b']:g} ↔ {q['a']:g})")

    speakers = set()
    for sc in scenes:
        d = sc["b"] - sc["a"]
        if d <= 0:
            bad.append(f"«{sc['title']}»: الوقت غلط")
            continue
        spoken = " ".join(re.sub(r"\(\*?[^)]*\*?\)", " ", t) for _, t in sc["lines"])
        n = len(words(spoken))
        if n / d > WORDS_PER_SEC + 0.9:
            bad.append(f"«{sc['title']}»: {n} كلمة في {d:g}s، سريع مرة (قصّر الكلام أو طوّل المشهد)")
        if sc["cap"] and len(words(sc["cap"])) > 7:
            bad.append(f"«{sc['title']}»: نص الشاشة «{sc['cap']}» أكثر من 7 كلمات")
        for who, said in sc["lines"]:
            if who:
                speakers.add(who)
            if len(words(said)) > 30:
                warn.append(f"«{sc['title']}»: سطر طويل ({len(words(said))} كلمة) — قسّمه")
        if mode == "narrative" and not sc["lines"] and d > 4:
            warn.append(f"«{sc['title']}»: {d:g}s بدون كلام — تأكد إن اللقطة تحكي")

    if mode == "narrative" and chars:
        extra = {s for s in speakers if s not in chars and not s.startswith("<")}
        if extra:
            bad.append("متكلمين مو في جدول الشخصيات: " + "، ".join(sorted(extra)))
        silent = chars - speakers
        if silent:
            warn.append("شخصيات ما تكلمت: " + "، ".join(sorted(silent)))

    first = scenes[0]
    opening = (first["cap"] + " " + " ".join(t for _, t in first["lines"][:1])).lower()
    if any(g in opening for g in GREETING_HOOK):
        bad.append("البداية تحية أو «في هذا الفيديو» — ابدأ من وسط الحدث أو بالسؤال")
    if first["b"] - first["a"] > 6 and total <= 90:
        warn.append(f"أول مشهد {first['b'] - first['a']:g}s — للريلز خلّ الهوك ≤ 3–4 ث")

    alltext = " ".join(t for sc in scenes for _, t in sc["lines"]) + " " + " ".join(sc["cap"] for sc in scenes)
    m = re.search(r"##\s*كابشن المنشور\s*\n(.+?)(?:\n##|\Z)", text, re.S)
    if m:
        alltext += " " + m.group(1)
    low = alltext.lower()
    for h in HYPE:
        if h.lower() in low:
            bad.append(f"كلمة مبالغة: «{h}»")
    warn += [w for w in stiff_hits(low, "fusha" if fusha else dialect_of(text)) if "السلام عليكم" not in w]
    per_speaker = {}
    for sc in scenes:
        for who, said in sc["lines"]:
            per_speaker[who or "الراوي"] = per_speaker.get(who or "الراوي", "") + " " + said
    for who, said in per_speaker.items():
        mix = mixed(said)
        if mix:
            warn.append(f"«{who}» يخلط لهجات ({mix}) — كل شخصية لهجة وحدة")
    if re.search(r"اكتب الحوار|حوار هنا|<line>|<spoken", text):
        bad.append("فيه حوار ما انكتب — السكِل تكتب الحوار كامل")
    body = "\n".join(t for sc in scenes for _, t in sc["lines"])
    if re.search(r"<[^>\n]{2,40}>", body + " ".join(sc["title"] for sc in scenes)):
        bad.append("فيه خانات <…> ما تعبّت في المشاهد")
    return report(bad, warn, ok)


if __name__ == "__main__":
    sys.exit(main())
