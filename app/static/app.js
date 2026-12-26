/* SK Stat front end: module menu, data entry (paste / upload / drop), results, charts, exports. */
'use strict';

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const NUM = /^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$/;
const store = {
  get(k, d = null) { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } },
  del(k) { try { localStorage.removeItem(k); } catch (e) { /* ignore */ } },
  wipe(prefix) { try { Object.keys(localStorage).filter(k => k.startsWith(prefix)).forEach(k => localStorage.removeItem(k)); } catch (e) { /* ignore */ } },
};

const ICON = {
  upload: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 16V4M7 9l5-5 5 5M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3"/></svg>',
  example: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h10l4 4v12H5zM14 4v5h5M8 13h8M8 17h5"/></svg>',
  clear: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 7h14M10 7V5h4v2M7 7l1 13h8l1-13"/></svg>',
  play: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5l12 7-12 7z"/></svg>',
  reset: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12a8 8 0 1 0 3-6.2M4 4v4h4"/></svg>',
  info: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.1"/></svg>',
  alert: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l10 18H2zM12 10v5M12 18v.1"/></svg>',
  chevron: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
  template: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="1.5"/><path d="M4 9h16M10 9v11"/></svg>',
};

const WRITEUP_MODS = new Set(['crd', 'rbd', 'lsd', 'factorial', 'split', 'strip', 'splitsplit', 'missrbd', 'misslsd', 'multichar', 'thesis',
  'dunnett', 'contrasts', 'trend', 'ancova', 'repeated', 'lattice', 'ammi', 'gge']);
const state = { modules: [], current: null, lastResult: null, lastFields: null, upload: null, running: false, page: null };
const TEMPLATE_GROUP = 'Data Sheet & Template';

/* ------------------------------------------------------------------ theme */
const THEMES = ['system', 'light', 'dark'];
function applyTheme(mode) {
  const root = document.documentElement;
  if (mode === 'system') delete root.dataset.theme; else root.dataset.theme = mode;
  const btn = $('#themeBtn');
  btn.dataset.mode = mode;
  const label = `Theme: ${mode}${mode === 'system' ? ' (follows your device)' : ''} — click to change`;
  btn.setAttribute('aria-label', label);
  btn.title = label;
}
function cycleTheme() {
  const next = THEMES[(THEMES.indexOf(savedTheme()) + 1) % THEMES.length];
  // stored raw (not JSON) because the inline script in <head> reads it before first paint
  try { localStorage.setItem('opstat-theme', next); } catch (e) { /* private mode */ }
  applyTheme(next);
  const tb = $('#themeBtn');
  tb.classList.remove('spin');
  void tb.offsetWidth;                   // restart the spin animation
  tb.classList.add('spin');
  drawCharts(true);          // graphs embed theme colours so exported files look right
  toast(`Theme: ${next}`);
}
function savedTheme() {
  try { const t = localStorage.getItem('opstat-theme'); return THEMES.includes(t) ? t : 'system'; } catch (e) { return 'system'; }
}

/* ------------------------------------------------------------------ toast */
let toastTimer;
/** Short status for screen readers only; the results area itself is not a live region. */
function announce(msg) {
  const s = $('#srStatus');
  if (!s) return;
  s.textContent = '';
  setTimeout(() => { s.textContent = msg; }, 50);
}

function toast(msg, action = null, opts = {}) {
  const t = $('#toast');
  t.classList.toggle('celebrate', !!opts.celebrate);
  t.textContent = msg;
  if (action) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'toast-btn';
    b.textContent = action.label;
    b.addEventListener('click', () => { t.hidden = true; clearTimeout(toastTimer); action.run(); });
    t.append(' ', b);
  }
  t.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { t.hidden = true; }, action ? (action.ms || 6000) : opts.celebrate ? 4200 : 2200);
}

/* ------------------------------------------------------------------ mascot moments (never inside the numbers or tables) */
/** The sprout-seed mascot from logo.svg as inline SVG. mood: happy | worried | cheer. Decorative, so hidden from screen readers. */
function mascot(mood = 'happy', cls = '') {
  const body = 'M32 23C45 23 51 32 50 41C49 51 42 56 32 56C22 56 15 51 14 41C13 32 19 23 32 23Z';
  const l1 = 'M32 24C24 25 15 21 14 12C23 10 31 15 32 24Z';
  const l2 = 'M32 24C32 15 39 8 49 9C50 19 42 25 32 24Z';
  const face = mood === 'worried'
    ? `<path d="M20.500 35L28.500 31.800M43.500 35L35.500 31.800" fill="none" stroke="#14532d" stroke-width="2.200" stroke-linecap="round"/>
       <path d="M28.500 49.500Q32 45.500 35.500 49.500" fill="none" stroke="#14532d" stroke-width="2.400" stroke-linecap="round"/>
       <path d="M54 22c2.200 3 3.200 5 3.200 6.700a3.200 3.200 0 0 1-6.400 0c0-1.700 1-3.700 3.200-6.700z" fill="#8fd3ff" stroke="#14532d" stroke-width="1.600" stroke-linejoin="round"/>`
    : mood === 'cheer'
      ? '<path d="M27 45.500Q32 54 37 45.500Z" fill="#14532d" stroke="#14532d" stroke-width="1.800" stroke-linejoin="round"/>'
      : '<path d="M28.500 46.500Q32 50.500 35.500 46.500" fill="none" stroke="#14532d" stroke-width="2.400" stroke-linecap="round"/>';
  const star = (x, y, f) => `<path d="M${x} ${y - 4}l1.200 2.800 2.800 1.200-2.800 1.200L${x} ${y + 4}l-1.200-2.800-2.800-1.200 2.800-1.200z" fill="${f}" stroke="#14532d" stroke-width="1"/>`;
  const extra = mood === 'cheer' ? star(56, 16, '#b6f24a') + star(8, 22, '#ff5fa2') + star(58, 44, '#fdfbe8') : '';
  return `<svg class="mascot ${cls}" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
    <g fill="#fdfbe8" stroke="#fdfbe8" stroke-width="7" stroke-linejoin="round"><path d="${body}"/><path d="${l1}"/><path d="${l2}"/></g>
    <path d="${body}" fill="#b6f24a" stroke="#14532d" stroke-width="2.600" stroke-linejoin="round"/>
    <g fill="#5bd16a" stroke="#14532d" stroke-width="2.600" stroke-linejoin="round"><path d="${l1}"/><path d="${l2}"/></g>
    <g fill="#14532d"><circle cx="25" cy="40" r="3.200"/><circle cx="39" cy="40" r="3.200"/></g>
    <g fill="#fdfbe8"><circle cx="26" cy="38.800" r="1.100"/><circle cx="40" cy="38.800" r="1.100"/></g>
    ${face}
    <g fill="#ff5fa2" opacity=".85"><ellipse cx="20.500" cy="46" rx="3" ry="2.100"/><ellipse cx="43.500" cy="46" rx="3" ry="2.100"/></g>${extra}</svg>`;
}

/** Seed to sprout while an analysis runs. Under reduced motion CSS shows the grown sprout and "Working…" instead. */
function sproutLoader(label) {
  return `<div class="run-loader" role="status" aria-live="polite">
    <svg class="sprout-svg" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
      <ellipse class="sp-seed" cx="32" cy="54" rx="11" ry="6.500" fill="#b6f24a" stroke="#14532d" stroke-width="2.400"/>
      <path class="sp-stem" d="M32 50V26" fill="none" stroke="#14532d" stroke-width="5" stroke-linecap="round"/>
      <path class="sp-stem" d="M32 50V26" fill="none" stroke="#5bd16a" stroke-width="2" stroke-linecap="round"/>
      <g transform="translate(0 2)">
        <g class="sp-leaf l"><path d="M32 24C24 25 15 21 14 12C23 10 31 15 32 24Z" fill="#5bd16a" stroke="#14532d" stroke-width="2.400" stroke-linejoin="round"/></g>
        <g class="sp-leaf r"><path d="M32 24C32 15 39 8 49 9C50 19 42 25 32 24Z" fill="#5bd16a" stroke="#14532d" stroke-width="2.400" stroke-linejoin="round"/></g>
      </g>
    </svg>
    <span class="lt-anim">${esc(label)}</span><span class="lt-static">Working…</span></div>`;
}

/** One-shot sparkle beside the results heading the first time significant results appear in a session. */
let sparkled = false;
const reducedMotion = () => !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
function maybeSparkle() {
  if (sparkled || reducedMotion() || !$('#out td.pval.sig1, #out td.pval.sig2, #out td.mark.sig1, #out td.mark.sig2')) return;
  const h = $('#out .res-head h2');
  if (!h) return;
  sparkled = true;
  const st = f => `<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0.500L9.800 6.200 15.500 8 9.800 9.800 8 15.500 6.200 9.800 0.500 8 6.200 6.200z" fill="${f}" stroke="#14532d" stroke-width="1.100" stroke-linejoin="round"/></svg>`;
  h.insertAdjacentHTML('beforeend', `<span class="sparkle" aria-hidden="true"><i>${st('#b6f24a')}</i><i>${st('#ff5fa2')}</i><i>${st('#b6f24a')}</i></span>`);
}

/** "Thesis-ready" toast on the first export ever in this browser; later exports get the plain message. */
const CELEBRATED_KEY = 'opstat-celebrated';
function exportToast(msg) {
  if (store.get(CELEBRATED_KEY, false)) { toast(msg); return; }
  store.set(CELEBRATED_KEY, true);
  toast(`Thesis-ready 🌱 ${msg}`, null, { celebrate: true });
}

/* ------------------------------------------------------------------ recents and local data */
const RECENT_KEY = 'opstat-recent';                 // { analysisId: last-used epoch ms }
function touchRecent(id) {
  const r = store.get(RECENT_KEY, {}) || {};
  r[id] = Date.now();
  store.set(RECENT_KEY, r);
}
function recentStamp(id) { const r = store.get(RECENT_KEY, {}) || {}; return Number(r[id]) || 0; }

let forgetTimer;
function forgetMyData(btn) {
  if (btn.dataset.armed !== '1') {
    btn.dataset.armed = '1';
    btn.textContent = 'Click again to forget';
    clearTimeout(forgetTimer);
    forgetTimer = setTimeout(() => { btn.dataset.armed = ''; btn.textContent = 'Forget my data'; }, 4000);
    return;
  }
  clearTimeout(forgetTimer);
  btn.dataset.armed = '';
  btn.textContent = 'Forget my data';
  store.wipe('opstat-draft:');
  document.documentElement.classList.remove('has-drafts');
  store.del(RECENT_KEY);
  store.del(CELEBRATED_KEY);
  try { sessionStorage.clear(); } catch (e) { /* ignore */ }
  wipeLast();
  clearTimeout(draftTimer);                                   // no pending save may re-create a draft
  if (state.current) {
    resetForm(state.current);
    $('#draftSlot').innerHTML = '';
    $('#err').innerHTML = '';
    const out = $('#out');
    out.innerHTML = '';
    out.hidden = true;
    state.lastResult = null;
    state.lastError = null;
  } else if (!$('#home').hidden) showHome();
  clearTimeout(draftTimer);
  store.wipe('opstat-draft:');                                // again, after the reset
  store.del(RECENT_KEY);
  toast('Saved drafts and recent analyses forgotten');
}

/* ------------------------------------------------------------------ navigation */
function buildNav(filter = '') {
  const list = $('#navList');
  const q = filter.trim().toLowerCase();
  const expanded = store.get('opstat-expanded', []);         // groups start collapsed
  const groups = new Map();
  state.modules.forEach(m => {
    if (m.group === TEMPLATE_GROUP) return;                    // pinned at the bottom of the menu instead
    if (q && !searchScore(m, q)) return;
    if (!groups.has(m.group)) groups.set(m.group, []);
    groups.get(m.group).push(m);
  });
  const mark = s => {
    if (!q) return esc(s);
    const i = s.toLowerCase().indexOf(q);
    return i < 0 ? esc(s) : esc(s.slice(0, i)) + '<mark>' + esc(s.slice(i, i + q.length)) + '</mark>' + esc(s.slice(i + q.length));
  };
  list.innerHTML = [...groups].map(([g, mods]) => `
    <div class="nav-group${!q && !expanded.includes(g) ? ' collapsed' : ''}${(state.current && state.current.group === g) || state.page === 'section:' + g ? ' current' : ''}" data-group="${esc(g)}">
      <button type="button" aria-expanded="${!!q || expanded.includes(g)}">
        <span class="gname">${esc(g)}</span><span class="gmeta"><span class="count">${mods.length}</span>${ICON.chevron}</span>
      </button>
      <div class="nav-items">${mods.map(m => `
        <button type="button" class="nav-item${state.current && state.current.id === m.id ? ' active' : ''}" data-id="${esc(m.id)}"
          ${state.current && state.current.id === m.id ? 'aria-current="page"' : ''}>${mark(m.name)}</button>`).join('')}
      </div>
    </div>`).join('');
  $('#navEmpty').hidden = groups.size > 0;
  if (!groups.size) $('#navEmpty').innerHTML = `No analysis matches your search. ${requestLink(filter)}`;
  const page = state.page || (state.current && state.current.id);
  $$('.nav-foot [data-page]').forEach(a => {
    const on = a.dataset.page === page;
    a.classList.toggle('active', on);
    if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
  });
}

function toggleGroup(g) {
  const expanded = new Set(store.get('opstat-expanded', []));
  expanded.has(g) ? expanded.delete(g) : expanded.add(g);
  store.set('opstat-expanded', [...expanded]);
  buildNav($('#search').value);
}

function openNav(open) {
  $('#nav').classList.toggle('open', open);
  $('#scrim').hidden = !open;
  $('#menuBtn').setAttribute('aria-expanded', String(open));
  if (open) setTimeout(() => $('#search').focus(), 50);
}

/* ------------------------------------------------------------------ form */
const draftKey = id => `opstat-draft:${id}`;
const isLabelField = f => !!f && /label/i.test(f.label) && !/number/i.test(f.label);

/** Label with an ⓘ button that opens a short explanation of the field. */
function labelHTML(f, id, forId = id) {
  if (!f.info) return `<label id="${id}_lab" for="${forId}">${esc(f.label)}</label>`;
  return `<span class="lab"><label id="${id}_lab" for="${forId}">${esc(f.label)}</label><button type="button" class="info-btn" data-act="info"
      data-target="${esc(f.name)}" aria-label="About ${esc(f.label)}" aria-expanded="false" aria-controls="${id}_info"
      title="${esc(f.info)}">i</button></span>`;
}
const infoPanel = (f, id) => (f.info ? `<p class="field-info" id="${id}_info" hidden>${esc(f.info)}</p>` : '');

function fieldHTML(f) {
  const id = 'f_' + f.name;
  if (f.type === 'textarea') {
    return `<div class="field" data-field="${esc(f.name)}">
      <div class="field-head">${labelHTML(f, id)}
        <div class="tools">
          <button type="button" class="tool" data-act="upload" data-target="${esc(f.name)}">${ICON.upload}Upload file</button>
          ${state.current && (state.current.long || state.current.raw) && f.name === 'data'
            ? `<a class="tool" href="/api/template" download title="Excel template: one row per plot — factors, Replication, characters">${ICON.template}Template</a>` : ''}
          <button type="button" class="tool" data-act="example-all" title="Load the example into every field">${ICON.example}Example</button>
          <button type="button" class="tool" data-act="clear-all" title="Clear every field">${ICON.clear}Clear</button>
        </div></div>
      ${infoPanel(f, id)}
      <div class="drop" data-target="${esc(f.name)}">
        <textarea id="${id}" name="${esc(f.name)}" spellcheck="false" autocomplete="off" aria-describedby="${id}_st"></textarea>
      </div>
      <div class="field-status" id="${id}_st"></div>
    </div>`;
  }
  if (f.type === 'select') {
    // a picker that shows what each choice means; the native select underneath keeps the value
    const oi = f.option_info || {};
    return `<div class="field"><div class="field-top">${labelHTML(f, id, id + '_pick')}${infoPanel(f, id)}</div>
      <div class="pick-wrap">
        <select id="${id}" name="${esc(f.name)}" class="native-select" tabindex="-1" aria-hidden="true">${f.options.map(o =>
          `<option value="${esc(o[0])}">${esc(o[1])}</option>`).join('')}</select>
        <button type="button" class="pick" id="${id}_pick" data-act="pick" aria-haspopup="listbox" aria-expanded="false"
          aria-controls="${id}_list" aria-labelledby="${id}_lab ${id}_pick"><span class="pick-title"></span>${ICON.chevron}</button>
        <ul class="pick-list" id="${id}_list" role="listbox" aria-labelledby="${id}_lab" hidden>${f.options.map(o => {
          const d = oi[o[0]] || {};
          return `<li role="option" tabindex="-1" data-value="${esc(o[0])}" aria-selected="false"><b>${esc(o[1])}</b>` +
            `${d.desc ? `<span>${esc(d.desc)}</span>` : ''}${d.example ? `<pre>${esc(d.example)}</pre>` : ''}</li>`;
        }).join('')}</ul>
      </div></div>`;
  }
  const num = f.type === 'number';
  return `<div class="field"><div class="field-top">${labelHTML(f, id)}${infoPanel(f, id)}</div>
    <input id="${id}" name="${esc(f.name)}" ${num ? 'inputmode="numeric"' : ''} autocomplete="off"></div>`;
}

/* ------------------------------------------------------------------ feedback */
const FB_PROMPT = {
  feature: ['What would you like SK Stat to do?', 'e.g. Add an AMMI biplot for multi-location trials, with…'],
  feedback: ['Your feedback', 'Tell us what you think — what works well, what is confusing…'],
  bug: ['What went wrong?', 'What you did, what you expected, and what happened instead…'],
};

function openFeedback(kind = 'feedback', prefill = '') {
  const dlg = $('#feedbackDlg');
  if ($('#helpDlg').open) $('#helpDlg').close();
  $('#fbBody').hidden = false;
  $('#fbFoot').hidden = false;
  $('.fb-done', dlg)?.remove();
  $('#fbErr').innerHTML = '';
  $('#fbConsent').checked = false;
  const radio = $(`#feedbackForm input[name=kind][value="${kind}"]`) || $('#feedbackForm input[name=kind][value=feedback]');
  radio.checked = true;
  updateFeedbackPrompt();
  // only an open analysis is sent as context; elsewhere (home, the test chooser) the option is hidden, not mislabelled
  $('#fbModule').textContent = state.current ? state.current.name : '';
  $('#fbContext').closest('.fb-ctx').hidden = !state.current;
  dlg.showModal();
  dlg.dataset.opened = String(Date.now());
  if (prefill) $('#fbMessage').value = prefill;
  $('#fbMessage').focus();
}

function updateFeedbackPrompt() {
  const kind = ($('#feedbackForm input[name=kind]:checked') || {}).value || 'feedback';
  const [label, ph] = FB_PROMPT[kind];
  $('#fbPrompt').textContent = label;
  $('#fbMessage').placeholder = ph;
}

async function sendFeedback(e) {
  e.preventDefault();
  const msg = $('#fbMessage').value.trim();
  const err = $('#fbErr');
  if (msg.length < 5) {
    err.innerHTML = `<div class="alert" role="alert">${ICON.alert}<div>Please write a little more (at least 5 characters).</div></div>`;
    $('#fbMessage').focus();
    return;
  }
  if (!$('#fbConsent').checked) {
    err.innerHTML = `<div class="alert" role="alert">${ICON.alert}<div>Please tick the consent box to send feedback.</div></div>`;
    $('#fbConsent').focus();
    return;
  }
  const btn = $('#fbSend');
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner" aria-hidden="true"></span><span>Sending…</span>';
  try {
    const r = await fetch('/api/feedback', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({
      kind: $('#feedbackForm input[name=kind]:checked').value, message: msg, name: $('#fbName').value, email: $('#fbEmail').value,
      module: $('#fbContext').checked && state.current ? state.current.name : '', consent: $('#fbConsent').checked, website: $('#fbWebsite').value,
      elapsed_ms: Date.now() - Number($('#feedbackDlg').dataset.opened || 0) }) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) {
      err.innerHTML = `<div class="alert" role="alert">${ICON.alert}<div>${esc(j.detail || 'Could not send — please try again.')}</div></div>`;
      return;
    }
    $('#fbMessage').value = '';
    $('#fbCount').textContent = '0';
    $('#fbBody').hidden = true;
    $('#fbFoot').hidden = true;
    $('#fbBody').insertAdjacentHTML('afterend', `<div class="fb-done" role="status">
      <div class="fb-mascot">${mascot('cheer')}</div>
      <h3>Thank you!</h3><p>Your message reached Shubhankar &amp; Shashank. Ideas like yours shape what SK Stat does next.</p>
      <button type="button" class="btn" data-close>Done</button></div>`);
  } catch (ex) {
    err.innerHTML = `<div class="alert" role="alert">${ICON.alert}<div>${NET_ERROR}</div></div>`;
  } finally {
    btn.disabled = false;
    btn.innerHTML = 'Send';
  }
}

/* ------------------------------------------------------------------ motion helpers */
/** Replay a one-shot entrance animation on an element. */
function enter(el) {
  el.classList.remove('enter');
  void el.offsetWidth;                     // force reflow so the animation starts again
  el.classList.add('enter');
}

