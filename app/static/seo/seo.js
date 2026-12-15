/* SEO and content pages: the theme toggle. Same storage key and cycle as the app (system -> light -> dark). */
(function () {
  'use strict';
  var KEY = 'opstat-theme';
  var MODES = ['system', 'light', 'dark'];
  var btn = document.getElementById('seoThemeBtn');
  if (!btn) return;

  function saved() {
    try {
      var t = localStorage.getItem(KEY);
      return MODES.indexOf(t) > -1 ? t : 'system';
    } catch (e) {
      return 'system';
    }
  }

  function show(mode) {
    var label = 'Theme: ' + mode;
    btn.dataset.mode = mode;
    btn.setAttribute('aria-label', label);
    btn.title = label + ' (click to change)';
  }

  function apply(mode) {
    var root = document.documentElement;
    if (mode === 'system') delete root.dataset.theme;
    else root.dataset.theme = mode;
    show(mode);
  }

  btn.addEventListener('click', function () {
    var next = MODES[(MODES.indexOf(btn.dataset.mode || saved()) + 1) % MODES.length];   // current mode kept on the button: a throwing localStorage cannot stall the cycle
    try {
      if (next === 'system') localStorage.removeItem(KEY);
      else localStorage.setItem(KEY, next);
    } catch (e) { /* private mode: the choice lasts for this page only */ }
    apply(next);
  });

  show(saved());
})();
