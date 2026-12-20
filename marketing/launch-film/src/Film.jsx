import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from 'remotion';
import { Captions, useL } from './components/ui';
import { Struggle } from './scenes/Struggle';
import { Reveal } from './scenes/Reveal';
import { Montage } from './scenes/Montage';
import { Who } from './scenes/Who';
import { filmTimeline, musicVolume, MUSIC } from './timeline';

const sec = (s, fps) => Math.round(s * fps);

function Sfx({ name, at, volume = 0.6 }) {
  const { fps } = useVideoConfig();
  return (
    <Sequence from={sec(at, fps)} durationInFrames={sec(3, fps)} layout="none">
      <Audio src={staticFile(`sfx/${name}.wav`)} volume={volume} />
    </Sequence>
  );
}

function wordTime(line, word) {
  const w = line.words.find(x => x.text.toLowerCase().startsWith(word));
  return w ? w.start : line.start;
}

/** The 60 s product film. Layout adapts to the composition's aspect ratio (16:9, 9:16, 1:1). */
export function Film({ take = 'A', music = MUSIC.master, captions = true }) {
  const { fps } = useVideoConfig();
  const { u, portrait, square, height } = useL();
  const tl = filmTimeline(take, music);
  const { scenes, shots, lines } = tl;
  const S = (name, el) => {
    const [a, b] = scenes[name];
    return <Sequence key={name} from={sec(a, fps)} durationInFrames={sec(b, fps) - sec(a, fps)} premountFor={fps}>{el}</Sequence>;
  };
  const who = lines.find(l => l.key === 'who');
  const capLines = lines.filter(l => ['struggle', 'how'].includes(l.key));   // the 'who' scene shows its words as titles
  const capSize = (portrait ? 54 : square ? 46 : 46) * u;
  return (
    <AbsoluteFill style={{ background: '#0c1a11' }}>
      {S('struggle', <Struggle end={scenes.struggle[1]} />)}
      {S('reveal', <Reveal popAt={0.05} />)}
      {S('montage', <Montage shots={shots} start={scenes.montage[0]} />)}
      {S('who', <Who cues={{ free: wordTime(who, 'free') - scenes.who[0], phone: wordTime(who, 'works') - scenes.who[0],
                             trust: wordTime(who, 'results') - scenes.who[0] }} />)}
      {S('end', <Reveal popAt={0.15} showUrl tagline="Statistics, made simple for agriculture." />)}

      {captions && (
        <Captions lines={capLines} size={capSize} maxWidth={(portrait ? 960 : square ? 960 : 1500) * u}
                  bottom={portrait ? height * 0.06 : square ? 46 * u : 40 * u} />
      )}

      {/* sound */}
      <Audio src={staticFile(`music/${music}`)} volume={f => musicVolume(f / fps, lines)} />
      {lines.map(l => (
        <Sequence key={l.key} from={sec(l.start, fps)} durationInFrames={sec(l.duration + 0.2, fps)} layout="none">
          <Audio src={staticFile(l.file)} volume={1} />
        </Sequence>
      ))}
      <Sfx name="paper" at={0.15} volume={0.45} />
      <Sfx name="paper" at={2.4} volume={0.3} />
      <Sfx name="whoosh" at={scenes.struggle[1] - 0.55} volume={0.55} />
      <Sfx name="chime" at={scenes.reveal[0] + 0.05} volume={0.5} />
      <Sfx name="whoosh" at={scenes.montage[0] - 0.25} volume={0.45} />
      {shots.map((sh, i) => (
        <React.Fragment key={i}>
          {sh.sfx === 'whoosh' && i > 0 && <Sfx name="whoosh" at={sh.start - 0.2} volume={0.22} />}
          {sh.clickAt != null && <Sfx name="click" at={sh.start + sh.clickAt} volume={0.7} />}
          <Sfx name="pop" at={sh.start + 0.08} volume={0.22} />
        </React.Fragment>
      ))}
      <Sfx name="whoosh" at={scenes.who[0] - 0.25} volume={0.45} />
      {['free', 'works', 'results'].map(w => <Sfx key={w} name="pop" at={wordTime(who, w)} volume={0.3} />)}
      <Sfx name="whoosh" at={scenes.end[0] - 0.3} volume={0.45} />
      <Sfx name="chime" at={scenes.end[0] + 0.15} volume={0.55} />
    </AbsoluteFill>
  );
}
