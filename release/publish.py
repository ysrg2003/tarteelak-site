#!/usr/bin/env python3
"""Turn the published values into a new release in one pass.

    python3 release/publish.py --apk /path/to/new.apk \
        --values new.json

It rewrites every place the version, size, hash, commit and file name appear,
regenerates version.json and the measured size section from the APK itself, and
moves the APK into download/. Run it with the values that are already published
and the tree does not change - that is the check that it covers everything.
"""
import argparse, hashlib, io, json, os, re, shutil, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR_DIGITS = str.maketrans('0123456789.', '٠١٢٣٤٥٦٧٨٩٫')
PAGES = ['index.html', 'en/index.html', 'download/index.html', 'en/download/index.html',
         'llms.txt'] + \
        ['articles/' + f for f in sorted(os.listdir(os.path.join(ROOT, 'articles')))
         if f.endswith('.html')]
# licences.html is deliberately absent: its version mentions are attribution, not the release.


def mb(n):
    return '%.1f' % (n / 1048576.0)


def measure(apk):
    z = zipfile.ZipFile(apk)
    total = assets = libs = dex = 0
    for i in z.infolist():
        s = i.file_size
        total += s
        if i.filename.startswith('assets/'):
            assets += s
        elif i.filename.startswith('lib/'):
            libs += s
        elif i.filename.endswith('.dex'):
            dex += s
    return total, assets, libs, dex


BASELINE_1012 = '5.51'  # the size the pre-offline release shipped at, a fixed reference

SIZE_SECTION = """<section class="section section-alt" id="size">
    <div class="wrap">
      <div class="section-head">
        <p class="kicker">الحجم</p>
        <h2>@@NEW_AR@@ ميجابايت، وأكثرها بيانات المطابقة</h2>
        <p class="section-lead">
          كبر الملف من @@BASE@@ ميجابايت في 1.0.12 إلى @@NEW@@ هنا، لأن التسميع صار يعمل على
          الجهاز: صار داخل الملف محرك التسميع وبيانات المطابقة التي كان يحتاجها من الخادم.
        </p>
      </div>

      <div class="size-grid">
        <div class="size-card">
          <p class="size-label">ملف التثبيت</p>
          <p class="size-now">@@NEW@@ <span>ميجابايت</span></p>
          <p class="size-was">كان @@BASE@@ ميجابايت في 1.0.12</p>
          <div class="bar" role="img" aria-label="الملف الحالي @@NEW@@ ميجابايت مقابل @@BASE@@ ميجابايت في 1.0.12"><span style="width:100%"></span></div>
          <p class="size-drop">@@BYTES@@ بايت</p>
        </div>
        <div class="size-card">
          <p class="size-label">بيانات المطابقة داخل الحزمة</p>
          <p class="size-now">@@ASSETS@@ <span>ميجابايت</span></p>
          <p class="size-was">مرجع النطق ومرجع الكلمات، بعد فك الضغط</p>
          <div class="bar" role="img" aria-label="بيانات المطابقة @@ASSETS@@ ميجابايت من أصل @@UNPACKED@@ ميجابايت داخل الحزمة"><span style="width:@@ASSETS_PCT@@%"></span></div>
          <p class="size-drop">أكبر جزء في الحزمة</p>
        </div>
        <div class="size-card">
          <p class="size-label">محتوى الحزمة بعد فك الضغط</p>
          <p class="size-now">@@UNPACKED@@ <span>ميجابايت</span></p>
          <p class="size-was">منها @@DEX@@ ميجابايت شيفرة و@@LIBS@@ مكتبات المحرك</p>
          <div class="bar" role="img" aria-label="محتوى الحزمة @@UNPACKED@@ ميجابايت"><span style="width:100%"></span></div>
          <p class="size-drop">حجم ما داخل الحزمة، لا ما تشغله على الهاتف</p>
        </div>
      </div>
      <p class="source">
        كل الأرقام مقيسة من ملف @@VERSION@@ المنشور على هذه الصفحة بعد فك ضغطه.
      </p>
    </div>
  </section>"""


