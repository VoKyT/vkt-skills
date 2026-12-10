(function () {
  var langue = 'fr', i = 0;
  try { var s = JSON.parse(localStorage.getItem('textes-profils') || '{}'); if (s.langue === 'fr' || s.langue === 'en') langue = s.langue; if (typeof s.i === 'number') i = s.i; } catch (e) {}
  function montre() {
    document.querySelectorAll('.profil').forEach(function (a) { a.hidden = !(a.dataset.lang === langue && +a.dataset.i === i); });
    document.querySelectorAll('.onglet').forEach(function (b) { b.setAttribute('aria-selected', String(+b.dataset.i === i)); });
    document.querySelectorAll('.langue').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.lang === langue)); });
    document.documentElement.lang = langue;
    try { localStorage.setItem('textes-profils', JSON.stringify({ langue: langue, i: i })); } catch (e) {}
  }
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest('button'); if (!b) return;
    if (b.classList.contains('onglet') || b.classList.contains('aller')) {
      i = +b.dataset.i; montre();
      if (b.classList.contains('aller')) document.querySelector('.onglets').scrollIntoView({ block: 'start' });
    } else if (b.classList.contains('langue')) { langue = b.dataset.lang; montre(); }
  });
  montre();
})();
