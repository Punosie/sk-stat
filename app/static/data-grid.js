/* The data grid: spreadsheet cells over a data box. The box (textarea) stays the single source of truth: analysis, drafts,
 * share links and uploads all read and write it. Opening the grid changes nothing; an edit rewrites only the rows it
 * touches, so names with spaces, blank lines between blocks and the original separators survive. Loaded before app.js. */
'use strict';

const DataGrid = (() => {
  const PREF = 'opstat-grid';
  const MAX_ROWS = 200, MAX_COLS = 30, MAX_CELLS = 2400;
  const isNumber = c => /^[-+]?(\d+[.,]?\d*|[.,]\d+)([eE][-+]?\d+)?$/.test(c);
  const isValue = c => c === '' || isNumber(c) || /^(na|nan|\*|\.|-|\?)$/i.test(c);
  const letter = n => { let s = ''; for (; n > 0; n = Math.floor((n - 1) / 26)) s = String.fromCharCode(65 + (n - 1) % 26) + s; return s; };
  const grids = new WeakMap();

  /* ---- text <-> rows. A row is { raw, cells }; raw is what was in the box and is written back as it is until the row is edited */
  function parse(text) {
    const lines = text.replace(/\r/g, '').split('\n'), tabbed = text.includes('\t');
    const cellsOf = l => {
      if (!l.trim()) return [];
      if (tabbed) return l.split('\t').map(c => c.trim());
      if (l.includes(',')) return l.split(',').map(c => c.trim());
      const t = l.trim().split(/\s+/);
      // no separator but spaces: "T1 25.1 26.0" is three cells, "Plant height" is one name
      return t.length > 1 && isValue(t[t.length - 1]) ? t : [l.trim()];
    };
    return { tabbed, rows: lines.map(raw => ({ raw, cells: cellsOf(raw) })) };
  }
  function serialise(rows) {
    const out = rows.map(r => r.raw);
    while (out.length > 1 && !out[out.length - 1].trim()) out.pop();
    return out.join('\n');
  }
  /** One separator for the whole box: the first edit of a comma or space separated box moves its rows to tabs. */
  function toTabs(g) {
    if (g.tabbed) return;
    g.rows.forEach(r => { if (r.cells.length > 1) r.raw = r.cells.join('\t'); });
    g.tabbed = true;
  }
  const rebuild = r => { r.raw = r.cells.some(c => c !== '') ? r.cells.join('\t') : ''; if (!r.raw) r.cells = []; };

  function setCell(g, i, j, v, tidy = false) {
    toTabs(g);
    while (g.rows.length <= i) g.rows.push({ raw: '', cells: [] });
    const r = g.rows[i];
    v = v.replace(/[\t\r\n]+/g, ' ').trim();
    if (v === '' && j >= r.cells.length) return;
    while (r.cells.length <= j) r.cells.push('');
    r.cells[j] = v;
    if (v === '' && tidy) {                                 // a slip typed beside the data and deleted leaves no empty cell behind
      const filled = c => { let n = c.length; while (n && c[n - 1] === '') n--; return n; };
      const others = Math.max(0, ...g.rows.map(x => (x === r ? 0 : filled(x.cells))));
      while (r.cells.length > others && r.cells[r.cells.length - 1] === '') r.cells.pop();
    }
    rebuild(r);
  }

  const width = g => Math.max(0, ...g.rows.map(r => r.cells.length));
  const lastRow = g => { let n = g.rows.length; while (n && !g.rows[n - 1].raw.trim()) n--; return n; };
  /** Text whose separators only the server can sort out (';', quotes, decimal commas) is never shown as cells. */
  const plain = t => !/[;"]/.test(t) && (t.includes('\t') || !(/\d,\d+[ ]+[-+]?\d+,\d/.test(t) || unclear(t)));
  /** Words set apart by spaces only: "Yield Height" over two columns may be two headings or one name. Leave it as text. */
  function unclear(t) {
    if (t.includes(',')) return false;
    const rows = t.split('\n').map(l => l.trim().split(/\s+/)).filter(r => r.length > 1);
    const data = new Set(rows.filter(r => isValue(r[r.length - 1])).map(r => r.length));
    return rows.some(r => !isValue(r[r.length - 1]) && data.has(r.length));
  }
  const fits = text => {
    if (!plain(text)) return false;
    const { rows } = parse(text), w = Math.max(0, ...rows.map(r => r.cells.length));
    return rows.length <= MAX_ROWS && w <= MAX_COLS && rows.length * w <= MAX_CELLS;
  };

  /* ---- drawing */
  function draw(g, focus = null) {
    const n = lastRow(g), w = width(g);
    g.nr = Math.max(n + 2, 7);
    g.nc = Math.max(w + 1, 5);
    const at = focus || g.at || [0, 0];
    g.at = [Math.min(at[0], g.nr - 1), Math.min(at[1], g.nc - 1)];
    const cell = (i, j) => {
      const v = (g.rows[i] && g.rows[i].cells[j]) || '';
      const tab = i === g.at[0] && j === g.at[1] ? 0 : -1;
      return `<td><input type="text" data-r="${i}" data-c="${j}" tabindex="${tab}" value="${esc(v)}" aria-label="${letter(j + 1)}${i + 1}" class="${isValue(v) ? '' : 'txt'}" autocomplete="off" spellcheck="false" autocapitalize="off"></td>`;
    };
    const cols = Array.from({ length: g.nc }, (_, j) => j);
    const keep = [g.box.scrollLeft, g.box.scrollTop];
    g.box.innerHTML = `<table aria-label="${esc(g.label)}"><thead><tr><th></th>${cols.map(j => `<th scope="col">${letter(j + 1)}</th>`).join('')}</tr></thead>
      <tbody>${Array.from({ length: g.nr }, (_, i) => `<tr class="${i < n && !(g.rows[i] && g.rows[i].cells.length) ? 'gap' : ''}"><th scope="row">${i + 1}</th>${cols.map(j => cell(i, j)).join('')}</tr>`).join('')}</tbody></table>`;
    [g.box.scrollLeft, g.box.scrollTop] = keep;
    buttons(g);
    if (focus) go(g, g.at[0], g.at[1]);
  }
  const input = (g, i, j) => g.box.querySelector(`input[data-r="${i}"][data-c="${j}"]`);
  function go(g, i, j) {
    const el = input(g, Math.max(0, Math.min(g.nr - 1, i)), Math.max(0, Math.min(g.nc - 1, j)));
    if (!el) return;
    el.focus();
    el.select();
  }

  /* ---- writing back */
  function write(g) {
    g.text = g.ta.value = serialise(g.rows);
    g.text = g.ta.value;                                    // the box may normalise line ends
    g.ta.dispatchEvent(new Event('input', { bubbles: true }));
  }
  function remember(g) {
    keep(g, g.ta.value);
  }
  function keep(g, text) {
    if (g.undo[g.undo.length - 1] !== text) g.undo.push(text);
    if (g.undo.length > 100) g.undo.shift();
    g.redo = [];
    buttons(g);
  }
  function buttons(g) { g.undoBtn.disabled = !g.undo.length; g.redoBtn.disabled = !g.redo.length; }
  /** The box was changed without the table (typed as text, uploaded, restored): Undo can still go back past that. */
  function outside(g) { if (g.text !== null && g.text !== g.ta.value) keep(g, g.text); }
  function load(g, text) { Object.assign(g, parse(text)); g.text = text; }
  function change(g, fn, focus) {
    remember(g);
    fn();
    write(g);
    if (fits(g.ta.value)) draw(g, focus); else setMode(g, 'text', false);     // checked before drawing thousands of cells
  }
  function step(g, from, to) {
    if (!from.length) return;
    to.push(g.ta.value);
    g.ta.value = from.pop();
    load(g, g.ta.value);
    g.ta.dispatchEvent(new Event('input', { bubbles: true }));
    if (!fits(g.ta.value)) setMode(g, 'text', false); else if (g.on) draw(g, g.at);
    buttons(g);
  }
  const undo = g => step(g, g.undo, g.redo), redo = g => step(g, g.redo, g.undo);

  function paste(g, i, j, text) {
    text = text.replace(/\r\n?/g, '\n').replace(/\n+$/, '');
    // this box alone decides: an analysis with two tables is filled one table at a time
    const f = state.current.fields.find(x => 'f_' + x.name === g.ta.id), same = t => String(t ?? '').replace(/\r/g, '').trim();
    const example = !!same(f.default) && same(f.default) === same(g.ta.value);
    if (example || !g.ta.value.trim()) {                    // the first paste replaces the example as a whole, untouched
      change(g, () => load(g, text), [0, 0]);
      if (example) toast('Your data replaced the example.', { label: 'Undo', run: () => undo(g) });
      return;
    }
    // from Excel: tabs. One column of names ("N 120") stays one column; only rows of plain numbers are split at spaces
    const src = text.includes('\t') || text.includes(',') ? parse(text).rows : text.split('\n').map(l => {
      const t = l.trim().split(/\s+/);
      return { cells: t.every(isNumber) ? t : [l.trim()] };
    });
    change(g, () => src.forEach((r, a) => (r.cells.length ? r.cells : ['']).forEach((v, b) => setCell(g, i + a, j + b, v))), [i, j]);
  }

  const EDIT = {
    'row-add': (g, i) => g.rows.splice(i, 0, { raw: '', cells: [] }),
    'row-del': (g, i) => g.rows.splice(i, 1),
    'col-add': (g, i, j) => { toTabs(g); g.rows.forEach(r => { if (r.cells.length > j) { r.cells.splice(j, 0, ''); rebuild(r); } }); },
    'col-del': (g, i, j) => { toTabs(g); g.rows.forEach(r => { if (r.cells.length > j) { r.cells.splice(j, 1); rebuild(r); } }); },
  };

  function bind(g) {
    g.box.addEventListener('focusin', e => {
      const el = e.target;
      if (!el.dataset || el.dataset.r === undefined) return;
      const old = input(g, g.at[0], g.at[1]);
      if (old) old.tabIndex = -1;
      el.tabIndex = 0;
      g.at = [+el.dataset.r, +el.dataset.c];
      g.before = el.value;
      g.leave = false;
    });
    g.box.addEventListener('input', e => {
      const el = e.target, i = +el.dataset.r, j = +el.dataset.c;
      e.stopPropagation();                                  // the box announces the change once, below
      if (g.before !== null) { remember(g); g.before = null; }   // one undo step per visit to a cell
      setCell(g, i, j, el.value, true);
      el.classList.toggle('txt', !isValue(el.value.trim()));
      el.parentElement.classList.remove('bad');
      write(g);
      if (i >= g.nr - 2 || j >= g.nc - 1) {                 // typing at the edge grows the sheet
        const pos = el.selectionStart;
        draw(g, [i, j]);
        const now = input(g, i, j);
        now.setSelectionRange(pos, pos);
        g.before = null;
      }
    });
    g.box.addEventListener('paste', e => {
      const text = (e.clipboardData || window.clipboardData).getData('text/plain');
      if (!/[\t\n]/.test(text.replace(/\s+$/, '')) && !isExampleOnly(g, text)) return;   // one value goes into the cell as usual
      e.preventDefault();
      paste(g, g.at[0], g.at[1], text);
    });
    g.box.addEventListener('keydown', e => {
      const el = e.target, [i, j] = g.at, k = e.key;
      if (el.dataset.r === undefined) return;
      const all = el.selectionStart === 0 && el.selectionEnd === el.value.length;
      const move = (a, b) => { e.preventDefault(); go(g, a, b); };
      if (e.ctrlKey || e.metaKey) {
        const key = k.toLowerCase();
        if (key === 'z' && !e.shiftKey) { e.preventDefault(); undo(g); return; }
        if (key === 'y' || key === 'z') { e.preventDefault(); redo(g); return; }
      }
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (k === 'Escape') { g.leave = true; return; }
      if (k === 'Tab') {
        if (g.leave) return;                                // Esc, then Tab, moves on to the next control
        const w = Math.max(width(g), 1), last = Math.max(lastRow(g) - 1, 0);
        if (e.shiftKey) { if (j > 0) move(i, j - 1); else if (i > 0) move(i - 1, w - 1); return; }
        if (j < w - 1 || i > last) move(i, j + 1); else move(i + 1, 0);
      } else if (k === 'Enter') move(i + (e.shiftKey ? -1 : 1), j);
      else if (k === 'ArrowDown') move(i + 1, j);
      else if (k === 'ArrowUp') move(i - 1, j);
      else if (k === 'ArrowLeft' && !e.shiftKey && (all || (el.selectionStart === 0 && el.selectionEnd === 0))) move(i, j - 1);
      else if (k === 'ArrowRight' && !e.shiftKey && (all || el.selectionStart === el.value.length)) move(i, j + 1);
      if (k !== 'Escape') g.leave = false;
    });
    g.root.addEventListener('click', e => {
      const b = e.target.closest('[data-dg]');
      if (!b) return;
      if (b.dataset.dg === 'undo') { undo(g); return; }
      if (b.dataset.dg === 'redo') { redo(g); return; }
      const [i, j] = g.at;
      change(g, () => EDIT[b.dataset.dg](g, i, j), [i, j]);
    });
  }
  const isExampleOnly = (g, text) => /[,;]/.test(text) && !g.ta.value.trim();

  /* ---- table or text */
  function setMode(g, mode, save = true) {
    const table = mode === 'table';
    if (save) store.set(PREF, mode);
    g.on = table;
    g.root.hidden = !table;
    g.ta.hidden = table;
    g.seg.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String((b.dataset.mode === 'table') === table)));
    if (table) { outside(g); load(g, g.ta.value); draw(g); }
    updateStatus(g.ta);
  }

  /** Put a grid on a data box. The switch goes in front of the box's own tools. */
  function mount(ta, label) {
    const root = document.createElement('div');
    root.className = 'dg';
    root.innerHTML = `<div class="dg-scroll" role="group" aria-label="${esc(label)}: data table"></div>
      <div class="dg-bar"><button type="button" data-dg="row-add">Insert row</button><button type="button" data-dg="row-del">Delete row</button>
        <button type="button" data-dg="col-add">Insert column</button><button type="button" data-dg="col-del">Delete column</button>
        <button type="button" data-dg="undo" disabled>Undo</button><button type="button" data-dg="redo" disabled>Redo</button><span class="kbd-hint">Paste from Excel into any cell. Esc, then Tab, leaves the table.</span></div>`;
    ta.before(root);
    const seg = document.createElement('span');
    seg.className = 'seg';
    seg.setAttribute('role', 'group');
    seg.setAttribute('aria-label', 'Show the data as');
    seg.innerHTML = '<button type="button" class="tool" data-mode="table">Table</button><button type="button" class="tool" data-mode="text">Text</button>';
    ta.closest('.field').querySelector('.tools').prepend(seg);
    const g = { ta, root, seg, label, box: root.querySelector('.dg-scroll'), undoBtn: root.querySelector('[data-dg="undo"]'), redoBtn: root.querySelector('[data-dg="redo"]'), undo: [], redo: [], at: [0, 0], before: null, on: false, text: null };
    grids.set(ta, g);
    bind(g);
    seg.addEventListener('click', e => {
      const b = e.target.closest('[data-mode]');
      if (!b) return;
      if (b.dataset.mode === 'table' && !fits(ta.value)) { toast(plain(ta.value) ? `The table shows up to ${MAX_ROWS} rows and ${MAX_COLS} columns. This data stays as text.` : 'This data uses separators the table cannot show. It stays as text.'); return; }
      setMode(g, b.dataset.mode);
    });
    const phone = matchMedia('(max-width: 620px)').matches;
    setMode(g, store.get(PREF, phone ? 'text' : 'table') === 'table' && fits(ta.value) ? 'table' : 'text', false);
  }

  /** The box was changed from outside (example, upload, restore, clear): show it again. */
  function sync(ta) {
    const g = grids.get(ta);
    if (!g || !g.on || g.text === ta.value) return;
    if (!fits(ta.value)) { setMode(g, 'text', false); return; }
    outside(g);
    load(g, ta.value);
    draw(g);
  }
  /** "Forget my data": no earlier version of the box may come back through Undo. */
  function forget(ta) {
    const g = grids.get(ta);
    if (g) { g.undo = []; g.redo = []; g.text = ta.value; buttons(g); }
  }
  /** Outline the cell that a message names, as [row, column] from 0; null clears it. */
  function mark(ta, rc) {
    const g = grids.get(ta);
    if (!g || !g.on) return;
    g.box.querySelectorAll('td.bad').forEach(td => td.classList.remove('bad'));
    const el = rc && input(g, rc[0], rc[1]);
    if (el) el.parentElement.classList.add('bad');
  }
  const isOn = ta => !!(grids.get(ta) || {}).on;
  function focus(ta) { const g = grids.get(ta); if (g && g.on) go(g, 0, 0); else ta.focus(); }

  return { mount, sync, mark, isOn, focus, forget, parse, serialise };
})();
