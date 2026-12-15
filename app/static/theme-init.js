/* Applies a saved light/dark choice before the page paints (loaded synchronously from <head>). */
try {
  var t = localStorage.getItem('opstat-theme');
  if (t === 'light' || t === 'dark') document.documentElement.dataset.theme = t;
} catch (e) { /* storage blocked: follow the system setting */ }
