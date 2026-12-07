<div dir="rtl">

# يلابت · Yallabit

**سكِلز عربية لـ Claude Code لكل الناس.** تفيد صنّاع المحتوى والمسافرين والمصممين والمونتيرية والمبرمجين وأصحاب المتاجر والخدمات والمواقع.
تعطيه فكرتك أو ملفاتك، وهو يكتب ويصمم ويمنتج ويسلّمك شي جاهز للنشر.

![أمثلة](docs/showcase.jpg)

## وش تقدر تسوي فيها؟

- صوّرت رحلتك؟ تعطيه المجلد، ويطلع لك **ريل** و**فيديو طويل لليوتيوب** و**ستوريات** و**بوستات** مع الكابشن.
- عندك تطبيق أو متجر أو خدمة؟ يسوي لك **فيديو إعلاني** بشاشاتك وألوانك.
- تبي **قصة وحوار**، مثل سكتش أو دراما أو كوميديا أو حلقة أطفال؟ هو يكتب كل شي، وما يطلب منك تكتب ولا ترسل صور.
- تبي **لوقو**؟ يعطيك ٣ اتجاهات، وبعدها الملفات النهائية كلها.
- عندك كود؟ يفحص **الثغرات** و**الأخطاء** و**البطء** ويصلحها.

## التثبيت (مرة وحدة)

داخل Claude Code أضف المتجر:

```
/plugin marketplace add mohamedabuassi99/yallabit
```

بعدها ركّب اللي تحتاجه، أو الثلاثة كلها:

```
/plugin install yalla-video@yallabit
/plugin install yalla-design@yallabit
/plugin install yalla-dev@yallabit
```

> **كنت مركّب `yalla-reel` من قبل؟** صار اسمها الحين `yalla-video`. شيل القديمة وركّب الجديدة:
> `/plugin marketplace update yallabit` ثم `/plugin uninstall yalla-reel@yallabit` ثم `/plugin install yalla-video@yallabit`

## الاستخدام

تكتب عادي بالعربي أو الإنجليزي، والسكِل المناسبة تشتغل لحالها. ولو مو متأكد وش تبي، اكتب `/yalla-video:yalla` ويعطيك قائمة تختار منها.

### 🎬 للمحتوى والفيديو: `yalla-video`

| السكِل | وش تسوي | قول له مثلاً |
|---|---|---|
| `yalla` | البداية لأي شي. تفهم وش تبي وتشغّل السكِل الصح، وتسوي الفيديو الإعلاني من الفكرة لين النشر | «يلا سوّ لي ريلز عن متجري» |
| `video-edit` | **مونتاج لمقاطعك أنت**: تشوف كل المقاطع، تختار أحلى اللحظات، وتطلع ريل ٩:١٦ وفيديو طويل ١٦:٩ بفصول وهايلايتس، مع كابشن وموسيقى وصوت مضبوط | «عندي مقاطع رحلتي لجورجيا في مجلد Trip، سوّ لي ريل وفيديو يوتيوب» |
| `story` | تكتب **القصة والحوار كاملين**: إعلان أو قصة بشخصيات (دراما، كوميديا، أطفال، فيلم قصير) أو سكربت يوتيوب. باللهجة السعودية أو أي لهجة خليجية (إماراتي، كويتي، قطري، بحريني، عماني) أو شامي أو مصري أو فصحى مبسطة، وتسوي مسلسل كامل لو تبي | «اكتب لي سكتش كوميدي عن واحد ينسى محفظته» |
| `reel` | تبني الفيديو من الصفر: شاشات تطبيقك أو شخصيات كرتونية، مع كابشن وأصوات وصوت يحكي لو تبي | «سوّ فيديو للقصة اللي كتبتها» |
| `brand-scan` | تتعرّف على هوية مشروعك (الاسم واللوقو والألوان والخطوط) عشان كل شي يطلع بستايلك | «تعرّف على البراند» |

### 🎨 للتصميم: `yalla-design`

