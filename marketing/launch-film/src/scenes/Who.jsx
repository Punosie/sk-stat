import React from 'react';
import { AbsoluteFill, useVideoConfig } from 'remotion';
import { C, FONT } from '../theme';
import { PhoneShot } from '../components/frames';
import { Chip, KineticTitle, Stage, springAt, useL, useT } from '../components/ui';

/** Phone in hand-off position plus the promises: Free · No sign-up · Your data stays yours. */
export function Who({ cues, rate = 0.82 }) {
  const t = useT();
  const { fps } = useVideoConfig();
  const { u, width, height, portrait, square } = useL();
  const phoneH = portrait ? height * 0.5 : square ? height * 0.72 : height * 0.74;
  const rise = springAt(t, 0, { damping: 15, stiffness: 90 });
  const chips = [['Free', cues.free], ['No sign-up', cues.free + 0.5], ['Your data stays yours', cues.free + 1.0]];
  const lines = [['Works on your phone.', cues.phone], ['Results you can trust.', cues.trust]];
  const text = (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 26 * u, alignItems: portrait ? 'center' : 'flex-start' }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 16 * u, justifyContent: portrait ? 'center' : 'flex-start' }}>
        {chips.map(([c, at]) => <Chip key={c} t={t} start={at} u={u}>{c}</Chip>)}
      </div>
      {lines.map(([l, at]) => (
        <KineticTitle key={l} text={l} t={t} start={at} size={(portrait ? 76 : square ? 60 : 78) * u}
                      align={portrait ? 'center' : 'left'} />
      ))}
      <div style={{ fontFamily: FONT.body, fontSize: 30 * u, color: C.muted, opacity: springAt(t, cues.trust + 0.6) }}>
        For students, scientists and plant breeders
      </div>
    </div>
  );
  return (
    <Stage>
      <AbsoluteFill style={{
        flexDirection: portrait ? 'column' : 'row', alignItems: 'center', justifyContent: 'center',
        gap: (portrait ? 60 : 110) * u, padding: portrait ? `${120 * u}px ${60 * u}px` : `0 ${110 * u}px`,
      }}>
        {!portrait && <div style={{ flex: 1, maxWidth: (square ? 520 : 820) * u }}>{text}</div>}
        <div style={{ transform: `translateY(${(1 - rise) * 260 * u}px) rotate(${(1 - rise) * 6}deg)`, opacity: rise }}>
          <PhoneShot clip="phone-flow" height={phoneH} u={u} fps={fps} tilt={portrait ? 0 : -8} rate={rate} />
        </div>
        {portrait && text}
      </AbsoluteFill>
    </Stage>
  );
}
