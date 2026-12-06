<div dir="rtl">

# يلا ريل · Yalla Reel

**من فكرة إلى فيديو جاهز للنشر، بأمر واحد.**
سكِلز عربية لـ Claude Code تشتغل على أي مشروع: تطبيق، متجر، خدمة، أو حتى فكرة بدون شاشات.

![أمثلة](docs/showcase.jpg)

## التثبيت (مرة وحدة)
داخل Claude Code:

```
/plugin marketplace add mohamedabuassi99/yallabit
/plugin install yalla-reel@yallabit
```

## الاستخدام
```
/yalla-reel:yalla فيديو عن ميزة تقسيم الفاتورة
```
أو اكتب عادي: «سوّ لي ريلز عن اشتراك القهوة حقنا».

وش يصير بعدها:
1. **يسألك رسالة وحدة** عن الناقص بس: لمين الفيديو، وش تبي الناس تسوي، وإذا عندك لوقو أو سكرين شوتس أو فيديو يعجبك أسلوبه.
2. **يتعلّم البراند** من ملفات مشروعك: الاسم واللوقو والألوان والخطوط.
3. **يعطيك ٣ هوكات** ويقول لك أيها ينصح فيه. تختار رقم أو تقول «كمّل».
4. **يبني الفيديو** بمقاس ١٠٨٠×١٩٢٠ بشاشات تطبيقك الحقيقية، وإذا ما عندك شاشات يسويه بأيقونات ونصوص متحركة.
5. **يسلّمك** الفيديو وصورة الغلاف ونص المنشور مع الهاشتاقات.

ما يخمّن: لو ناقصه شي يسألك. ولو قلت «كمّل» يكمّل ويكتب لك افتراضاته.

## السكِلز
| السكِل | وش تسوي |
|---|---|
| `yalla` | كل الخطوات من الفكرة للمنشور |
| `brand-scan` | تقرأ هوية مشروعك وتحفظها في `.claude/brand/BRAND.md` |
| `story` | قصة فيديو قصير: ٣ هوكات وسيناريو بالثواني ونص على الشاشة |
| `reel` | تبني الفيديو (أو بوست ٤:٥): شاشات حقيقية وكابشن سعودي وستيكرات وأصوات، وصوت يحكي عربي أو إنجليزي لو تبي |
| `commit` | رسالة commit واضحة بنفس أسلوب الريبو |
| `secret-guard` | تمسك المفاتيح والتوكنز قبل ما تنرفع |

## وش يميّز الفيديوهات
- لهجة سعودية بيضاء، مو فصحى نشرة أخبار.
- رمز الريال السعودي الجديد مرسوم صح، ومعه ١٦ عملة ثانية.
- ٩٠ أيقونة بستايل واحد بدل الإيموجي.
- ما يختلق أرقام أو عملاء أو تقييمات أبد.
- كل فيديو بأسلوب مختلف عن اللي قبله.
- صوت يحكي (اختياري): Azure أو ElevenLabs أو Google أو OpenAI أو تسجيلك أنت. تكلفته سنتات للفيديو، والتفاصيل في `skills/reel/references/voice.md`.
- فحص تلقائي للتداخل بين العناصر، وأداة قياس للشاشات عشان الدوائر والضغطات تجي بمكانها.

## المتطلبات
Node 18+ و Google Chrome (أو Chromium أو Edge) و ffmpeg. يشتغل على macOS و Linux و Windows.
السكِل تفحص جهازك قبل ما تبدأ، ولو ناقصك شي تقول لك الأمر اللي يركّبه:

```
brew install ffmpeg        # macOS
sudo apt install ffmpeg    # Linux
winget install ffmpeg      # Windows
```

</div>

---

## English

**Idea in, post-ready vertical video out.** Arabic-first Claude Code skills that work on any project.

```
/plugin marketplace add mohamedabuassi99/yallabit
/plugin install yalla-reel@yallabit
/yalla-reel:yalla make a reel about our bill-splitting feature
```

It asks once for whatever is missing, learns your brand from your files, offers 3 hooks, renders a 1080×1920 MP4 locally (real app screens, or an icon-and-type mode when there are none), and hands back the video, a cover image and a ready caption. Optional Arabic or English voice-over (Azure, ElevenLabs, Google, OpenAI or your own recording — cents per video, see `skills/reel/references/voice.md`), 4:5 feed posts, an overlap checker and a screen-measuring grid. Requirements: Node 18+, Chrome/Chromium/Edge, ffmpeg.

License: MIT. Sound effects: see `skills/reel/toolkit/assets/sfx/LICENSES.txt`.
