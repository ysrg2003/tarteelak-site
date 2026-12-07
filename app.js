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

// Videos: nothing is fetched until the visitor asks for it.
(function () {
  function wire(boxId, btnId, src, w, h, poster, label) {
    var box = document.getElementById(boxId);
    var btn = document.getElementById(btnId);
    if (!box || !btn) return;

    var started = false;
    function start() {
      if (started) return;
      started = true;
      var v = document.createElement('video');
      v.controls = true;
      v.playsInline = true;
      v.preload = 'auto';
      v.width = w;
      v.height = h;
      v.setAttribute('poster', poster);
      v.setAttribute('aria-label', label);
      v.src = src;
      box.innerHTML = '';
      box.appendChild(v);
      if (btn.parentNode) btn.remove();
      var p = v.play();
      if (p && p.catch) p.catch(function () {});
    }
    btn.addEventListener('click', start);
    box.addEventListener('click', start);
    box.style.cursor = 'pointer';
  }

  wire('install-video', 'install-play', 'assets/install/install.mp4', 576, 1280,
       'assets/install/poster.webp', 'تسجيل تثبيت التطبيق على أندرويد');
  wire('demo-video', 'demo-play', 'assets/demo/first-run.mp4', 576, 1230,
       'assets/demo/poster.webp', 'تسجيل أول تشغيل للتطبيق');
})();