| السكِل | وش تسوي | قول له مثلاً |
|---|---|---|
| `post` | **بوستات وكاروسيل وستوريات صور وثمبنيل يوتيوب** من صورك أو من البراند، مع الكابشن والهاشتاقات، وتسوي جدول محتوى للأسبوع | «سوّ لي كاروسيل ٦ صور عن أماكن زرتها بإسطنبول» |
| `logo` | **لوقو** من الفكرة: ٣ اتجاهات، اختبار بكل المقاسات، وبعدها SVG و PNG و favicon و app icon ودليل استخدام | «ابغى لوقو لمقهى اسمه سَحَر» |
| `design-check` | تراجع أي تصميم: الوضوح والتباين والترتيب والمسافات والعربي (RTL)، وتعطيه درجة وتصلّحه | «شيك على هالبوست قبل لا أنزله» |
| `brand-scan` | نفس اللي في حزمة الفيديو | |

### 💻 للمبرمجين: `yalla-dev`

| السكِل | وش تسوي | قول له مثلاً |
|---|---|---|
| `security-audit` | **فحص ثغرات**: المكتبات القديمة، الصلاحيات، Firebase و Supabase rules، الحقن، XSS، الأسرار. تكتب تقرير وتصلّح بعد موافقتك | «افحص المشروع أمنياً» |
| `bug-hunt` | **تصيد الأخطاء**: تعيد المشكلة، توصل لسببها، تكتب اختبار، وتصلّح بأقل تغيير. أو تمر على الكود وتطلّع المشاكل قبل لا تصير | «التطبيق يكرش لما أفتح السلة» |
| `speed` | **تسريع**: تقيس أول (Lighthouse، الحجم، الاستعلامات، N+1، الصور)، تصلّح الأكبر أثر، وتوريك الأرقام قبل وبعد | «الموقع ثقيل، سرّعه» |
| `secret-guard` | تمسك المفاتيح والتوكنز قبل ما تنرفع على GitHub | «فيه أسرار بالكود؟» |
| `commit` | رسالة commit واضحة بنفس أسلوب الريبو | «سوّ commit» |

## أمثلة حسب شغلك

- **صانع محتوى سفر:** «هذي مقاطع وصور رحلتي في مجلد `~/Desktop/Bali`. أبي ريل ٣٠ ثانية وفيديو يوتيوب ١٠ دقايق و٥ ستوريات وكاروسيل، والكابشن بالسعودي.»
- **صاحب متجر أو خدمة:** «سوّ لي ٤ بوستات لعرض الويكند، وريل قصير، ولوقو جديد لو تقدر.»
- **صاحب تطبيق أو موقع:** «فيديو ٢٠ ثانية عن ميزة الدفع الجديدة، وشيك على سرعة الموقع.»
- **كاتب أو صانع قصص:** «اكتب حلقة أطفال ٦٠ ثانية عن الأمانة، بشخصيتين، وحوّلها فيديو.»

## يسألك عن مراجع

عشان يطلع الشغل بالستايل اللي تحبه، يسألك مرة وحدة عن مثال:
- **فيديو أو ريل:** ارفع فيديو يعجبك أو حط رابط يوتيوب أو تيك توك أو انستقرام. يحلل الإيقاع وطول اللقطات والهوك.
- **لوقو:** لوقوات تعجبك ولوقوات ما تعجبك.
- **بوستات:** حسابات أو بوستات يعجبك أسلوبها.

ما عندك مثال؟ عادي، هو يختار ستايل ويقول لك وش اختار.

## اللي ما يسويه أبد

- ما يطلب منك تكتب الحوار أو الكابشن، هو يكتبهم.
- ما يختلق أسعار أو تقييمات أو أرقام. لو ناقصه شي يسألك أو يحط مكانه فراغ واضح.
- ما ينسخ شغل غيره ولا يستخدم أغاني محمية.
- ما يلمس ملفاتك الأصلية. كل الناتج يروح في مجلد جديد.
- ما يغيّر كودك قبل ما يوريك وش بيسوي وتوافق.