/** Fade sections and cards up as they scroll into view (immediately when motion is reduced). */
function revealOnScroll(root, belowFoldOnly = false) {
  const items = $$('.home-sec, .mod-card, .cat-card, .how li', root);
  const still = !('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (still && belowFoldOnly) return;
  if (!belowFoldOnly) items.forEach((el, k) => { el.classList.add('reveal'); el.style.setProperty('--d', `${(k % 6) * 60}ms`); });
  if (still) { items.forEach(el => el.classList.add('in')); return; }
  // server-rendered page: never hide what is already on screen. The observer's first report says what is in view
  // (without a forced layout read); only items still below the fold are hidden, to fade up when scrolled to.
  const seen = new WeakSet();
  const io = new IntersectionObserver(entries => entries.forEach(e => {
    const firstLook = !seen.has(e.target);
    seen.add(e.target);
    if (belowFoldOnly && firstLook) {
      if (e.isIntersecting) io.unobserve(e.target);
      else e.target.classList.add('reveal');
      return;
    }
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { rootMargin: '0px 0px -40px 0px', threshold: 0.08 });
  items.forEach(el => io.observe(el));
}

/** Graphs animate on their first draw only; later redraws (resize, rotate, theme) are instant. */
function animateCharts(root) {
  $$('.chart', root).forEach(fig => fig.classList.add('anim'));
  setTimeout(() => $$('.chart.anim', root).forEach(fig => fig.classList.remove('anim')), 1800);
}

/* ------------------------------------------------------------------ home (landing page) */
const GROUP_ICON = {
  'Data Sheet & Template': '<rect x="4" y="4" width="16" height="16" rx="1.5"/><path d="M4 9h16M4 14.5h16M10 9v11"/>',
  'Basic Statistics': '<path d="M5 19V9M10 19V5M15 19v-7M20 19v-4"/>',
  'Experimental Designs': '<rect x="4" y="4" width="7" height="7" rx="1"/><rect x="13" y="4" width="7" height="7" rx="1"/><rect x="4" y="13" width="7" height="7" rx="1"/><rect x="13" y="13" width="7" height="7" rx="1"/>',
  'Plant Breeding & Genetics': '<path d="M12 21V9M12 13c-3 0-5-2-5-5 3 0 5 2 5 5zM12 11c0-3 2-5 5-5 0 3-2 5-5 5z"/>',
  'Non-parametric Tests': '<path d="M4 18h16M6 15l3-5 3 3 4-7 2 3"/>',
  'Multivariate & Other': '<circle cx="8" cy="9" r="2.5"/><circle cx="16" cy="8" r="2"/><circle cx="12" cy="16" r="3"/>',
  'Advanced Analysis & Graphs': '<path d="M4 20V4M4 20h16M8 16v-5M12 16V8M16 16v-3"/>',
  'Planning, Simulation & 3D': '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9zM12 12l8-4.5M12 12v9M12 12L4 7.5"/>',
};
const GROUP_DESC = {
  'Basic Statistics': 'Describe your data and run the everyday tests: t-tests, chi-square, correlation, regression and transformations.',
  'Experimental Designs': 'ANOVA for field and lab trials — CRD, RBD, Latin square, factorial, split and strip plots, pooled and augmented designs.',
  'Plant Breeding & Genetics': 'Genetic parameters, correlations and path analysis, line × tester, diallel, stability, D² clustering and generation means.',
  'Non-parametric Tests': 'Tests that need no normal distribution: Mann-Whitney, Wilcoxon, Kruskal-Wallis and Friedman.',
  'Multivariate & Other': 'Partial correlation, principal component analysis and probit analysis for LD50 / LC50.',
  'Advanced Analysis & Graphs': 'Prism-style one- and two-way ANOVA with post-hoc tests, column statistics, outliers, dose-response and survival curves.',
  'Planning, Simulation & 3D': 'Plan a trial before sowing: response surfaces in 3D, randomized field layouts and the replications you need.',
};
const groupSlug = g => g.toLowerCase().replace(/&/g, 'and').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

const icon = g => `<svg viewBox="0 0 24 24" aria-hidden="true">${GROUP_ICON[g] || GROUP_ICON['Basic Statistics']}</svg>`;

function moduleCard(m) {
  return `<a class="mod-card" href="#${esc(m.id)}"><span class="mod-ic">${icon(m.group)}</span>
    <span class="mod-txt"><b>${esc(m.name)}</b><small>${esc(m.desc.length > 120 ? m.desc.slice(0, 117) + '…' : m.desc)}</small></span></a>`;
}

/** The landing page as the server rendered it (server.py, home_page.py); restored on every later visit. */
let HOME_HTML = '';

function showHome() {
  state.current = null;
  state.page = null;
  state.lastResult = null;
  document.body.classList.add('home');
  document.title = 'SK Stat — Free Agricultural Statistics: ANOVA, RBD, C.D.';
  $('#formCard').hidden = true;
  $('#out').hidden = true;
  openNav(false);
  const recent = state.modules.filter(m => store.get(draftKey(m.id)))
    .sort((a, b) => recentStamp(b.id) - recentStamp(a.id));
  const home = $('#home');
  const first = home.dataset.ssr === '1';           // the server's landing page is already on screen: keep it
  delete home.dataset.ssr;
  if (!first) home.innerHTML = HOME_HTML;
  document.documentElement.classList.toggle('has-drafts', recent.length > 0);
  if (recent.length) {
    $('#homeRecent', home).innerHTML = `<div class="mod-grid">${recent.slice(0, 6).map(moduleCard).join('')}</div>`;
  }
  home.hidden = false;
  if (!first) enter(home);
  revealOnScroll(home, first);
  startHero();
  buildNav($('#search').value);
  if (!first) window.scrollTo(0, 0);
}

/** '#section/<name>': every analysis of one section, as cards; the section opens in the menu too. */
function showSection(slug) {
  const g = [...new Set(state.modules.map(m => m.group))].find(x => groupSlug(x) === slug);
  if (!g) { showHome(); return; }
  state.current = null;
  state.lastResult = null;
  state.page = 'section:' + g;
  document.body.classList.remove('home');
  document.title = `${g} — SK Stat`;
  $('#formCard').hidden = true;
  $('#out').hidden = true;
  openNav(false);
  const expanded = new Set(store.get('opstat-expanded', []));
  expanded.add(g);
  store.set('opstat-expanded', [...expanded]);
  buildNav($('#search').value);
  const mods = state.modules.filter(m => m.group === g);
  const home = $('#home');
  home.hidden = false;
  home.innerHTML = `<section class="card sec-page">
      <p class="crumb">Section</p>
      <h2 class="sec-page-title"><span class="cat-ic">${icon(g)}</span>${esc(g)}</h2>
      <p class="desc">${esc(GROUP_DESC[g] || '')}</p>
      <div class="mod-grid">${mods.map(moduleCard).join('')}</div>
    </section>`;
  enter(home);
  window.scrollTo(0, 0);
}

/* ------------------------------------------------------------------ "Which test?" wizard */
/** The decision tree. A step has a question and options; an option leads to another step ('next') or to
 *  recommendations ('rec': [analysis id, why]). Ids missing from the catalogue are skipped at run time. */
const WIZARD = {
  start: { q: 'What are you comparing or studying?', opts: [
    { label: 'Treatment means from an experiment', hint: 'Field or lab trial with treatments, replications, blocks or plots', next: 'design' },
    { label: 'Relationship between characters', hint: 'Correlation, regression, path, clustering', next: 'rel' },
    { label: 'Genetic parameters and breeding', hint: 'Heritability, crosses, stability, divergence', next: 'gen' },
    { label: 'A single sample or two groups', hint: 'Simple tests on a few columns of numbers', next: 'small' },
    { label: 'Counts, proportions or survival', hint: 'Tables of counts, ratios, time to event, mortality', next: 'count' },
    { label: 'Dose-response', hint: 'Response to rising doses or amounts', next: 'dose' }] },
  design: { q: 'How was the experiment laid out?', opts: [
    { label: 'One factor, replications in blocks', hint: 'Randomised block design (RBD)', next: 'rbdmiss' },
    { label: 'One factor, no blocking', hint: 'Completely randomised design (CRD)', rec: [['crd', 'One treatment factor, units allocated completely at random.']] },
    { label: 'Blocks in two directions (rows and columns)', hint: 'Latin square', next: 'lsdmiss' },
    { label: 'Two or three factors, every combination', hint: 'Factorial experiment', rec: [['factorial', 'Main effects and interactions of 2 or 3 factors in a CRD or RBD.']] },
    { label: 'Main plots divided into sub-plots', hint: 'Split plot', next: 'splitq' },
    { label: 'Two factors in strips across the whole block', hint: 'Strip plot', rec: [['strip', 'Horizontal and vertical strips, each with its own error term.']] },
    { label: 'The same trial over years or locations', hint: 'Pooled analysis', rec: [
      ['pooled', 'Pools RBD trials over environments and tests the interaction with them.'],
      ['ammi', 'Splits the genotype x environment interaction and ranks stability.']] },
    { label: 'Checks replicated, new lines not', hint: 'Augmented design', rec: [['augmented', 'Adjusts unreplicated entries using the replicated checks (Federer).']] },
    { label: 'Many entries, each replication split into small blocks', hint: 'Alpha lattice, incomplete blocks', rec: [['lattice', 'Adjusts the means for the small blocks (REML) and compares the precision with RBD.']] },
    { label: 'Many characters from the same trial', hint: 'One sheet, one row per plot', rec: [
      ['multichar', 'Runs CRD or RBD ANOVA for every character at once.'],
      ['thesis', 'ANOVA, genetic parameters, correlations and path from one sheet.']] },
    { label: 'Planned questions about the treatments', hint: 'Against a control, groups of treatments, rising doses', rec: [
      ['dunnett', 'Compares every treatment with the control.'],
      ['contrasts', 'Tests the comparisons you planned, such as organic vs inorganic.'],
      ['trend', 'Linear, quadratic and cubic response to doses.']] },
    { label: 'A covariate was measured on every plot', hint: 'Plant stand, initial weight', rec: [['ancova', 'Compares treatment means adjusted for the covariate.']] },
    { label: 'The same plots measured several times', hint: 'Repeated measures', rec: [['repeated', 'Treatments, time and their interaction, with sphericity corrections.']] },
    { label: 'Ranks or scores, not measurements', hint: 'Data are not normally distributed', next: 'rankgrp' }] },
  rbdmiss: { q: 'Are any plots missing?', opts: [
    { label: 'No, all plots have a value', rec: [
      ['rbd', 'One factor in blocks: ANOVA with SE(m), SE(d), C.D. and C.V.'],
      ['multichar', 'The same for many characters pasted together.']] },
    { label: 'Yes, some plots are missing', rec: [['missrbd', 'Estimates the missing plots and corrects the ANOVA.']] }] },
  lsdmiss: { q: 'Are any plots missing?', opts: [
    { label: 'No, all plots have a value', rec: [['lsd', 'Row, column and treatment effects in a Latin square.']] },
    { label: 'Yes, some plots are missing', rec: [['misslsd', 'Estimates the missing plots in a Latin square and corrects the ANOVA.']] }] },
  splitq: { q: 'How many levels of splitting?', opts: [
    { label: 'Main plots and sub-plots', rec: [['split', 'Separate errors for main plots and sub-plots.']] },
    { label: 'Main, sub and sub-sub plots', rec: [['splitsplit', 'Three nested factors with three error terms.']] }] },
  rankgrp: { q: 'How are the groups related?', opts: [
    { label: 'Independent groups', hint: 'Different units in each treatment', rec: [['kruskal', 'Rank test for three or more independent groups.']] },
    { label: 'The same blocks or subjects under every treatment', rec: [['friedman', 'Rank test for treatments within blocks.']] }] },
  rel: { q: 'What do you want to know?', opts: [
    { label: 'How strongly characters go together', rec: [
      ['corr', 'Correlation matrix with p values.'],
      ['gcorr', 'Genotypic and phenotypic correlation from replicated data.']] },
    { label: 'Predict one character from others', rec: [['regression', 'Linear or multiple regression.']] },
    { label: 'Direct and indirect effects on yield', rec: [['path', 'Path coefficients from the correlation matrix.']] },
    { label: 'The link between two characters with the others held fixed', rec: [['pcorr', 'Partial correlation.']] },
    { label: 'Summarise many characters or group genotypes', rec: [
      ['pca', 'Principal components of many characters.'],
      ['d2', 'Mahalanobis D2 and Tocher clustering of genotypes.']] }] },
  gen: { q: 'What do you want to estimate?', opts: [
    { label: 'GCV, PCV, heritability and genetic advance', rec: [['genparam', 'Genetic parameters from a replicated trial.']] },
    { label: 'Combining ability of lines and testers', rec: [['lxt', 'Line x tester analysis.']] },
    { label: 'Combining ability in a diallel cross', rec: [['diallel', 'Griffing diallel analysis.']] },
    { label: 'Performance across environments', rec: [
      ['stability', 'Eberhart and Russell stability parameters.'],
      ['ammi', 'AMMI: interaction axes, biplots and the AMMI stability value.'],
      ['gge', 'GGE biplot: which genotype wins in which environments.']] },
    { label: 'Genetic divergence between genotypes', rec: [['d2', 'D2 statistic and Tocher clustering.']] },
    { label: 'Gene action from generation means', rec: [['gma', 'Generation mean analysis for scaling and epistasis.']] }] },
  small: { q: 'What type of data do you have?', opts: [
    { label: 'Measurements', hint: 'Roughly normal numbers such as yield or height', next: 'smallnum' },
    { label: 'Ranks, scores or skewed data', hint: 'No normal distribution assumed', next: 'smallrank' }] },
  smallnum: { q: 'What are you comparing?', opts: [
    { label: 'One sample against a fixed value', rec: [['t1', 'One-sample t-test against a given mean.']] },
    { label: 'Two independent groups', rec: [['t2', 'Two-sample t-test (Welch and pooled).']] },
    { label: 'The same units measured twice', rec: [['tpaired', 'Paired t-test on the differences.']] },
    { label: 'Three or more groups', rec: [['oneway', 'One-way ANOVA with multiple comparisons.']] },
    { label: 'Just describe the data or check outliers', rec: [
      ['descriptive', 'Mean, SD, SE, CV and more.'], ['grubbs', 'Grubbs test for a single outlier.']] }] },
  smallrank: { q: 'What are you comparing?', opts: [
    { label: 'Two independent groups', rec: [['mannwhitney', 'Rank-sum test for two independent groups.']] },
    { label: 'The same units measured twice', rec: [['wilcoxon', 'Signed-rank test for paired data.']] },
    { label: 'Three or more independent groups', rec: [['kruskal', 'Rank test for three or more groups.']] },
    { label: 'Three or more conditions on the same subjects', rec: [['friedman', 'Rank test for repeated measures or blocks.']] }] },
  count: { q: 'What kind of data?', opts: [
    { label: 'A 2 x 2 table with small counts', rec: [['fisher', 'Exact test, valid for small counts.']] },
    { label: 'A larger table of counts', rec: [['chisq', 'Chi-square test of independence.']] },
    { label: 'Observed counts against an expected ratio (e.g. 3:1)', rec: [['chigof', 'Chi-square goodness of fit.']] },
    { label: 'Time to an event, with censoring', rec: [['survival', 'Kaplan-Meier curves and log-rank test.']] },
    { label: 'Mortality at different doses (LD50, LC50)', rec: [['probit', 'Probit analysis with LD50 and LC50.']] }] },
  dose: { q: 'What do you need?', opts: [
    { label: 'A curve with an EC50', rec: [['doseresp', 'Four-parameter logistic dose-response fit.']] },
    { label: 'The lethal dose from mortality', rec: [['probit', 'Probit analysis for LD50 and LC50.']] },
    { label: 'The best fertiliser dose or a response surface', rec: [['rsm', 'Response surface with the optimum dose and economics.']] },
    { label: 'Compare a few dose groups', rec: [['oneway', 'One-way ANOVA with multiple comparisons.']] }] },
};

const wiz = { path: [] };   // [{ step, label }] answers so far
const wizStep = () => wiz.path.length ? wiz.path[wiz.path.length - 1].next : 'start';

function showWizard() {
  state.current = null;
  state.page = 'which-test';
  state.lastResult = null;
  document.body.classList.remove('home');
  document.title = 'Which test should I use? — SK Stat';
  $('#formCard').hidden = true;
  $('#out').hidden = true;
  openNav(false);
  buildNav($('#search').value);
  wiz.path = [];
  const home = $('#home');
  home.hidden = false;
  home.innerHTML = `<section class="card sec-page wizard" id="wizard"><p class="crumb">Guide</p>
    <h2 class="sec-page-title" id="wizTitle" tabindex="-1">Which test should I use?</h2>
    <div id="wizBody"></div></section>`;
  home.onclick = wizClick;
  renderWizard(false);
  enter(home);
  window.scrollTo(0, 0);
}

function wizClick(e) {
  const opt = e.target.closest('[data-wiz-opt]');
  if (opt) {
    const node = WIZARD[wizStep()], o = node.opts[+opt.dataset.wizOpt];
    wiz.path.push({ label: o.label, next: o.next, rec: o.rec });
    renderWizard(true);
  } else if (e.target.closest('[data-wiz-back]')) { wiz.path.pop(); renderWizard(true); }
  else if (e.target.closest('[data-wiz-reset]')) { wiz.path = []; renderWizard(true); }
}

function renderWizard(focus) {
  const body = $('#wizBody');
  if (!body) return;
  const last = wiz.path[wiz.path.length - 1];
  const crumbs = wiz.path.length ? `<p class="wiz-trail">${wiz.path.map(p => esc(p.label)).join(' › ')}</p>` : '';
  const back = wiz.path.length ? '<button type="button" class="btn ghost" data-wiz-back>← Back</button>' : '';
  const stepNo = `Step ${Math.min(wiz.path.length + 1, 3)}`;
  if (last && last.rec) {
    const recs = last.rec.filter(([id]) => state.modules.some(m => m.id === id));   // skip ids the catalogue lacks
    body.innerHTML = `${crumbs}<h3 id="wizHead" tabindex="-1">${recs.length > 1 ? 'Recommended analyses' : 'Recommended analysis'}</h3>
      <div class="wiz-recs">${recs.map(([id, why]) => {
        const m = state.modules.find(x => x.id === id);
        return `<a class="mod-card wiz-rec" href="#${esc(id)}"><span class="mod-ic">${icon(m.group)}</span>
          <span class="mod-txt"><b>${esc(m.name)}</b><small>${esc(why)}</small></span></a>`;
      }).join('') || '<p class="muted">No matching analysis is available.</p>'}</div>
      <div class="wiz-nav">${back}<button type="button" class="btn ghost" data-wiz-reset>Start over</button></div>`;
  } else {
    const node = WIZARD[wizStep()];
    body.innerHTML = `${crumbs}<p class="wiz-step">${stepNo}</p>
      <h3 id="wizHead" tabindex="-1">${esc(node.q)}</h3>
      <div class="wiz-opts" role="group" aria-labelledby="wizHead">${node.opts.map((o, i) =>
        `<button type="button" class="wiz-opt" data-wiz-opt="${i}"><b>${esc(o.label)}</b>${o.hint ? `<small>${esc(o.hint)}</small>` : ''}</button>`).join('')}</div>
      <div class="wiz-nav">${back}</div>`;
  }
  if (focus) $('#wizHead').focus({ preventScroll: false });
}

/* ------------------------------------------------------------------ example gallery */
/** An analysis has an example when any of its boxes carries a built-in default. */
const hasExample = m => m.group !== TEMPLATE_GROUP && m.fields.some(f => f.default);

function showExamples() {
  state.current = null;
  state.page = 'examples';
  state.lastResult = null;
  document.body.classList.remove('home');
  document.title = 'Example gallery — SK Stat';
  $('#formCard').hidden = true;
  $('#out').hidden = true;
  openNav(false);
  buildNav($('#search').value);
  const groups = [...new Set(state.modules.map(m => m.group))].filter(g => g !== TEMPLATE_GROUP);
  const home = $('#home');
  home.onclick = null;
  home.hidden = false;
  home.innerHTML = `<section class="card sec-page"><p class="crumb">Gallery</p>
    <h2 class="sec-page-title">Example gallery</h2>
    <p class="desc">Every analysis comes with a worked example. Open one to see the data layout and the finished tables, then replace the numbers with your own.</p>
    ${groups.map(g => {
      const mods = state.modules.filter(m => m.group === g && hasExample(m));
      return mods.length ? `<h3 class="ex-group">${esc(g)}</h3><div class="ex-grid">${mods.map(m => `
        <div class="ex-card"><b>${esc(m.name)}</b><small>${esc(m.desc.length > 110 ? m.desc.slice(0, 107) + '…' : m.desc)}</small>
          <a class="btn ghost" href="#${esc(m.id)}?example=1" aria-label="Open example: ${esc(m.name)}">Open example</a></div>`).join('')}</div>` : '';
    }).join('')}</section>`;
  enter(home);
  window.scrollTo(0, 0);
}

/** '#<id>?example=1': load the built-in example into the open analysis, run it, and clean the address bar. */
function openExample(id) {
  history.replaceState(null, '', '#' + id);
  const m = state.current;
  const kept = backupDraft(m);
  store.del(draftKey(m.id));
  resetForm(m);
  $('#draftSlot').innerHTML = '';
  run();
  if (kept) offerRestore(m);
}
/** Before a link or an example overwrites the user's inputs, keep them under a backup key and offer to bring them back. */
const backupKey = id => `opstat-draft-backup:${id}`;
function backupDraft(m) {
  const cur = store.get(draftKey(m.id));
  const d = defaults(m);
  if (!cur || typeof cur !== 'object' || Object.keys(cur).every(k => cur[k] === d[k])) return false;
  store.set(backupKey(m.id), cur);
  return true;
}
function offerRestore(m) {
  toast('Your previous inputs for this analysis were replaced.', {
    label: 'Restore my previous inputs', ms: 12000,
    run: () => {
      const prev = store.get(backupKey(m.id));
      if (!prev || !state.current || state.current.id !== m.id) return;
      setValues({ ...defaults(m), ...prev });
      $$('textarea', $('#formCard')).forEach(updateStatus);
      store.set(draftKey(m.id), prev);
      store.del(backupKey(m.id));
      $('#out').hidden = true;
      state.lastResult = null;
      state.lastFields = null;
      $('#draftSlot').innerHTML = '';
      showDraftPill();
    },
  });
}

/* ------------------------------------------------------------------ row-order preview (factorial, split, strip, split-split) */
/** Row order of the "combinations x replications" grid: the first factor changes slowest, the last fastest. */
const GRID_FACTORS = {
  factorial: () => ({ levels: (($('#f_levels') || {}).value || '').split(/[\s,;]+/).filter(Boolean).map(Number), names: ($('#f_names') || {}).value }),
  split: () => ({ levels: [+$('#f_a').value, +$('#f_b').value], names: $('#f_names').value }),
  strip: () => ({ levels: [+$('#f_a').value, +$('#f_b').value], names: $('#f_names').value }),
  splitsplit: () => ({ levels: [+$('#f_a').value, +$('#f_b').value, +$('#f_c').value], names: $('#f_names').value }),
};
let rowPreviewTimer = 0;
function queueRowPreview() {
  clearTimeout(rowPreviewTimer);
  rowPreviewTimer = setTimeout(updateRowPreview, 200);
}
function updateRowPreview() {
  const m = state.current;
  const ta = $('#f_data');
  if (!m || !ta || !GRID_FACTORS[m.id]) return;
  let box = $('#rowPreview');
  if (!box) {
    box = document.createElement('div');
    box.id = 'rowPreview';
    box.className = 'row-preview';
    box.setAttribute('aria-live', 'polite');
    ta.closest('.field').appendChild(box);
  }
  const lines = ta.value.replace(/\r/g, '').split('\n').filter(l => l.trim());
  if (!lines.length) { box.hidden = true; return; }
  box.hidden = false;
  const cells = l => (l.includes('\t') ? l.split('\t') : l.includes(',') ? l.split(',') : l.trim().split(/\s+/)).map(c => c.trim());
  if (cells(lines[0]).some(c => c && !NUM.test(c) && !/^(na|nan|\*|\.|-|\?)$/i.test(c))) {
    box.className = 'row-preview'; box.textContent = 'Read as a one-row-per-plot sheet: levels, order and names are taken from its columns.'; return;
  }
  const { levels, names } = GRID_FACTORS[m.id]();
  if (!levels.length || levels.some(n => !Number.isInteger(n) || n < 1)) {
    box.className = 'row-preview'; box.textContent = 'Enter the number of levels of each factor to see the row order.'; return;
  }
  const given = (names || '').split(',').map(s => s.trim()).filter(Boolean);
  const letters = levels.map((_, i) => String.fromCharCode(65 + i));
  const total = levels.reduce((a, b) => a * b, 1);
  const shown = Math.min(total, 6);
  const combo = k => {
    const idx = [];
    for (let i = levels.length - 1; i >= 0; i--) { idx[i] = k % levels[i] + 1; k = Math.floor(k / levels[i]); }
    return idx.map((v, i) => letters[i] + v).join(' ');
  };
  const order = Array.from({ length: shown }, (_, k) => `Row ${k + 1} = ${combo(k)}`).join(', ') + (total > shown ? ', …' : '');
  const legend = letters.map((l, i) => `${l} = ${given[i] || 'factor ' + l} (${levels[i]} levels)`).join(', ');
  const ok = lines.length === total;
  const example = ta.value === String(defaults(m)[ta.name] ?? '');   // still the example: a gentle note, not an error
  box.className = 'row-preview' + (ok ? '' : example ? ' warn soft' : ' warn');
  box.innerHTML = `<b>Row order:</b> ${esc(order)} <span class="muted">(first factor changes slowest)</span><br>
    <span class="muted">${esc(legend)}</span>
    ${ok ? '' : `<br><b>Check:</b> ${lines.length} row${lines.length === 1 ? '' : 's'} pasted, but ${levels.join(' × ')} = ${total} combinations are expected.${example ? ' <button type="button" class="link-btn" data-act="clear-all">Clear example</button>' : ''}`}`;
}

/** '#template': the standard data sheet — example, rules, columns per design and the downloads. */
async function showTemplate() {
  state.current = null;
  state.lastResult = null;
  state.page = 'template';
  document.body.classList.remove('home');          // a menu page: the menu stays visible
  document.title = 'Data template — SK Stat';
  $('#formCard').hidden = true;
  $('#out').hidden = true;
  openNav(false);
  buildNav($('#search').value);
  const home = $('#home');
  home.hidden = false;
  if (!state.templateInfo) {
    home.innerHTML = '<p class="muted">Loading the template…</p>';
    try { state.templateInfo = await (await fetch('/api/template/info')).json(); }
    catch (e) { home.innerHTML = `<div class="alert" role="alert">${ICON.alert}<div>Could not load the template. Check your connection and reload the page.</div></div>`; return; }
  }
  if (state.page !== 'template') return;              // the user moved on while it loaded
  const t = state.templateInfo;
  const rep = t.columns.findIndex(c => /^(rep|block|replica)/i.test(c));
  const kind = j => (j <= rep ? 'lab-col' : 'val-col');
  home.innerHTML = `
    <section class="card tpl-page">
      <p class="crumb">Data template</p>
      <h2>The standard data sheet</h2>
      <p class="desc">One sheet layout for the designs and the thesis set (genetic parameters, correlations, path, D², stability, pooled): <b>one row per plot</b>, the factor columns first, then a
        <b>Replication</b> column, then one column per character. This is the layout GraphPad Prism imports as
        "indexed" data; SK Stat turns a Prism grouped table into it for you.</p>
      <div class="tpl-actions">
        <a class="btn" href="/api/template" download>${ICON.template}Template with example (.xlsx)</a>
        <a class="btn ghost" href="/api/template?blank=1" download>Blank template (.xlsx)</a>
        <a class="btn ghost" href="#convert">Convert my data</a>
      </div>
      <h3>How it looks</h3>
      <p class="tpl-legend"><span><span class="sw lab-col"></span>Labels: factors and replication</span>
        <span><span class="sw val-col"></span>Characters: the measured values</span></p>
      <div class="tbl tpl-example" tabindex="0" role="region" aria-label="Example data sheet"><table>
        <thead><tr>${t.columns.map((c, j) => `<th scope="col" class="${kind(j)}">${esc(c)}</th>`).join('')}</tr></thead>
        <tbody>${t.rows.slice(0, 7).map(r => `<tr>${r.map((v, j) => `<td class="${kind(j)}">${esc(v)}</td>`).join('')}</tr>`).join('')}
          <tr><td colspan="${t.columns.length}" class="na">… ${t.rows.length - 7} more rows (2 nitrogen levels × 3 varieties × 3 replications)</td></tr></tbody>
      </table></div>
      ${t.table_layout ? `<h3>Or the usual table, one per character</h3>
      <p class="desc">Pasting into one analysis? The table layout works too: one table per character under its name,
        rows = treatment combinations (first factor changing slowest), columns = replications, and a blank line between
        characters. Do not put characters side by side. The downloaded template has this as its "Table layout" sheet.</p>
      <div class="tbl tpl-example" tabindex="0" role="region" aria-label="Example in table layout"><table><tbody>
        ${t.table_layout.map(r => r.length === 0 ? `<tr><td colspan="3" class="na">&nbsp;</td></tr>`
          : r.length === 1 ? `<tr><th scope="row" colspan="3" class="lab-col">${esc(r[0])}</th></tr>`
          : `<tr>${r.map(v => `<td class="val-col">${esc(v)}</td>`).join('')}</tr>`).join('')}
      </tbody></table></div>` : ''}
      <h3>How to fill it</h3>
      <ol class="tpl-rules">${t.rules.map(r => `<li>${esc(r)}</li>`).join('')}</ol>
      <h3>Which columns for which design</h3>
      <div class="tbl" tabindex="0" role="region" aria-label="Columns for each design"><table>
        <thead><tr><th scope="col">Design</th><th scope="col">Factor columns (in this order)</th>
          <th scope="col">Replication column holds</th><th scope="col">Analysis</th></tr></thead>
        <tbody>${t.designs.map(d => `<tr>${d.map(v => `<td>${esc(v)}</td>`).join('')}</tr>`).join('')}</tbody>
      </table></div>
    </section>`;
  enter(home);
  window.scrollTo(0, 0);
}

/* ---------- hero: a slowly turning 3D response surface (yield over two factors) with readouts ---------- */
const hexRgb = h => { const m = /^#?([0-9a-f]{6})$/i.exec(String(h).trim()); const n = m ? parseInt(m[1], 16) : 0x1d7a3f; return [n >> 16, (n >> 8) & 255, n & 255]; };
const mixRgb = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));

function startHero() {
  const cv = $('#heroCanvas');
  if (!cv) return;
  const ctx = cv.getContext('2d');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const N = 24;
  // yield response: a broad optimum, a second smaller rise, falling off at high doses
  const f = (x, y) => 0.62 * Math.exp(-((x - 0.22) ** 2 + (y + 0.12) ** 2) * 1.7)
    + 0.22 * Math.exp(-((x + 0.55) ** 2 + (y - 0.5) ** 2) * 3.2) - 0.06 * (x * x + y * y);
  let seed = 7;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const obs = Array.from({ length: 26 }, () => { const x = rnd() * 2 - 1, y = rnd() * 2 - 1; return [x, y, f(x, y) + (rnd() - 0.5) * 0.16]; });
  let colors = null, frame = 0, visible = true, raf = 0, W = 0, H = 0;
  const readColors = () => {
    const c = name => hexRgb(css(name));
    colors = { low: c('--mesh-low'), mid: c('--s1'), high: c('--mesh-high'), ink: c('--ink'), muted: c('--muted') };
  };
  const size = r => {                         // r: the ResizeObserver's content box, so no forced layout read
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    W = r.width; H = r.height;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  };
  let last = -1e9, started = false;           // the turning starts once the page has loaded (see go below)
  const loop = () => { if (started && !still && visible) raf = requestAnimationFrame(draw); };
  const draw = t => {
    if (!cv.isConnected) { cancelAnimationFrame(raf); return; }
    if (started && !still && t - last < 32) { loop(); return; }    // about 30 frames a second is plenty
    last = t;
    if (!W) { loop(); return; }                                    // not measured yet
    if (!colors || frame++ % 45 === 0) readColors();
    ctx.clearRect(0, 0, W, H);
    const az = still ? 0.75 : 0.6 + t * 0.00012, el = 0.92, s = Math.min(W, H) * 0.42, cx = W / 2, cy = H * 0.58;
    const ca = Math.cos(az), sa = Math.sin(az), ce = Math.cos(el), se = Math.sin(el);
    const P = (x, y, z) => {                     // rotate about the vertical axis, tilt, then perspective
      const xr = x * ca - y * sa, yr = x * sa + y * ca;
      const yv = yr * ce - z * 1.35 * se, depth = yr * se + z * 1.35 * ce;
      const k = 3.2 / (3.2 + yr * 0.9);
      return [cx + xr * s * k, cy + yv * s * k * 0.62, depth, yr];
    };
    const rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
    // floor grid
    ctx.lineWidth = 1;
    for (let i = 0; i <= 8; i++) {
      const u = -1 + i / 4;
      for (const [a0, b0, a1, b1] of [[u, -1, u, 1], [-1, u, 1, u]]) {
        const p = P(a0, b0, -0.32), q = P(a1, b1, -0.32);
        ctx.strokeStyle = rgba(colors.muted, 0.16);
        ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]); ctx.stroke();
      }
    }
    // surface wireframe, coloured by height, fainter at the back
    const pt = (i, j) => { const x = -1 + 2 * i / N, y = -1 + 2 * j / N, z = f(x, y); return [P(x, y, z), z]; };
    const grid = [];
    for (let i = 0; i <= N; i++) { grid.push([]); for (let j = 0; j <= N; j++) grid[i].push(pt(i, j)); }
    const seg = (A, B) => {
      const z = (A[1] + B[1]) / 2, tz = Math.max(0, Math.min(1, (z + 0.05) / 0.62));
      const col = tz < 0.55 ? mixRgb(colors.low, colors.mid, tz / 0.55) : mixRgb(colors.mid, colors.high, (tz - 0.55) / 0.45);
      const back = (A[0][3] + B[0][3]) / 2;
      ctx.strokeStyle = rgba(col, 0.25 + 0.55 * (1 - (back + 1) / 2));
      ctx.beginPath(); ctx.moveTo(A[0][0], A[0][1]); ctx.lineTo(B[0][0], B[0][1]); ctx.stroke();
    };
    ctx.lineWidth = 1.15;
    for (let i = 0; i <= N; i++) for (let j = 0; j < N; j++) { seg(grid[i][j], grid[i][j + 1]); seg(grid[j][i], grid[j + 1][i]); }
    // observations: stems from the floor and points, like plots measured in the field
    obs.forEach(([x, y, z]) => {
      const p = P(x, y, z), q = P(x, y, -0.32);
      ctx.strokeStyle = rgba(colors.muted, 0.22);
      ctx.beginPath(); ctx.moveTo(q[0], q[1]); ctx.lineTo(p[0], p[1]); ctx.stroke();
      ctx.fillStyle = rgba(colors.ink, 0.75);
      ctx.beginPath(); ctx.arc(p[0], p[1], 2.2, 0, 7); ctx.fill();
    });
    // the optimum glows
    const o = P(0.22, -0.12, f(0.22, -0.12)), pulse = still ? 1 : 1 + 0.25 * Math.sin(t / 420);
    const g = ctx.createRadialGradient(o[0], o[1], 0, o[0], o[1], 18 * pulse);
    g.addColorStop(0, rgba(colors.high, 0.95)); g.addColorStop(0.35, rgba(colors.high, 0.35)); g.addColorStop(1, rgba(colors.high, 0));
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(o[0], o[1], 18 * pulse, 0, 7); ctx.fill();
    ctx.fillStyle = rgba(colors.high, 1);
    ctx.beginPath(); ctx.arc(o[0], o[1], 3.4, 0, 7); ctx.fill();
    loop();
  };
  // a still first frame as soon as the canvas has a size; redraw on resize when not animating
  new ResizeObserver(([e]) => { size(e.contentRect); if (!started || still || !visible) draw(performance.now()); }).observe(cv);
  new IntersectionObserver(([e]) => {
    visible = e.isIntersecting;
    cancelAnimationFrame(raf);
    loop();
  }).observe(cv);
  const go = () => { started = true; cancelAnimationFrame(raf); loop(); };
  const idle = f => (window.requestIdleCallback ? requestIdleCallback(f, { timeout: 1500 }) : setTimeout(f, 200));
  if (document.readyState === 'complete') go();
  else window.addEventListener('load', () => idle(go), { once: true });
}