def size_section(unpacked, assets, libs, dex, new_mb, version, size_bytes):
    return (SIZE_SECTION
            .replace('@@NEW_AR@@', new_mb.translate(AR_DIGITS))
            .replace('@@NEW@@', new_mb)
            .replace('@@BASE@@', BASELINE_1012)
            .replace('@@BYTES@@', f'{size_bytes:,}')
            .replace('@@ASSETS@@', mb(assets))
            .replace('@@UNPACKED@@', mb(unpacked))
            .replace('@@DEX@@', mb(dex))
            .replace('@@LIBS@@', mb(libs))
            .replace('@@ASSETS_PCT@@', str(assets * 100 // max(unpacked, 1)))
            .replace('@@VERSION@@', version))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apk', required=True)
    ap.add_argument('--values', required=True)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    cur = json.load(open(os.path.join(ROOT, 'release/values.json')))
    new = json.load(open(a.values))
    new.setdefault('siteHost', cur['siteHost'])

    digest = hashlib.sha256(open(a.apk, 'rb').read()).hexdigest()
    size = os.path.getsize(a.apk)
    for k, v in (('sha256', digest), ('sizeBytes', size)):
        if k in new and new[k] != v:
            sys.exit(f'{k} in {a.values} does not match the APK: {new[k]} vs {v}')
    new.setdefault('sha256', digest)
    new.setdefault('sizeBytes', size)

    old_mb, new_mb = '%.1f' % (cur['sizeBytes'] / 1e6), '%.1f' % (new['sizeBytes'] / 1e6)
    unpacked, assets, libs, dex = measure(a.apk)

    # literal old -> new, applied to every page that carries release values
    pairs = [
        (cur['versionName'], new['versionName']),
        (cur['versionName'].translate(AR_DIGITS), new['versionName'].translate(AR_DIGITS)),
        (cur['sha256'], new['sha256']),
        (f"{cur['sha256'][:8]}\u2026{cur['sha256'][-4:]}", f"{new['sha256'][:8]}\u2026{new['sha256'][-4:]}"),
        (f"versionCode {cur['versionCode']}", f"versionCode {new['versionCode']}"),
        (cur['commit'], new['commit']),
        (cur['apkFile'], new['apkFile']),
        (f'{cur["sizeBytes"]:,}', f'{new["sizeBytes"]:,}'),
        (str(cur['sizeBytes']), str(new['sizeBytes'])),
        (f'{old_mb} ميجابايت', f'{new_mb} ميجابايت'),
        (f'{old_mb} MB', f'{new_mb} MB'),
    ]
    changed = 0
    for page in PAGES:
        p = os.path.join(ROOT, page)
        if not os.path.exists(p):
            continue
        s = io.open(p, encoding='utf-8').read()
        o = s
        for old, rep in pairs:
            if old and old != rep:
                s = s.replace(old, rep)
        # any apk file name still in the page is the old one, whatever values.json says
        s = re.sub(r'tarteelak-[0-9.]+-\d+\.apk', new['apkFile'], s)
        # the measured size block is regenerated, not patched
        i, j = s.find('<section class="section section-alt" id="size">'), None
        if i >= 0:
            j = s.find('</section>', i) + len('</section>')
            block = size_section(unpacked, assets, libs, dex, new_mb, new['versionName'], new['sizeBytes'])
            s = s[:i] + block + s[j:]
        stale = sorted(set(re.findall(r'tarteelak-[0-9.]+-\d+\.apk', s)) - {new['apkFile']})
        if stale:
            sys.exit(f'{page}: apk name left behind: {stale}')
        if s != o:
            changed += 1
            if not a.dry_run:
                io.open(p, 'w', encoding='utf-8').write(s)

    manifest = {
        'versionCode': int(new['versionCode']),
        'versionName': new['versionName'],
        'url': f"{new['siteHost']}/download/{new['apkFile']}",
    }
    # notes is optional in the manifest: it is omitted until an approved line exists,
    # so the app never shows words nobody signed off on.
    if new.get('notesAr'):
        manifest['notes'] = new['notesAr']
    if not a.dry_run:
        io.open(os.path.join(ROOT, 'version.json'), 'w', encoding='utf-8').write(
            json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
        dest = os.path.join(ROOT, 'download', new['apkFile'])
        if os.path.abspath(a.apk) != os.path.abspath(dest):
            shutil.copyfile(a.apk, dest)
        for f in os.listdir(os.path.join(ROOT, 'download')):
            if f.endswith('.apk') and f != new['apkFile']:
                os.remove(os.path.join(ROOT, 'download', f))
        json.dump(new, open(os.path.join(ROOT, 'release/values.json'), 'w'), ensure_ascii=False, indent=2)
        open(os.path.join(ROOT, 'release/values.json'), 'a').write('\n')
    print(f'pages changed: {changed}; manifest versionCode {manifest["versionCode"]} url {manifest["url"]}')


if __name__ == '__main__':
    main()
