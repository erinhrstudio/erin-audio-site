(function () {
  var root = document.documentElement;
  function setLang(l) {
    root.lang = l;
    document.querySelectorAll('[data-set-lang]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.setLang === l); });
    try { localStorage.setItem('erin-lang', l); } catch (e) {}
  }
  var saved = null;
  try { saved = localStorage.getItem('erin-lang'); } catch (e) {}
  setLang(saved || ((navigator.language || 'it').toLowerCase().indexOf('it') === 0 ? 'it' : 'en'));
  document.querySelectorAll('[data-set-lang]').forEach(function (b) { b.addEventListener('click', function () { setLang(b.dataset.setLang); }); });

  var burger = document.querySelector('.burger'), links = document.querySelector('nav.links');
  if (burger) burger.addEventListener('click', function () {
    var open = links.classList.toggle('open');
    burger.setAttribute('aria-expanded', open);
  });

  document.querySelectorAll('[data-shot]').forEach(function (b) {
    b.addEventListener('click', function () {
      document.getElementById(b.dataset.target).src = b.dataset.shot;
      document.querySelectorAll('[data-target="' + b.dataset.target + '"]').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
    });
  });
  document.querySelectorAll('.yr').forEach(function (y) { y.textContent = new Date().getFullYear(); });
})();
