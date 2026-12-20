/* Vercel Web Analytics (cookieless page-view counts). Loaded before /_vercel/insights/script.js.
 * Share links carry the user's data in the URL fragment (#...), and some pages have queries, so every event is sent
 * with the bare path only: no fragment and no query ever leave the browser. */
window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
window.va('beforeSend', function (event) {
  try {
    var u = new URL(event.url);
    return Object.assign({}, event, { url: u.origin + u.pathname });
  } catch (e) {
    return null;                                    // an address we cannot clean is not sent
  }
});