/* ------------------------------------------------------------------ search
 * One matcher for the home search and the menu: name, section, description, id and keywords (heritability, d2,
 * DMRT ...). Spelling variants are folded ('t-test' = 't test' = 'ttest', 'C.D.' = 'cd', 'D²' = 'd2'), every word of
 * the query must match, and a word of 5+ letters may be one letter off ('corelation'). */
const foldText = s => String(s).toLowerCase().replace(/²/g, '2').replace(/[×]/g, 'x').replace(/[.'’()]/g, '')
  .replace(/[-–—_/,:;]+/g, ' ').replace(/\s+/g, ' ').trim();
function editWithin(a, b, k) {
  if (Math.abs(a.length - b.length) > k) return false;
  let prev = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i++) {
    const cur = [i];
    for (let j = 1; j <= b.length; j++) cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    if (Math.min(...cur) > k) return false;
    prev = cur;
  }
  return prev[b.length] <= k;
}
const METHOD_WORDS = new Set(['ancova', 'manova', 'ammi', 'gge', 'blup', 'blue', 'reml', 'glmm', 'audpc']);
/** Nothing matches: say so, and offer to ask for the missing analysis with the words already filled in. */
const requestLink = q => `<button type="button" class="link-btn" data-request="${esc(q.trim().slice(0, 80))}">Ask us to add it</button>`;
function searchScore(m, q) {
  const fq = foldText(q);
  if (!fq) return 1;
  const hay = m._hay || (m._hay = foldText(`${m.name} ${m.group} ${m.desc} ${m.id} ${m.keywords || ''}`));
  const compactHay = m._compact || (m._compact = hay.replace(/ /g, ''));
  const words = m._words || (m._words = hay.split(' '));
  if (foldText(m.name).includes(fq)) return 4;
  if (hay.includes(fq) || compactHay.includes(fq.replace(/ /g, ''))) return 3;
  const toks = fq.split(' ').filter(t => t.length > 1 || fq.length === 1);
  if (toks.length && toks.every(t => hay.includes(t))) return 2;
  // a real method name one letter away from another ("ancova", "anova") is not a spelling mistake
  if (toks.some(t => METHOD_WORDS.has(t))) return 0;
  if (toks.length && toks.every(t => hay.includes(t) || (t.length >= 5 && words.some(w => editWithin(t, w, t.length >= 8 ? 2 : 1))))) return 1;
  return 0;
}
/** Modules matching q, best first (stable within a score). */
function searchModules(q, mods = state.modules) {
  return mods.map((m, i) => [m, searchScore(m, q), i]).filter(x => x[1] > 0)
    .sort((a, b) => b[1] - a[1] || a[2] - b[2]).map(x => x[0]);
}

function homeSearch(q) {
  const box = $('#homeResults');
  q = q.trim().toLowerCase();
  if (!q) { box.hidden = true; return; }
  const hits = searchModules(q).slice(0, 8);
  box.innerHTML = hits.length
    ? hits.map(m => `<a href="#${esc(m.id)}"><b>${esc(m.name)}</b><small>${esc(m.group)}</small></a>`).join('')
    : `<div class="empty-state sm">${mascot('worried')}<p>No analysis matches “${esc(q.slice(0, 60))}”. Try another word, <a href="#which-test">find which test to use</a>, or ${requestLink(q)}.</p></div>`;
  box.hidden = false;
}

function select(id, { push = true, restore = true } = {}) {
  const m = state.modules.find(x => x.id === id) || state.modules[0];
  state.current = m;
  state.page = null;
  document.body.classList.remove('home');
  $('#home').hidden = true;
  $('#formCard').hidden = false;
  enter($('#formCard'));
  if (push && hashId() !== m.id) history.pushState(null, '', '#' + m.id);   // Back returns to the previous page
  document.title = `${m.name} — SK Stat`;
  const big = m.fields.filter(f => f.type === 'textarea');
  const small = m.fields.filter(f => f.type !== 'textarea');
  touchRecent(m.id);
  const draft = store.get(draftKey(m.id));
  $('#formCard').innerHTML = `
    <p class="crumb">${esc(m.group)}</p>
    <h2>${esc(m.name)}</h2>
    <p class="desc">${esc(m.desc)}</p>
    ${m.help ? helpBox(m.help) : ''}
    <div id="draftSlot"></div>
    <div class="example-note" id="exampleNote" hidden>${ICON.example}<span><b>Example data.</b> Paste yours to replace it, or press ${esc(verb(m)[0])} to see how the results look.</span>
      <button type="button" class="mini" data-act="own-data">Start with my data</button></div>
    <form id="modForm" novalidate>
      ${big.map(fieldHTML).join('')}
      ${small.length ? `<div class="row">${small.map(fieldHTML).join('')}</div>` : ''}
      <div class="actions">
        <button type="submit" class="btn" id="runBtn">${ICON.play}<span>${esc(verb(m)[0])}</span></button>
        <span class="hint kbd-hint">or press <kbd>Ctrl</kbd> + <kbd>Enter</kbd></span>
      </div>
      <div id="err"></div>
      <p class="drafts-note">Your inputs are saved as a draft in this browser only. On a shared or lab computer, use
        <button type="button" class="link-btn" data-forget>Forget my data</button> when you finish.</p>
    </form>
    <input type="file" id="fileInput" aria-label="Upload data file" accept=".csv,.tsv,.txt,.tab,.dat,.xlsx,.xlsm,text/csv,text/plain" hidden>`;
  setValues(draft || defaults(m));
  if (draft) showDraftPill();
  $$('textarea', $('#formCard')).forEach(updateStatus);
  $('#out').hidden = true;
  state.lastResult = null;
  state.lastFields = null;
  state.writeup = null;
  if (restore) restoreLast(m);
  buildNav($('#search').value);
  openNav(false);
  const active = $('.nav-item.active');
  if (active) active.scrollIntoView({ block: 'nearest' });
  window.scrollTo(0, 0);                              // opened from a long page (home on a phone): start at the form
}

/* ------------------------------------------------------------------ hash routing, last result, share links */
/** '#rbd?s=...' -> 'rbd'. The part after '?' carries a shared analysis. */
function hashId() { return location.hash.slice(1).split('?')[0]; }
function hashParam(name) {
  const q = location.hash.slice(1).split('?')[1];
  return q ? new URLSearchParams(q).get(name) : null;
}
function hashShare() { return hashParam('s'); }

const LAST_PREFIX = 'opstat-last:';
const LAST_MAX = 1.5 * 1024 * 1024;
// Vercel accepts request bodies up to 4.5 MB and the file travels base64-encoded (4/3 larger): about 3 MB of file.
const UPLOAD_MAX = 3 * 1024 * 1024;
const BODY_MAX = 4.3 * 1024 * 1024;     // an analysis request, just under Vercel's 4.5 MB body limit
/** The last result of each analysis lives in sessionStorage (this tab only) and is shown again on return. */
function saveLast(m, res) {
  try {
    const text = JSON.stringify({ v: getValues(), r: res });
    if (text.length > LAST_MAX) { sessionStorage.removeItem(LAST_PREFIX + m.id); return; }
    sessionStorage.setItem(LAST_PREFIX + m.id, text);
  } catch (e) { /* storage full or blocked */ }
}
function restoreLast(m) {
  try {
    const raw = sessionStorage.getItem(LAST_PREFIX + m.id);
    if (!raw) return;
    const saved = JSON.parse(raw);
    if (JSON.stringify(saved.v) !== JSON.stringify(getValues()) || !saved.r || !Array.isArray(saved.r.sections)) return;
    state.lastResult = saved.r;
    state.lastFields = saved.v;
    render(saved.r, { scroll: false });
  } catch (e) { /* unreadable: show the empty form */ }
}
function wipeLast() {
  try { Object.keys(sessionStorage).filter(k => k.startsWith(LAST_PREFIX)).forEach(k => sessionStorage.removeItem(k)); } catch (e) { /* ignore */ }
}

const SHARE_MAX = 16000;
function b64urlEncode(bytes) {
  let bin = '';
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
function b64urlDecode(t) {
  const bin = atob(t.replace(/-/g, '+').replace(/_/g, '/'));
  return Uint8Array.from(bin, c => c.charCodeAt(0));
}
async function pipeBytes(bytes, transform, maxOut = 0) {
  const reader = new Blob([bytes]).stream().pipeThrough(transform).getReader();
  const chunks = [];
  let total = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    total += value.length;
    if (maxOut && total > maxOut) { try { await reader.cancel(); } catch (e) { /* ignore */ } throw new Error('too large'); }
    chunks.push(value);
  }
  const out = new Uint8Array(total);
  let at = 0;
  chunks.forEach(c => { out.set(c, at); at += c.length; });
  return out;
}
/** 'z' = deflate-raw + base64url, 'j' = plain JSON + base64url (browsers without CompressionStream). */
async function encodeShare(obj) {
  const raw = new TextEncoder().encode(JSON.stringify(obj));
  if (typeof CompressionStream === 'function') {
    try { return 'z' + b64urlEncode(await pipeBytes(raw, new CompressionStream('deflate-raw'))); } catch (e) { /* plain below */ }
  }
  return 'j' + b64urlEncode(raw);
}
const SHARE_OUT_MAX = 1024 * 1024;       // decoded payload cap: a crafted link must not inflate into memory
async function decodeShare(payload) {
  if (typeof payload !== 'string' || payload.length > SHARE_MAX + 4000) throw new Error('too large');
  const kind = payload[0], body = b64urlDecode(payload.slice(1));
  let raw;
  if (kind === 'z') raw = await pipeBytes(body, new DecompressionStream('deflate-raw'), SHARE_OUT_MAX);
  else if (kind === 'j') raw = body;
  else throw new Error('unknown format');
  const obj = JSON.parse(new TextDecoder().decode(raw));
  if (!obj || typeof obj !== 'object' || Array.isArray(obj)) throw new Error('bad payload');
  return obj;
}

/** A link that re-opens and re-runs the current analysis with these inputs, or null (toast shown) when too long. */
async function shareUrl() {
  const m = state.current;
  if (!m) return null;
  const d = defaults(m), vals = getValues(), changed = {};
  m.fields.forEach(f => { if (vals[f.name] !== String(d[f.name])) changed[f.name] = vals[f.name]; });
  const url = `${location.origin}${location.pathname}#${m.id}?s=${await encodeShare(changed)}`;
  if (url.length > SHARE_MAX) { toast('This data is too large to share as a link. Export the results instead.'); return null; }
  return url;
}

const SHARE_OK_KEY = 'opstat-share-ok';
let pendingShare = null;
/** Share links carry the data: say so once, before the first share. fn runs inside the Continue click, so it is
 *  still a user gesture (needed to open WhatsApp in a new tab and to copy or share the link). */
function confirmShareOnce(fn) {
  if (store.get(SHARE_OK_KEY)) { fn(); return; }
  pendingShare = fn;
  $('#shareDlg').showModal();
}

/** Send the result link to WhatsApp (app on phones, WhatsApp Web on computers) with a short message. */
async function shareWhatsApp(win) {
  const url = await shareUrl();
  if (!url) { win && win.close(); return; }
  const text = `${state.current.name} results, made free with SK Stat (no login). Open the link to see and re-run them: ${url}`;
  const wa = `https://wa.me/?text=${encodeURIComponent(text)}`;
  if (win) { win.opener = null; win.location.href = wa; } else window.open(wa, '_blank', 'noopener');
}

async function shareLink() {
  const m = state.current;
  const url = await shareUrl();
  if (!url) return;
  if (navigator.share && matchMedia('(pointer: coarse)').matches) {
    try { await navigator.share({ title: `${m.name} — SK Stat`, url }); return; }
    catch (e) { if (e && e.name === 'AbortError') return; /* otherwise copy instead */ }
  }
  try {
    await navigator.clipboard.writeText(url);
    toast('Link copied — anyone with it can re-run this analysis; the data travels inside the link');
  } catch (e) { toast('Could not copy the link — your browser blocked clipboard access'); }
}

/** Fill the open analysis from a share link, run it, and clear the payload from the address bar. */
async function openShared(id, payload) {
  history.replaceState(null, '', '#' + id);                   // a refresh must not re-run a stale share
  const m = state.current;
  let kept = false;
  try {
    const vals = await decodeShare(payload);
    const clean = {};
    m.fields.forEach(f => { if (typeof vals[f.name] === 'string' || typeof vals[f.name] === 'number') clean[f.name] = String(vals[f.name]); });
    kept = backupDraft(m);
    setValues({ ...defaults(m), ...clean });
    $$('textarea', $('#formCard')).forEach(updateStatus);
    saveDraft();
  } catch (e) {
    toast('That share link is damaged or incomplete, so it could not be opened.');
    return;
  }
  run();
  if (kept) offerRestore(m);
}

function defaults(m) { return Object.fromEntries(m.fields.map(f => [f.name, f.default ?? ''])); }
/** Empty every box; a drop-down goes back to its first-choice setting (it cannot be empty). */
function clearAll(m) {
  m.fields.forEach(f => {
    const el = $('#f_' + f.name);
    if (el) el.value = f.type === 'select' ? (f.default ?? f.options[0][0]) : '';
  });
  $$('select.native-select').forEach(syncPick);
  $$('textarea', $('#formCard')).forEach(updateStatus);
  $('#err').innerHTML = '';
  saveDraft();
}
/** Put every box back to its default without saving a draft. */
function resetForm(m) {
  setValues(defaults(m));
  $$('textarea', $('#formCard')).forEach(updateStatus);
}
function setValues(vals) {
  state.current.fields.forEach(f => {
    const el = $('#f_' + f.name);
    if (!el || vals[f.name] === undefined) return;
    // a stored choice that no longer exists (older version) leaves the drop-down on its default
    if (el.tagName === 'SELECT' && ![...el.options].some(o => o.value === String(vals[f.name]))) return;
    el.value = vals[f.name];
  });
  $$('select.native-select').forEach(syncPick);
}

/* ---------- drop-down picker: title, explanation and example for every choice ---------- */
function syncPick(sel) {
  const wrap = sel.closest('.pick-wrap');
  if (!wrap) return;
  const opt = sel.options[sel.selectedIndex];
  $('.pick-title', wrap).textContent = opt ? opt.text : '';
  $$('[role=option]', wrap).forEach(li => li.setAttribute('aria-selected', String(li.dataset.value === sel.value)));
}
function closePicks(except = null) {
  $$('.pick-list:not([hidden])').forEach(list => {
    if (list === except) return;
    list.hidden = true;
    const btn = $('#' + list.id.replace(/_list$/, '_pick'));
    if (btn) btn.setAttribute('aria-expanded', 'false');
  });
}
function openPick(btn) {
  const list = $('#' + btn.getAttribute('aria-controls'));
  closePicks(list);
  list.hidden = false;
  btn.setAttribute('aria-expanded', 'true');
  // keep the list on screen: shift it sideways if needed, and open it upwards when there is no room below
  list.style.left = '0px';
  list.classList.remove('up');
  let r = list.getBoundingClientRect();
  let shift = 0;
  if (r.right > window.innerWidth - 8) shift = window.innerWidth - 8 - r.right;
  if (r.left + shift < 8) shift = 8 - r.left;
  list.style.left = `${shift}px`;
  r = list.getBoundingClientRect();
  const above = btn.getBoundingClientRect().top - 8;
  if (r.bottom > window.innerHeight - 8 && above > window.innerHeight - r.top) list.classList.add('up');
  const cur = $('[aria-selected="true"]', list) || $('[role=option]', list);
  cur.focus();
  cur.scrollIntoView({ block: 'nearest' });
}
function choosePick(li) {
  const wrap = li.closest('.pick-wrap');
  const sel = $('select', wrap);
  sel.value = li.dataset.value;
  sel.dispatchEvent(new Event('change', { bubbles: true }));
  closePicks();
  $('.pick', wrap).focus();
}
function getValues() { return Object.fromEntries(state.current.fields.map(f => [f.name, $('#f_' + f.name).value])); }

/** Are the data boxes still exactly the example the form opens with? Options and names may have been changed. */
function isExample(vals, m = state.current) {
  const d = defaults(m), boxes = m.fields.filter(f => f.type === 'textarea' && String(d[f.name]).trim());
  const same = f => String(vals[f.name] ?? '').replace(/\r/g, '').trim() === String(d[f.name]).replace(/\r/g, '').trim();
  return boxes.length > 0 && boxes.every(same);
}
function showExampleNote() {
  const box = $('#exampleNote');
  if (box) box.hidden = !isExample(getValues());
}

function showDraftPill() {
  $('#draftSlot').innerHTML = `<div class="draft-pill">Your last inputs were restored.
    <button type="button" data-act="example-all">Reset to example</button></div>`;
}

let draftTimer;
function saveDraft() {
  clearTimeout(draftTimer);
  if (!state.current) return;                           // hiding the form fires a last change event
  const m = state.current, vals = getValues();          // read now: the form may belong to another page in 300 ms
  draftTimer = setTimeout(() => {
    const d = defaults(m);
    if (Object.keys(vals).every(k => vals[k] === d[k])) store.del(draftKey(m.id));
    else store.set(draftKey(m.id), vals);
  }, 300);
}

/** Live description of what was pasted, so layout mistakes show up before Analyse. */
function updateStatus(ta) {
  if (ta.id === 'f_data') queueRowPreview();
  showExampleNote();
  queueDataPreview(ta);
  const st = $('#' + ta.id + '_st');
  if (!st) return;
  const f = state.current.fields.find(x => 'f_' + x.name === ta.id);
  const text = ta.value.replace(/\r/g, '');
  st.classList.remove('bad');
  if (!text.trim()) { st.textContent = 'Empty — paste from Excel, upload a file, or drop one here. Typing? Separate values with Tab, a space or a comma (Esc, then Tab, leaves the box).'; return; }
  const lines = text.replace(/^\n+|\n+$/g, '').split('\n');
  const blocks = [], starts = [];                    // starts: the line each block begins on, however many blank lines part them
  let cur = [];
  lines.forEach((l, i) => {
    if (l.trim()) { if (!cur.length) starts.push(i); cur.push(l); } else if (cur.length) { blocks.push(cur); cur = []; }
  });
  if (cur.length) blocks.push(cur);
  const split = l => (l.includes('\t') ? l.split('\t') : l.includes(',') ? l.split(',') : l.trim().split(/\s+/));
  const rows = blocks.flat().map(split);
  alignColumns(ta, rows);
  const isNum = c => !c || NUM.test(c) || /^(na|nan|\*|\.|-|\?)$/i.test(c);
  // label text below the heading row: a sheet with label columns, which these modules read themselves
  // (a label column is mostly text; one stray word among numbers is a typo)
  const body = rows.slice(1), width = Math.max(0, ...body.map(r => r.length));
  const longSheet = state.current.long && Array.from({ length: width }, (_, j) => {
    const cells = body.map(r => (r[j] || '').trim()).filter(c => c && !/^(na|nan|\*|\.|-|\?)$/i.test(c));
    return cells.length && cells.filter(c => !NUM.test(c)).length > cells.length / 2;
  }).some(Boolean);
  if (longSheet) {
    st.textContent = `${rows.length} rows · headings / labels read from the sheet`;
    return;
  }
  // a heading row and a label column are allowed in every analysis (read as names); text elsewhere is a mistake
  let named = false;
  const shapes = [];
  for (const [bi, b] of blocks.entries()) {
    const br = b.map(split).map(r => r.map(c => c.trim()));
    const body = br.length > 1 ? br.slice(1) : br;
    const lab = Math.max(...br.map(r => r.length)) > 1 && body.some(r => r[0]) && body.every(r => !r[0] || !isNum(r[0]));
    const first = lab ? 1 : 0;
    const head = br.length > 1 && br[0].slice(first).some(c => !isNum(c));
    named = named || lab || head;
    if (!isLabelField(f) && !state.current.raw) {
      for (let i = head ? 1 : 0; i < br.length; i++) {
        const j = br[i].findIndex((c, k) => k >= first && !isNum(c));
        if (j >= 0) {
          st.classList.add('bad');
          st.textContent = `Cell ${colLetter(j + 1)}${starts[bi] + i + 1} contains “${br[i][j].slice(0, 24)}”, which is not a number. ` +
            'Only the first row and first column may hold headings and names.';
          return;
        }
      }
    }
    const data = br.slice(head ? 1 : 0).map(r => r.slice(first).filter(c => c !== '').length);
    shapes.push(...data);
  }
  const lo = Math.min(...shapes), hi = Math.max(...shapes), n = shapes.length;
  const shape = lo === hi ? `${n} rows × ${hi} columns of values` : `${n} rows, ${lo}–${hi} values per row`;
  st.textContent = (blocks.length > 1 ? `${blocks.length} blocks · ${shape} in total` : shape) +
    (named && !isLabelField(f) && !state.current.raw ? ' · headings / labels used as names (not counted)' : '');
  // 1, 2, 3 ... down the first column with no heading is read as data, but is usually a serial or treatment number
  const col = rows.map(r => (r[0] || '').trim());
  if (!named && !isLabelField(f) && !state.current.raw && f.name === 'data' && width > 2 && col.length > 2 && col.every((c, i) => c === String(i + 1))) {
    st.textContent += '. The first column counts 1, 2, 3 … and is read as measurements: if it only numbers the rows, delete it or add a heading row';
  }
}

/* ---------- preview: the first rows as SK Stat reads them, with the cells that need a look outlined ---------- */
const PREVIEW_ROWS = 5, PREVIEW_COLS = 8;
const splitCells = l => (l.includes('\t') ? l.split('\t') : l.includes(',') ? l.split(',') : l.trim().split(/\s+/)).map(c => c.trim());
const previewTimers = {};
function queueDataPreview(ta) {
  clearTimeout(previewTimers[ta.id]);
  previewTimers[ta.id] = setTimeout(() => { if (ta.isConnected && state.current) dataPreview(ta); }, 200);
}
/** The cell a status or error message names ("Cell C4"), as [row, column] from 0, or null. */
function namedCell(text) {
  const m = /\bcell ([A-Z]{1,3})(\d+)\b/i.exec(text || '');
  return m ? [+m[2] - 1, [...m[1].toUpperCase()].reduce((n, c) => n * 26 + c.charCodeAt(0) - 64, 0) - 1] : null;
}
function dataPreview(ta, message = '') {
  const st = $('#' + ta.id + '_st');
  if (!st) return;
  let box = $('#' + ta.id + '_pv');
  const text = ta.value.replace(/\r/g, '').replace(/^\n+|\s+$/g, '');
  const bad = namedCell(message) || (st.classList.contains('bad') ? namedCell(st.textContent) : null);
  if (!text || (isExample(getValues()) && !bad)) { if (box) box.remove(); return; }
  const lines = text.split('\n').map(l => (l.trim() ? splitCells(l) : null));
  const width = Math.max(...lines.map(r => (r ? r.length : 0)));
  const rows = lines.map((r, i) => i).filter(i => lines[i]).slice(0, PREVIEW_ROWS);
  if (bad && lines[bad[0]] && !rows.includes(bad[0])) rows.push(bad[0]);
  let cols = Array.from({ length: Math.min(width, PREVIEW_COLS) }, (_, j) => j);
  if (bad && bad[1] >= PREVIEW_COLS && bad[1] < width) cols = [...cols.slice(0, -1), bad[1]];
  if (!box) {
    box = document.createElement('details');
    box.id = ta.id + '_pv';
    box.className = 'data-preview';
    st.insertAdjacentElement('afterend', box);
  }
  const isOpen = box.open || !!bad;
  const blank = rows.some(i => cols.some(j => (lines[i][j] ?? '') === ''));
  const cell = (i, j) => {
    const v = lines[i][j] ?? '', wrong = bad && bad[0] === i && bad[1] === j;
    return `<td class="${wrong ? 'pv-bad' : v === '' ? 'pv-blank' : NUM.test(v) ? 'num' : ''}">${v === '' ? '<i>blank</i>' : esc(v.slice(0, 24))}</td>`;
  };
  const total = lines.filter(Boolean).length;
  box.innerHTML = `<summary>${bad ? `Check cell ${colLetter(bad[1] + 1)}${bad[0] + 1}` : 'See how the rows were read'}</summary>
    <div class="pv-scroll" tabindex="0" role="region" aria-label="Preview of the data"><table><thead><tr><th></th>${cols.map(j => `<th scope="col">${colLetter(j + 1)}</th>`).join('')}</tr></thead>
    <tbody>${rows.map(i => `<tr><th scope="row">${i + 1}</th>${cols.map(j => cell(i, j)).join('')}</tr>`).join('')}</tbody></table></div>
    <p class="small muted">${total} row${total === 1 ? '' : 's'} × ${width} column${width === 1 ? '' : 's'} pasted${total > rows.length || width > cols.length ? ', only some shown' : ''}.${blank ? ' Blank cells are outlined.' : ''}</p>`;
  box.open = isOpen;
}
/** An error from the server that names a cell: show that cell in the preview. */
function previewError(msg) {
  const areas = $$('#formCard textarea');
  // the server counts filled rows only, so with blank lines in the box its row numbers are not line numbers
  if (namedCell(msg) && areas.length === 1 && !/\n[ \t]*\n/.test(areas[0].value.replace(/\r/g, '').trim())) dataPreview(areas[0], msg);
}

const colLetter = n => { let s = ''; while (n > 0) { const r = (n - 1) % 26; s = String.fromCharCode(65 + r) + s; n = Math.floor((n - 1) / 26); } return s; };

/** Tab stops wide enough for the longest cell, so pasted columns line up under their headings. */
function alignColumns(ta, rows) {
  const longest = Math.max(0, ...rows.flat().map(c => c.trim().length));
  ta.style.tabSize = String(Math.min(30, Math.max(8, longest + 2)));
}

/** Up to the first full stop that ends a sentence: outside brackets, before a capital, so "(e.g. Before …)",
 *  "T1, T2 ..." and "one row per plot: block, entry" are never cut in the middle. */
function firstSentence(text) {
  let depth = 0;
  for (let i = 0; i < text.length; i++) {
    if (text[i] === '(') depth++;
    else if (text[i] === ')') depth = Math.max(0, depth - 1);
    else if (text[i] === '.' && !depth && text[i - 1] !== '.' && /^\s+[A-Z]/.test(text.slice(i + 1))) return text.slice(0, i + 1);
  }
  return text;
}

/** "How to arrange your data": the first sentence always shows, the rest opens on request. */
function helpBox(help) {
  const first = firstSentence(help);
  const rest = first === help ? '' : help.slice(first.length).trim();
  return `<div class="help">${ICON.info}<div><b>How to arrange your data:</b> ${esc(first)}${rest
    ? ` <details class="help-more"><summary>More layouts</summary>${esc(rest)}</details>` : ''}</div></div>`;
}

/** A results table wider than its card gets a "swipe for more columns" line (the edge shade alone is easy to miss). */
function markScrollTables(root) {
  requestAnimationFrame(() => $$('.tbl', root).forEach(t => {
    const more = t.scrollWidth > t.clientWidth + 4;
    const cue = t.previousElementSibling && t.previousElementSibling.classList.contains('scroll-cue') ? t.previousElementSibling : null;
    if (more && !cue) t.insertAdjacentHTML('beforebegin', '<p class="scroll-cue">Swipe the table sideways for more columns →</p>');
    else if (!more && cue) cue.remove();
  }));
}

/** Results that no longer match the inputs are dimmed with a note, until the next run replaces them. */
function markStale() {
  const out = $('#out');
  if (!out || out.hidden || !state.lastResult || out.classList.contains('stale')) return;
  out.classList.add('stale');
  out.insertAdjacentHTML('afterbegin', `<div class="stale-banner" role="status">${ICON.info}<span>The inputs have
    changed since these results were made. Press <b>${esc(verb(state.current)[0])}</b> to update them.</span></div>`);
}

/* ------------------------------------------------------------------ run */
async function run() {
  if (state.running) return;
  $('#toast').hidden = true;
  clearTimeout(toastTimer);
  const btn = $('#runBtn');
  const err = $('#err');
  err.innerHTML = '';
  state.running = true;
  touchRecent(state.current.id);
  btn.disabled = true;
  btn.innerHTML = `<span>${esc(verb(state.current)[1])}</span>`;
  const loaderTimer = setTimeout(() => { err.innerHTML = sproutLoader(verb(state.current)[1]); }, 150);   // quick runs never flash it
  try {
    const values = getValues();
    const body = JSON.stringify({ fields: values });
    if (new Blob([body]).size > BODY_MAX) {                  // Vercel refuses bodies over 4.5 MB with a bare 413
      const msg = 'This data is too large to analyse in one go (more than about 4 MB of text). Split it into parts, '
        + 'or remove columns you do not need.';
      state.lastError = { msg, status: 413, requestId: '', action: null, moduleId: state.current.id };
      err.innerHTML = errorBox(msg, state.lastError);
      return;
    }
    const r = await fetch('/api/analyze/' + encodeURIComponent(state.current.id), {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body,
    });
    let j;
    try { j = await r.json(); } catch (e) { j = {}; }
    if (!r.ok) {
      const msg = httpErrorMessage(r.status, j).replace(/^Input problem:\s*/, '');
      state.lastError = { msg, status: r.status, requestId: j.request_id || '', action: j.action || null, moduleId: state.current.id };
      err.innerHTML = errorBox(msg, state.lastError);
      previewError(msg);
      $('.alert', err).focus();
      announce(`Analysis failed: ${msg.replace(/\.+$/, '')}.`);
      return;
    }
    state.lastFields = values;
    state.lastResult = j;
    render(j);
    maybeSparkle();
    saveLast(state.current, j);
    announce(`Results ready: ${j.title || state.current.id}.`);
  } catch (e) {
    state.lastError = { msg: NET_ERROR, status: 0, requestId: '', action: null, moduleId: state.current.id };
    err.innerHTML = errorBox(NET_ERROR, state.lastError);
    announce('Analysis failed: could not reach SK Stat.');
  } finally {
    clearTimeout(loaderTimer);
    $('.run-loader', err)?.remove();
    state.running = false;
    btn.disabled = false;
    btn.innerHTML = `${ICON.play}<span>${esc(verb(state.current)[0])}</span>`;
  }
}

/** A failed analysis: what went wrong, and where to get help with the layout when that is the problem. */
function errorBox(msg, info = {}) {
  const layout = /layout|rows|columns|row \d|cell [a-z]+\d|not a number|heading|label|levels|replicat|blocks?\b/i.test(msg);
  const hint = layout ? `<p class="alert-hint">Not sure how to arrange the data? See the
      <a href="#template">data template</a> or use <a href="#convert">Convert data to template</a>.</p>` : '';
  const buttons = errorButtons(info);
  return `<div class="alert" role="alert" tabindex="-1">${mascot('worried', 'in-alert')}<div><b class="alert-title">Couldn't ${verb(state.current)[2]} this data</b>
    <p>${esc(msg)}</p>${hint}<div class="alert-actions">${buttons}</div></div></div>`;
}

const NET_ERROR = "Couldn't reach SK Stat. Check your connection and try again.";
/** Plain-words message for a failed request; never the raw status line. */
function httpErrorMessage(status, j) {
  if (status === 413) return 'This data or file is too large to send (about 3 MB for a file, 4 MB of pasted text). Split it into smaller parts.';
  if (status === 502 || status === 503 || status === 504) return 'The server took too long. Please try again in a moment.';
  return String((j && j.detail) || 'Something went wrong. Please try again.');
}

/** Buttons under an error: re-run, the follow-up analysis the server suggested, and report. */
function errorButtons(info) {
  let b = !info.status || info.status >= 500 ? '<button type="button" class="mini" data-err="retry">Retry</button>' : '';
  if (info.action && info.action.module) b += `<button type="button" class="mini" data-err="action">${esc(info.action.label || 'Open')}</button>`;
  if (!info.status || info.status >= 500) b += '<button type="button" class="mini" data-err="report">Report this</button>';
  return b;
}

const MISSING_CARRY = { rbd: 'missrbd', lsd: 'misslsd' };   // analysis -> missing-plot analysis with the same layout
function errorAction() {
  const e = state.lastError;
  if (!e || !e.action) return;
  const from = state.current, vals = getValues();
  select(e.action.module);
  // carry the boxes the two analyses share (same name, same layout) into the missing-plot analysis
  if (from && MISSING_CARRY[from.id] === e.action.module) {
    const carry = {};
    state.current.fields.forEach(f => { if (f.type !== 'select' && vals[f.name] !== undefined) carry[f.name] = vals[f.name]; });
    setValues(carry);
    $$('textarea', $('#formCard')).forEach(updateStatus);
    saveDraft();
  }
}

/** One-click fixes under a failed assumption check: a transformation, or the non-parametric test for the layout. */
const FIX_NONPAR = { crd: 'kruskal', rbd: 'friedman' };   // same boxes and layout, so the data carries over
const NO_NONPAR = ['split', 'strip', 'splitsplit', 'pooled'];   // several error terms: no rank test here fits the layout
function fixButtons(sec) {
  if (!String(sec.heading).endsWith('Assumption checks')) return '';
  const vi = sec.columns.indexOf('Verdict');
  if (vi < 0 || !sec.rows.some(r => r[vi] === 'Check')) return '';
  const id = (state.current || {}).id;
  // the transformed values come back as one block, and a pooled analysis needs its empty rows between environments
  const transform = id !== 'pooled', nonpar = !NO_NONPAR.includes(id);
  if (!transform && !nonpar) return '';
  return `<div class="alert-actions assume-fix"><span class="muted small">A check failed. You could:</span>
    ${transform ? '<button type="button" class="mini" data-act="fix-transform">Try a transformation</button>' : ''}
    ${nonpar ? '<button type="button" class="mini" data-act="fix-nonpar">Use a non-parametric test</button>' : ''}</div>`;
}
function carryTo(target, from, vals) {
  select(target);
  const carry = {};
  state.current.fields.forEach(f => {
    if (f.type !== 'select' && vals[f.name] !== undefined && from.fields.some(g => g.name === f.name)) carry[f.name] = vals[f.name];
  });
  setValues(carry);
  $$('textarea', $('#formCard')).forEach(updateStatus);
  saveDraft();
}
function assumptionFix(kind) {
  const from = state.current, vals = getValues();
  if (!from) return;
  if (kind === 'transform') {
    carryTo('transform', from, vals);
    toast('Pick a transformation and run it, then analyse the transformed values with the same design.');
  } else if (FIX_NONPAR[from.id]) {
    carryTo(FIX_NONPAR[from.id], from, vals);
  } else {
    select('kruskal');
    toast('Arrange the data with one column per treatment (Kruskal-Wallis), or one row per treatment and one column per block (Friedman, for a block design).');
  }
}

function reportError() {
  const e = state.lastError || {};
  openFeedback('bug', `Analysis: ${e.moduleId || (state.current && state.current.id) || ''}\nError: ${e.msg || ''}\n${e.requestId ? `Reference: ${e.requestId}\n` : ''}\nWhat I was doing: `);
}

/** Words for the run button: [label, while running, verb]; most modules analyse, the converter converts. */
const verb = m => (m && m.action) || ['Analyse', 'Analysing…', 'analyse'];

/* ------------------------------------------------------------------ results */
/* Significance stars: ** = 1% level, * = 5% level; *** and **** mark the 0.1% and 0.01% levels */
const STAR_TEXT = {
  '****': 'Significant at the 0.01% level (P ≤ 0.0001)',
  '***': 'Significant at the 0.1% level (P ≤ 0.001)',
  '**': 'Significant at the 1% level (p < 0.01)',
  '*': 'Significant at the 5% level (p < 0.05)',
};
function starTip(v) {
  const s = String(v).trim();
  const m = s.match(/(\*{1,4})$/);
  if (m) return STAR_TEXT[m[1]];
  return /^ns$/i.test(s) ? 'Not significant (p ≥ 0.05)' : '';
}
/** A one-line key under any table that uses stars, listing only the levels that appear. */
/** One-line key under a table with p values: how to read them at the 5% and 1% levels. */
function sigKey(sec) {
  const cols = sec.columns.map((c, j) => (isPColumn(c) ? j : -1)).filter(j => j >= 0);
  if (!cols.length || !sec.rows.some(r => cols.some(j => r[j] !== '' && r[j] !== undefined))) return '';
  return '<p class="sig-key">p < 0.05: significant at 5% · p < 0.01: significant at 1% · <b>bold</b> p values are significant</p>';
}

const isPColumn = col => String(col).trim() !== 'P' && /^(p|p value)$|^(p-value|p value|p \(|adjusted p)/i.test(String(col).trim());

function cellClass(col, v) {
  const s = String(v);
  if (isPColumn(col) && s !== '') {                // p values: strong below 0.01, normal below 0.05, muted otherwise
    const p = s.startsWith('<') ? 0 : Number(s);
    if (!Number.isFinite(p)) return '';
    return p < 0.01 ? 'pval sig2' : p < 0.05 ? 'pval sig1' : 'pval ns';
  }
  if (/^(sig|summary)/i.test(col)) {           // ** / * / NS, and **** … ns in the advanced analyses
    if (/^\*{2,4}$/.test(s)) return 'mark sig2';
    if (s === '*') return 'mark sig1';
    return /^ns$/i.test(s) ? 'mark ns' : 'mark';
  }
  if (/^significant\?$/i.test(col)) return 'mark';
  if (/^group$/i.test(col) && /^[a-z]{1,8}$/.test(s)) return 'grp';      // letter groupings only
  if (s === 'NA') return 'na';
  if (s === 'NS' && /^C\.D\./.test(col)) return 'mark ns';                  // the effect's F test is not significant
  return '';
}

/** Mean-comparison tables (with Mean and Group columns) get a column chart with the letters. The returned array of
 *  bars carries `.meta`: the value-axis title, whether SE(m) error bars are available, and, for interaction tables,
 *  the first factor (groups of bars) and the second factor (colour). Every number comes straight from the tables. */
function chartItems(sec) {
  const mi = sec.columns.findIndex(c => c === 'Mean');
  const gi = sec.columns.findIndex(c => c === 'Group');
  // a mean-comparison table: Group comes after Mean and holds letter groupings (a, ab, bc ...)
  if (mi < 1 || gi <= mi || sec.rows.length < 2 || sec.rows.length > 40) return null;
  // a dash in every row: the F test is not significant, so the bars carry no letters
  const plain = sec.rows.every(r => String(r[gi]) === '—');
  if (!plain && !sec.rows.every(r => /^[A-Za-z\d]{1,16}$/.test(String(r[gi])))) return null;
  const items = sec.rows.map(r => ({ label: r.slice(0, mi).join(' · '), v: Number(r[mi]), g: plain ? '' : String(r[gi]), parts: r.slice(0, mi).map(String) }));
  if (items.some(x => !Number.isFinite(x.v))) return null;
  const secs = (state.lastResult && state.lastResult.sections) || [];
  const cm = /^(?:\d+\.\s*)?(?:.*—\s*)?([^:—]+?):\s*mean comparison/i.exec(sec.heading || '');
  const meta = { ylabel: cm ? cm[1].trim() : 'Mean', se: false, groups: null, series: null };
  attachSE(sec, items, secs, meta);
  attachNesting(sec, items, secs, mi, meta);
  items.meta = meta;
  return items;
}

const reEsc = s => String(s).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/** In a multi-character result every table heading starts with its character ("Yield: Treatment means"). Returns
 *  [character, heading without it]; the character is '' for single-character results. */
function splitChar(heading) {
  const h = String(heading || ''), tabs = (state.lastResult && state.lastResult.tabs) || [];
  const ch = tabs.length > 1 ? tabs.find(c => h.startsWith(c + ': ')) : undefined;
  return ch === undefined ? ['', h] : [ch, h.slice(ch.length + 2)];
}
/** The tables of the result that belong to the same character as `sec`. */
const sameChar = (sec, secs) => secs.filter(t => t.type === 'table' && splitChar(t.heading)[0] === splitChar(sec.heading)[0]);

/** SE(m) for each bar, exactly as the engine reports it: a per-treatment SE(m) column, or the matching row of the
 *  "SE and C.D." table of the same character. When the match is not certain no error bars are drawn. */
function attachSE(sec, items, secs, meta) {
  const set = vals => {
    if (vals.length !== items.length || vals.some(v => !(Number.isFinite(v) && v >= 0))) return false;
    items.forEach((x, i) => { x.se = vals[i]; });
    meta.se = true;
    return true;
  };
  const mine = sameChar(sec, secs);
  const per = mine.find(t => t !== sec && t.columns[0] === sec.columns[0] && t.columns.includes('SE(m)') && t.columns.includes('Mean'));
  if (per) {
    const k = per.columns.indexOf('SE(m)'), by = new Map(per.rows.map(r => [String(r[0]), Number(r[k])]));
    if (set(items.map(x => (by.has(x.parts[0]) ? by.get(x.parts[0]) : NaN)))) return;
  }
  const t = mine.find(u => u.columns[0] === 'Comparison' && /^SE\(m\)/.test(u.columns[1] || ''));
  if (!t) return;
  const head = splitChar(sec.heading)[1], h = head.replace(/^.*?—\s*/, '');
  const base = r => String(r[0]).replace(/\s*\(.*\)\s*$/, '').replace(/\s+means$/i, '').trim();
  let row = null;
  if (t.rows.length === 1) row = t.rows[0];
  else if (/\bwithin\b/i.test(h)) {
    const parts = h.split(/\s+within\s+/i), f = parts[0].trim().toLowerCase();
    // "C within each A x B (Error c)" is the engine's "C at same A x B" row; try that exact row first
    const rest = (parts[1] || '').replace(/\s*\(.*\)\s*$/, '').replace(/^each\s+/i, '').trim().toLowerCase();
    const exact = t.rows.filter(r => String(r[0]).trim().toLowerCase() === `${f} at same ${rest}`);
    if (exact.length === 1) row = exact[0];
    else {
      const c = t.rows.filter(r => String(r[0]).toLowerCase().startsWith(f) && /same|each|different/i.test(r[0]));
      if (c.length === 1) row = c[0];
    }
  } else {
    const c = t.rows.filter(r => !/same|within|each|different/i.test(r[0]) && new RegExp('(^|\\W)' + reEsc(base(r)) + '(\\W|$)', 'i').test(h))
      .sort((a, b) => base(b).length - base(a).length);
    if (c.length) row = c[0];
    else if (/^mean comparison/i.test(head)) {          // pooled RBD: "Treatments (pooled, vs T x E)"
      const tr = t.rows.filter(r => /^treatments?$/i.test(base(r)));
      if (tr.length === 1) row = tr[0];
    }
  }
  if (row) set(items.map(() => Number(row[1])));
}

const natural = (a, b) => String(a).localeCompare(String(b), undefined, { numeric: true });
/** Interaction tables: bars grouped by the first factor, coloured by the second. */
function attachNesting(sec, items, secs, mi, meta) {
  let names = null;
  if (mi >= 2) {
    items.forEach(x => { x.grp = x.parts[0]; x.ser = x.parts.slice(1).join(' · '); });
    names = [sec.columns[0], sec.columns.slice(1, mi).join(' · ')];
  } else if (/^combination$/i.test(sec.columns[0])) {
    // the two-way table of the same factor pair (and character) as the chart: "N x K (combination means)" <-> "Two-way means N x K"
    const pair = splitChar(sec.heading)[1].replace(/^.*?—\s*/, '').replace(/\s*\(combination means\)\s*$/i, '').trim().toLowerCase();
    const cand = sameChar(sec, secs).filter(t => /\\/.test(t.columns[0]) && /^Two-way means\s/i.test(splitChar(t.heading)[1])
      && splitChar(t.heading)[1].replace(/^Two-way means\s+/i, '').trim().toLowerCase() === pair);
    const tw = cand.length === 1 ? cand[0] : null;
    if (!tw) return;
    const lab = new Map();
    tw.rows.forEach(r => tw.columns.slice(1).forEach(c => lab.set(`${r[0]} ${c}`, { grp: String(r[0]), ser: String(c) })));
    if (!items.every(x => lab.has(x.label))) return;
    items.forEach(x => Object.assign(x, lab.get(x.label)));
    names = tw.columns[0].split('\\').map(s => s.trim());
  }
  if (!names) return;
  const groups = [...new Set(items.map(x => x.grp))].sort(natural), series = [...new Set(items.map(x => x.ser))].sort(natural);
  if (groups.length < 2 || series.length < 2 || series.length > palette().length) return;   // one colour per series: more than the palette holds stays a single series
  Object.assign(meta, { groups, series, gname: names[0], sname: names[1] });
}

/** A theme colour as an opaque rgb() string (blended over the page), so exported files do not depend on CSS. */
function solid(name) {
  const x = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  x.canvas.width = x.canvas.height = 1;
  x.fillStyle = css('--surface'); x.fillRect(0, 0, 1, 1);
  x.fillStyle = css(name); x.fillRect(0, 0, 1, 1);
  const d = x.getImageData(0, 0, 1, 1).data;
  return `rgb(${d[0]},${d[1]},${d[2]})`;
}

/** Column chart at the real container width (text stays legible on phones; many bars widen it and the figure scrolls). */
function chartSVG(items, W) {
  const meta = items.meta || {}, nested = !!(meta.groups && meta.series);
  const ink = css('--ink'), muted = css('--muted'), grid = css('--line'), bar = css('--chart-bar'), pal = palette();
  const halo = css('--surface'), pill = solid('--sig-bg'), pillTx = css('--sig'), pillLn = css('--brand');
  const G = nested ? meta.groups.length : items.length, S = nested ? meta.series.length : 1;
  const m = { l: 62, r: 14, t: 26, b: 34 };
  const Wd = Math.max(W, m.l + m.r + (nested ? G * (S * 24 + 18) : G * 30));
  const inner = Wd - m.l - m.r;
  // legend rows (interaction charts)
  let legend = '', legRows = 0;
  if (nested) {
    let x = m.l, y = 6;
    legend += `<text x="${x}" y="${y + 10}" font-size="11.5" font-weight="700" fill="${ink}">${esc(meta.sname)}:</text>`;
    x += String(meta.sname).length * 7 + 18;
    meta.series.forEach((n, k) => {
      const w = 22 + Math.min(String(n).length, 18) * 6.8;
      if (x + w > W - m.r && x > m.l) { x = m.l; y += 20; }
      legend += `<rect x="${x}" y="${y}" width="11" height="11" rx="2.5" fill="${pal[k % pal.length]}"/>
        <text x="${x + 16}" y="${y + 10}" font-size="11.5" fill="${ink}">${esc(String(n).slice(0, 18))}</text>`;
      x += w;
    });
    legRows = Math.round((y - 6) / 20) + 1;
    m.t += legRows * 20;
  }
  const slot = inner / G;
  const barW = nested ? Math.min(46, slot * 0.8 / S) : Math.min(76, slot * 0.64);
  const gcx = g => m.l + slot * (g + 0.5);
  const names = nested ? meta.groups : items.map(x => x.label);
  const xl = xLabels(names, gcx, 0, Wd, ink);
  const narrow = W < 560, xTitle = nested ? 18 : 0, cap = meta.se ? (narrow ? 30 : 16) : 0;   // the footnote takes two lines on a phone
  m.b = 34 + xl.extra + xTitle + cap;
  const H = 300 + legRows * 20 + xl.extra + xTitle + cap;
  const lo = Math.min(0, ...items.map(x => x.v - (x.se || 0))), hi = Math.max(0, ...items.map(x => x.v + (x.se || 0)));
  const f = frame(Wd, H, m, lo, hi + (hi - lo) * 0.1, meta.ylabel || 'Mean', ink, muted, grid);
  const zero = f.sy(0);
  let body = f.y0 < 0 ? `<line x1="${m.l}" x2="${Wd - m.r}" y1="${zero}" y2="${zero}" stroke="${ink}" stroke-width="1"/>` : '';
  items.forEach((x, i) => {
    let cx, bw = barW, col = bar;
    if (nested) {
      const s = meta.series.indexOf(x.ser), g = meta.groups.indexOf(x.grp);
      bw = barW; cx = gcx(g) - (S * bw) / 2 + (s + 0.5) * bw; col = pal[s % pal.length];
    } else cx = gcx(i);
    const top = f.sy(x.v), w = Math.max(bw - (nested ? 2 : 0), 2);
    const topV = Math.max(x.v + (x.se || 0), x.v, 0), by = f.sy(topV);
    const bwid = Math.max(16, String(x.g).length * 7 + 10), bh = 16;
    let whisk = '';
    if (x.se) {
      const e1 = f.sy(x.v + x.se), e2 = f.sy(x.v - x.se), cap2 = Math.min(8, w / 3);
      // two-tone whisker: a page-coloured halo under an ink core, so it stands out on the bar and on the page in both themes
      const wl = (st, sw) => `<line x1="${cx}" x2="${cx}" y1="${e1}" y2="${e2}" stroke="${st}" stroke-width="${sw}" stroke-linecap="round"/>
        <line x1="${cx - cap2}" x2="${cx + cap2}" y1="${e1}" y2="${e1}" stroke="${st}" stroke-width="${sw}" stroke-linecap="round"/>
        <line x1="${cx - cap2}" x2="${cx + cap2}" y1="${e2}" y2="${e2}" stroke="${st}" stroke-width="${sw}" stroke-linecap="round"/>`;
      whisk = `<g class="whisker" data-se="${x.se}" data-len="${+Math.abs(e2 - e1).toFixed(3)}">${wl(halo, 3.6)}${wl(ink, 1.4)}</g>`;
    }
    body += `<g><title>${esc(x.label)}\nMean: ${esc(x.v)}${x.se ? `\n± SE(m): ${esc(x.se)}` : ''}\n${x.g ? `Group: ${esc(x.g)} (means sharing a letter do not differ at 5%)` : 'F test not significant: means not separated'}</title>
      <rect class="gbar" style="--i:${i}" x="${cx - w / 2}" y="${Math.min(top, zero)}" width="${w}" height="${Math.max(Math.abs(zero - top), 1)}" rx="4" fill="${col}" fill-opacity="${nested ? 0.9 : 0.85}"></rect>
      <g class="gpt" style="--i:${i}">${whisk}${x.g ? `<rect x="${cx - bwid / 2}" y="${by - 6 - bh}" width="${bwid}" height="${bh}" rx="${bh / 2}" fill="${pill}" stroke="${pillLn}" stroke-width="0.8"></rect>
      <text x="${cx}" y="${by - 6 - bh / 2 + 4}" text-anchor="middle" font-size="11.5" font-weight="700" fill="${pillTx}">${esc(x.g)}</text>` : ''}</g></g>`;
  });
  const base = H - m.b;
  const lab = names.map((n, k) => {
    const c = gcx(k);
    return xl.extra
      ? `<text transform="translate(${c} ${base + 12}) rotate(-35)" text-anchor="end" font-size="11" fill="${ink}">${esc(String(n).slice(0, 24))}</text>`
      : `<text x="${c}" y="${base + 16}" text-anchor="middle" font-size="11" fill="${ink}">${esc(String(n).length > 22 ? String(n).slice(0, 21) + '…' : n)}</text>`;
  }).join('');
  const xt = nested ? `<text x="${(m.l + Math.min(Wd, W) - m.r) / 2}" y="${H - m.b + 34 + xl.extra}" text-anchor="middle" font-size="12" fill="${ink}">${esc(meta.gname)}</text>` : '';
  const key = items.some(x => x.g) ? 'Letters: means sharing a letter do not differ.' : 'NS: means not separated.';
  const note = !meta.se ? '' : narrow
    ? `<text x="${m.l}" y="${H - 18}" font-size="10.5" fill="${muted}">Error bars: ± SE(m).</text><text x="${m.l}" y="${H - 5}" font-size="10.5" fill="${muted}">${key}</text>`
    : `<text x="${Wd - m.r}" y="${H - 5}" text-anchor="end" font-size="10.5" fill="${muted}">Error bars: ± SE(m). ${key}</text>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${Wd}" height="${H}" viewBox="0 0 ${Wd} ${H}" font-family="system-ui, Segoe UI, sans-serif">
      <rect width="${Wd}" height="${H}" fill="${css('--surface')}"/>${legend}${f.g}${body}${lab}${xt}${note}</svg>`;
}

/* ------------------------------------------------------------------ graphs (chart sections) */
const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
const palette = () => ['--s1', '--s2', '--s3', '--s4', '--s5', '--s6'].map(css);
const tipNum = v => esc(Number.isFinite(+v) ? String(Math.abs(+v) < 1e-4 && +v !== 0 ? +(+v).toPrecision(5) : +(+v).toFixed(4)) : v);   // numbers in hover text
const fmtTick = v => (Math.abs(v) >= 1e4 || (Math.abs(v) < 1e-3 && v !== 0) ? v.toExponential(1) : +v.toPrecision(4)).toString();

/** 1/2/5 x 10^k steps; `quarters` also allows 2.5 (finer steps, used for contour levels). */
function niceTicks(lo, hi, n = 5, quarters = false) {
  if (!(hi > lo)) { hi = lo + 1; }
  const raw = (hi - lo) / n;
  const mag = 10 ** Math.floor(Math.log10(raw));
  const step = (quarters ? [1, 2, 2.5, 5, 10] : [1, 2, 5, 10]).map(s => s * mag).find(s => s >= raw) || raw;
  // the axis must cover the data: first tick at or below lo, last tick at or above hi
  const start = Math.floor(lo / step + 1e-9) * step;
  const end = Math.ceil(hi / step - 1e-9) * step;
  const ticks = [];
  for (let v = start; v <= end + step * 1e-9; v += step) ticks.push(+v.toFixed(10));
  return ticks;
}

/** Shared frame: y axis with ticks + grid, x axis line, labels. Returns pixel mappers. */
function frame(W, H, m, ylo, yhi, ylabel, ink, muted, grid) {
  const ticks = niceTicks(ylo, yhi);
  const y0 = ticks[0], y1 = ticks[ticks.length - 1];
  const sy = v => m.t + (H - m.t - m.b) * (1 - (v - y0) / ((y1 - y0) || 1));
  let g = ticks.map(v => `<line x1="${m.l}" x2="${W - m.r}" y1="${sy(v)}" y2="${sy(v)}" stroke="${grid}" stroke-width="1"/>
    <text x="${m.l - 6}" y="${sy(v) + 4}" text-anchor="end" font-size="11" fill="${muted}">${esc(fmtTick(v))}</text>`).join('');
  g += `<line x1="${m.l}" x2="${m.l}" y1="${m.t}" y2="${H - m.b}" stroke="${ink}" stroke-width="1.2"/>
    <line x1="${m.l}" x2="${W - m.r}" y1="${H - m.b}" y2="${H - m.b}" stroke="${ink}" stroke-width="1.2"/>`;
  if (ylabel) g += `<text transform="translate(14 ${(m.t + H - m.b) / 2}) rotate(-90)" text-anchor="middle" font-size="12" fill="${ink}">${esc(ylabel)}</text>`;
  return { g, sy, y0, y1 };
}

function xLabels(names, cx, base, W, ink) {
  const longest = Math.max(...names.map(n => String(n).length));
  const slot = (W - 80) / Math.max(1, names.length);
  const rotate = longest * 6.5 > slot;
  return {
    svg: names.map((n, i) => rotate
      ? `<text transform="translate(${cx(i)} ${base + 12}) rotate(-35)" text-anchor="end" font-size="11" fill="${ink}">${esc(String(n).slice(0, 24))}</text>`
      : `<text x="${cx(i)}" y="${base + 16}" text-anchor="middle" font-size="11" fill="${ink}">${esc(n)}</text>`).join(''),
    extra: rotate ? Math.min(110, longest * 5.5) : 0,
  };
}

/* ---------- 3D views: orthographic projection, painter's algorithm, drag / arrow keys to rotate ---------- */
const angle = (v, d) => (v === undefined || v === '' ? d : +v);
const YLGN = ['#ffffcc', '#d9f0a3', '#addd8e', '#78c679', '#41ab5d', '#238443', '#005a32'];
function ramp(t) {
  const x = Math.min(1, Math.max(0, t)) * (YLGN.length - 1);
  const i = Math.min(YLGN.length - 2, Math.floor(x)), f = x - i;
  const c = k => parseInt(YLGN[i].slice(1 + 2 * k, 3 + 2 * k), 16) * (1 - f) + parseInt(YLGN[i + 1].slice(1 + 2 * k, 3 + 2 * k), 16) * f;
  return `rgb(${Math.round(c(0))},${Math.round(c(1))},${Math.round(c(2))})`;
}

function view3d(sec, W, opts, th) {
  const s = sec.spec, { ink, muted, grid, pal, head } = th;
  if (sec.kind === 'surface3d' && opts.view === 'contour') return contourMap(sec, W, th);
  const az = angle(opts.az, -38) * Math.PI / 180, el = angle(opts.el, 24) * Math.PI / 180;
  const H = Math.round(Math.min(560, Math.max(320, W * 0.72)));
  let xs, ys, zs;
  if (sec.kind === 'surface3d') {
    xs = s.x; ys = s.y; zs = s.z.flat().concat(s.points.map(p => p[2]));
  } else {
    xs = s.points.map(p => p.x); ys = s.points.map(p => p.y); zs = s.points.map(p => p.z);
  }
  const rng = a => { const lo = Math.min(...a), hi = Math.max(...a); return [lo, hi, (hi - lo) || 1]; };
  const [x0, , xr] = rng(xs), [y0, , yr] = rng(ys), [z0, , zr] = rng(zs);
  const nx = v => (v - x0) / xr * 2 - 1, ny = v => (v - y0) / yr * 2 - 1, nz = v => (v - z0) / zr * 1.4 - 0.7;
  const ca = Math.cos(az), sa = Math.sin(az), ce = Math.cos(el), se = Math.sin(el);
  // rotated axes plus labels reach ~2.05 S from the centre; keep that inside the width
  const S = Math.min(H * 0.3, (W / 2 - 24) / 2.05), cx = W / 2, cy = H / 2 + 10;
  const P = (x, y, z) => {                 // normalised coords -> [screenX, screenY, closeness to viewer]
    const x1 = x * ca - y * sa, y1 = x * sa + y * ca;
    return [cx + S * x1, cy - S * (y1 * se + z * ce), -y1 * ce + z * se];
  };
  const pt = p => `${p[0].toFixed(1)},${p[1].toFixed(1)}`;
  let out = '';
  // floor grid and box edges
  const fz = -0.7;
  for (let k = 0; k <= 4; k++) {
    const t = -1 + k / 2;
    out += `<line x1="${P(t, -1, fz)[0]}" y1="${P(t, -1, fz)[1]}" x2="${P(t, 1, fz)[0]}" y2="${P(t, 1, fz)[1]}" stroke="${grid}"/>`;
    out += `<line x1="${P(-1, t, fz)[0]}" y1="${P(-1, t, fz)[1]}" x2="${P(1, t, fz)[0]}" y2="${P(1, t, fz)[1]}" stroke="${grid}"/>`;
  }
  // vertical axis on the corner furthest from the viewer
  const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  const back = corners.reduce((a, c) => (P(c[0], c[1], 0)[2] < P(a[0], a[1], 0)[2] ? c : a));
  out += `<line x1="${P(back[0], back[1], fz)[0]}" y1="${P(back[0], back[1], fz)[1]}" x2="${P(back[0], back[1], 0.7)[0]}" y2="${P(back[0], back[1], 0.7)[1]}" stroke="${ink}" stroke-width="1"/>`;
  const tick = (a, b, z, label, anchor = 'middle') => { const p = P(a, b, z); return `<text x="${p[0]}" y="${p[1]}" font-size="10.5" fill="${muted}" text-anchor="${anchor}">${esc(label)}</text>`; };
  [0, 0.5, 1].forEach(f => {
    out += tick(-1 + 2 * f, -1.18, fz, fmtTick(x0 + f * xr)) + tick(1.18, -1 + 2 * f, fz, fmtTick(y0 + f * yr), 'start')
      + tick(back[0] * 1.12, back[1] * 1.12, -0.7 + 1.4 * f, fmtTick(z0 + f * zr), 'end');
  });
  out += tick(0, -1.42, fz, s.xlabel || 'X') + tick(1.42, 0, fz, s.ylabel || 'Y', 'start')
    + tick(back[0] * 1.12, back[1] * 1.12, 0.92, s.zlabel || 'Z', 'end');
  const items = [];
  if (sec.kind === 'surface3d') {
    const zm = s.z;
    for (let j = 0; j < s.y.length - 1; j++) {
      for (let i = 0; i < s.x.length - 1; i++) {
        const q = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(([a, b]) => P(nx(s.x[a]), ny(s.y[b]), nz(zm[b][a])));
        const zmean = (zm[j][i] + zm[j][i + 1] + zm[j + 1][i + 1] + zm[j + 1][i]) / 4;
        items.push({ d: (q[0][2] + q[1][2] + q[2][2] + q[3][2]) / 4,
          svg: `<polygon points="${q.map(pt).join(' ')}" fill="${ramp((zmean - z0) / zr)}" stroke="rgba(0,0,0,0.12)" stroke-width="0.4"><title>Predicted ${esc(s.zlabel || 'response')}: ${tipNum(zmean)}\n${esc(s.xlabel || 'X')}: ${tipNum((s.x[i] + s.x[i + 1]) / 2)}\n${esc(s.ylabel || 'Y')}: ${tipNum((s.y[j] + s.y[j + 1]) / 2)}</title></polygon>` });
      }
    }
    s.points.forEach(p => {
      const a = P(nx(p[0]), ny(p[1]), nz(p[2])), b = P(nx(p[0]), ny(p[1]), fz);
      items.push({ d: a[2] + 0.02, svg: `<line x1="${b[0]}" y1="${b[1]}" x2="${a[0]}" y2="${a[1]}" stroke="${muted}" stroke-width="0.6" stroke-dasharray="2 2"/><circle cx="${a[0]}" cy="${a[1]}" r="2.6" fill="${ink}"><title>Observed mean\n${esc(s.xlabel)}: ${tipNum(p[0])}\n${esc(s.ylabel)}: ${tipNum(p[1])}\n${esc(s.zlabel || 'Response')}: ${tipNum(p[2])}</title></circle>` });
    });
    if (s.optimum) {
      const o = P(nx(s.optimum[0]), ny(s.optimum[1]), nz(s.optimum[2]));
      items.push({ d: 99, svg: `<circle cx="${o[0]}" cy="${o[1]}" r="6" fill="${pal[1]}" stroke="${ink}" stroke-width="1.4"><title>${esc(s.optimum_label || 'Optimum')}\n${esc(s.xlabel)}: ${tipNum(s.optimum[0])}\n${esc(s.ylabel)}: ${tipNum(s.optimum[1])}\nPredicted ${esc(s.zlabel || 'response')}: ${tipNum(s.optimum[2])}</title></circle>` });
    }
  } else {
    s.points.forEach(p => {
      const a = P(nx(p.x), ny(p.y), nz(p.z));
      items.push({ d: a[2], svg: `<circle cx="${a[0]}" cy="${a[1]}" r="${(3.2 + a[2] * 0.8).toFixed(2)}" fill="${pal[(p.group || 0) % pal.length]}" fill-opacity="0.85" stroke="${th.bg}" stroke-width="0.8"><title>${esc(p.label)}\n${esc(s.xlabel || 'X')}: ${tipNum(p.x)}\n${esc(s.ylabel || 'Y')}: ${tipNum(p.y)}\n${esc(s.zlabel || 'Z')}: ${tipNum(p.z)}</title></circle>` });
    });
    const vmax = Math.max(...(s.vectors || []).map(v => Math.hypot(v.x, v.y, v.z)), 1e-9);
    (s.vectors || []).forEach(v => {
      const k = 0.95 / vmax, o = P(0, 0, 0), e = P(v.x * k, v.y * k, v.z * k * 0.7);
      items.push({ d: e[2], svg: `<line x1="${o[0]}" y1="${o[1]}" x2="${e[0]}" y2="${e[1]}" stroke="${pal[1]}" stroke-width="1.6"/><text x="${e[0]}" y="${e[1] - 4}" font-size="11" fill="${ink}" text-anchor="middle">${esc(v.label)}</text>` });
    });
  }
  items.sort((a, b) => a.d - b.d);
  out += items.map(i => i.svg).join('');
  let legend = '';
  if (sec.kind === 'surface3d') {
    const lw = Math.min(160, W * 0.3);
    for (let k = 0; k < 20; k++) legend += `<rect x="${W - lw - 14 + k * lw / 20}" y="10" width="${lw / 20 + 0.5}" height="9" fill="${ramp(k / 19)}"/>`;
    legend += `<text x="${W - lw - 14}" y="32" font-size="10.5" fill="${muted}">${esc(fmtTick(z0))}</text><text x="${W - 14}" y="32" font-size="10.5" fill="${muted}" text-anchor="end">${esc(fmtTick(z0 + zr))}</text>`;
  }
  const hint = opts.export ? '' : `<text x="12" y="${H - 10}" font-size="10.5" fill="${muted}">Drag or use arrow keys to rotate</text>`;
  return head(H) + out + legend + hint + '</svg>';
}

/** Filled contour map with iso-lines (marching squares) for a surface grid. */
function contourMap(sec, W, th) {
  const s = sec.spec, { ink, muted, pal, head } = th;
  const H = Math.round(Math.min(520, Math.max(300, W * 0.7)));
  const m = { l: 60, r: 70, t: 14, b: 46 };
  const zf = s.z.flat(), zlo = Math.min(...zf), zhi = Math.max(...zf), zr = (zhi - zlo) || 1;
  const nxs = s.x.length, nys = s.y.length;
  const X = i => m.l + (W - m.l - m.r) * i / (nxs - 1), Y = j => H - m.b - (H - m.t - m.b) * j / (nys - 1);
  const xv = v => m.l + (W - m.l - m.r) * (v - s.x[0]) / ((s.x[nxs - 1] - s.x[0]) || 1);
  const yv = v => H - m.b - (H - m.t - m.b) * (v - s.y[0]) / ((s.y[nys - 1] - s.y[0]) || 1);
  let out = '';
  for (let j = 0; j < nys - 1; j++) {
    for (let i = 0; i < nxs - 1; i++) {
      const zmean = (s.z[j][i] + s.z[j][i + 1] + s.z[j + 1][i] + s.z[j + 1][i + 1]) / 4;
      out += `<rect x="${X(i)}" y="${Y(j + 1)}" width="${X(i + 1) - X(i) + 0.4}" height="${Y(j) - Y(j + 1) + 0.4}" fill="${ramp((zmean - zlo) / zr)}"><title>Predicted ${esc(s.zlabel || 'response')}: ${tipNum(zmean)}\n${esc(s.xlabel)}: ${tipNum((s.x[i] + s.x[i + 1]) / 2)}\n${esc(s.ylabel)}: ${tipNum((s.y[j] + s.y[j + 1]) / 2)}</title></rect>`;
    }
  }
  const levels = niceTicks(zlo, zhi, 8, true).filter(v => v > zlo && v < zhi);
  levels.forEach(L => {
    let d = '';
    for (let j = 0; j < nys - 1; j++) {
      for (let i = 0; i < nxs - 1; i++) {
        const c = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]];
        const v = c.map(([a, b]) => s.z[b][a]);
        const pts = [];
        for (let e = 0; e < 4; e++) {
          const a = v[e], b = v[(e + 1) % 4];
          if ((a < L) !== (b < L)) {
            const f = (L - a) / (b - a);
            const [i0, j0] = c[e], [i1, j1] = c[(e + 1) % 4];
            pts.push([X(i0 + (i1 - i0) * f), Y(j0 + (j1 - j0) * f)]);
          }
        }
        for (let k = 0; k + 1 < pts.length; k += 2) d += `M${pts[k][0].toFixed(1)} ${pts[k][1].toFixed(1)}L${pts[k + 1][0].toFixed(1)} ${pts[k + 1][1].toFixed(1)}`;
      }
    }
    if (d) out += `<path d="${d}" fill="none" stroke="${ink}" stroke-opacity="0.55" stroke-width="0.9"/>`;
  });
  s.points.forEach(p => { out += `<circle cx="${xv(p[0])}" cy="${yv(p[1])}" r="2.4" fill="${ink}" fill-opacity="0.7"/>`; });
  if (s.optimum) out += `<circle cx="${xv(s.optimum[0])}" cy="${yv(s.optimum[1])}" r="6" fill="${pal[1]}" stroke="${ink}" stroke-width="1.4"><title>${esc(s.optimum_label || 'Optimum')}</title></circle>`;
  out += `<rect x="${m.l}" y="${m.t}" width="${W - m.l - m.r}" height="${H - m.t - m.b}" fill="none" stroke="${ink}"/>`;
  niceTicks(s.x[0], s.x[nxs - 1], 5).filter(v => v >= s.x[0] - 1e-9 && v <= s.x[nxs - 1] + 1e-9).forEach(v => {
    out += `<text x="${xv(v)}" y="${H - m.b + 15}" font-size="10.5" fill="${muted}" text-anchor="middle">${esc(fmtTick(v))}</text>`;
  });
  niceTicks(s.y[0], s.y[nys - 1], 5).filter(v => v >= s.y[0] - 1e-9 && v <= s.y[nys - 1] + 1e-9).forEach(v => {
    out += `<text x="${m.l - 6}" y="${yv(v) + 4}" font-size="10.5" fill="${muted}" text-anchor="end">${esc(fmtTick(v))}</text>`;
  });
  out += `<text x="${(m.l + W - m.r) / 2}" y="${H - 8}" font-size="12" fill="${ink}" text-anchor="middle">${esc(s.xlabel)}</text>
    <text transform="translate(16 ${(m.t + H - m.b) / 2}) rotate(-90)" font-size="12" fill="${ink}" text-anchor="middle">${esc(s.ylabel)}</text>`;
  for (let k = 0; k < 24; k++) out += `<rect x="${W - m.r + 18}" y="${m.t + (H - m.t - m.b) * (1 - (k + 1) / 24)}" width="14" height="${(H - m.t - m.b) / 24 + 0.5}" fill="${ramp(k / 23)}"/>`;
  out += `<text x="${W - m.r + 36}" y="${m.t + 10}" font-size="10.5" fill="${muted}">${esc(fmtTick(zhi))}</text>
    <text x="${W - m.r + 36}" y="${H - m.b}" font-size="10.5" fill="${muted}">${esc(fmtTick(zlo))}</text>`;
  return head(H) + out + '</svg>';
}

