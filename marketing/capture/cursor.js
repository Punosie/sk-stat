// Visible cursor for screen captures (injected by record.py before any page script runs).
// Desktop: an arrow that follows real mouse events and shows a ripple on press.
// Phone: a soft touch dot, shown by window.__cap.touch(x, y) just before a tap.
// The cursor is a manual popover so it can sit above modal <dialog>s (both live in the top layer);
// it is re-promoted whenever a dialog opens.
(() => {
  if (window.__cap) return;
  const MODE = '__CURSOR_MODE__';   // 'mouse' | 'touch' (replaced by record.py)
  const css = `
    #__cap { position: fixed; inset: 0; margin: 0; padding: 0; border: 0; background: transparent; overflow: visible;
             width: 100vw; height: 100vh; max-width: none; max-height: none; pointer-events: none; z-index: 2147483647; }
    #__cap .arrow { position: absolute; left: 0; top: 0; width: 26px; height: 26px; will-change: transform;
             filter: drop-shadow(0 2px 3px rgba(0,0,0,.45)); transition: scale .12s ease; }
    #__cap .arrow.down { scale: .86; }
    #__cap .ring { position: absolute; width: 44px; height: 44px; margin: -22px 0 0 -22px; border-radius: 50%;
             border: 3px solid rgba(143, 224, 122, .95); background: rgba(143, 224, 122, .18);
             animation: __capRing .55s ease-out forwards; }
    #__cap .dot { position: absolute; width: 46px; height: 46px; margin: -23px 0 0 -23px; border-radius: 50%;
             background: rgba(255,255,255,.38); border: 2px solid rgba(255,255,255,.85);
             box-shadow: 0 2px 10px rgba(0,0,0,.35); animation: __capDot .6s ease-out forwards; }
    @keyframes __capRing { from { transform: scale(.35); opacity: 1 } to { transform: scale(1.35); opacity: 0 } }
    @keyframes __capDot { 0% { transform: scale(.6); opacity: 0 } 25% { transform: scale(1); opacity: 1 }
                          100% { transform: scale(1.15); opacity: 0 } }`;
  const ARROW = `<svg viewBox="0 0 26 26" width="26" height="26"><path d="M3 2 L3 21 L8.2 16.4 L11.6 24 L15 22.5 L11.7 15.1 L18.6 15.1 Z"
      fill="#fff" stroke="#111" stroke-width="1.6" stroke-linejoin="round"/></svg>`;
  let root, arrow, x = -100, y = -100;

  function promote() {
    if (!root || !root.isConnected) return;
    try { root.hidePopover(); root.showPopover(); } catch (e) { /* not supported: z-index still applies */ }
  }
  function mount() {
    if (root && root.isConnected) return;
    const st = document.createElement('style'); st.textContent = css; document.documentElement.appendChild(st);
    root = document.createElement('div'); root.id = '__cap'; root.setAttribute('popover', 'manual');
    document.body.appendChild(root);
    if (MODE === 'mouse') {
      arrow = document.createElement('div'); arrow.className = 'arrow'; arrow.innerHTML = ARROW;
      arrow.style.transform = `translate(${x}px, ${y}px)`;
      root.appendChild(arrow);
    }
    promote();
    // a modal dialog opening goes above us in the top layer: come back on top
    new MutationObserver(ms => { if (ms.some(m => m.target.tagName === 'DIALOG')) requestAnimationFrame(promote); })
      .observe(document.body, { attributes: true, attributeFilter: ['open'], subtree: true });
  }
  if (document.body) mount(); else document.addEventListener('DOMContentLoaded', mount);

  if (MODE === 'mouse') {
    addEventListener('mousemove', e => { x = e.clientX; y = e.clientY; if (arrow) arrow.style.transform = `translate(${x - 3}px, ${y - 2}px)`; }, true);
    addEventListener('mousedown', e => {
      if (!root) return;
      arrow && arrow.classList.add('down');
      const r = document.createElement('div'); r.className = 'ring';
      r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px';
      root.appendChild(r); setTimeout(() => r.remove(), 600);
    }, true);
    addEventListener('mouseup', () => arrow && arrow.classList.remove('down'), true);
  }
  window.__cap = {
    promote,
    touch(px, py) {
      mount();
      const d = document.createElement('div'); d.className = 'dot';
      d.style.left = px + 'px'; d.style.top = py + 'px';
      root.appendChild(d); setTimeout(() => d.remove(), 700);
    },
    // eased smooth scroll of the window (or an element) over ms milliseconds
    scroll(toY, ms, sel) {
      const el = sel ? document.querySelector(sel) : document.scrollingElement;
      const from = el.scrollTop, max = el.scrollHeight - el.clientHeight, to = Math.max(0, Math.min(max, toY));
      const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
      return new Promise(res => {
        const t0 = performance.now();
        const step = now => {
          const t = Math.min(1, (now - t0) / ms);
          el.scrollTop = from + (to - from) * ease(t);
          if (t < 1) requestAnimationFrame(step); else res(el.scrollTop);
        };
        requestAnimationFrame(step);
      });
    },
  };
})();
