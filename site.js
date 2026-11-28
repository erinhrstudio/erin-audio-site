(function () {
  var root = document.documentElement;
  function setLang(l) {
    root.lang = l;
    document.querySelectorAll('[data-set-lang]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.setLang === l); });
    try { localStorage.setItem('erin-lang', l); } catch (e) {}
  }
  var saved = null;
  try { saved = localStorage.getItem('erin-lang'); } catch (e) {}
  var nav = (navigator.language || 'en').toLowerCase().slice(0, 2);
  setLang(['it', 'en', 'de', 'ja'].indexOf(saved) >= 0 ? saved : (['it', 'de', 'ja'].indexOf(nav) >= 0 ? nav : 'en'));
  document.querySelectorAll('[data-set-lang]').forEach(function (b) { b.addEventListener('click', function () { setLang(b.dataset.setLang); }); });

  // menu mobile
  var burger = document.querySelector('.burger'), links = document.querySelector('nav.links');
  if (burger) burger.addEventListener('click', function () {
    burger.setAttribute('aria-expanded', links.classList.toggle('open'));
  });

  // Clean / Dirty
  document.querySelectorAll('[data-shot]').forEach(function (b) {
    b.addEventListener('click', function () {
      document.getElementById(b.dataset.target).src = b.dataset.shot;
      document.querySelectorAll('[data-target="' + b.dataset.target + '"]').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
    });
  });

  // carosello
  document.querySelectorAll('[data-carousel]').forEach(function (c) {
    var slides = c.querySelectorAll('[data-slide]'), dots = c.querySelectorAll('.dots i'), i = 0, timer;
    function show(n) {
      i = (n + slides.length) % slides.length;
      slides.forEach(function (s, k) { s.classList.toggle('on', k === i); });
      dots.forEach(function (d, k) { d.classList.toggle('on', k === i); });
    }
    function auto() { clearInterval(timer); timer = setInterval(function () { show(i + 1); }, 7000); }
    c.querySelector('[data-prev]').addEventListener('click', function () { show(i - 1); auto(); });
    c.querySelector('[data-next]').addEventListener('click', function () { show(i + 1); auto(); });
    dots.forEach(function (d, k) { d.addEventListener('click', function () { show(k); auto(); }); });
    if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) auto();
  });

  // filtri del catalogo
  var filters = document.querySelectorAll('[data-filter]');
  function filter(cat) {
    var shown = 0;
    filters.forEach(function (f) { f.setAttribute('aria-pressed', f.dataset.filter === cat); });
    document.querySelectorAll('.pcard[data-cat]').forEach(function (p) {
      var on = cat === 'all' || p.dataset.cat === cat;
      p.classList.toggle('hide', !on);
      if (on) shown++;
    });
    document.querySelectorAll('.empty-msg').forEach(function (m) { m.style.display = shown ? 'none' : 'block'; });
  }
  if (filters.length) {
    filters.forEach(function (f) { f.addEventListener('click', function () { filter(f.dataset.filter); }); });
    var q = new URLSearchParams(location.search).get('cat');
    if (q) filter(q);
  }

  // newsletter: per ora apre un'email di iscrizione
  document.querySelectorAll('form.nl').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var mail = f.querySelector('input').value;
      location.href = 'mailto:' + f.dataset.mail + '?subject=' + encodeURIComponent('Iscrizione newsletter ERIN Soundlab') +
        '&body=' + encodeURIComponent('Iscrivetemi alla newsletter: ' + mail);
    });
  });

  document.querySelectorAll('.yr').forEach(function (y) { y.textContent = new Date().getFullYear(); });
})();
