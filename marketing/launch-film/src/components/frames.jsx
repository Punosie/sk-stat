import React from 'react';
import { OffthreadVideo, staticFile, interpolate } from 'remotion';
import { C, FONT } from '../theme';
import { clamp, ease } from './ui';

/**
 * A capture clip inside a browser window, with a slow camera push-in towards `focus`.
 * `p` is 0..1 progress through the shot; the clip plays from `from` seconds.
 */
export function BrowserShot({ clip, from = 0, p, focus = [0.5, 0.5], zoom = 1.15, width, u, fps, enter = 1, aspect = 9 / 16 }) {
  // the window's screen area is width x h; a taller window (portrait reels) crops the 16:9 capture around the focus
  const h = width * aspect;
  const vh = Math.max(h, width * 9 / 16), vw = vh * 16 / 9;
  const vx = Math.min(0, Math.max(width - vw, width / 2 - focus[0] * vw));
  const vy = Math.min(0, Math.max(h - vh, h / 2 - focus[1] * vh));
  const bar = 44 * u;
  const z = interpolate(p, [0, 1], [1, zoom], { ...clamp, easing: ease });
  const [fx, fy] = focus;
  // keep the focus point steady while zooming: shift by (focus - 0.5) of the extra size
  // focus point inside the window after cropping, kept steady while zooming
  const px = (vx + fx * vw) / width, py = (vy + fy * vh) / h;
  const tx = -(px - 0.5) * width * (z - 1);
  const ty = -(py - 0.5) * h * (z - 1);
  return (
    <div style={{
      width, borderRadius: 18 * u, overflow: 'hidden', background: C.surface,
      boxShadow: `0 ${30 * u}px ${90 * u}px rgba(0,0,0,.55), 0 0 0 ${1.5 * u}px rgba(143,224,122,.18)`,
      transform: `perspective(${2400 * u}px) rotateX(${(1 - enter) * 10}deg) translateY(${(1 - enter) * 60 * u}px) scale(${0.94 + 0.06 * enter})`,
      opacity: enter,
    }}>
      <div style={{ height: bar, display: 'flex', alignItems: 'center', gap: 9 * u, padding: `0 ${18 * u}px`,
                    background: C.surface2, borderBottom: `${1 * u}px solid ${C.line}` }}>
        {['#ff5f57', '#febc2e', '#28c840'].map(c => <div key={c} style={{ width: 12 * u, height: 12 * u, borderRadius: 99, background: c, opacity: 0.9 }} />)}
        <div style={{ marginLeft: 18 * u, flex: 1, maxWidth: 520 * u, height: 26 * u, borderRadius: 99, background: C.bg,
                      color: C.muted, fontFamily: FONT.body, fontSize: 15 * u, display: 'flex', alignItems: 'center',
                      padding: `0 ${14 * u}px`, gap: 8 * u }}>
          <span style={{ color: C.primary }}>🔒</span> sk-stat.vercel.app
        </div>
      </div>
      <div style={{ width, height: h, overflow: 'hidden', position: 'relative' }}>
        <div style={{ width, height: h, position: 'relative', transform: `translate(${tx}px, ${ty}px) scale(${z})`, transformOrigin: '50% 50%' }}>
          <OffthreadVideo src={staticFile(`captures/${clip}.mp4`)} startFrom={Math.round(from * fps)} muted
                          style={{ position: 'absolute', left: vx, top: vy, width: vw, height: vh, display: 'block' }} />
        </div>
      </div>
    </div>
  );
}

/** A phone body around the 9:16 phone capture. */
export function PhoneShot({ clip, from = 0, height, u, fps, tilt = 0, rate = 1 }) {
  const w = height * 9 / 16;
  const bezel = 14 * u;
  return (
    <div style={{
      width: w + bezel * 2, height: height + 40 * u + bezel * 2, borderRadius: 64 * u, background: '#0a0f0c', padding: bezel,
      boxShadow: `0 ${40 * u}px ${110 * u}px rgba(0,0,0,.6), inset 0 0 0 ${2 * u}px #2b3a30, 0 0 0 ${2 * u}px #1a241d`,
      transform: `perspective(${2600 * u}px) rotateY(${tilt}deg)`, position: 'relative',
    }}>
      <div style={{ width: w, height: height + 40 * u, borderRadius: 50 * u, overflow: 'hidden', position: 'relative', background: '#13241a' }}>
        <div style={{ height: 40 * u, display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                      padding: `0 ${30 * u}px`, color: '#e8f3e9', fontFamily: FONT.body, fontWeight: 650, fontSize: 17 * u }}>
          <span>9:41</span>
          <div style={{ width: 96 * u, height: 26 * u, borderRadius: 99, background: '#000' }} />
          <span style={{ letterSpacing: 2 * u }}>▂▄▆ ▮</span>
        </div>
        <OffthreadVideo src={staticFile(`captures/${clip}.mp4`)} startFrom={Math.round(from * fps)} muted playbackRate={rate}
                        style={{ width: w, height, display: 'block' }} />
      </div>
    </div>
  );
}
