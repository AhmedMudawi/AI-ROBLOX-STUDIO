# AI-ROBLOX-STUDIO

مشروع تجريبي قابل للتشغيل لبناء فيديو قصصي بأسلوب Roblox: قصة ومشاهد، شخصيات مكعبة بوجوه معبرة، بيئات وإضاءة درامية ومؤثرات جوية عبر Blender، حركة كاميرا وتجميع MP4 عبر FFmpeg. المسار ثلاثي الأبعاد يرندر لقطات ثابتة بأوضاع مختلفة ثم يضيف حركة كاميرا؛ لا يحرك أجسام الشخصيات ولا يزامن الشفاه.

## الحالة والموارد

| الميزة | الوضع الحالي | المتطلبات/الحدود |
|---|---|---|
| Gradio | واجهة لإنشاء مشروع وتشغيل الطابور | تثبيت `requirements.txt` |
| القصة وتقسيم اللقطات | قالب محلي حتمي، ومحول OpenAI اختياري | `pip install -r requirements-openai.txt` ثم `OPENAI_API_KEY` |
| مراجع الشخصيات والبيئات | رسوم أصلية مولدة إجرائياً | لا أصول خارجية ولا أوزان نماذج |
| المشاهد والحركة | لقطات Blender ثلاثية الأبعاد اختيارية مع مطر/نار/وهج؛ FFmpeg لحركة الكاميرا | يتطلب تثبيت Blender؛ اللقطات ذات أوضاع ثابتة وليست تحريك جسم كامل |
| Remotion Shorts | قصة R6 قصيرة مخصصة مع حركة جسم وكاميرا وكابشن | يحتاج الأرشيف ونموذج Kokoro؛ لم يُرندر بعد في Kaggle |
| الحوار والصوت | نغمة إجرائية منخفضة افتراضياً؛ Edge TTS اختياري ومدمج في MP4 | `pip install -r requirements-tts.txt`؛ يتطلب الشبكة ومراجعة الشروط؛ لا مزامنة شفاه |
| الموسيقى | نغمة جوية إجرائية بسيطة | ليست موسيقى مؤلفة؛ لا ملفات خارجية؛ مرخصة وفق MIT مثل الكود |
| كابشن وترجمة | SRT إنجليزي مولد من نص المشاهد | الترجمة العربية تحتاج مزود ترجمة API أو تحريراً |
| MP4 | FFmpeg H.264/AAC بدقة 1080p | مدة 8–10 دقائق تتطلب وقت تخزين وحوسبة كبيرين؛ لم تُختبر هنا كاملة |
| حفظ/استئناف | SQLite وحالة كل مهمة ومجلد نتائج | اربط `OUTPUT_DIR` بتخزين دائم، مثل Google Drive؛ قرص جلسة Kaggle مؤقت |
| إنتاج يومي لفيديوهين | أمر `daily-two` يضيف مهمتين للطابور | Kaggle لا يبقى عاملاً بعد انتهاء الجلسة. جدولة دفتر Kaggle وإرفاق Drive إعداد يدوي، والتشغيل اليومي غير مضمون |

### التشغيل المحلي

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Kaggle/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

تعتمد المتطلبات الأساسية Gradio 6. ثبّت Blender في Kaggle من خلية الدفتر ليعمل `renderer=auto` على مشاهد 3D. مزودا OpenAI وEdge TTS منفصلان كي لا يغيّرا حزم البيئة ما لم تخترهما.

افتح رابط Gradio الظاهر. في Kaggle تشغّل خلية الواجهة رابط Gradio عاماً ومؤقتاً، لذا لا تترك جلسة إنتاج مفتوحة بلا حاجة. لإنتاج عينة صغيرة من الطرفية:

```bash
python -m ai_roblox_studio.cli --title "The Lost Signal" --minutes 0.1 --output ./outputs
```

لإجبار استخدام Blender بعد تثبيته، أضف `--renderer blender`. اختيار `auto` يستخدم Blender عند توفره، وإلا يرجع إلى بطاقات 2D. `cards` يختار البطاقات صراحةً.

### محرك Remotion والقصة المخصصة

