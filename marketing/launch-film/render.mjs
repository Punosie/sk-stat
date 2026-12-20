// Render the film's compositions, then normalise loudness to -14 LUFS (two-pass ffmpeg loudnorm, true peak -1 dB).
//   node render.mjs                        all outputs at 60 fps
//   node render.mjs --fps 30 --only Film-16x9 --take B
//   node render.mjs --stills 0,8,14,30,45,58 --only Film-16x9     frames for review (PNG)
import { bundle } from '@remotion/bundler';
import { renderMedia, renderStill, selectComposition } from '@remotion/renderer';
import { execFileSync, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
const fps = Number(arg('fps', 60));
const take = arg('take', 'A');
const only = arg('only', '');
const stills = arg('stills', '');
const outDir = path.join(here, 'out');
fs.mkdirSync(outDir, { recursive: true });
const chrome = [path.join(process.env.LOCALAPPDATA || '', 'Google/Chrome/Application/chrome.exe'),
                'C:/Program Files/Google/Chrome/Application/chrome.exe'].find(p => fs.existsSync(p));
const browser = { browserExecutable: chrome, chromeMode: 'chrome-for-testing' };
const ids = only ? only.split(',') : ['Film-16x9', 'Film-9x16', 'Film-1x1', 'Teaser-16x9', 'Teaser-9x16'];

const serveUrl = await bundle({ entryPoint: path.join(here, 'src/index.jsx'), publicDir: path.join(here, 'public') });
for (const id of ids) {
  const inputProps = { take, fps, captions: true };
  const comp = await selectComposition({ serveUrl, id, inputProps, ...browser });
  if (stills) {
    for (const s of stills.split(',').map(Number)) {
      const out = path.join(outDir, `${id}-t${String(s).padStart(2, '0')}.png`);
      await renderStill({ serveUrl, composition: comp, inputProps, frame: Math.min(comp.durationInFrames - 1, Math.round(s * fps)), output: out, ...browser });
      console.log('still', out);
    }
    continue;
  }
  const raw = path.join(os.tmpdir(), `skfilm-${id}-raw.mp4`);
  const t0 = Date.now();
  if (!process.argv.includes('--reuse-raw') || !fs.existsSync(raw)) await renderMedia({
    serveUrl, composition: comp, inputProps, codec: 'h264', outputLocation: raw, crf: 16, pixelFormat: 'yuv420p',
    audioBitrate: '320k', concurrency: Math.max(2, os.cpus().length - 2), ...browser,
    onProgress: ({ progress }) => process.stdout.write(`\r${id} ${(progress * 100).toFixed(0)}%   `),
  });
  // loudness: measure, then apply with the measured values (linear normalisation)
  // ffmpeg prints the loudnorm report on stderr
  const m = spawnSync('ffmpeg', ['-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'],
                      { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 }).stderr;
  const j = JSON.parse(m.match(/\{[^{}]*"input_i"[^{}]*\}/)[0]);
  const out = path.join(outDir, `${id}${fps !== 60 ? `-${fps}fps` : ''}-take${take}.mp4`);
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', raw, '-c:v', 'copy', '-af',
    `loudnorm=I=-14:TP=-1:LRA=11:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true,aresample=48000`,
    '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', out]);
  fs.rmSync(raw, { force: true });
  console.log(`\n${id} -> ${out} (${((Date.now() - t0) / 1000).toFixed(0)} s; input ${j.input_i} LUFS)`);
}