/** Field map of a randomized layout: one coloured cell per plot. Wide fields scroll inside the figure. */
function fieldMap(sec, W, th) {
  const s = sec.spec, { ink, muted, bg, pal, head } = th;
  const gut = s.group_rows ? 58 : 0;                     // left gutter for block labels
  const cw = Math.max(52, Math.min(110, (W - 30 - gut) / s.cols)), ch = 46, gap = s.group_rows ? 10 : 4, pad = 14;
  const width = Math.max(W, pad * 2 + gut + s.cols * cw);
  const legendRows = Math.ceil(s.legend.length / Math.max(1, Math.floor((width - 2 * pad) / 120)));
  const H = pad * 2 + s.rows * (ch + gap) + legendRows * 20 + 8;
  const shade = k => pal[k % pal.length];
  const op = k => (k < pal.length ? 0.35 : 0.65);
  let out = '';
  s.plots.forEach((p, n) => {
    const x = pad + gut + (p.col - 1) * cw, y = pad + (p.row - 1) * (ch + gap);
    const lab = String(p.label);
    const fit = Math.floor((cw - 8) / 6.5);
    out += `<g><title>Plot ${esc(p.plot)}\nTreatment: ${esc(lab)}\nRow ${esc(p.row)}, column ${esc(p.col)}${p.block ? ` (block ${esc(p.block)})` : ''}</title><rect class="gpt" style="--i:${n}" x="${x + 1.5}" y="${y}" width="${cw - 3}" height="${ch}" rx="5" fill="${shade(p.key)}" fill-opacity="${op(p.key)}" stroke="${shade(p.key)}" stroke-width="1.4"/>
      <text x="${x + 6}" y="${y + 14}" font-size="10" fill="${muted}">${esc(p.plot)}</text>
      <text x="${x + cw / 2}" y="${y + 33}" font-size="12" font-weight="650" fill="${ink}" text-anchor="middle">${esc(lab.length > fit ? lab.slice(0, fit - 1) + '…' : lab)}</text></g>`;
  });
  if (s.group_rows) {
    for (let r = 1; r <= s.rows; r++) out += `<text x="${pad + gut - 8}" y="${pad + (r - 1) * (ch + gap) + ch / 2 + 4}" font-size="11" fill="${muted}" text-anchor="end">Block ${r}</text>`;
  }
  const per = Math.max(1, Math.floor((width - 2 * pad - gut) / 120));
  const ly = pad + s.rows * (ch + gap) + 6;
  s.legend.forEach((n, k) => {
    out += `<rect x="${pad + gut + (k % per) * 120}" y="${ly + Math.floor(k / per) * 20}" width="12" height="12" rx="2" fill="${shade(k)}" fill-opacity="${op(k)}" stroke="${shade(k)}"/>
      <text x="${pad + gut + (k % per) * 120 + 17}" y="${ly + Math.floor(k / per) * 20 + 10}" font-size="11" fill="${ink}">${esc(String(n).slice(0, 15))}</text>`;
  });
  return head(H).replace(`width="${W}"`, `width="${width}"`).replace(`viewBox="0 0 ${W} ${H}"`, `viewBox="0 0 ${width} ${H}"`).replace(`<rect width="${W}"`, `<rect width="${width}"`) + out + '</svg>';
}

