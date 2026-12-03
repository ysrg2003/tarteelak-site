# موقع ترتيلك

صفحة هبوط ثابتة لتطبيق ترتيلك، عربية أولًا وباتجاه RTL. لا بناء ولا تبعيات:
HTML وCSS وملف JS صغير واحد، وخطوط مستضافة محليًا.

## الملفات

```
index.html        الصفحة
styles.css        التنسيق
app.js            عرض التسميع التوضيحي فقط
robots.txt        يسمح بالفهرسة ويشير إلى sitemap.xml
sitemap.xml       خريطة الموقع
.nojekyll         يمنع معالجة Jekyll على GitHub Pages
assets/
  screenshot-real.png   لقطة من التطبيق على هاتف (أرسلها صاحب المشروع)
  render-p1.png         إعادة بناء لصفحة ١ من بيانات التطبيق وخطه
  render-p50.png        إعادة بناء لصفحة ٥٠
  render-p604.png       إعادة بناء لصفحة ٦٠٤
  og.png                صورة المشاركة 1200×630
  favicon.svg
  icon-192.png
  fonts/                نسخ woff2 مختصرة من Noto Kufi Arabic وNoto Sans Arabic وخط KFGQPC
preview-desktop.png   لقطة الصفحة كاملة على 1440
preview-mobile.png    لقطة الصفحة كاملة على 390
```

## النشر على GitHub Pages

الرابط الإنتاجي: `https://ysrg2003.github.io/tarteelak-site/` — مستودع عام باسم
`tarteelak-site` تحت الحساب `ysrg2003`، وGitHub Pages يخدمه من الجذر.

1. أنشئ المستودع العام `tarteelak-site`.
2. ارفع محتوى هذا المجلد إلى الفرع `main` (بما فيه `.nojekyll`).
3. من إعدادات المستودع: Pages ← Source ← Deploy from a branch ← `main` ← `/ (root)`.
4. الموقع يظهر على `https://ysrg2003.github.io/tarteelak-site/`.

`.nojekyll` موجود، فلا حاجة إلى إعداد آخر. الصفحة مفهرسة (`robots.txt` يسمح،
و`sitemap.xml` في الجذر)، ولم يُرسل شيء إلى Search Console.

إن نُشر الموقع على مسار آخر، استبدل الرابط في: `index.html` (`canonical`،
`og:url`، `og:image`، `twitter:image`، وحقل `url` في JSON-LD)، و`sitemap.xml`،
و`robots.txt`.

## إعادة توليد الصور

لقطتا `preview-desktop.png` و`preview-mobile.png` مأخوذتان من الصفحة نفسها عبر Chrome:

```bash
google-chrome --headless=new --hide-scrollbars --window-size=1440,7200 \
  --force-device-scale-factor=1 --virtual-time-budget=6000 \
  --screenshot=preview-desktop.png "file://$PWD/index.html"

google-chrome --headless=new --hide-scrollbars --window-size=390,9000 \
  --force-device-scale-factor=2 --virtual-time-budget=6000 \
  --screenshot=preview-mobile.png "file://$PWD/index.html"
```

اللقطتان بطول الصفحة كاملة، ويُقصّ الفراغ أسفلهما.

صور `render-p*.png` ليست لقطات من التطبيق: هي إعادة بناء للصفحات من
`word_reference_layout.json` وخط KFGQPC المضمّن في التطبيق، بقواعد الرسم نفسها
المأخوذة من `WordReferenceLineView.kt` و`MainActivity.kt` (الإطار الذهبي، شريط
السورة، شريط البسملة، لون الورق). تُعرض في الصفحة على أنها إعادة بناء. مصادرها
في `../build/renders/`.

## ما لم يُفعل

- لا شيء نُشر، ولا مُسّ مستودع `tarteelak`.
- لا يوجد بريد إلكتروني شخصي على الصفحة؛ التواصل عبر المستودع وصفحة المشكلات.
- لا إحصاءات ولا مكتبات تتبّع في الصفحة.
