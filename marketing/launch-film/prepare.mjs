// Link the capture clips and brand assets into public/ so Remotion can serve them (hard links: no extra disk use).
//   node prepare.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const marketing = path.resolve(here, '..');
const pub = path.join(here, 'public');

function link(src, dst) {
  fs.mkdirSync(path.dirname(dst), { recursive: true });
  try { fs.rmSync(dst, { force: true }); } catch {}
  try { fs.linkSync(src, dst); } catch { fs.copyFileSync(src, dst); }
}

const caps = path.join(marketing, 'captures');
let n = 0;
for (const f of fs.readdirSync(caps)) {
  if (f.endsWith('.mp4')) { link(path.join(caps, f), path.join(pub, 'captures', f)); n++; }
}
const brand = path.join(marketing, 'brand');
link(path.join(brand, 'logo.svg'), path.join(pub, 'brand', 'logo.svg'));
for (const f of fs.readdirSync(path.join(brand, 'fonts'))) {
  if (f.endsWith('.woff2')) link(path.join(brand, 'fonts', f), path.join(pub, 'brand', 'fonts', f));
}
fs.copyFileSync(path.join(brand, 'brand.json'), path.join(here, 'src', 'brand.json'));
for (const t of fs.readdirSync(path.join(pub, 'vo'), { withFileTypes: true })) {
  if (t.isDirectory()) fs.copyFileSync(path.join(pub, 'vo', t.name, 'timing.json'), path.join(here, 'src', `vo-${t.name}.json`));
}
fs.copyFileSync(path.join(pub, 'beats.json'), path.join(here, 'src', 'beats.json'));
console.log(`linked ${n} captures, logo, fonts; copied brand.json, beats.json and voiceover timings into src/`);
