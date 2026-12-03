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