/** Genotypes and environments on two axes (AMMI, GGE). spec: genotypes / environments [[name, x, y]], x0 / y0 reference lines,
 *  equal (same scale on both axes), vectors (lines to the environments), hull (genotype indexes), rays ([dx, dy]). */
function biplotSVG(sec, W, th) {
  const s = sec.spec, { ink, muted, grid, bg, pal, head } = th;
  const gen = s.genotypes, env = s.environments, all = gen.concat(env);
  const m = { l: 60, r: 18, t: 34, b: 44 }, H = Math.round(Math.max(340, Math.min(560, W * 0.75)));
  const range = k => {
    const v = all.map(p => p[k]).concat(k === 1 ? s.x0 : s.y0), lo = Math.min(...v), hi = Math.max(...v), pad = (hi - lo || 1) * 0.09;
    return [lo - pad, hi + pad];
  };
  let [xa, xb] = range(1), [ya, yb] = range(2);
  const pw = W - m.l - m.r, ph = H - m.t - m.b;
  if (s.equal) {                                          // right angles and vector lengths need one scale
    const u = Math.max((xb - xa) / pw, (yb - ya) / ph), cx = (xa + xb) / 2, cy = (ya + yb) / 2;
    [xa, xb, ya, yb] = [cx - u * pw / 2, cx + u * pw / 2, cy - u * ph / 2, cy + u * ph / 2];
  }
  const X = v => m.l + pw * (v - xa) / (xb - xa), Y = v => m.t + ph * (yb - v) / (yb - ya);
  const line = (x1, y1, x2, y2, col, extra) => `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${col}" ${extra || ''}/>`;
  let out = '';
  niceTicks(xa, xb).filter(v => v >= xa && v <= xb).forEach(v => {
    out += line(X(v), H - m.b, X(v), H - m.b + 4, ink) + `<text x="${X(v)}" y="${H - m.b + 16}" text-anchor="middle" font-size="11" fill="${muted}">${esc(fmtTick(v))}</text>`;
  });
  niceTicks(ya, yb).filter(v => v >= ya && v <= yb).forEach(v => {
    out += line(m.l, Y(v), W - m.r, Y(v), grid) + `<text x="${m.l - 7}" y="${Y(v) + 4}" text-anchor="end" font-size="11" fill="${muted}">${esc(fmtTick(v))}</text>`;
  });
  out += line(X(s.x0), m.t, X(s.x0), H - m.b, muted, 'stroke-dasharray="5 4"') + line(m.l, Y(s.y0), W - m.r, Y(s.y0), muted, 'stroke-dasharray="5 4"');
  if (s.hull) out += `<polygon points="${s.hull.map(i => `${X(gen[i][1]).toFixed(1)},${Y(gen[i][2]).toFixed(1)}`).join(' ')}" fill="${pal[0]}" fill-opacity="0.05" stroke="${pal[0]}" stroke-width="1.4"/>`;
  (s.rays || []).forEach(([dx, dy]) => {                  // from the centre to the edge of the plot
    const k = Math.min(dx ? ((dx > 0 ? xb : xa) / dx) : Infinity, dy ? ((dy > 0 ? yb : ya) / dy) : Infinity);
    out += line(X(0), Y(0), X(dx * k), Y(dy * k), ink, 'stroke-opacity="0.6" stroke-width="1.1"');
  });
  if (s.vectors) env.forEach(p => { out += line(X(0), Y(0), X(p[1]), Y(p[2]), pal[1], 'stroke-opacity="0.55" stroke-width="1.2"'); });
  const boxes = all.map(p => [X(p[1]) - 4, Y(p[2]) - 4, X(p[1]) + 4, Y(p[2]) + 4]);
  const free = b => b[0] >= m.l && b[2] <= W - 2 && b[1] >= m.t - 6 && b[3] <= H - m.b && !boxes.some(o => b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]);
  const put = (p, col, kind, square) => {
    const x = X(p[1]), y = Y(p[2]), name = String(p[0]), lab = name.length > 14 ? name.slice(0, 13) + '…' : name, w = lab.length * 6.3;
    const spots = [[x + 6, y + 4], [x - 6 - w, y + 4], [x - w / 2, y - 7], [x - w / 2, y + 15], [x + 5, y - 6], [x + 5, y + 13], [x - 5 - w, y - 6], [x - 5 - w, y + 13]];
    const at = spots.find(([a, b]) => free([a, b - 9, a + w, b + 2]));
    const mark = square ? `<rect x="${x - 3.5}" y="${y - 3.5}" width="7" height="7" fill="${col}"/>` : `<circle cx="${x}" cy="${y}" r="3.6" fill="${col}"/>`;
    let label = '';                                       // no free place: the name is in the tooltip
    if (at) { boxes.push([at[0], at[1] - 9, at[0] + w, at[1] + 2]); label = `<text x="${at[0].toFixed(1)}" y="${at[1].toFixed(1)}" font-size="11" fill="${ink}"${square ? ' font-weight="650"' : ''}>${esc(lab)}</text>`; }
    out += `<g class="gpt"><title>${kind}: ${esc(name)}\n${esc(s.xlabel)}: ${tipNum(p[1])}\n${esc(s.ylabel)}: ${tipNum(p[2])}</title>${mark}${label}</g>`;
  };
  env.forEach(p => put(p, pal[1], 'Environment', true));
  gen.forEach(p => put(p, pal[0], 'Genotype', false));
  out += `<rect x="${m.l}" y="${m.t}" width="${pw}" height="${ph}" fill="none" stroke="${ink}" stroke-opacity="0.5"/>
    <circle cx="${m.l + 6}" cy="14" r="3.6" fill="${pal[0]}"/><text x="${m.l + 15}" y="18" font-size="11.5" fill="${ink}">Genotype</text>
    <rect x="${m.l + 86}" y="10.5" width="7" height="7" fill="${pal[1]}"/><text x="${m.l + 98}" y="18" font-size="11.5" fill="${ink}">Environment</text>
    <text x="${m.l + pw / 2}" y="${H - 8}" text-anchor="middle" font-size="12" fill="${ink}">${esc(s.xlabel)}</text>
    <text transform="translate(16 ${m.t + ph / 2}) rotate(-90)" text-anchor="middle" font-size="12" fill="${ink}">${esc(s.ylabel)}</text>`;
  return head(H) + out + '</svg>';
}

