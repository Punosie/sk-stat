import React from 'react';
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from 'remotion';
import { C, FONT, useLayout } from '../theme';

export const ease = Easing.bezier(0.22, 1, 0.36, 1);
export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };

/** Seconds since this Sequence started. */
export function useT() {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f / fps;
}

export function useL() {
  const { width, height } = useVideoConfig();
  return { ...useLayout(width, height), width, height };
}

export function springAt(t, start, { damping = 14, mass = 0.6, stiffness = 140 } = {}) {
  const { fps } = useVideoConfig();
  return spring({ frame: Math.max(0, (t - start) * fps), fps, config: { damping, mass, stiffness } });
}

/** Dark green stage with the app's dotted grid and a soft light from above. */
export function Stage({ children, glow = 0.55 }) {
  return (
    <AbsoluteFill style={{ background: C.bg, overflow: 'hidden' }}>
      <AbsoluteFill style={{
        backgroundImage: `radial-gradient(${C.line} 1.3px, transparent 1.4px)`, backgroundSize: '34px 34px', opacity: 0.55,
        maskImage: 'radial-gradient(ellipse at 50% 40%, black 30%, transparent 78%)',
      }} />
      <AbsoluteFill style={{
        background: `radial-gradient(ellipse 70% 55% at 50% 0%, rgba(143,224,122,${0.16 * glow}), transparent 70%),
                     radial-gradient(ellipse 60% 50% at 50% 110%, rgba(35,138,73,${0.22 * glow}), transparent 70%)`,
      }} />
      {children}
    </AbsoluteFill>
  );
}

export function Logo({ size, style }) {
  return <Img src={staticFile('brand/logo.svg')} style={{ width: size, height: size, ...style }} />;
}

export function Wordmark({ size, style }) {
  return (
    <div style={{ fontFamily: FONT.display, fontWeight: 700, fontSize: size, letterSpacing: '-0.02em', color: C.ink,
                  lineHeight: 1, ...style }}>
      SK <span style={{ color: C.primary }}>Stat</span>
    </div>
  );
}

/** A title that slides up word by word. */
export function KineticTitle({ text, t, start = 0, size, color = C.ink, weight = 700, align = 'left', stagger = 0.06, style }) {
  const words = text.split(' ');
  return (
    <div style={{ fontFamily: FONT.display, fontWeight: weight, fontSize: size, color, lineHeight: 1.08,
                  letterSpacing: '-0.02em', textAlign: align, ...style }}>
      {words.map((w, i) => {
        const p = springAt(t, start + i * stagger, { damping: 16, stiffness: 170 });
        return (
          <span key={i} style={{ display: 'inline-block', overflow: 'hidden', verticalAlign: 'bottom', paddingBottom: '0.08em' }}>
            <span style={{ display: 'inline-block', transform: `translateY(${(1 - p) * 105}%)`, opacity: p }}>
              {w}{i < words.length - 1 ? '\u00a0' : ''}
            </span>
          </span>
        );
      })}
    </div>
  );
}

/** Pill label like the app's chips. */
export function Chip({ children, t, start, u, style }) {
  const p = springAt(t, start, { damping: 13, stiffness: 180 });
  return (
    <div style={{
      display: 'inline-flex', alignItems: 'center', gap: 12 * u, padding: `${12 * u}px ${26 * u}px`, borderRadius: 999,
      background: 'rgba(143,224,122,0.12)', border: `${2 * u}px solid ${C.primary}`, color: C.ink, fontFamily: FONT.body,
      fontWeight: 650, fontSize: 34 * u, transform: `scale(${0.6 + 0.4 * p}) translateY(${(1 - p) * 20 * u}px)`, opacity: p,
      boxShadow: `0 ${8 * u}px ${30 * u}px rgba(0,0,0,.35)`, whiteSpace: 'nowrap', ...style,
    }}>{children}</div>
  );
}

/** Captions from the voiceover word timings: the current line, each word lighting up as it is spoken. */
export function Captions({ lines, bottom, size, maxWidth, align = 'center' }) {
  const t = useT();
  const line = lines.find(l => t >= l.start - 0.15 && t <= l.end + 0.6);
  if (!line) return null;
  const out = interpolate(t, [line.end + 0.25, line.end + 0.6], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ justifyContent: 'flex-end', alignItems: 'center', paddingBottom: bottom, pointerEvents: 'none' }}>
      <div style={{ maxWidth, textAlign: align, fontFamily: FONT.body, fontWeight: 750, fontSize: size, lineHeight: 1.22,
                    letterSpacing: '-0.01em', opacity: out, padding: '0.34em 0.8em 0.4em', borderRadius: '0.6em',
                    background: 'rgba(8,20,12,0.78)', backdropFilter: 'blur(14px)', boxShadow: '0 10px 40px rgba(0,0,0,.45)',
                    border: '1px solid rgba(143,224,122,0.16)' }}>
        {line.words.map((w, i) => {
          const on = interpolate(t, [w.start - 0.08, w.start + 0.06], [0, 1], clamp);
          const said = t >= w.start;
          return (
            <span key={i} style={{
              display: 'inline-block', marginRight: '0.26em', color: said ? C.ink : 'rgba(232,243,233,0.42)',
              transform: `translateY(${(1 - on) * 0.18}em) scale(${0.94 + 0.06 * on})`,
            }}>{w.text}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
}
