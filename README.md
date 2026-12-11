# IGNITE Portal

بوابة تخصصات فعالية IGNITE — ملف واحد يعمل أوفلاين، مع تحديث تلقائي للبيانات من `data.json`.

## كيف يشتغل

```
public/
  index.html   الصفحة (الصور + صفحات التخصصات + نسخة احتياطية مدمجة من البيانات)
  data.json    بيانات التخصصات والكورسات والقنوات  ← ده الملف اللي بتعدّله
  _headers     يمنع الكاش القديم (Netlify / Cloudflare Pages)
tools/embed-data.py   يتحقق من data.json ويحدّث النسخة المدمجة
.github/workflows/    نشر GitHub Pages تلقائياً
```

عند فتح الصفحة:
1. تظهر فوراً بالبيانات المدمجة داخل `index.html` (بدون انتظار شبكة).
2. في الخلفية تجلب `data.json` (مهلة 4 ثوانٍ). لو سليم وأحدث، تتبدّل البيانات تلقائياً.
3. لو فشل الاتصال أو الملف فيه خطأ، تبقى على المدمجة ولا يتعطل العرض.
4. تعيد التحقق كل 5 دقائق، وعند رجوع الإنترنت، وعند العودة للتبويب.

أضف `?debug` لآخر الرابط لترى مصدر البيانات الحالي (`embedded` أو `remote`).

## أول مرة: رفع المستودع

```bash
cd ignite-portal
git init -b main
git add .
git commit -m "IGNITE portal"
git remote add origin https://github.com/<حسابك>/<المستودع>.git
git push -u origin main
```

## النشر (اختر واحداً)

**GitHub Pages**: Settings ← Pages ← Source: **GitHub Actions**. الـ workflow جاهز، وكل push على `main` ينشر خلال ثوانٍ.

**Cloudflare Pages**: Create project ← Connect to Git ← Build command: فارغ ← Output directory: `public`.

**Netlify**: Add new site ← Import from Git ← الإعداد جاهز في `netlify.toml` (publish = `public`).

## تعديل البيانات

عدّل `public/data.json` مباشرة من واجهة GitHub (أيقونة القلم) واعمل Commit. خلال ثوانٍ يظهر التحديث لكل من يفتح الصفحة.

- عدّل `updated` عند كل تغيير (للتتبع فقط).
- `k` و`c` في المراحل ألوان جاهزة: `p1..p3` و`c1..c3`.
- تفعيل تخصص جديد يحتاج صفحة له داخل `index.html` (`src-<id>`)؛ التخصص بدون صفحة يظهر "قريباً" تلقائياً.
- **لا تغيّر ترتيب الكورسات بعد بدء الفعالية**: تقدّم الطلاب محفوظ بترتيب الكورس، فتغيير الترتيب يزحزح علامات "مكتمل". إضافة كورس في آخر القائمة آمنة.

## الرجوع لنسخة سابقة

من GitHub: افتح الـ Commit المطلوب ← **Revert** ← Commit. يُنشر الرجوع تلقائياً.
أو من الطرفية: `git revert <commit>` ثم `git push`.

لو `data.json` فيه خطأ، الـ workflow يفشل في خطوة التحقق ولا ينشر، فتبقى النسخة السابقة شغالة. (في Cloudflare/Netlify الصفحة نفسها ترفض البيانات الخاطئة وتكمل بالمدمجة.)

## قبل يوم الفعالية

حدّث النسخة المدمجة لتطابق آخر `data.json`، فتكون الاحتياطية الأحدث لو انقطع النت:

```bash
python3 tools/embed-data.py
git commit -am "sync embedded data" && git push
```

للتحقق فقط بدون تعديل: `python3 tools/embed-data.py --check`