function graphSVG(sec, W, opts) {
  const s = sec.spec, ink = css('--ink'), muted = css('--muted'), grid = css('--line'), bg = css('--surface'), pal = palette();
  const head = (H) => `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="system-ui, Segoe UI, sans-serif"><rect width="${W}" height="${H}" fill="${bg}"/>`;
  if (sec.kind === 'bars' || sec.kind === 'box') {
    const gs = s.groups;
    const vals = sec.kind === 'bars'
      ? gs.flatMap(g => [g.mean - g.err, g.mean + g.err, ...(g.points || [])])
      : gs.flatMap(g => [g.min, g.max]);
    const lo = Math.min(0, ...vals), hi = Math.max(...vals);
    const names = gs.map(g => g.name);
    let H = 300;
    const probe = xLabels(names, () => 0, 0, W, ink);
    const m = { l: 56, r: 14, t: 14, b: 30 + probe.extra };
    H += probe.extra;
    const f = frame(W, H, m, lo, hi + (hi - lo) * 0.06, s.ylabel || '', ink, muted, grid);
    const slot = (W - m.l - m.r) / gs.length;
    const cx = i => m.l + slot * (i + 0.5);
    const bw = Math.min(56, slot * 0.6);
    let body = '';
    gs.forEach((g, i) => {
      const col = pal[i % pal.length];
      if (sec.kind === 'bars') {
        const top = f.sy(g.mean), zero = f.sy(Math.max(f.y0, 0));
        const e1 = f.sy(g.mean + g.err), e2 = f.sy(g.mean - g.err);
        const n = (g.points || []).length;
        body += `<g><title>${esc(g.name)}\nMean: ${tipNum(g.mean)}\n${esc((s.err_label || 'Mean ± error').replace(/^Mean\s*/, ''))}: ${tipNum(g.err)}${n ? `\nn: ${n}` : ''}</title>
          <rect class="gbar" style="--i:${i}" x="${cx(i) - bw / 2}" y="${Math.min(top, zero)}" width="${bw}" height="${Math.abs(zero - top)}" fill="${col}" fill-opacity="0.28" stroke="${col}" stroke-width="1.5"/>
          <line x1="${cx(i)}" x2="${cx(i)}" y1="${e1}" y2="${e2}" stroke="${ink}" stroke-width="1.4"/>
          <line x1="${cx(i) - bw / 5}" x2="${cx(i) + bw / 5}" y1="${e1}" y2="${e1}" stroke="${ink}" stroke-width="1.4"/>
          <line x1="${cx(i) - bw / 5}" x2="${cx(i) + bw / 5}" y1="${e2}" y2="${e2}" stroke="${ink}" stroke-width="1.4"/></g>`;
        (g.points || []).forEach((v, k) => {
          const jit = ((k * 37) % 11 - 5) / 5 * bw * 0.28;      // deterministic jitter
          body += `<circle class="gpt" style="--i:${i}" cx="${cx(i) + jit}" cy="${f.sy(v)}" r="3" fill="${col}" stroke="${bg}" stroke-width="0.8"><title>${esc(g.name)}\nValue ${k + 1} of ${n}: ${tipNum(v)}</title></circle>`;
        });
      } else {
        body += `<g><title>${esc(g.name)}\nMaximum: ${tipNum(g.max)}\n75th percentile: ${tipNum(g.q3)}\nMedian: ${tipNum(g.median)}\n25th percentile: ${tipNum(g.q1)}\nMinimum: ${tipNum(g.min)}</title>
          <line x1="${cx(i)}" x2="${cx(i)}" y1="${f.sy(g.max)}" y2="${f.sy(g.q3)}" stroke="${ink}"/>
          <line x1="${cx(i)}" x2="${cx(i)}" y1="${f.sy(g.q1)}" y2="${f.sy(g.min)}" stroke="${ink}"/>
          <line x1="${cx(i) - bw / 4}" x2="${cx(i) + bw / 4}" y1="${f.sy(g.max)}" y2="${f.sy(g.max)}" stroke="${ink}"/>
          <line x1="${cx(i) - bw / 4}" x2="${cx(i) + bw / 4}" y1="${f.sy(g.min)}" y2="${f.sy(g.min)}" stroke="${ink}"/>
          <rect class="gbar" style="--i:${i}" x="${cx(i) - bw / 2}" y="${f.sy(g.q3)}" width="${bw}" height="${Math.max(1, f.sy(g.q1) - f.sy(g.q3))}" fill="${col}" fill-opacity="0.28" stroke="${col}" stroke-width="1.5"/>
          <line x1="${cx(i) - bw / 2}" x2="${cx(i) + bw / 2}" y1="${f.sy(g.median)}" y2="${f.sy(g.median)}" stroke="${ink}" stroke-width="2"/></g>`;
      }
    });
    const xl = xLabels(names, cx, H - m.b, W, ink);
    const cap = s.err_label ? `<text x="${W - m.r}" y="${m.t + 2}" text-anchor="end" font-size="11" fill="${muted}">${esc(s.err_label)}</text>` : '';
    return head(H) + f.g + body + xl.svg + cap + '</svg>';
  }
  if (sec.kind === 'grouped') {
    const cats = s.categories, ser = s.series;
    const vals = ser.flatMap(x => x.means.flatMap((v, i) => [v - x.errs[i], v + x.errs[i]]));
    const lo = Math.min(0, ...vals), hi = Math.max(...vals);
    const legendRows = Math.ceil(ser.length / Math.max(1, Math.floor((W - 60) / 120)));
    const m = { l: 56, r: 14, t: 16 + legendRows * 18, b: 34 };
    const H = 300 + legendRows * 18;
    const f = frame(W, H, m, lo, hi + (hi - lo) * 0.06, s.ylabel || '', ink, muted, grid);
    const slot = (W - m.l - m.r) / cats.length;
    const bw = Math.min(40, slot * 0.8 / ser.length);
    const cx = i => m.l + slot * (i + 0.5);
    let body = '';
    ser.forEach((x, k) => {
      const col = pal[k % pal.length];
      x.means.forEach((v, i) => {
        const bx = cx(i) - (ser.length * bw) / 2 + k * bw;
        const top = f.sy(v), zero = f.sy(Math.max(f.y0, 0));
        body += `<rect class="gbar" style="--i:${i}" x="${bx + 1}" y="${Math.min(top, zero)}" width="${bw - 2}" height="${Math.abs(zero - top)}" fill="${col}" fill-opacity="0.8"><title>${esc(cats[i])} · ${esc(x.name)}\nMean: ${tipNum(v)}\n${esc((s.err_label || 'Mean ± error').replace(/^Mean\s*/, ''))}: ${tipNum(x.errs[i])}</title></rect>`;
        const e1 = f.sy(v + x.errs[i]), e2 = f.sy(v - x.errs[i]), mx = bx + bw / 2;
        body += `<line x1="${mx}" x2="${mx}" y1="${e1}" y2="${e2}" stroke="${ink}" stroke-width="1.2"/>
          <line x1="${mx - bw / 5}" x2="${mx + bw / 5}" y1="${e1}" y2="${e1}" stroke="${ink}" stroke-width="1.2"/>`;
      });
    });
    const per = Math.max(1, Math.floor((W - 60) / 120));
    const legend = ser.map((x, k) => `<rect x="${m.l + (k % per) * 120}" y="${6 + Math.floor(k / per) * 18}" width="11" height="11" fill="${pal[k % pal.length]}"/>
      <text x="${m.l + (k % per) * 120 + 16}" y="${15 + Math.floor(k / per) * 18}" font-size="11.5" fill="${ink}">${esc(String(x.name).slice(0, 16))}</text>`).join('');
    const xl = xLabels(cats, cx, H - m.b, W, ink);
    return head(H) + f.g + body + legend + xl.svg + `<text x="${W - m.r}" y="${m.t - 4}" text-anchor="end" font-size="11" fill="${muted}">${esc(s.err_label || '')}</text></svg>`;
  }
  if (sec.kind === 'surface3d' || sec.kind === 'scatter3d') return view3d(sec, W, opts || {}, { ink, muted, grid, bg, pal, head });
  if (sec.kind === 'biplot') return biplotSVG(sec, W, { ink, muted, grid, bg, pal, head });
  if (sec.kind === 'field') return fieldMap(sec, W, { ink, muted, bg, pal, head });
  // xy and step share a numeric x axis
  const all = (s.series || []).flatMap(x => x.points.concat(x.censored || [])).concat((s.curves || []).flatMap(c => c.points));
  const xs = all.map(p => p[0]), ys = all.map(p => p[1]);
  const xlo = Math.min(...xs), xhi = Math.max(...xs);
  const ylo = sec.kind === 'step' ? 0 : (s.ymin ?? Math.min(...ys)), yhi = sec.kind === 'step' ? 1 : (s.ymax ?? Math.max(...ys));
  const nLegend = (s.series || []).length + (s.curves || []).length;
  const perRow = Math.max(1, Math.floor((W - 60) / 140));
  const legendRows = (s.series || []).length > 1 || (s.curves || []).length ? Math.ceil(nLegend / perRow) : 0;
  const m = { l: 56, r: 16, t: 14 + legendRows * 18, b: 44 };
  const H = 320;
  const f = frame(W, H, m, ylo, yhi + (sec.kind === 'step' || s.ymax != null ? 0 : (yhi - ylo) * 0.05), s.ylabel || '', ink, muted, grid);
  const xt = niceTicks(xlo, xhi);
  const x0 = xt[0], x1 = xt[xt.length - 1];
  const sx = v => m.l + (W - m.l - m.r) * (v - x0) / ((x1 - x0) || 1);
  let body = xt.map(v => `<text x="${sx(v)}" y="${H - m.b + 16}" text-anchor="middle" font-size="11" fill="${muted}">${esc(fmtTick(v))}</text>
    <line x1="${sx(v)}" x2="${sx(v)}" y1="${H - m.b}" y2="${H - m.b + 4}" stroke="${ink}"/>`).join('');
  body += `<text x="${(m.l + W - m.r) / 2}" y="${H - 8}" text-anchor="middle" font-size="12" fill="${ink}">${esc(s.xlabel || '')}</text>`;
  const legendItems = [];
  if (s.hline != null) {
    body += `<line x1="${m.l}" x2="${W - m.r}" y1="${f.sy(s.hline)}" y2="${f.sy(s.hline)}" stroke="${muted}" stroke-dasharray="5 4"/>
      <text x="${W - m.r}" y="${f.sy(s.hline) - 4}" font-size="10.5" fill="${muted}" text-anchor="end">${esc(s.hline * 100)}%</text>`;
  }
  if (sec.kind === 'step') {
    s.series.forEach((x, k) => {
      const col = pal[k % pal.length];
      let d = '';
      x.points.forEach(([t, v], i) => { d += i ? `H${sx(t)}V${f.sy(v)}` : `M${sx(t)} ${f.sy(v)}`; });
      const tmax = Math.max(...x.points.map(p => p[0]), ...(x.censored || []).map(p => p[0]));
      d += `H${sx(tmax)}`;
      body += `<path class="gline" pathLength="1" d="${d}" fill="none" stroke="${col}" stroke-width="2"><title>${esc(x.name)}</title></path>`;
      // invisible hit targets at every step so each event can be inspected
      x.points.forEach(([t, v], i) => {
        if (!i) return;
        body += `<circle cx="${sx(t)}" cy="${f.sy(v)}" r="7" fill="${col}" fill-opacity="0"><title>${esc(x.name)}\nTime: ${tipNum(t)}\nSurviving: ${tipNum(v * 100)}%</title></circle>`;
      });
      (x.censored || []).forEach(([t, v]) => { body += `<line x1="${sx(t)}" x2="${sx(t)}" y1="${f.sy(v) - 5}" y2="${f.sy(v) + 5}" stroke="${col}" stroke-width="1.6"><title>${esc(x.name)}\nCensored at time ${tipNum(t)}\nSurviving: ${tipNum(v * 100)}%</title></line>`; });
      legendItems.push([x.name, col]);
    });
  } else {
    (s.series || []).forEach((x, k) => {
      const col = pal[k % pal.length];
      x.points.forEach(([a, b]) => { body += `<circle cx="${sx(a)}" cy="${f.sy(b)}" r="3.4" fill="${col}" fill-opacity="0.75" class="gpt"><title>${esc(x.name)}\n${esc(s.xlabel || 'X')}: ${tipNum(a)}\n${esc(s.ylabel || 'Y')}: ${tipNum(b)}</title></circle>`; });
      legendItems.push([x.name, col]);
    });
    (s.curves || []).forEach((c, k) => {
      const col = pal[(k + 1) % pal.length];
      body += `<path d="${c.points.map(([a, b], i) => `${i ? 'L' : 'M'}${sx(a)} ${f.sy(b)}`).join('')}" fill="none" stroke="${col}" stroke-width="2.2" class="gline" pathLength="1"><title>${esc(c.name)}</title></path>`;
      if (c.points.length <= 60) {        // short curves (e.g. power by replications): inspect every point
        c.points.forEach(([a, b]) => { body += `<circle cx="${sx(a)}" cy="${f.sy(b)}" r="6" fill="${col}" fill-opacity="0"><title>${esc(c.name)}\n${esc(s.xlabel || 'X')}: ${tipNum(a)}\n${esc(s.ylabel || 'Y')}: ${tipNum(b)}</title></circle>`; });
      }
      legendItems.push([c.name, col]);
    });
  }
  if (legendRows) body += legendItems.map(([n, col], k) => `<rect x="${m.l + (k % perRow) * 140}" y="${6 + Math.floor(k / perRow) * 18}" width="11" height="11" fill="${col}"/>
    <text x="${m.l + (k % perRow) * 140 + 16}" y="${15 + Math.floor(k / perRow) * 18}" font-size="11.5" fill="${ink}">${esc(String(n).slice(0, 18))}</text>`).join('');
  return head(H) + f.g + body + '</svg>';
}

/** Move each SVG <title> into data-tip so our instant tooltip replaces the slow native one. */
function liveTips(fig) {
  fig.querySelectorAll('title').forEach(t => {
    if (t.parentNode && t.parentNode.tagName !== 'svg') t.parentNode.setAttribute('data-tip', t.textContent);
    t.remove();
  });
}

let tipEl = null;
function showTip(target, x, y) {
  const host = target && target.closest && target.closest('[data-tip]');
  if (!host || !host.closest('#out .chart')) { hideTip(); return; }
  if (!tipEl) {
    tipEl = document.createElement('div');
    tipEl.className = 'chart-tip';
    tipEl.setAttribute('role', 'tooltip');
    document.body.appendChild(tipEl);
  }
  const [head, ...rest] = host.getAttribute('data-tip').split('\n');
  tipEl.innerHTML = `<b>${esc(head)}</b>${rest.map(l => `<span>${esc(l)}</span>`).join('')}`;
  tipEl.hidden = false;
  const r = tipEl.getBoundingClientRect(), vw = document.documentElement.clientWidth, vh = window.innerHeight;
  let left = x + 14, top = y + 14;
  if (left + r.width > vw - 8) left = Math.max(8, x - r.width - 14);   // keep the tooltip on screen
  if (top + r.height > vh - 8) top = Math.max(8, y - r.height - 14);
  tipEl.style.left = `${left}px`;
  tipEl.style.top = `${top}px`;
}
function hideTip() { if (tipEl) tipEl.hidden = true; }

/** Charts fill the card (up to a sensible maximum); 3D views and field maps keep their tuned sizes. */
function chartWidth(sec, fig) {
  const cap = sec.type !== 'chart' ? 1200 : /3d$|^field$/.test(sec.kind) ? 820 : 1100;
  return Math.max(260, Math.min(cap, Math.floor(fig.clientWidth)));
}

function drawCharts(force = false) {
  if (!state.lastResult) return;
  $$('#out .chart').forEach(fig => {
    if (fig.hidden) return;
    const sec = state.lastResult.sections[+fig.dataset.i];
    const W = chartWidth(sec, fig);
    if (!force && fig.dataset.w === String(W)) return;
    if (sec.type === 'chart') fig.innerHTML = graphSVG(sec, W, fig.dataset);
    else {
      const items = chartItems(sec);
      if (!items) return;
      fig.innerHTML = chartSVG(items, W);
      fig.classList.toggle('scrollx', +fig.firstElementChild.getAttribute('width') > W + 1);   // many bars: scroll, do not squash
    }
    liveTips(fig);
    fig.dataset.w = String(W);
  });
}

let rotFrame = 0;
function rotate(fig, az, el) {
  fig.dataset.az = String(((az + 540) % 360) - 180);
  fig.dataset.el = String(Math.max(-5, Math.min(89, el)));
  cancelAnimationFrame(rotFrame);
  rotFrame = requestAnimationFrame(() => redraw(fig));
}
function redraw(fig) {
  const sec = state.lastResult.sections[+fig.dataset.i];
  const W = chartWidth(sec, fig);
  fig.innerHTML = graphSVG(sec, W, fig.dataset);
  liveTips(fig);
  fig.dataset.w = String(W);
}

/* ---------- exports: graphs are re-drawn in the light theme at a fixed publication width ---------- */
const EXPORT_FONT = 'Arial, Helvetica, sans-serif';
const EXPORT_W = 860;

function withLightTheme(fn) {
  const root = document.documentElement, prev = root.dataset.theme;
  root.dataset.theme = 'light';
  try { return fn(); } finally { if (prev === undefined) delete root.dataset.theme; else root.dataset.theme = prev; }
}

/** Light-theme SVG of the graph in section i (a chart section or a mean-comparison table). */
function exportChart(i, W = EXPORT_W) {
  const sec = state.lastResult.sections[i];
  const fig = $(`#sec${i} .chart`);
  const svg = withLightTheme(() => (sec.type === 'chart'
    ? graphSVG(sec, W, { ...(fig ? fig.dataset : {}), export: true })
    : chartSVG(chartItems(sec), W)));
  const m = svg.match(/width="([\d.]+)" height="([\d.]+)"/);
  return { svg: svg.replace(/font-family="[^"]*"/, `font-family="${EXPORT_FONT}"`), w: +m[1], h: +m[2],
           title: sec.type === 'chart' ? sec.title : sec.heading };
}

/** Publication frame: white page, title, analysis name, and a small source line. */
function framedSVG(i) {
  const { svg, w, h, title } = exportChart(i);
  const pad = 28, top = 66, foot = 30, W = w + pad * 2, H = h + top + foot;
  const inner = svg.replace(/^<svg/, `<svg x="${pad}" y="${top}"`);
  const date = new Date().toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' });
  return { w: W, h: H, svg: `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="${EXPORT_FONT}">
  <rect width="${W}" height="${H}" fill="#ffffff"/>
  <text x="${pad}" y="32" font-size="18" font-weight="700" fill="#1b2a20">${esc(title)}</text>
  <text x="${pad}" y="52" font-size="12.5" fill="#56665a">${esc(state.lastResult.title)}</text>
  <line x1="${pad}" x2="${W - pad}" y1="${top - 6}" y2="${top - 6}" stroke="#1d7a3f" stroke-width="1.5"/>
  ${inner}
  <text x="${pad}" y="${H - 11}" font-size="10" fill="#8a958c">Verify before you publish</text>
  <text x="${W - pad}" y="${H - 11}" font-size="10" fill="#8a958c" text-anchor="end">SK Stat · ${esc(date)} · ${esc(location.host)}</text>
</svg>` };
}

function svgToPng(svg, w, h, scale = 3) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    const url = URL.createObjectURL(new Blob([svg], { type: 'image/svg+xml' }));
    img.onload = () => {
      const c = document.createElement('canvas');
      c.width = Math.round(w * scale); c.height = Math.round(h * scale);
      const ctx = c.getContext('2d');
      ctx.fillStyle = '#ffffff';
      ctx.fillRect(0, 0, c.width, c.height);
      ctx.scale(scale, scale);
      ctx.drawImage(img, 0, 0);
      URL.revokeObjectURL(url);
      c.toBlob(b => (b ? resolve(b) : reject(new Error('PNG failed'))), 'image/png');
    };
    img.onerror = () => { URL.revokeObjectURL(url); reject(new Error('SVG could not be rendered')); };
    img.src = url;
  });
}

const blobToB64 = b => new Promise(res => { const fr = new FileReader(); fr.onload = () => res(String(fr.result).split(',')[1]); fr.readAsDataURL(b); });
const fileStem = s => String(s).replace(/[^\w]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 48) || 'chart';

async function downloadChart(i, kind) {
  const f = framedSVG(i);
  const name = `${state.current.id}_${fileStem(state.lastResult.sections[i].title || state.lastResult.sections[i].heading)}`;
  if (kind === 'svg') { download(new Blob([f.svg], { type: 'image/svg+xml' }), name + '.svg'); exportToast('SVG downloaded'); return; }
  try { download(await svgToPng(f.svg, f.w, f.h, 3), name + '.png'); exportToast('PNG downloaded (300 dpi at print size)'); }
  catch (e) { toast('PNG export failed — try SVG'); }
}

/** Draft thesis text from the server (templated from the result's numbers); shown in a panel above the tables. */
async function toggleWriteup(btn) {
  const box = $('#writeup');
  if (!box) return;
  if (!box.hidden) { box.hidden = true; btn.setAttribute('aria-expanded', 'false'); return; }
  btn.disabled = true;
  try {
    const r = await fetch('/api/writeup/' + encodeURIComponent(state.current.id), {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ fields: state.lastFields || getValues() }),
    });
    let j;
    try { j = await r.json(); } catch (e) { j = {}; }
    if (!r.ok) { toast(httpErrorMessage(r.status, j).replace(/^Input problem:\s*/, '')); return; }
    const map = cellMap(state.lastResult);
    j.blocks.forEach(p => { if (/^Results/.test(p.heading)) p.paragraphs = p.paragraphs.map(t => { const n = roundWords(t, map); j.text = j.text.replace(t, () => n); return n; }); });
    state.writeup = j.text;
    box.innerHTML = `<div class="sec-head"><h3>Write-up (draft)</h3>
        <div class="sec-tools"><button type="button" class="mini" data-act="writeup-copy">Copy text</button></div></div>
      <p class="small muted">${esc(j.notice)}</p>
      <div class="writeup-text" id="writeupText">${j.blocks.map(b => `<h4>${esc(b.heading)}</h4>` +
        b.paragraphs.map(p => `<p>${esc(p)}</p>`).join('')).join('')}<p class="small muted">${esc(j.verify)}</p></div>`;
    box.hidden = false;
    btn.setAttribute('aria-expanded', 'true');
  } catch (e) { toast(NET_ERROR); } finally { btn.disabled = false; }
}
/** Redraw the results with another number of decimals, keeping the open character tab and the "inputs changed" note. */
function setDecimals(d) {
  store.set(DECIMALS_KEY, d);
  const stale = $('#out').classList.contains('stale'), tab = $('#out .char-tab[aria-selected="true"]');
  const k = tab ? tab.dataset.ctab : '0', y = window.scrollY;
  render(state.lastResult, { scroll: false });
  if (+k) $(`#ctab${k}`).click();
  if (stale) markStale();
  window.scrollTo(0, y);
  $(`#out [data-act=decimals][data-d="${d}"]`).focus({ preventScroll: true });
}
function copyWriteup() {
  const el = $('#writeupText');
  if (!el || !state.writeup) return;
  copyText(state.writeup, 'Write-up', el.innerHTML);
}

/** Settings and data that produced the result, for the report header and the Excel "Input data" sheet. */
function inputSummary() {
  return state.current.fields.map(f => {
    const el = $('#f_' + f.name);
    let v = el ? el.value : '';
    if (f.type === 'select' && el) v = el.options[el.selectedIndex] ? el.options[el.selectedIndex].text : v;
    return [f.label, v];
  });
}

