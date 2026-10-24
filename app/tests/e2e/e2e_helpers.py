"""Layout assertions shared by the Playwright tests."""

# Elements may only extend past the viewport inside deliberate scroll containers or the closed drawer.
OVERFLOW_JS = """() => {
  const W = document.documentElement.clientWidth;
  const skip = el => el.closest('.tbl, .preview, .scrollx, textarea, .nav:not(.open), dialog:not([open])');
  const bad = [];
  for (const el of document.querySelectorAll('body *')) {
    if (skip(el)) continue;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const st = getComputedStyle(el);
    if (st.visibility === 'hidden' || st.display === 'none') continue;
    if (r.right > W + 1 || r.left < -1) bad.push(`${el.tagName.toLowerCase()}.${el.className} [${Math.round(r.left)}, ${Math.round(r.right)}]`);
  }
  return { scrollW: document.documentElement.scrollWidth, W, bad: bad.slice(0, 8) };
}"""


def assert_no_overflow(page, where=""):
    res = page.evaluate(OVERFLOW_JS)
    assert res["scrollW"] <= res["W"] + 1, f"{where}: page scrolls horizontally ({res['scrollW']} > {res['W']})"
    assert not res["bad"], f"{where}: elements outside the viewport: {res['bad']}"
