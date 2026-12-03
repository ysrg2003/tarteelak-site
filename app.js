// Tarteelak landing page: the tasmee demo only.
// Everything on the page is readable with JavaScript off; this just lets the
// visitor see the behaviour the app applies when a recitation session starts.
(function () {
  var page = document.getElementById('demo-page');
  var btn = document.getElementById('demo-toggle');
  if (!page || !btn) return;

  var hidden = false;

  function setHidden(next) {
    hidden = next;
    page.setAttribute('data-hidden', String(hidden));
    btn.setAttribute('aria-pressed', String(hidden));
    btn.textContent = hidden ? 'أظهر النص' : 'أخفِ النص';
  }

  btn.addEventListener('click', function () { setHidden(!hidden); });

  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !('IntersectionObserver' in window)) return;

  // One demonstration the first time the card is on screen, then it is the visitor's.
  var seen = false;
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting || seen) return;
      seen = true;
      io.disconnect();
      window.setTimeout(function () {
        setHidden(true);
        window.setTimeout(function () { setHidden(false); }, 2200);
      }, 700);
    });
  }, { threshold: 0.55 });
  io.observe(page);
})();

// Theme: follow the system by default, remember a manual choice.
(function () {
  var root = document.documentElement;
  var btn = document.getElementById('theme-toggle');
  var meta = document.getElementById('theme-color');
  if (!btn) return;

  var dark = window.matchMedia('(prefers-color-scheme: dark)');

  function current() {
    var set = root.getAttribute('data-theme');
    if (set === 'dark' || set === 'light') return set;
    return dark.matches ? 'dark' : 'light';
  }

  function paint() {
    var mode = current();
    var isDark = mode === 'dark';
    btn.setAttribute('aria-label', isDark ? 'التبديل إلى المظهر الفاتح' : 'التبديل إلى المظهر الداكن');
    btn.setAttribute('aria-pressed', String(isDark));
    if (meta) meta.setAttribute('content', isDark ? '#0D1B17' : '#F5F7F2');
  }

  btn.addEventListener('click', function () {
    var next = current() === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('tarteelak-theme', next); } catch (e) {}
    paint();
  });

  dark.addEventListener('change', paint);
  paint();
})();

// Keep anchor targets clear of the sticky header, at every width.
(function () {
  var head = document.querySelector('header');
  if (!head) return;
  function measure() {
    document.documentElement.style.setProperty('--head-h', Math.round(head.getBoundingClientRect().height) + 'px');
  }
  measure();
  window.addEventListener('resize', measure);
  window.addEventListener('load', measure);
})();

// Install video: nothing is fetched until the visitor asks for it.
(function () {
  var box = document.getElementById('install-video');
  var btn = document.getElementById('install-play');
  if (!box || !btn) return;

  btn.addEventListener('click', function () {
    var v = document.createElement('video');
    v.controls = true;
    v.playsInline = true;
    v.preload = 'auto';
    v.width = 576;
    v.height = 1280;
    v.setAttribute('poster', 'assets/install/poster.webp');
    v.setAttribute('aria-label', 'تسجيل تثبيت التطبيق على أندرويد');
    v.src = 'assets/install/install.mp4';
    box.innerHTML = '';
    box.appendChild(v);
    var p = v.play();
    if (p && p.catch) p.catch(function () {});
  });
})();