function render(res, { scroll = true } = {}) {
  const out = $('#out');
  const full = res;
  res = shownResult(res);                      // the same result with the chosen number of decimals
  const example = isExample(state.lastFields || getValues());
  const tables = res.sections.filter(s => s.type === 'table');
  const fold = tables.length > 4;
  let html = printHeader(res) + `<div class="res-head"><div><p class="crumb">Results${example ? ' <span class="example-tag">Example data</span>' : ''}</p><h2>${esc(res.title)}</h2></div>
    <div class="res-actions">
      <button class="mini" data-act="copy-all" title="Copy every table in one go — paste into Excel or Word">Copy all</button>
      ${WRITEUP_MODS.has(state.current.id) ? '<button class="mini" data-act="writeup" aria-expanded="false" aria-controls="writeup" title="Draft results, methods and references for your thesis, written from these numbers">Write-up</button>' : ''}
      <button class="mini more-btn" data-act="more" aria-expanded="false" aria-controls="moreActions">Export</button>
      <span class="more-actions" id="moreActions">
      <button class="mini" data-act="docx" title="Every table as an editable Word table">Word</button>
      <button class="mini" data-act="xlsx">Excel</button>
      <button class="mini" data-act="csv">CSV</button>
      <button class="mini" data-act="print">Print / PDF</button>
      <button class="mini" data-act="share" title="Copy a link that re-runs this analysis; your data travels inside the link">Share</button>
      <button class="mini" data-act="whatsapp" title="Send the result link on WhatsApp; your data travels inside the link">WhatsApp</button>
      </span>
    </div></div>
    <p class="res-notice small muted">${resultNotice()}</p>
    <div class="decimals" role="group" aria-label="Decimals shown"><span class="small muted">Decimals</span>${[2, 3, 4].map(d =>
      `<button type="button" class="mini" data-act="decimals" data-d="${d}" aria-pressed="${d === decimals()}">${d}</button>`).join('')}</div>
    ${summaryCard(full)}
    <section class="writeup" id="writeup" hidden aria-label="Write-up (draft)"></section>`;
  if (res.use) {
    const byId = Object.fromEntries(state.modules.map(m => [m.id, m]));
    html += `<div class="use-bar"><div><b>Your data in the standard format</b>
        <span class="muted small">${res.use.t} treatments × ${res.use.r} replications · ${res.use.k} character${res.use.k > 1 ? 's' : ''}</span></div>
      <div class="use-mods"><button class="btn" data-act="sheet-xlsx">${ICON.template}Download converted sheet (.xlsx)</button>
        <button class="btn ghost" data-act="sheet-copy">Copy to paste into Excel</button></div>
      <div><b>Or analyse it now</b> <span class="muted small">opens the analysis with this sheet filled in</span></div>
      <div class="use-mods">${res.use.modules.filter(id => byId[id]).map(id =>
        `<button class="mini" data-act="use" data-id="${esc(id)}">${esc(byId[id].name)}</button>`).join('')}</div></div>`;
  }
  // several characters: one tab per character (plus All); each section carries the tab it belongs to
  const tabs = resultTabs(res);
  const tabOf = s => {
    const k = sectionTab(tabs, s);
    return k < 0 ? '' : ` data-tab="${k}"`;
  };
  if (tabs) {
    html += `<div class="char-tabs" role="tablist" aria-label="Characters">${['All', ...tabs].map((t, k) =>
      `<button type="button" role="tab" class="char-tab" id="ctab${k}" data-ctab="${k}" aria-selected="${k === 0}" aria-controls="ctabpanel" tabindex="${k === 0 ? 0 : -1}">${esc(t)}</button>`).join('')}</div>`;
  }
  if (tables.length > 4) {
    html += `<nav class="toc" aria-label="Result sections">${res.sections.map((s, i) => s.type === 'table'
      ? `<a href="#sec${i}"${tabOf(s)}>${esc(s.heading.length > 42 ? s.heading.slice(0, 40) + '…' : s.heading)}</a>` : '').join('')}</nav>`;
  }
  html += `<div class="bento"${tabs ? ' id="ctabpanel" role="tabpanel" aria-labelledby="ctab0"' : ''}>`;
  res.sections.forEach((s, i) => {
    if (s.type === 'table') {
      const chart = chartItems(full.sections[i]) !== null;
      const tall = s.rows.length > TALL_ROWS;
      const dec = columnDecimals(s);
      const later = fold && sectionTab(tabs, s) > 0;            // under All, characters after the first
      const folds = fold && FOLDS.test(s.heading) && !KEEPS.test(s.heading);
      html += `<section class="sec${chart ? ' b-full' : ''}${tall ? ' b-tall' : ''}${folds ? ' folds' : ''}${later ? ' folds-char' : ''}" data-w="${tableWidth(s)}" id="sec${i}"${tabOf(s)}>
        <div class="sec-head"><h3>${esc(s.heading)}</h3>
          <div class="sec-tools">${chart ? `<button class="mini" data-act="toggle-chart" data-i="${i}">Hide chart</button>
            <button class="mini" data-act="svg" data-i="${i}">SVG</button><button class="mini" data-act="png" data-i="${i}">PNG</button>` : ''}
          ${tall ? `<button class="mini" data-act="expand" data-i="${i}" aria-expanded="false">Show all ${s.rows.length} rows</button>` : ''}
          <button class="mini" data-act="copy" data-i="${i}">Copy</button>${folds || later
            ? `<button class="mini fold-btn" data-act="unfold" aria-expanded="false" aria-label="Show ${esc(s.heading)}">Show</button>` : ''}</div></div>
        ${chart ? `<figure class="chart" data-i="${i}" role="img" aria-label="Bar chart of ${esc(s.heading)}"></figure>` : ''}
        <div class="tbl" tabindex="0" role="region" aria-label="${esc(s.heading)}"><table>
          <thead><tr>${s.columns.map(c => `<th scope="col">${esc(c)}</th>`).join('')}</tr></thead>
          <tbody>${s.rows.map(r => `<tr>${r.map((v, j) => {
            const tip = starTip(v);
            return `<td class="${cellClass(s.columns[j] || '', v)}${tip ? ' has-tip' : ''}"${tip ? ` title="${esc(tip)}"` : ''}>${alignNum(v, dec[j])}</td>`;
          }).join('')}</tr>`).join('')}</tbody>
        </table></div>${sigKey(s)}${fixButtons(s)}</section>`;
    } else if (s.type === 'chart') {
      html += `<section class="sec b-full" id="sec${i}"${tabOf(s)}>
        <div class="sec-head"><h3>${esc(s.title)}</h3>
          <div class="sec-tools">${s.kind === 'surface3d' ? `<button class="mini" data-act="contour" data-i="${i}">Contour view</button>` : ''}
          ${/3d$/.test(s.kind) ? `<button class="mini" data-act="reset3d" data-i="${i}">Reset view</button>` : ''}
          <button class="mini" data-act="svg" data-i="${i}">SVG</button>
          <button class="mini" data-act="png" data-i="${i}">PNG</button></div></div>
        <figure class="chart graph${/3d$/.test(s.kind) ? ' rot' : ''}${s.kind === 'field' ? ' scrollx' : ''}" data-i="${i}" data-kind="${esc(s.kind)}"
          role="img" aria-label="${esc(s.title)}${/3d$/.test(s.kind) ? ' — drag or use the arrow keys to rotate' : ''}" ${/3d$/.test(s.kind) ? 'tabindex="0"' : ''}></figure></section>`;
    } else if (s.type === 'note') {
      const warn = /warning/i.test(s.heading || '');
      const text = `${s.heading ? `<b>${esc(s.heading)}:</b> ` : ''}${esc(s.text)}`;
      // a note that explains the tile above it goes inside that tile, so it does not break the row of tiles
      if (!warn && !/^data$/i.test(s.heading || '') && html.endsWith('</section>')) {
        html = html.slice(0, -'</section>'.length) + `<p class="tile-note">${text}</p></section>`;
      } else {
        html += `<div class="note b-full${warn ? ' warn' : ''}"${tabOf({ heading: s.heading })}>${text}</div>`;
      }
    }
  });
  html += '</div>';
  html += `<p class="cite-chip"><a class="mini" href="/cite" target="_blank" rel="noopener">How to cite SK Stat</a></p>`;
  out.innerHTML = html;
  out.classList.remove('stale');
  out.hidden = false;
  if (tabs) setupCharTabs(out);
  layoutBento();
  markScrollTables(out);
  enter(out);
  $$('.sec', out).forEach((sec, k) => sec.style.setProperty('--si', String(Math.min(k, 12))));
  animateCharts(out);
  drawCharts();
  if (scroll) out.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
}

/** On a phone a long result opens with these tables folded to their heading; ANOVA, means and C.D. stay open. Print and
 *  every export always hold all of them. */
const FOLDS = / x |within|at (the )?same|pairwise|combination|assumption checks|two-way/i;
const KEEPS = /ANOVA$|\bSE and|^General|^Summary/i;
function unfold(sec) {
  const btn = sec && $('.fold-btn', sec);
  if (!btn) return;
  const open = sec.classList.toggle('unfolded');
  btn.textContent = open ? 'Hide' : 'Show';
  btn.setAttribute('aria-expanded', String(open));
  drawCharts();
  fitTables();
  markScrollTables(sec);
}

/* ---------- decimals: 2, 3 or 4 on screen, in copies and in exports; the calculation is not touched ---------- */
const DECIMALS_KEY = 'opstat-decimals';
const decimals = () => { const d = +store.get(DECIMALS_KEY, 4); return [2, 3].includes(d) ? d : 4; };
/** Round the digits of a displayed number (at most 4 decimals), half away from zero. down: the unrounded value is just
 *  below the half, as the server says. Works on the text, so 1.005 is not at the mercy of binary fractions. */
function roundText(text, d, down) {
  const m = /^([-+−]?)(\d+)(?:\.(\d+))?$/.exec(text);
  if (!m) return text;
  const frac = (m[3] || '').padEnd(d + 1, '0');
  if (d < 4 && +text !== 0 && Math.abs(+text) < 0.5 * 10 ** -d) return text;      // would read 0: keep its digits
  let n = BigInt(m[2] + frac.slice(0, d));
  if (frac[d] >= '5' && !(down && /^50*$/.test(frac.slice(d)))) n += 1n;
  const s = String(n).padStart(d + 1, '0');
  return `${n === 0n ? '' : m[1]}${s.slice(0, -d)}.${s.slice(-d)}`;
}
/** Tables that are never shortened: matrices of p values (their columns are named after the variables), and transformed
 *  data, which people paste into the next analysis. Coefficients of an equation too: 0.0062x² is not 0.01x². */