أضفنا اختيار `remotion-demo` لعرض المشهد الجاهز من الأرشيف (نحو 39 ثانية)، و`remotion-story` لإنتاج القصة المخصصة [The Shadow That Ran](stories/the_shadow_that_ran.py) عبر خط إنتاج Remotion الأصلي. القصة 9:16 عمودية، فيها 16 نبضة سردية وحركة R6 وتعليق صوتي وكابشن ومؤثرات مولدة؛ لا تستخدم موسيقى الأرشيف. أضفنا نسخة الدليل المرفق في [docs/roblox-shorts-director.SKILL.md](docs/roblox-shorts-director.SKILL.md).

`remotion-demo` يبقى قصة ثابتة. `remotion-story` يستخدم ملف القصة المذكور؛ حقول العنوان والمدة والصوت في Gradio لا تغيّر هذا الملف بعد. الخياران مخصصان لفيديو قصير، ولا ينتجان أفلام 8–10 دقائق أو مهمتين مختلفتين، لذلك لا تستخدمهما مع `--daily-two`. Blender يبقى مسار الفيديوهات المخصصة الحالي في المشروع.

الأرشيف كبير ولا يُرفع إلى GitHub مع كود المشروع. ارفعه كـ Kaggle Dataset خاص بك، ثم في الدفتر أضف خلية الإعداد التالية بعد تثبيت FFmpeg وBlender. غيّر مسار `ENGINE_ARCHIVE` ليتطابق مع اسم Dataset في حسابك:

```python
import os, subprocess

ENGINE_ARCHIVE = "/kaggle/input/roblox-engine/roblox-engine.7z"  # عدّل اسم Dataset هنا
ENGINE_PARENT = "/kaggle/working/roblox-engine"
subprocess.run(["apt-get", "update", "-qq"], check=True)
subprocess.run(["apt-get", "install", "-y", "p7zip-full", "nodejs", "npm"], check=True)
subprocess.run([
    "7z", "x", ENGINE_ARCHIVE, f"-o{ENGINE_PARENT}", "-y",
    "-xr!node_modules", "-xr!out", "-xr!.agents", "-xr!AGENTS.md", "-xr!music", "-xr!references",
], check=True)
ENGINE_DIR = f"{ENGINE_PARENT}/roblox-remotion"
subprocess.run(["npm", "ci"], cwd=ENGINE_DIR, check=True)
subprocess.run(["pip", "install", "kokoro-onnx"], check=True)
os.environ["ROBLOX_REMOTION_DIR"] = ENGINE_DIR
```

بعدها شغّل `app.py` واختر `remotion-demo`، أو من الطرفية:

```bash
python -m ai_roblox_studio.cli --renderer remotion-demo --output /kaggle/working/roblox_outputs
```

لإنتاج القصة المكتوبة في المشروع، اختر `remotion-story` أو شغّل:

```bash
python -m ai_roblox_studio.cli --renderer remotion-story --output /kaggle/working/roblox_outputs
```

هذا المسار يستدعي `scripts/make_short.py` مع معاينة اللقطات ثم MP4. يتطلب نموذجَي `kokoro-v1.0.onnx` و`voices-v1.0.bin` المرفقين بالأرشيف وحزمة `kokoro-onnx`. يعيد ملفات المعاينة إلى جانب MP4. إذا فشل فحص المشاهد أو الكادرات، لن يصدر MP4؛ راجع تقرير الخلية وصور المعاينة.

تظهر النتيجة في مشغل الفيديو وتُحفظ في مجلد المخرجات. ملف الأرشيف نفسه يبقى في Kaggle Dataset؛ الملفات المستخرجة وحزم Node والنتيجة في `/kaggle/working` مؤقتة. أعد تشغيل خلية الإعداد بعد بدء جلسة Kaggle جديدة. هذه الطريقة لا تحفظ الملف الناتج بعد انتهاء الجلسة؛ وجّه `OUTPUT_DIR` إلى تخزين دائم مركب إذا أردت الاحتفاظ به.

