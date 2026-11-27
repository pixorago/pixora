# Pixora — الموقع الرسمي

موقع Pixora Digital Agency (عربي/إنجليزي): صفحات HTML ثابتة + `lead.php` لاستقبال الطلبات + لوحة `admin/` لقراءتها. مُعدّ للاستضافة على Hostinger (LiteSpeed). هذا المستودع هو **جذر النشر** نفسه (`public_html`)، وليس مشروع المصدر.

> اجعل المستودع **Private**.

## البنية
- `*.html`, `services/`, `work/` — الصفحات.
- `assets/` — الصور والخطوط وJS/CSS (أسماء الملفات فيها hash للكاش).
- `lead.php`, `_lib/`, `_leads/` — نموذج التواصل وتخزين الطلبات (`_leads/` محمي ولا يُرفع منه غير `.htaccess`).
- `admin/` — لوحة قراءة الطلبات. `cms/` — واجهة Sveltia (غير مفعّلة، انظر أدناه).
- `.htaccess` — الضغط والكاش وسياسة الأمان (CSP) والتحويلات.
- `project-docs/` — توثيق داخلي وسكربتات (تغيير الدومين، معالجة صور الفريق، بناء المعاينة) — محجوب من الويب.
- `docs/` — **نسخة المعاينة لـ GitHub Pages** (مولَّدة تلقائياً، لا تُعدَّل يدوياً، ومحجوبة على Hostinger).

## قبل كل إطلاق
1. الدومين: `bash project-docs/set-domain.sh الدومين-الجديد.com` ثم راجع `git diff --stat`.
2. فعّل SSL من hPanel (الـ `.htaccess` يحوّل كل شيء إلى https).
3. لوحة الإدارة: افتح `/admin/` واكتب كلمة السر، وسيعرض سطراً يُلصق في `admin/config.php` **على الاستضافة** (File Manager). لا تُدخل الـ hash في Git.
4. افتح الموقع على الجوال وجرّب نموذج التواصل وتأكد من وصول الإيميل (`LEAD_TO` في `lead.php`).
5. Search Console: أضف الدومين وأرسل `sitemap.xml`.

## تنبيهات
- **النشر عبر Git يعيد كتابة `admin/config.php`** فيمسح الـ hash. بعد أي نشر تأكد أن `/admin/` ما زال يطلب تسجيل الدخول، وإلا أعد لصق السطر.
- **الـ CMS (`/cms/`) معطّل عملياً**: يتوقع مجلدي `content/` و`overlay/` من مشروع المصدر وهما غير موجودين هنا. اسم المستودع في `cms/config.yml` هو `OWNER/REPO` ويُستبدل عند تفعيله.
- **ملف `.htaccess` مُولَّد** من `tools/build-deploy.js` (غير موجود هنا). أي تعديل يدوي سيضيع إن أُعيد البناء من المصدر.
- الصفحات تحمل سكربتات inline مضمّنة في CSP بالـ hash. أي تعديل داخل وسم `<script>` يتطلب تحديث الـ hash في `.htaccess`، وإلا يُحجب السكربت.
- الحساب الاجتماعي الوحيد حالياً: انستغرام `pixorago` (في الفوتر وقسم التواصل وبيانات SEO). رابطا LinkedIn وBehance يظهران فقط في بطاقة مهلب بصفحة `about.html`.

التفاصيل الكاملة للمراجعة: `project-docs/REVIEW.md`

## إضافة عضو جديد للفريق
1. الصورة بنفس المعالجة الثابتة: `python3 project-docs/team-photo.py الصورة.jpg اسم-العضو --eye-y رقم` (الرقم = صف العينين في الصورة الأصلية). للصور الواسعة أو الكاملة أضف `--eye-x رقم --crop-w رقم` للتقريب على الوجه. تُنشأ `assets/team/اسم-العضو-400.webp` و`-800.webp`.
2. انسخ بطاقة `c-team` داخل `c-team-list` (في كل صفحة، أو اطلب توليدها من Claude) وغيّر الصورة والاسم والمسمى بالعربي والإنجليزي.
3. روابط التواصل تُضاف كأيقونات `c-social-icon` داخل البطاقة، لا كنص.
4. أعد توليد المعاينة: `python3 project-docs/make-preview.py /pixora https://pixorago.github.io`.

## المعاينة على GitHub Pages
- الرابط: `https://pixorago.github.io/pixora/` — الإعداد: Settings ← Pages ← Deploy from a branch ← `main` ← مجلد `/docs`.
- تُولَّد من ملفات الجذر بالأمر: `python3 project-docs/make-preview.py /pixora https://pixorago.github.io` (يضيف `/pixora` لكل المسارات ويستبعد PHP والأدمن).
- كل صفحاتها `noindex` حتى لا تنافس الموقع الحقيقي في جوجل.
- لا تعمل فيها: ملفات PHP ولوحة الأدمن وتحويلات `.htaccess`. اختبار كامل يكون على Hostinger.
- أعد توليدها بعد أي تعديل على الموقع، قبل الـ commit.

## الفيلم التعريفي
- يظهر في `about.html` بعد المقدمة وقبل الفريق. الملفات في `assets/film/`: الفيديو المضغوط 720p (`pixora-identity-720.mp4`) وغلافان أفقيان (`poster-ar.webp` و`poster-en.webp`).
- الفيديو يُرفع مع الموقع ولا يُضمَّن من يوتيوب أو فيميو (سياسة الأمان `default-src 'self'` تحجبهما).
- لإعادة توليد الغلافين: `python3 project-docs/make-film-poster.py`.
- لضغط فيديو جديد: `ffmpeg -i الأصل.mp4 -vf scale=1280:720 -c:v libx264 -crf 26 -profile:v main -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 96k out.mp4`
- الترجمة النصية غير مطلوبة حالياً (الجمهور عربي). إن احتجناها لاحقاً نضيف ملفي WebVTT.
- إطار التشغيل متوسّط في الصفحة، وكذلك قسم الريلز.

## ريلز الخدمات (عمودية)
- الأمر: `python3 project-docs/add-reel.py <branding|websites|social|marketing|integrated> الريل.mp4`
- يضغط الريل إلى 720×1280، ويرسم غلافين (عربي/إنجليزي) بهوية غلاف الفيلم التعريفي، ويضيف القسم في صفحة الخدمة بعد المقدمة. إعادة التشغيل تستبدل الريل السابق.
- على الجوال: الريل بإطار عمودي. على الكمبيوتر: نفس الفيديو العمودي في منتصف مسرح أفقي 16:9 بهوية Pixora (CSS فقط)، فلا يتغير محتوى الفيديو ولا يُقصّ ولا يُمطّ.
- ثم أعد توليد المعاينة: `python3 project-docs/make-preview.py /pixora https://pixorago.github.io`
