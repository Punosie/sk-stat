import React from 'react';
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useVideoConfig } from 'remotion';
import { Captions, KineticTitle, Stage, useL, useT, clamp } from './components/ui';
import { Reveal } from './scenes/Reveal';
import { Montage } from './scenes/Montage';
import { Who } from './scenes/Who';
import { MUSIC, SHOTS, TAKES, snap } from './timeline';

const sec = (s, fps) => Math.round(s * fps);

function Hook() {
  const t = useT();
  const { u, portrait } = useL();
  return (
    <Stage>
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', padding: 80 * u }}>
        <KineticTitle text="Field data → thesis tables." t={t} start={0.05} size={(portrait ? 96 : 104) * u} align="center" />
        <div style={{ height: 18 * u }} />
        <KineticTitle text="In seconds." t={t} start={0.55} size={(portrait ? 96 : 104) * u} align="center" color="#8fe07a" />
      </AbsoluteFill>
    </Stage>
  );
}

/** 15 s teaser on the punchy track: hook, five fast shots, phone, end card. */
export function Teaser({ take = 'A', music = MUSIC.teaser }) {
  const { fps } = useVideoConfig();
  const { u, portrait, height } = useL();
  const s = t => snap(music, t);
  const hookEnd = s(1.9), montEnd = s(9.6), whoEnd = s(12.4);
  const pick = ['upload-dialog', 'upload-insert-analyse', 'bar-chart-letters', 'trait-tabs'];
  let t = hookEnd;
  const shots = pick.map((c, i) => {
    const base = SHOTS.find(x => x.clip === c);
    const start = t, end = i === pick.length - 1 ? montEnd : s(t + (montEnd - hookEnd) / pick.length);
    t = end;
    return { ...base, start, end };
  });
  const vo = TAKES[take].lines.how;
  const voStart = hookEnd + 0.2;
  const line = { key: 'how', start: voStart, end: voStart + vo.words[vo.words.length - 1].end,
                 words: vo.words.map(w => ({ ...w, start: voStart + w.start, end: voStart + w.end })) };
  const vol = f => {
    const x = f / fps;
    const duck = x > line.start - 0.3 && x < line.end + 0.3 ? 0.3 : 0.85;
    return duck * interpolate(x, [0, 0.3, 13.6, 15], [0, 1, 1, 0], clamp);
  };
  return (
    <AbsoluteFill style={{ background: '#0c1a11' }}>
      <Sequence durationInFrames={sec(hookEnd, fps)}><Hook /></Sequence>
      <Sequence from={sec(hookEnd, fps)} durationInFrames={sec(montEnd - hookEnd, fps)}>
        <Montage shots={shots} start={hookEnd} />
      </Sequence>
      <Sequence from={sec(montEnd, fps)} durationInFrames={sec(whoEnd - montEnd, fps)}>
        <Who cues={{ free: 0.15, phone: 1.0, trust: 1.7 }} rate={1.4} />
      </Sequence>
      <Sequence from={sec(whoEnd, fps)}><Reveal popAt={0.05} showUrl tagline="Free statistics for agricultural research" /></Sequence>
      <Captions lines={[line]} size={(portrait ? 54 : 46) * u} maxWidth={(portrait ? 960 : 1500) * u}
                bottom={portrait ? height * 0.06 : 40 * u} />
      <Audio src={staticFile(`music/${music}`)} volume={vol} />
      <Sequence from={sec(voStart, fps)} layout="none"><Audio src={staticFile(vo.file)} /></Sequence>
      <Sequence from={sec(whoEnd + 0.05, fps)} layout="none"><Audio src={staticFile('sfx/chime.wav')} volume={0.5} /></Sequence>
    </AbsoluteFill>
  );
}