## المتطلبات

| تحتاج | ليش |
|---|---|
| **ffmpeg** | الفيديو والمونتاج والصور |
| **Google Chrome** (أو Edge أو Chromium) | رسم الفيديو والبوستات واللوقو |
| **Node 18+** | لسكِل `reel` بس |
| **Python 3** | أدوات الفحص والمونتاج (موجود في ماك ولينكس) |
| اختياري: **yt-dlp** | يحلل روابط يوتيوب وتيك توك المرجعية |
| اختياري: **whisper** | يطلّع الكابشن من الكلام تلقائياً |

```
brew install ffmpeg yt-dlp        # macOS
sudo apt install ffmpeg yt-dlp    # Linux
winget install ffmpeg yt-dlp      # Windows
```

السكِلز تفحص جهازك بنفسها، ولو ناقصك شي تقول لك الأمر اللي يركّبه.

</div>

---

## English

**Arabic-first Claude Code skills for everyone**: creators, travellers, designers, video editors, developers, shops, services and websites. Give it an idea or a folder of files; it writes, designs, edits and hands back something ready to post.

### Install

```
/plugin marketplace add mohamedabuassi99/yallabit
/plugin install yalla-video@yallabit     # content & video
/plugin install yalla-design@yallabit    # logos, posts, design review
/plugin install yalla-dev@yallabit       # security, bugs, speed
```

Upgrading from `yalla-reel`? It is now `yalla-video`. Run `/plugin marketplace update yallabit`, then `/plugin uninstall yalla-reel@yallabit`, then `/plugin install yalla-video@yallabit`.

### What's inside

| Pack | Skill | What it does |
|---|---|---|
| video | `yalla` | Start here. Routes to the right skill; runs the full idea → promo-video pipeline |
| video | `video-edit` | Edits **your own footage** (trip, event, vlog): scans every clip, picks the best moments, cuts a 9:16 reel, a chaptered 16:9 YouTube video, highlights and story clips, with captions, music ducking and −14 LUFS |
| video | `story` | Writes the **whole story and dialogue**: promos, skits, drama, comedy, kids episodes, short films, YouTube scripts, series. Saudi, any Gulf country, Levantine, Egyptian or simple MSA, with a word guide per dialect. Never asks you to write lines |
| video | `reel` | Builds the video from HTML scenes: real app screens or cartoon characters, captions, SFX, optional voice-over |
| video, design | `brand-scan` | Learns a project's name, logo, colours and fonts so everything matches |
| design | `post` | Posts, carousels, photo stories, thumbnails and LinkedIn/X images, from your photos or brand, with captions and hashtags |
| design | `logo` | Three directions → small-size tests → final SVG/PNG/favicon/app icon + usage guide |
| design | `design-check` | Scored critique: contrast (WCAG), hierarchy, spacing, RTL, safe zones, with fixes applied to HTML/SVG |
| dev | `security-audit` | Dependency CVEs, access control, Firebase/Supabase rules, injection, XSS, SSRF, secrets. Report first, fixes after your OK |
| dev | `bug-hunt` | Reproduce → root cause → failing test → minimal fix → verify; or hunt for bugs in a diff or project |
| dev | `speed` | Measure (Lighthouse, bundle, queries, N+1, profiling) → fix the biggest wins → before/after numbers |
| dev | `secret-guard` | Catches keys and tokens before they reach git |
| dev | `commit` | Clear commit messages in the repo's own style |

**References:** for videos, the skills ask for a reference clip or a YouTube, TikTok or Instagram link and analyse its pace, shot length and hook. For logos they ask for logos you like and dislike, and for posts, accounts whose style you like.

**Requirements:** ffmpeg, Chrome/Edge/Chromium, Python 3, and Node 18+ for `reel`. Optional: yt-dlp for reference links and whisper for auto-captions. Works on macOS, Linux and Windows.

License: MIT. Sound effects: see `plugins/video/skills/reel/toolkit/assets/sfx/LICENSES.txt`.
