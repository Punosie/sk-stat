import { continueRender, delayRender, staticFile } from 'remotion';
import brand from './brand.json';

const d = brand.dark;
export const C = {
  bg: d.bg || '#0c1a11',
  surface: d.surface || '#13241a',
  surface2: d['surface-2'] || '#1a2f22',
  ink: d.ink || '#e8f3e9',
  muted: d.muted || '#9bb5a0',
  line: d.line || '#25392b',
  primary: d.primary || '#8fe07a',
  accent: d.accent || '#b6f24a',
  brand: brand.light.brand || '#238a49',
  brandDeep: brand.light['brand-deep'] || '#14532d',
  cream: brand.light.bg || '#fdfbe8',
  paper: '#f3ecd8',
  ink_pen: '#23408e',
};

export const FONT = {
  body: '"Inter", system-ui, sans-serif',
  display: '"Space Grotesk", "Inter", sans-serif',
  mono: '"JetBrains Mono", ui-monospace, monospace',
};

// load the brand fonts once, before the first frame is captured
const fonts = [
  ['Inter', 'brand/fonts/InterVariable.woff2', { weight: '100 900' }],
  ['Space Grotesk', 'brand/fonts/SpaceGrotesk.woff2', { weight: '300 700' }],
  ['JetBrains Mono', 'brand/fonts/JetBrainsMono.woff2', { weight: '100 800' }],
];
if (typeof document !== 'undefined' && !window.__skFonts) {
  window.__skFonts = true;
  const h = delayRender('brand fonts');
  Promise.all(fonts.map(([fam, file, desc]) =>
    new FontFace(fam, `url(${staticFile(file)})`, desc).load().then(f => document.fonts.add(f))))
    .then(() => continueRender(h))
    .catch(e => { console.error(e); continueRender(h); });
}

/** Aspect-aware layout values: '16x9', '9x16' or '1x1'. */
export function useLayout(width, height) {
  const r = width / height;
  const kind = r > 1.3 ? '16x9' : r < 0.8 ? '9x16' : '1x1';
  const u = Math.min(width, height) / 1080;      // 1 at 1080p, scales the type everywhere
  return { kind, u, portrait: kind === '9x16', square: kind === '1x1', wide: kind === '16x9' };
}