لم أجد في الأرشيف ترخيصاً رئيسياً واضحاً. لا نستخرج مجلد الموسيقى أو المراجع ولا نستخدمها في القصة الجديدة؛ لكنها تستخدم صوت Kokoro الموجود في الأرشيف. تحقق من حقوق نموذج الصوت والملفات الصوتية قبل النشر. نستبعد `node_modules` و`out` لإعادة تثبيت حزم مناسبة لـ Kaggle عبر `npm ci`، بينما نحتاج `models` لتوليد التعليق الصوتي للقصة. لم أشغّل رندر القصة حتى الآن.

لإضافة مهمتين يوميتين وتشغيلهما بالتتابع:

```bash
python -m ai_roblox_studio.cli --daily-two --minutes 8 --output "$OUTPUT_DIR"
```

كل مهمة ناجحة لا تعاد عند استئناف الطابور. المهام المتروكة في حالة `running` يعاد ضبطها إلى `queued` عند بدء العامل التالي. عيّن `OUTPUT_DIR` إلى مجلد Google Drive بعد تركيبه في Kaggle، واستخدم `DATABASE_PATH` على Drive أيضاً إذا أردت حفظ الطابور. لا تضع مفاتيح API في الدفتر أو Git؛ أضفها كـ Kaggle Secrets ثم اقرأها من متغيرات البيئة.

## Kaggle

1. افتح المستودع [AI-ROBLOX-STUDIO على GitHub](https://github.com/AhmedMudawi/AI-ROBLOX-STUDIO)، ثم أنشئ دفتر Kaggle من ملف `notebooks/AI_ROBLOX_STUDIO.ipynb` أو انسخ خلاياه.
2. فعّل الإنترنت في إعدادات الدفتر لتثبيت Blender والحزم، ثم شغّل خلايا الإعداد من أعلى لأسفل.
3. لا تحتاج مفتاحاً للعينة. عند اختيار مزود OpenAI فقط، ثبّت `requirements-openai.txt` وأضف `OPENAI_API_KEY` كـ Kaggle Secret؛ لا تحفظ المفتاح في الدفتر.
4. اربط Google Drive أو وجه `OUTPUT_DIR` إلى وجهة تخزين دائم مدعومة ومركبة في الجلسة. تحقق من وجود ملف MP4 بعد كل جلسة.
5. شغّل اختبار الدفتر بعينة قصيرة أولاً. بعد ذلك عدّل `MINUTES=8` وشغّل `--daily-two`.
6. يمكن ضبط جدول تشغيل الدفتر من واجهة Kaggle إن كان متاحاً لحسابك. يلزم أن يبقى الوصول إلى الأسرار والتخزين صالحاً وأن تكفي حصة GPU/CPU. الجدولة لا تعني تشغيل خادم دائم ولا تضمن إخراج فيديوهين.

## إعداد GitHub

نُشرت ملفات المصدر والدفتر والتوثيق في [AhmedMudawi/AI-ROBLOX-STUDIO](https://github.com/AhmedMudawi/AI-ROBLOX-STUDIO). ملف فيديو العينة `sample_1080p.mp4` متاح في مساحة العمل المحلية، ولم يُرفق بالمستودع.

## الترخيص وسلامة الأصول

المشروع والأصول المرئية الإجرائية مرخصة MIT في `LICENSE`. لا ينزل المشروع أوزان نماذج أو موسيقى أو صوراً من الإنترنت. المسار الافتراضي يولد نغمة جوية بسيطة، وEdge TTS اختياري. قبل تفعيل أي مزود خارجي، راجع شروط استخدامه وترخيص الأصول التي ينتجها وحقوق الاستخدام التجاري. يجب تجنب شعارات Roblox أو الشخصيات المحمية ما لم يكن لديك إذن مناسب.

## التحقق

شُغّل المسار السابق ببطاقات 2D بعينة قصيرة عبر FFmpeg للتحقق من تكوين MP4 وSRT والمراجع وسجل المهمة، كما أُنشئت عينة 3 ثوانٍ بدقة 1920×1080 وتأكد ترميز H.264. محرك Blender أضيف بعد ذلك ولم يُختبر بعد في بيئة Kaggle؛ هذا لا يثبت أداء رندر 8–10 دقائق أو تحريك الشخصيات أو مزامنة الشفاه أو التشغيل المجدول.

