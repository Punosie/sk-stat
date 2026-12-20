import React from 'react';
import { AbsoluteFill, Sequence, interpolate, useVideoConfig } from 'remotion';
import { C } from '../theme';
import { BrowserShot } from '../components/frames';
import { KineticTitle, Stage, clamp, ease, springAt, useL, useT } from '../components/ui';

function Shot({ shot, index, len }) {
  const t = useT();
  const { fps } = useVideoConfig();
  const { u, width, height, portrait, square } = useL();
  const winW = portrait ? width * 0.94 : square ? width * 0.9 : width * 0.66;
  const aspect = portrait ? 1.2 : 9 / 16;           // reels: a tall window filled by the cropped capture
  const winH = winW * aspect + 44 * u;
  // first shot rises in; later shots ease in with a soft crossfade and a slight settle
  const enter = index === 0 ? springAt(t, 0, { damping: 16, stiffness: 110 }) : 1;
  const whip = index === 0 ? 0 : interpolate(t, [0, 0.5], [1, 0], { ...clamp, easing: ease });
  const top = portrait ? height * 0.47 - winH / 2 : square ? height * 0.52 - winH / 2 : height * 0.49 - winH / 2;
  const titleSize = (portrait ? 74 : square ? 64 : 64) * u;
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: (width - winW) / 2, top,
                    transform: `translateY(${whip * 24 * u}px) scale(${1 - whip * 0.03})`, opacity: 1 - whip }}>
        <BrowserShot clip={shot.clip} from={shot.from} p={t / len} focus={shot.focus} zoom={shot.zoom}
                     width={winW} u={u} fps={fps} enter={enter} aspect={aspect} />
      </div>
      <div style={{ position: 'absolute', left: (width - winW) / 2, width: winW,
                    top: portrait ? top - titleSize * 2.6 : top - titleSize * 1.45, textAlign: portrait ? 'center' : 'left' }}>
        <div style={{ display: 'inline-block', width: 64 * u, height: 7 * u, borderRadius: 9, background: C.primary,
                      marginBottom: 14 * u, transform: `scaleX(${springAt(t, 0.05)})`, transformOrigin: portrait ? '50% 50%' : '0 50%' }} />
        <KineticTitle text={shot.title} t={t} start={0.06} size={titleSize} align={portrait ? 'center' : 'left'} />
      </div>
    </AbsoluteFill>
  );
}

export function Montage({ shots, start }) {
  const { fps } = useVideoConfig();
  return (
    <Stage>
      {shots.map((sh, i) => {
        const from = Math.round((sh.start - start) * fps);
        // each shot stays 0.5 s longer, under the next one, so the cut is a true crossfade
        const dur = Math.round((sh.end - start) * fps) - from + (i < shots.length - 1 ? Math.round(0.5 * fps) : 0);
        return (
          <Sequence key={i} from={from} durationInFrames={dur} premountFor={fps}>
            <Shot shot={sh} index={i} len={sh.end - sh.start} />
          </Sequence>
        );
      })}
    </Stage>
  );
}