const FULL_DECIMALS = /\bp[- ]values? of\b|transformed (data|values)|fitted equations|regression coefficient|(^|: )coefficients$/i;
/** The result with every table at the chosen decimals. p values keep their 4; counts and df stay whole. */
function shownResult(res) {
  const d = decimals();
  if (d === 4) return res;
  const cut = s => {
    const down = new Set(((s.down || {})[d] || []).map(([i, j]) => `${i},${j}`));
    const isFrac = v => typeof v === 'number' && !Number.isInteger(v);
    const pad = s.columns.map((c, j) => !/^(value|statistic|result|df|n)$/i.test(c)
      && s.rows.filter(r => isFrac(r[j])).length * 2 > s.rows.filter(r => typeof r[j] === 'number').length);
    return { ...s, rows: s.rows.map((r, i) => r.map((v, j) => (typeof v !== 'number' || isPColumn(s.columns[j]) || j === 0
      || !(isFrac(v) || pad[j]) ? v : roundText(String(v), d, down.has(`${i},${j}`))))) };
  };
  return { ...res, sections: res.sections.map(s => (s.type === 'table' && !FULL_DECIMALS.test(s.heading) ? cut(s) : s)) };
}
/** Displayed 4-decimal number -> the same cell at the chosen decimals, so sentences agree with the tables. */
function cellMap(res) {
  const map = new Map(), cut = shownResult(res), names = new Set();
  if (cut === res) return map;
  res.sections.forEach((s, k) => s.type === 'table' && s.rows.forEach((r, i) => r.forEach((v, j) => {
    if (j === 0) (String(v).match(/\d+\.\d+/g) || []).forEach(t => names.add(t));
    else if (typeof v === 'number' && !Number.isInteger(v) && !isPColumn(s.columns[j])) map.set(String(v), cut.sections[k].rows[i][j]);
  })));
  names.forEach(t => map.delete(t));                   // "N 37.5 kg" is a treatment's name, not a result
  return map;
}
/** No lookbehind here: Safari before 16.4 refuses to load a file that contains one. */
const roundWords = (text, map) => (map.size ? text.split(/(\by = [^(]*|\(b = [^,]*)/).map((part, i) => (i % 2 ? part      // an equation stays exact
  : part.replace(/(p [=<] )?(\d[\d.]*\d)/g, (all, p, t) => {
    if (p || !/^\d+\.\d+$/.test(t)) return all;
    return map.get(t) ?? map.get('-' + t)?.replace(/^-/, '') ?? all;
  }))).join('') : text);

/** The answer first: is each effect significant, which mean is highest and which are at par with it. */
function summaryCard(res) {
  if (!Array.isArray(res.summary) || !res.summary.length) return '';
  const map = cellMap(res), num = t => esc(map.get(t) ?? t), MAX = 6;
  const line = (e, char) => {
    const what = e.effect === 'Treatments' ? 'Treatments' : / x /.test(e.effect) ? `${e.effect} interaction` : e.effect;
    let s = `<b>${esc(what)}</b>: <span class="sum-tag${e.level ? ' yes' : ''}">${e.level ? `significant at ${e.level}%` : 'not significant'}</span> <span class="muted">(${esc(e.p)})</span>`;
    if (e.top) {
      s += `. Highest mean: <b>${esc(e.top[0])}</b> (${num(e.top[1])})`;
      if (e.par) {
        const more = e.par.length - MAX;
        s += e.par.length ? `, at par with ${e.par.slice(0, MAX).map(p => `${esc(p[0])} (${num(p[1])})`).join(', ')}${more > 0 ? ` and ${more} more` : ''}`
          : ', above all the others';
      }
      if (e.cd) s += `. C.D. (5%) ${num(e.cd)}`;
    } else if (!e.level && e.means) s += '. Its means do not differ at 5%';
    return `<li>${s}.</li>`;
  };
  const block = c => {
    const cv = c.cv.length ? `<p class="small muted">C.V. ${c.cv.map(([k, v]) => `${num(v)}%${k ? ` (${esc(k)})` : ''}`).join(', ')}</p>` : '';
    return `${c.character ? `<h4>${esc(c.character)}</h4>` : ''}<ul>${c.effects.map(line).join('')}</ul>${cv}`;
  };
  const head = res.summary.slice(0, 3), rest = res.summary.slice(3);
  return `<section class="summary-card" aria-labelledby="sumHead"><h3 id="sumHead">In short</h3>${head.map(block).join('')}${rest.length
    ? `<details><summary>${rest.length} more character${rest.length > 1 ? 's' : ''}</summary>${rest.map(block).join('')}</details>` : ''}
    ${res.summary.some(c => c.effects.some(e => e.top)) ? '<p class="small muted">“Highest” is not always best: for disease, lodging or cost, look for the lowest mean.</p>' : ''}</section>`;
}
/** What Copy all, CSV, Excel and Word write: the chosen decimals, and the title says so when the data is the example. */
function exportResult() {
  const res = shownResult(state.lastResult);
  return isExample(state.lastFields || getValues()) ? { ...res, title: `${res.title} (example data)` } : res;
}

/** The character names of a several-character result (one tab each), or null. */
const resultTabs = res => (Array.isArray(res.tabs) && res.tabs.length > 1 ? res.tabs : null);
/** Index of the character a section belongs to (its heading starts with "<character>: "), or -1. */
function sectionTab(tabs, s) {
  if (!tabs) return -1;
  const label = s.heading || s.title || '';
  return tabs.findIndex(ch => label.startsWith(ch + ': ') || label.includes(' \u2014 ' + ch + ': '));
}

/** Copy all: every table and note in one go, as text (Excel) and HTML (Word). With a character tab selected,
 *  only that character's sections are copied (the shared Data note included); with All, every character. */
function copyAll(res) {
  const tabs = resultTabs(res);
  const sel = $('#out .char-tab[aria-selected="true"]');
  const k = tabs && sel ? +sel.dataset.ctab - 1 : -1;      // -1 = All
  const secs = res.sections.filter(s => (s.type === 'table' || (s.type === 'note' && s.text))
    && (k < 0 || sectionTab(tabs, s) === k || (s.type === 'note' && sectionTab(tabs, s) < 0)));
  const title = k < 0 ? res.title : `${res.title} — ${tabs[k]}`;
  const noteText = s => (s.heading ? s.heading + ': ' : '') + s.text;
  const text = title + '\n\n' + secs.map(s => (s.type === 'table' ? s.heading + '\n' + tableTSV(s) : noteText(s))).join('\n\n')
    + '\n\n' + resultNotice(false);
  const html = `<h3>${esc(title)}</h3>` + secs.map(s => (s.type === 'table' ? tableHTML(s) : `<p>${esc(noteText(s))}</p>`)).join('')
    + `<p><small>${resultNotice(false)}</small></p>`;
  copyText(text, k < 0 ? 'All results' : `${tabs[k]} results`, html);
}

/** Tab strip over the per-character sections: All shows everything, a character shows only its own sections.
 *  Hiding is by the hidden attribute only; Copy all follows the selected tab, Excel / CSV / Print keep everything. */
function setupCharTabs(root) {
  const tabs = $$('.char-tab', root);
  const panel = $('#ctabpanel', root);
  const toc = $('.toc', root);
  const copyBtn = $('[data-act="copy-all"]', root);
  const off = (el, k) => { const own = el.dataset.tab; return k > 0 && (own === undefined || +own !== k - 1); };
  const show = (k, focus) => {
    tabs.forEach((t, j) => { t.setAttribute('aria-selected', String(j === k)); t.tabIndex = j === k ? 0 : -1; });
    if (copyBtn) {
      copyBtn.textContent = k > 0 ? `Copy ${tabs[k].textContent}` : 'Copy all';
      copyBtn.title = k > 0 ? `Copy every ${tabs[k].textContent} table in one go` : 'Copy every table of every character in one go';
    }
    panel.setAttribute('aria-labelledby', 'ctab' + k);
    panel.classList.toggle('one-char', k > 0);
    [...panel.children].forEach(el => { el.hidden = off(el, k); });
    if (toc) {                                       // the section chips follow the selected character
      const links = $$('a', toc);
      links.forEach(a => { a.hidden = off(a, k); });
      toc.hidden = links.every(a => a.hidden);
    }
    if (focus) tabs[k].focus();
    layoutBento();
    drawCharts();
  };
  tabs.forEach((t, k) => {
    t.addEventListener('click', () => show(k, false));
    t.addEventListener('keydown', e => {
      const n = tabs.length;
      const to = { ArrowRight: (k + 1) % n, ArrowLeft: (k + n - 1) % n, Home: 0, End: n - 1 }[e.key];
      if (to === undefined) return;
      e.preventDefault();
      show(to, true);
    });
  });
}

/* ---------- bento results: each table is a tile sized to its content, small tiles share a row ---------- */
const TALL_ROWS = 12;            // longer tables scroll inside their tile (Show all opens them)
function tableWidth(s) {
  // natural width of the table: per column the longest of heading and cells, ~7.5 px a character plus padding
  return Math.round(s.columns.reduce((w, c, j) =>
    w + 30 + 7.5 * Math.max(String(c).length, ...s.rows.map(r => String(r[j] ?? '').length)), 0));
}

/** Pack the tiles row by row in their original order on a 6-column grid: each takes the columns its table
 *  needs, and the space left at the end of a row is shared among that row's tiles, so rows have no gaps. */
function layoutBento() {
  const grid = $('#out .bento');
  if (!grid || !grid.clientWidth) return;
  const COLS = 6, GAP = 14, W = grid.clientWidth;
  const col = (W - GAP * (COLS - 1)) / COLS;
  let row = [];
  const flush = () => {
    let spare = COLS - row.reduce((a, t) => a + t.span, 0);
    const order = [...row].sort((a, b) => b.span - a.span);      // the widest tiles grow first
    for (let k = 0; spare > 0 && row.length; k++, spare--) order[k % order.length].span++;
    row.forEach(t => { t.el.style.gridColumn = `span ${t.span}`; });
    row = [];
  };
  [...grid.children].forEach(el => {
    if (el.hidden) return;
    if (W < 620 || el.classList.contains('b-full') || !el.dataset.w) { flush(); el.style.gridColumn = '1 / -1'; return; }
    const span = Math.min(COLS, Math.max(2, Math.ceil((+el.dataset.w + 28 + GAP) / (col + GAP))));
    if (row.reduce((a, t) => a + t.span, 0) + span > COLS) flush();
    row.push({ el, span });
  });
  flush();
  fitTables();
}

/* ---------- decimal alignment: presentation only; copy and export read the untouched values ---------- */
const PLAIN_NUM = /^([-+−]?\d+)(?:\.(\d+))?$/;
/** Per column (not the label column): the most decimals among its plain numbers, or 0 when nothing needs aligning. */
function columnDecimals(s) {
  return s.columns.map((_, j) => (j === 0 ? 0 : Math.max(0, ...s.rows.map(r => {
    const m = PLAIN_NUM.exec(String(r[j] ?? '').trim());
    return m && m[2] ? m[2].length : 0;
  }))));
}
/** The number split into integer and fraction parts; the fraction part has a fixed width, so decimal points line up.
 *  No digit is added or removed. Text, "< 0.0001", dashes and letters are returned as they are. */
function alignNum(v, maxd) {
  const str = String(v ?? ''), m = PLAIN_NUM.exec(str);
  if (!m || !maxd) return esc(v);
  return `<span class="ni">${esc(m[1])}</span><span class="nf" style="min-width:${maxd + 1}ch">${m[2] ? '.' + esc(m[2]) : ''}</span>`;
}

/** A table that fits its tile is not a scroll container, so its header can stick to the page below the top bar;
 *  one that is wider than its tile scrolls sideways (and its header sticks inside it). */
function fitTables() {
  const all = $$('#out .tbl');
  all.forEach(t => t.classList.remove('fits'));
  all.filter(t => t.offsetParent !== null && !t.closest('.b-tall:not(.expanded)') && t.scrollWidth <= t.clientWidth + 1).forEach(t => t.classList.add('fits'));
}

/** Text that Excel would run as a formula (=, +, -, @ at the start and not a number) gets a leading apostrophe,
 *  so a treatment name such as '=HYPERLINK(...)' stays text when results are pasted or opened in Excel. */
const cellSafe = v => {
  const t = String(v ?? '');
  return /^[=+\-@\t\r]/.test(t) && !/^[+-]?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?$/i.test(t.trim()) ? "'" + t : t;
};
const tableTSV = s => [s.columns, ...s.rows].map(r => r.map(cellSafe).join('\t')).join('\n');
/** A clean HTML table (inline borders) that Word and Google Docs keep as a real table when pasted. */
function tableHTML(s, caption = true) {
  const td = 'style="border:1px solid #000;padding:2px 6px;"';
  const head = s.columns.map(c => `<th ${td}>${esc(c)}</th>`).join('');
  const body = s.rows.map(r => `<tr>${r.map(v => `<td ${td}>${esc(v)}</td>`).join('')}</tr>`).join('');
  return `${caption && s.heading ? `<p><b>${esc(s.heading)}</b></p>` : ''}<table border="1" cellspacing="0" cellpadding="3" style="border-collapse:collapse;"><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table>`;
}
async function copyText(text, what, html = '') {
  try {
    if (html && window.ClipboardItem && navigator.clipboard.write) {
      try {
        await navigator.clipboard.write([new ClipboardItem({
          'text/html': new Blob([`<html><body>${html}</body></html>`], { type: 'text/html' }),
          'text/plain': new Blob([text], { type: 'text/plain' }),
        })]);
        (/results$/.test(what) ? exportToast : toast)(`${what} copied — paste into Excel or Word`);
        return;
      } catch (e) { /* fall back to plain text below */ }
    }
    await navigator.clipboard.writeText(text);
    (/results$/.test(what) ? exportToast : toast)(`${what} copied — paste into Excel or Word`);
  } catch (e) { toast('Copy failed — select the table and press Ctrl+C'); }
}
function download(blob, name) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}
function downloadCSV() {
  const q = raw => { const v = cellSafe(raw); return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
  const res = exportResult();
  let csv = q(res.title) + '\n' + q(resultNotice(false)) + '\n\n';
  res.sections.forEach(s => {
    if (s.type === 'table') csv += q(s.heading) + '\n' + [s.columns, ...s.rows].map(r => r.map(q).join(',')).join('\n') + '\n\n';
    else if (s.type === 'note') csv += q(s.text) + '\n\n';
  });
  download(new Blob(['﻿' + csv], { type: 'text/csv' }), state.current.id + '_results.csv');
  exportToast('CSV downloaded');
}
async function chartImages() {
  const charts = [];
  for (const fig of $$('#out .chart')) {
    const i = +fig.dataset.i;
    try {
      const c = exportChart(i, 760);
      charts.push({ i, png: await blobToB64(await svgToPng(c.svg, c.w, c.h, 2)), w: c.w, h: c.h,
                    title: state.lastResult.sections[i].type === 'chart' ? c.title : '' });
    } catch (e) { /* a graph that cannot be rendered is left out; the tables still export */ }
  }
  return charts;
}
async function exportFile(kind) {
  const m = state.current;
  const body = { result: exportResult(), inputs: inputSummary(), module: m.name, decimals: decimals() };
  body.charts = await chartImages();
  return fetch('/api/export/' + kind, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
}
async function downloadDOCX() {
  toast('Preparing Word file…');
  const id = state.current.id;
  let r;
  try { r = await exportFile('docx'); } catch (e) { toast(NET_ERROR); return; }
  if (!r.ok) { toast('Word export failed'); return; }
  download(await r.blob(), id + '_results.docx');
  exportToast('Word file downloaded');
}
async function downloadXLSX() {
  toast('Preparing Excel file…');
  const r = await exportFile('xlsx');
  if (!r.ok) { toast('Excel export failed'); return; }
  download(await r.blob(), `${state.current.id}_${fileStem(state.lastResult.title)}.xlsx`);
  exportToast('Excel file downloaded');
}

/* ---------- standard data sheet: hand it to another analysis, or save it as Excel ---------- */
function useSheet(id, use) {
  select(id);
  const vals = { data: use.data };
  if (id === 'multichar') Object.assign(vals, { t: String(use.t), r: String(use.r), k: String(use.k), layout: 'auto' });
  setValues(vals);
  $$('textarea', $('#formCard')).forEach(updateStatus);
  saveDraft();
  $('#formCard').scrollIntoView({ block: 'start' });
  toast(`Data sheet loaded — check the options, then Analyse`);
}
async function downloadSheet(data) {
  const r = await fetch('/api/template', { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ data }) });
  if (!r.ok) { toast('Could not prepare the Excel file'); return; }
  download(await r.blob(), 'SK_Stat_data_sheet.xlsx');
}

/* ---------- print / PDF: light theme, report header, graphs re-drawn for paper ---------- */
let printState = null;
function beforePrint() {
  if (!state.lastResult || printState) return;
  printState = { title: document.title, theme: document.documentElement.dataset.theme };
  document.documentElement.dataset.theme = 'light';
  document.title = `${state.lastResult.title} — SK Stat`;      // browsers use it as the PDF file name
  drawCharts(true);
}
function afterPrint() {
  if (!printState) return;
  document.title = printState.title;
  if (printState.theme === undefined) delete document.documentElement.dataset.theme;
  else document.documentElement.dataset.theme = printState.theme;
  printState = null;
  drawCharts(true);
}

const APP_VERSION = (document.querySelector('meta[name=app-version]') || {}).content || '';
/** The no-claim-of-accuracy line shown under every result, in print and (in server-side form) in Excel exports. */
function resultNotice(link = true) {
  const see = link ? `See the <a href="/disclaimer" target="_blank" rel="noopener">Disclaimer</a>.` : 'See the Disclaimer.';
  return `Computed by SK Stat ${esc(APP_VERSION)}. Results are provided as is, without any claim of accuracy \u2014 verify before use in research or publication. ${see}`;
}

function printHeader(res) {
  const now = new Date().toLocaleString(undefined, { day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit' });
  const rows = inputSummary().map(([label, v]) => {
    const text = String(v);
    if (text.includes('\n')) {
      const lines = text.trim().split('\n');
      const blocks = text.trim().split(/\n\s*\n/).length;
      return [label, `${lines.filter(l => l.trim()).length} rows${blocks > 1 ? ` in ${blocks} blocks` : ''} of data`];
    }
    return [label, text || '—'];
  });
  return `<div class="print-head">
    <div class="ph-brand"><span class="ph-logo"></span>SK Stat <span>· statistics for agricultural research</span></div>
    <h1>${esc(res.title)}${isExample(state.lastFields || getValues()) ? ' (example data)' : ''}</h1>
    <p class="ph-meta">${esc(state.current.name)} · ${esc(state.current.group)} · ${esc(now)}</p>
    <table class="ph-inputs"><tbody>${rows.map(([l, v]) => `<tr><th>${esc(l)}</th><td>${esc(v)}</td></tr>`).join('')}</tbody></table>
    <p class="ph-notice">${resultNotice(false)} Analysed with SK Stat v${esc(APP_VERSION)} (${esc(location.origin)}). How to cite: ${esc(location.origin)}/cite</p>
  </div>`;
}

/* ------------------------------------------------------------------ upload */
function readAsBase64(file) {
  return new Promise((resolve, reject) => {
    const fr = new FileReader();
    fr.onload = () => resolve(String(fr.result).split(',')[1] || '');
    fr.onerror = () => reject(fr.error);
    fr.readAsDataURL(file);
  });
}

async function startUpload(file, target, sheet = null) {
  if (!file) return;
  if (file.size > UPLOAD_MAX) { toast('This file is larger than 3 MB. Save only the sheet you need, or as .csv, and try again.'); return; }
  let b64;
  try { b64 = await readAsBase64(file); } catch (e) { toast('Could not read the file'); return; }
  const r = await fetch('/api/upload', { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ filename: file.name, content_b64: b64, sheet }) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) {
    const err = $('#err');
    err.innerHTML = `<div class="alert" role="alert" tabindex="-1">${mascot('worried', 'in-alert')}<div>${esc(httpErrorMessage(r.status, j).replace(/^File problem:\s*/, ''))}</div></div>`;
    return;
  }
  const hasNames = state.current.fields.some(f => f.name === 'names');
  state.upload = { file, target, data: j, skipHeader: j.header_guess, skipCol: j.label_col_guess, namesFrom: 'none', hasNames };
  if (state.current.raw || state.current.own_headings || (state.current.long && j.long_guess)
      || (state.current.match_labels && j.label_col_guess)) {
    // this module reads headings and label columns itself, so import the sheet unchanged
    Object.assign(state.upload, { skipHeader: false, skipCol: false, hasNames: false, keepAll: true });
  } else if (hasNames && !isLabelField(state.current.fields.find(f => f.name === target))) {
    state.upload.namesFrom = j.label_col_guess ? 'col' : j.header_guess ? 'header' : 'none';
  }
  renderUpload();
  const dlg = $('#uploadDlg');
  if (!dlg.open) dlg.showModal();
}

const AUTO_COUNTS = ['t', 'r', 'k'];    // quick-paste counts: left blank, they are read from the sheet

function uploadRows() {
  const u = state.upload;
  let seenFirst = false;
  return u.data.rows.map(r => {
    if (!r.length) return { blank: true, cells: [] };
    const header = !seenFirst;
    seenFirst = true;
    return { header, cells: r };
  });
}

function renderUpload() {
  const u = state.upload;
  const d = u.data;
  $('#uploadInfo').textContent = `${u.file.name} — ${d.n_rows} rows × ${d.n_cols} columns in the file, headings included${d.sheet ? ` (sheet “${d.sheet}”)` : ''}.`;
  const opts = [];
  if (d.sheets && d.sheets.length > 1) {
    opts.push(`<label>Sheet <select id="upSheet">${d.sheets.map(s => `<option ${s === d.sheet ? 'selected' : ''}>${esc(s)}</option>`).join('')}</select></label>`);
  }
  if (u.keepAll) {
    // this analysis reads the heading row and label columns itself: nothing to leave out
    opts.push('<p class="up-note">Headings and label columns are kept: this analysis reads names, levels and replications from them.</p>');
  } else {
    opts.push(`<label><input type="checkbox" id="upHeader" ${u.skipHeader ? 'checked' : ''}> First row is a heading — leave it out</label>`);
    opts.push(`<label><input type="checkbox" id="upCol" ${u.skipCol ? 'checked' : ''}> First column holds labels — leave it out</label>`);
  }
  if (u.hasNames) {
    opts.push(`<label>Use as names <select id="upNames">
      <option value="none" ${u.namesFrom === 'none' ? 'selected' : ''}>Don't change names</option>
      <option value="col" ${u.namesFrom === 'col' ? 'selected' : ''}>First column (row labels)</option>
      <option value="header" ${u.namesFrom === 'header' ? 'selected' : ''}>Heading row (column labels)</option></select></label>`);
  }
  $('#uploadOpts').innerHTML = opts.join('');
  const rows = uploadRows().slice(0, 14);
  const ncol = d.n_cols;
  $('#uploadPreview').innerHTML = `<table><tbody>${rows.map(r => r.blank
    ? `<tr class="blank"><td colspan="${ncol}"></td></tr>`
    : `<tr class="${r.header && u.skipHeader ? 'cut' : ''}">${Array.from({ length: ncol }, (_, j) =>
      `<td class="${j === 0 && u.skipCol ? 'cut' : ''}">${esc(r.cells[j] ?? '')}</td>`).join('')}</tr>`).join('')}
    ${d.rows.length > 14 ? `<tr><td colspan="${ncol}" class="na">… ${d.rows.length - 14} more rows</td></tr>` : ''}</tbody></table>`;
  const sheetSel = $('#upSheet');
  if (sheetSel) sheetSel.onchange = () => startUpload(u.file, u.target, sheetSel.value);
  if ($('#upHeader')) $('#upHeader').onchange = e => { u.skipHeader = e.target.checked; renderUpload(); };
  if ($('#upCol')) $('#upCol').onchange = e => { u.skipCol = e.target.checked; renderUpload(); };
  const ns = $('#upNames');
  if (ns) ns.onchange = e => { u.namesFrom = e.target.value; };
}

function insertUpload() {
  const u = state.upload;
  const rows = uploadRows();
  const body = rows.filter(r => r.blank || !(r.header && u.skipHeader));
  const lines = body.map(r => (r.blank ? '' : (u.skipCol ? r.cells.slice(1) : r.cells).join('\t')));
  const ta = $('#f_' + u.target);
  ta.value = lines.join('\n').replace(/^\n+|\n+$/g, '');
  if (u.hasNames && u.namesFrom !== 'none') {
    let names = [];
    if (u.namesFrom === 'col') names = body.filter(r => !r.blank).map(r => r.cells[0]).filter(Boolean);
    else { const h = rows.find(r => r.header); if (h) names = (u.skipCol ? h.cells.slice(1) : h.cells).filter(Boolean); }
    // multi-block inputs repeat the row labels per block; keep the first block's set
    names = [...new Set(names)];
    if (names.length) $('#f_names').value = names.join(', ');
  }
  // counts typed for the previous data (or the example) would not fit the new sheet; blank means "read from the sheet"
  const counts = u.keepAll && state.current.id === 'multichar' ? AUTO_COUNTS.filter(k => $('#f_' + k) && $('#f_' + k).value) : [];
  counts.forEach(k => { $('#f_' + k).value = ''; });
  updateStatus(ta);
  saveDraft();
  markStale();
  const n = body.filter(r => !r.blank).length;
  toast(`Imported ${n} rows into “${state.current.fields.find(f => f.name === u.target).label}”`
    + (counts.length ? ' — treatments, replications and characters will be read from the sheet' : ''));
  ta.focus();
}

/* ------------------------------------------------------------------ events */
/* ---------- adjustable menu width (desktop only; on phones the menu is a drawer) ---------- */
const NAV_W = { min: 220, max: 480, def: 280, step: 16 };

function setNavWidth(w, save = true) {
  w = Math.round(Math.min(NAV_W.max, Math.max(NAV_W.min, w)));
  document.documentElement.style.setProperty('--nav-w', w + 'px');
  $('#navResizer').setAttribute('aria-valuenow', String(w));
  if (save) store.set('opstat-nav-w', w);
  return w;
}

function bindNavResizer() {
  const handle = $('#navResizer');
  const desktop = () => !matchMedia('(max-width: 900px)').matches;
  let redraw = 0;
  const changed = w => { setNavWidth(w); clearTimeout(redraw); redraw = setTimeout(() => drawCharts(true), 150); };
  handle.addEventListener('pointerdown', e => {
    if (!desktop() || e.button !== 0) return;
    e.preventDefault();
    handle.setPointerCapture(e.pointerId);
    document.body.classList.add('resizing');
    const left = $('#nav').getBoundingClientRect().left;
    const move = ev => setNavWidth(ev.clientX - left, false);
    const up = ev => {
      handle.removeEventListener('pointermove', move);
      handle.removeEventListener('pointerup', up);
      handle.removeEventListener('pointercancel', up);
      document.body.classList.remove('resizing');
      changed(ev.clientX - left);
    };
    handle.addEventListener('pointermove', move);
    handle.addEventListener('pointerup', up);
    handle.addEventListener('pointercancel', up);
  });
  handle.addEventListener('dblclick', () => changed(NAV_W.def));
  handle.addEventListener('keydown', e => {
    const cur = Number(handle.getAttribute('aria-valuenow')) || NAV_W.def;
    const next = { ArrowLeft: cur - NAV_W.step, ArrowRight: cur + NAV_W.step, Home: NAV_W.min, End: NAV_W.max }[e.key];
    if (next === undefined) return;
    e.preventDefault();
    changed(next);
  });
}

function bind() {
  bindNavResizer();
  $('#themeBtn').addEventListener('click', cycleTheme);
  $('#helpBtn').addEventListener('click', () => $('#helpDlg').showModal());
  $('#helpDlg').addEventListener('click', e => { if (e.target.closest('a[href^="#"]')) $('#helpDlg').close(); });
  // feedback can be opened from the header, the footer links and the help dialog
  document.addEventListener('click', e => {
    const t = e.target.closest('[data-feedback]');
    if (t) { e.preventDefault(); openFeedback(t.dataset.feedback); return; }
    const ask = e.target.closest('[data-request]');
    if (ask) { openFeedback('feature', `Please add: ${ask.dataset.request}`); return; }
    if (e.target.closest('#feedbackDlg [data-close]')) $('#feedbackDlg').close();
  });
  $('#feedbackForm').addEventListener('submit', sendFeedback);
  $('#feedbackForm').addEventListener('change', e => { if (e.target.name === 'kind') updateFeedbackPrompt(); });
  $('#fbMessage').addEventListener('input', e => { $('#fbCount').textContent = String(e.target.value.length); });
  $('#menuBtn').addEventListener('click', () => openNav(!$('#nav').classList.contains('open')));
  $('#scrim').addEventListener('click', () => openNav(false));
  $('#brand').addEventListener('click', e => {
    e.preventDefault();
    if (location.hash) history.pushState(null, '', location.pathname);   // Back returns to the analysis
    showHome();
  });
  $('#search').addEventListener('input', e => buildNav(e.target.value));
  $('#search').addEventListener('keydown', e => {
    if (e.key === 'Enter') { const first = $('.nav-item'); if (first) select(first.dataset.id); }
  });
  $('#navList').addEventListener('click', e => {
    const item = e.target.closest('.nav-item');
    if (item) { select(item.dataset.id); $('#main').focus({ preventScroll: true }); return; }
    const g = e.target.closest('.nav-group > button');
    if (g) toggleGroup(g.parentElement.dataset.group);
  });
  window.addEventListener('hashchange', () => {
    const id = hashId();
    if (hashShare() || hashParam('example') || (id ? !state.current || id !== state.current.id : !document.body.classList.contains('home'))) route();
  });
  const hs = $('#homeSearch');
  if (hs && matchMedia('(max-width: 560px)').matches) hs.placeholder = 'Search, e.g. heritability';
  $('#home').addEventListener('input', e => { if (e.target.id === 'homeSearch') homeSearch(e.target.value); });
  $('#home').addEventListener('keydown', e => {
    if (e.target.id === 'homeSearch' && e.key === 'Enter') { const first = $('#homeResults a'); if (first) location.hash = first.getAttribute('href'); }
  });
  $('#home').addEventListener('click', e => {
    if (e.target.closest('[data-home=browse]')) $('#allAnalyses').scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  document.addEventListener('click', e => { const b = e.target.closest('[data-forget]'); if (b) forgetMyData(b); });
  $('#shareOk').addEventListener('click', () => {
    store.set(SHARE_OK_KEY, 1);
    const fn = pendingShare;
    pendingShare = null;
    if (fn) fn();
  });
  $('#shareDlg').addEventListener('close', () => { pendingShare = null; });
  const card = $('#formCard');
  card.addEventListener('submit', e => { e.preventDefault(); run(); });
  card.addEventListener('input', e => { if (e.target.matches('textarea')) updateStatus(e.target); queueRowPreview(); saveDraft(); markStale(); });
  card.addEventListener('change', () => { saveDraft(); markStale(); });
  // Tab types a tab inside a data box (the column separator Excel uses); Esc and then Tab moves on as usual
  card.addEventListener('keydown', e => {
    const ta = e.target;
    if (!ta.matches || !ta.matches('textarea')) return;
    if (e.key === 'Escape') { ta.dataset.tabOut = '1'; return; }
    if (e.key !== 'Tab' || e.shiftKey || e.ctrlKey || e.altKey || e.metaKey) { delete ta.dataset.tabOut; return; }
    if (ta.dataset.tabOut) { delete ta.dataset.tabOut; return; }
    e.preventDefault();
    ta.setRangeText('\t', ta.selectionStart, ta.selectionEnd, 'end');
    ta.dispatchEvent(new Event('input', { bubbles: true }));
  });
  card.addEventListener('click', e => {
    const li = e.target.closest('.pick-list [role=option]');
    if (li) { choosePick(li); return; }
    const b = e.target.closest('[data-act]');
    if (!b) return;
    const m = state.current;
    const act = b.dataset.act;
    if (act === 'upload') { const fi = $('#fileInput'); fi.dataset.target = b.dataset.target; fi.value = ''; fi.click(); }
    else if (act === 'example-all') {
      // the example is a whole set: data together with its counts, levels, names and options
      const prev = getValues(), hadDraft = !!store.get(draftKey(m.id));
      store.del(draftKey(m.id)); setValues(defaults(m)); $('#draftSlot').innerHTML = '';
      $$('textarea', card).forEach(updateStatus); $('#err').innerHTML = '';
      toast('Example loaded into every field.', { label: 'Undo', run: () => {
        if (state.current !== m) return;
        setValues(prev); $$('textarea', card).forEach(updateStatus); saveDraft();
        if (hadDraft) showDraftPill();
        toast('Restored');
      } });
    } else if (act === 'clear-all' || act === 'own-data') {
      const prev = getValues();
      clearAll(m);
      markStale();
      if (act === 'own-data') $('textarea', card).focus();      // the button itself has just been hidden
      toast('Cleared.', { label: 'Undo', run: () => {
        if (state.current !== m) return;
        setValues(prev); $$('textarea', card).forEach(updateStatus); saveDraft(); toast('Restored');
      } });
    } else if (act === 'pick') {
      if (b.getAttribute('aria-expanded') === 'true') closePicks(); else openPick(b);
    } else if (act === 'info') {
      const panel = $('#f_' + b.dataset.target + '_info');
      const open = panel.hidden;
      $$('.field-info', card).forEach(p => { p.hidden = true; });
      $$('.info-btn', card).forEach(x => x.setAttribute('aria-expanded', 'false'));
      panel.hidden = !open;
      b.setAttribute('aria-expanded', String(open));
    }
  });
  // an open explanation closes on Escape or a click elsewhere
  card.addEventListener('change', e => { if (e.target.matches('select.native-select')) syncPick(e.target); });
  card.addEventListener('keydown', e => {
    const btn = e.target.closest('.pick');
    if (btn && ['ArrowDown', 'ArrowUp'].includes(e.key)) { e.preventDefault(); openPick(btn); return; }
    const li = e.target.closest('.pick-list [role=option]');
    if (!li) return;
    const items = $$('[role=option]', li.parentElement);
    const k = items.indexOf(li);
    const go = n => { e.preventDefault(); const t = items[Math.max(0, Math.min(items.length - 1, n))]; t.focus(); t.scrollIntoView({ block: 'nearest' }); };
    if (e.key === 'ArrowDown') go(k + 1);
    else if (e.key === 'ArrowUp') go(k - 1);
    else if (e.key === 'Home') go(0);
    else if (e.key === 'End') go(items.length - 1);
    else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choosePick(li); }
    else if (e.key === 'Escape' || e.key === 'Tab') {
      if (e.key === 'Escape') e.preventDefault();
      const b2 = $('.pick', li.closest('.pick-wrap'));
      closePicks();
      if (e.key === 'Escape') b2.focus();
    }
  });
  document.addEventListener('click', e => {
    if (!e.target.closest('.pick-wrap')) closePicks();
    if (e.target.closest('.info-btn, .field-info')) return;
    $$('.field-info').forEach(p => { p.hidden = true; });
    $$('.info-btn').forEach(x => x.setAttribute('aria-expanded', 'false'));
  });
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    const open = $('.field-info:not([hidden])');
    if (open) { open.hidden = true; const btn = $(`[aria-controls="${open.id}"]`); if (btn) { btn.setAttribute('aria-expanded', 'false'); btn.focus(); } }
  });
  card.addEventListener('change', e => {
    if (e.target.id !== 'fileInput') return;
    const fallback = state.current.fields.find(f => f.type === 'textarea');
    startUpload(e.target.files[0], e.target.dataset.target || (fallback && fallback.name));
  });
  ['dragenter', 'dragover'].forEach(ev => card.addEventListener(ev, e => {
    const d = e.target.closest('.drop');
    if (!d || !e.dataTransfer || ![...e.dataTransfer.types].includes('Files')) return;
    e.preventDefault(); d.classList.add('over');
  }));
  ['dragleave', 'drop'].forEach(ev => card.addEventListener(ev, e => {
    const d = e.target.closest('.drop');
    if (!d) return;
    d.classList.remove('over');
    if (ev === 'drop' && e.dataTransfer && e.dataTransfer.files.length) { e.preventDefault(); startUpload(e.dataTransfer.files[0], d.dataset.target); }
  }));

  document.addEventListener('click', e => {       // #err lives inside the form card, which is rebuilt per analysis
    const b = e.target.closest('#err [data-err]');
    if (!b) return;
    if (b.dataset.err === 'retry') run();
    else if (b.dataset.err === 'action') errorAction();
    else if (b.dataset.err === 'report') reportError();
  });

  // Table of contents: jump to the section in place. The address keeps the analysis id, because the router reads
  // '#<id>' as an analysis and '#sec3' would otherwise send the visitor to the home page.
  $('#out').addEventListener('click', e => {
    const a = e.target.closest('.toc a[href^="#sec"]');
    if (!a) return;
    e.preventDefault();
    const target = document.getElementById(a.getAttribute('href').slice(1));
    if (!target) return;
    if (!target.classList.contains('unfolded')) unfold(target);
    if (target.hidden) $('#ctab0')?.click();          // a character tab hides it: show All first
    const smooth = !matchMedia('(prefers-reduced-motion: reduce)').matches;
    target.scrollIntoView({ behavior: smooth ? 'smooth' : 'auto', block: 'start' });
    if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
    target.focus({ preventScroll: true });
  });
  $('#out').addEventListener('click', e => {
    const b = e.target.closest('[data-act]');
    if (!b) return;
    const res = state.lastResult && shownResult(state.lastResult);
    const act = b.dataset.act;
    if (act === 'copy') copyText(tableTSV(res.sections[+b.dataset.i]), 'Table', tableHTML(res.sections[+b.dataset.i], false));
    else if (act === 'copy-all') copyAll(exportResult());
    else if (act === 'more') b.setAttribute('aria-expanded', String($('#moreActions').classList.toggle('open')));
    else if (act === 'docx') downloadDOCX();
    else if (act === 'unfold') unfold(b.closest('.sec'));
    else if (act === 'decimals') setDecimals(+b.dataset.d);
    else if (act === 'share') confirmShareOnce(shareLink);
    else if (act === 'whatsapp') confirmShareOnce(() => shareWhatsApp(window.open('', '_blank')));
    else if (act === 'fix-transform') assumptionFix('transform');
    else if (act === 'fix-nonpar') assumptionFix('nonpar');
    else if (act === 'writeup') toggleWriteup(b);
    else if (act === 'writeup-copy') copyWriteup();
    else if (act === 'use') useSheet(b.dataset.id, res.use);
    else if (act === 'sheet-copy') copyText(res.use.data, 'Data sheet');
    else if (act === 'sheet-xlsx') downloadSheet(res.use.data);
    else if (act === 'expand') {
      const sec = $(`#sec${b.dataset.i}`);
      const open = sec.classList.toggle('expanded');
      b.textContent = open ? 'Show fewer rows' : `Show all ${res.sections[+b.dataset.i].rows.length} rows`;
      b.setAttribute('aria-expanded', String(open));
      fitTables();
    }
    else if (act === 'csv') downloadCSV();
    else if (act === 'xlsx') downloadXLSX();
    else if (act === 'print') { exportToast('Opening the print dialog — choose “Save as PDF”'); window.print(); }
    else if (act === 'svg' || act === 'png') downloadChart(+b.dataset.i, act);
    else if (act === 'reset3d' || act === 'contour') {
      const fig = $(`#sec${b.dataset.i} .chart`);
      if (act === 'reset3d') { delete fig.dataset.az; delete fig.dataset.el; delete fig.dataset.view; }
      else { fig.dataset.view = fig.dataset.view === 'contour' ? '' : 'contour'; b.textContent = fig.dataset.view ? '3D view' : 'Contour view'; }
      if (act === 'reset3d') { const cb = $(`#sec${b.dataset.i} [data-act=contour]`); if (cb) cb.textContent = 'Contour view'; }
      redraw(fig);
    }
    else if (act === 'toggle-chart') {
      const fig = $(`#sec${b.dataset.i} .chart`);
      fig.hidden = !fig.hidden;
      b.textContent = fig.hidden ? 'Show chart' : 'Hide chart';
      drawCharts();
    }
  });

  // 3D: drag (mouse, pen or touch) or arrow keys rotate the view
  let drag = null;
  $('#out').addEventListener('pointerdown', e => {
    const fig = e.target.closest('.chart.rot');
    if (!fig || fig.dataset.view === 'contour') return;
    drag = { fig, x: e.clientX, y: e.clientY, az: angle(fig.dataset.az, -38), el: angle(fig.dataset.el, 24) };
    fig.setPointerCapture(e.pointerId);
    fig.classList.add('dragging');
  });
  $('#out').addEventListener('pointermove', e => {
    if (!drag) {                                   // hover details for any mark in any graph
      if (e.pointerType !== 'touch') showTip(e.target, e.clientX, e.clientY);
      return;
    }
    hideTip();
    rotate(drag.fig, drag.az + (e.clientX - drag.x) * 0.5, drag.el + (e.clientY - drag.y) * 0.4);
  });
  // touch screens have no hover: a tap shows the details, a tap elsewhere hides them
  $('#out').addEventListener('click', e => { if (e.target.closest('.chart')) showTip(e.target, e.clientX, e.clientY); });
  $('#out').addEventListener('pointerleave', hideTip);
  window.addEventListener('scroll', hideTip, { passive: true });
  const endDrag = () => { if (drag) { drag.fig.classList.remove('dragging'); drag = null; } };
  $('#out').addEventListener('pointerup', endDrag);
  $('#out').addEventListener('pointercancel', endDrag);
  $('#out').addEventListener('keydown', e => {
    const fig = e.target.closest('.chart.rot');
    const d = { ArrowLeft: [-6, 0], ArrowRight: [6, 0], ArrowUp: [0, 5], ArrowDown: [0, -5] }[e.key];
    if (!fig || !d || fig.dataset.view === 'contour') return;
    e.preventDefault();
    rotate(fig, angle(fig.dataset.az, -38) + d[0], angle(fig.dataset.el, 24) + d[1]);
  });
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => drawCharts(true));
  window.addEventListener('beforeprint', beforePrint);
  window.addEventListener('afterprint', afterPrint);
  let resizeTimer;
  window.addEventListener('resize', () => { clearTimeout(resizeTimer); resizeTimer = setTimeout(() => { layoutBento(); drawCharts(); markScrollTables($('#out')); }, 150); });

  $('#uploadDlg').addEventListener('close', () => { if ($('#uploadDlg').returnValue === 'ok' && state.upload) insertUpload(); });

  document.addEventListener('keydown', e => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter' && state.current) { e.preventDefault(); run(); }
    else if (e.key === '/' && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName) && !$('dialog[open]')) {
      e.preventDefault();
      if (document.body.classList.contains('home')) $('#homeSearch').focus();
      else if (matchMedia('(max-width: 900px)').matches) openNav(true); else $('#search').focus();
    } else if (e.key === 'Escape' && $('#nav').classList.contains('open')) openNav(false);
  });
}

async function init() {
  HOME_HTML = $('#home').innerHTML;
  applyTheme(savedTheme());
  setNavWidth(store.get('opstat-nav-w', NAV_W.def), false);
  bind();
  try {
    state.modules = await (await fetch(`/api/modules?v=${encodeURIComponent(APP_VERSION)}`)).json();
  } catch (e) {
    $('#home').hidden = true;
    $('#formCard').hidden = false;
    $('#formCard').innerHTML = `<div class="alert" role="alert">${ICON.alert}<div>Could not load the analyses. Check your connection and reload the page.</div></div>`;
    return;
  }
  route();
}

/** '#rbd' opens that analysis; no hash (or '#home') shows the landing page. */
function route() {
  const id = hashId();
  const shared = hashShare();
  const example = hashParam('example');
  if (id === 'template') showTemplate();
  else if (id === 'which-test') showWizard();
  else if (id === 'examples') showExamples();
  else if (id.startsWith('section/')) showSection(id.slice(8));
  else if (id && id !== 'home' && state.modules.some(m => m.id === id)) {
    select(id, { push: false, restore: !shared && !example });
    if (shared) openShared(id, shared);
    else if (example) openExample(id);
  }
  else showHome();
  document.documentElement.classList.remove('deep');
}
init();
