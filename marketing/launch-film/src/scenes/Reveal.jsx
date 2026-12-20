import React from 'react';
import { AbsoluteFill, interpolate } from 'remotion';
import { C, FONT } from '../theme';
import { Logo, Stage, Wordmark, clamp, springAt, useL, useT } from '../components/ui';

/** The sprout logo pops in with ripples, then the wordmark and line. Also used, shorter, as the end-card sting. */
export function Reveal({ tagline = 'Statistics for agricultural research', popAt = 0.15, showUrl = false }) {
  const t = useT();
  const { u, portrait: tall, square } = useL();
  const portrait = tall || square;          // stacked layout for 9:16 and 1:1
  const pop = springAt(t, popAt, { damping: 9, mass: 0.7, stiffness: 150 });
  const wm = springAt(t, popAt + 0.45, { damping: 15, stiffness: 140 });
  const tag = interpolate(t, [popAt + 0.9, popAt + 1.4], [0, 1], clamp);
  const url = springAt(t, popAt + 1.3, { damping: 14, stiffness: 160 });
  const size = (portrait ? 300 : 260) * u;
  return (
    <Stage glow={0.4 + pop * 0.8}>
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        {[0, 1, 2].map(i => {
          const r = interpolate(t, [popAt + i * 0.14, popAt + 1.4 + i * 0.14], [0.6, 2.6], clamp);
          const o = interpolate(t, [popAt + i * 0.14, popAt + 1.4 + i * 0.14], [0.5, 0], clamp);
          return <div key={i} style={{ position: 'absolute', width: size, height: size, borderRadius: '30%',
                                       border: `${3 * u}px solid ${C.primary}`, transform: `scale(${r})`, opacity: o }} />;
        })}
        <div style={{ display: 'flex', flexDirection: portrait ? 'column' : 'row', alignItems: 'center', gap: 48 * u }}>
          <Logo size={size} style={{ transform: `scale(${pop}) rotate(${(1 - pop) * -18}deg)`,
                                     filter: `drop-shadow(0 ${20 * u}px ${50 * u}px rgba(91,209,106,${0.35 * pop}))` }} />
          <div style={{ opacity: wm, transform: `translateX(${(1 - wm) * (portrait ? 0 : -40) * u}px) translateY(${(1 - wm) * (portrait ? 30 : 0) * u}px)`,
                        textAlign: portrait ? 'center' : 'left' }}>
            <Wordmark size={(portrait ? 150 : 170) * u} />
            <div style={{ marginTop: 20 * u, fontFamily: FONT.body, fontWeight: 500, fontSize: 40 * u, color: C.muted, opacity: tag }}>
              {tagline}
            </div>
            {showUrl && (
              <div style={{ marginTop: 34 * u, display: 'inline-block', padding: `${14 * u}px ${30 * u}px`, borderRadius: 999,
                            background: C.primary, color: C.bg, fontFamily: FONT.body, fontWeight: 750, fontSize: 40 * u,
                            transform: `scale(${0.7 + 0.3 * url})`, opacity: url, transformOrigin: portrait ? '50% 50%' : '0 50%' }}>
                sk-stat.vercel.app
              </div>
            )}
          </div>
        </div>
      </AbsoluteFill>
    </Stage>
  );
}
