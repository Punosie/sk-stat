/* WebMCP: SK Stat's key actions as tools for AI agents working in the browser (webmachinelearning.github.io/webmcp).
   Uses window.toolManager (current spec) when present, else document.modelContext / navigator.modelContext. */
(() => {
  'use strict';
  const NOTE = 'Verify every result before you publish it.';
  let modules = null;
  async function catalog() {
    if (!modules) {
      const r = await fetch('/api/modules');
      if (!r.ok) throw new Error(`Could not load the analyses (HTTP ${r.status})`);
      modules = await r.json();
    }
    return modules;
  }
  async function find(id) {
    const m = (await catalog()).find(x => x.id === id);
    if (!m) throw new Error(`Unknown analysis id '${id}'. Call list_analyses for the ids.`);
    return m;
  }
  const obj = (properties, required = []) => ({ type: 'object', properties, required });
  const str = description => ({ type: 'string', description });

  const tools = [
    {
      name: 'list_analyses', title: 'List analyses',
      description: 'List SK Stat\'s statistical analyses for agricultural research (id, name, group, description), '
        + 'optionally filtered by a word such as "split" or "heritability".',
      inputSchema: obj({ query: str('Optional word to filter by.') }),
      outputSchema: obj({ analyses: { type: 'array', items: obj({ id: str('id'), name: str('name'), group: str('group'), description: str('description') }) } }),
      annotations: { readOnlyHint: true },
      async execute({ query = '' } = {}) {
        const q = String(query).toLowerCase().trim();
        const analyses = (await catalog())
          .filter(m => !q || `${m.id} ${m.name} ${m.group} ${m.desc}`.toLowerCase().includes(q))
          .map(m => ({ id: m.id, name: m.name, group: m.group, description: m.desc }));
        return { analyses };
      },
    },
    {
      name: 'open_analysis', title: 'Open an analysis',
      description: 'Open an analysis form on this page so the user can paste data and run it, and return its input fields.',
      inputSchema: obj({ id: str('Analysis id from list_analyses, e.g. "rbd".') }, ['id']),
      outputSchema: obj({ id: str('id'), name: str('name'), fields: { type: 'array', items: { type: 'object' } } }),
      annotations: { readOnlyHint: false },
      async execute({ id }) {
        const m = await find(id);
        location.hash = m.id;
        return { id: m.id, name: m.name, help: m.help || '', fields: m.fields.map(f => ({ name: f.name, label: f.label, type: f.type, default: f.default, info: f.info })) };
      },
    },
    {
      name: 'run_analysis', title: 'Run an analysis',
      description: 'Run an analysis on data and return the result tables (ANOVA, means, SE(m), SE(d), C.D., C.V., ...). '
        + 'Values are text; data rows are separated by newlines and cells by tabs. Fields left out take their '
        + 'defaults, except the data boxes, which are left empty.',
      inputSchema: obj({ id: str('Analysis id, e.g. "rbd".'), fields: { type: 'object', additionalProperties: { type: 'string' }, description: 'Field name -> value as text.' } }, ['id', 'fields']),
      outputSchema: obj({ result: { type: 'object' }, note: str('Reminder to verify results.') }),
      annotations: { readOnlyHint: true, idempotentHint: true },
      async execute({ id, fields = {} }) {
        const m = await find(id);
        const values = Object.fromEntries(m.fields.map(f => [f.name, f.type === 'textarea' ? '' : String(f.default ?? '')]));
        for (const [k, v] of Object.entries(fields || {})) values[k] = v == null ? '' : String(v);
        const r = await fetch(`/api/analyze/${encodeURIComponent(m.id)}`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ fields: values }),
        });
        const body = await r.json().catch(() => ({}));
        if (!r.ok) throw new Error(body.detail || `The analysis failed (HTTP ${r.status})`);
        return { result: body, note: NOTE };
      },
    },
  ];

  const controller = new AbortController();
  const wrap = t => async input => {
    const out = await t.execute(input || {});
    return { content: [{ type: 'text', text: JSON.stringify(out) }], structuredContent: out };
  };
  function register() {
    for (const t of tools) {
      try {
        if (window.toolManager && typeof window.toolManager.registerTool === 'function') {
          const { name, title, description, inputSchema, outputSchema, annotations } = t;
          Promise.resolve(window.toolManager.registerTool({
            name, naturalLanguageProperties: { title, description, inputSchema, outputSchema, annotations }, execute: t.execute,
          }, { signal: controller.signal })).catch(() => {});
        } else {
          const mc = document.modelContext || navigator.modelContext;
          if (mc && typeof mc.registerTool === 'function') {
            const { name, title, description, inputSchema, annotations } = t;
            Promise.resolve(mc.registerTool({ name, title, description, inputSchema, annotations, execute: wrap(t) },
              { signal: controller.signal })).catch(() => {});
          }
        }
      } catch (e) { /* an agent API this browser does not have: the page works as before */ }
    }
  }
  register();
  window.skStatWebMcp = { unregister: () => controller.abort() };
})();
