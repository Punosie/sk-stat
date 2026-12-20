// The film's timing, in seconds. Scene edges snap to the music's beat grid; the voiceover lines are placed
// inside their scenes and their word timings drive the captions and the music ducking.
import beats from './beats.json';
import voA from './vo-A-neerja-natural.json';
import voB from './vo-B-neerja-warm.json';
import voC from './vo-C-neerja-expressive.json';

export const TAKES = { A: voA, B: voB, C: voC };
export const MUSIC = {
  master: 'skstat-music-3-yourtunes-uplifting-corporate.mp3',   // soft intro, lifts at 8 s: the logo reveal
  teaser: 'skstat-music-6-maeve-catchy-reels-hiphop.mp3',       // punchy from the first second
};

// lines left out of the film: the opening "Every harvest ends with a pile of numbers..." (cut 20 Dec 2026)
export const DROPPED = new Set(['struggle']);

export function snap(track, t) {
  const b = beats[track]?.beats;
  if (!b || !b.length) return t;
  return b.reduce((best, x) => (Math.abs(x - t) < Math.abs(best - t) ? x : best), b[0]);
}

/** Montage shots: clip, where in the clip to start, how long, the push-in focus (0..1 of the frame) and the title. */
export const SHOTS = [
  { clip: 'upload-dialog', from: 5.0, len: 4, focus: [0.55, 0.5], zoom: 1.25, title: 'Paste or upload your data', sfx: 'whoosh' },
  { clip: 'upload-insert-analyse', from: 1.6, len: 4, focus: [0.5, 0.4], zoom: 1.2, title: 'Click once', sfx: 'click', clickAt: 0.7 },
  { clip: 'rbd-results-scroll', from: 0.6, len: 4, focus: [0.45, 0.3], zoom: 1.35, title: 'Every table your thesis needs' },
  { clip: 'bar-chart-letters', from: 1.4, len: 4, focus: [0.37, 0.45], zoom: 1.55, title: 'Graphs with letter groups', sfx: 'whoosh' },
  { clip: 'trait-tabs', from: 0.3, len: 3.5, focus: [0.3, 0.24], zoom: 1.75, title: 'Every trait in its own tab' },
  { clip: 'copy-all', from: 0.2, len: 3.5, focus: [0.55, 0.6], zoom: 1.1, title: 'Straight into Excel and Word', sfx: 'whoosh' },
  { clip: 'writeup-panel', from: 1.6, len: 3, focus: [0.6, 0.3], zoom: 1.3, title: 'Even a draft write-up' },
];

/** Build the full timeline for the 60 s film. */
export function filmTimeline(take = 'A', track = MUSIC.master) {
  const vo = TAKES[take];
  const s = t => snap(track, t);
  const scenes = {
    struggle: [0, s(8)],
    reveal: [s(8), s(14)],
    montage: [s(14), s(40)],
    who: [s(40), s(52)],
    end: [s(52), 60],
  };
  // shots fill the montage back to back; each edge on a beat
  let t = scenes.montage[0];
  const shots = SHOTS.map((sh, i) => {
    const start = t;
    const end = i === SHOTS.length - 1 ? scenes.montage[1] : s(t + sh.len);
    t = end;
    return { ...sh, start, end };
  });
  const lineAt = { struggle: 0.7, reveal: scenes.reveal[0] + 0.55, how: scenes.montage[0] + 0.35,
                   who: scenes.who[0] + 0.5, end: scenes.end[0] + 1.1 };
  const lines = Object.entries(vo.lines).filter(([key]) => !DROPPED.has(key)).map(([key, l]) => {
    const start = lineAt[key];
    const words = punctuate(l.text, l.words).map(w => ({ ...w, start: start + w.start, end: start + w.end }));
    return { key, file: l.file, text: l.text, start, end: words[words.length - 1].end, duration: l.duration, words };
  });
  return { scenes, shots, lines, track, duration: 60 };
}

/** Music volume at time t: ducked under the voice, faded in and out. */
export function musicVolume(t, lines, { full = 0.85, duck = 0.26, ramp = 0.3, total = 60, fadeOut = 2.2 } = {}) {
  let v = full;
  for (const l of lines) {
    const a = l.start - ramp, b = l.end + ramp;
    if (t >= a && t <= b) {
      const k = Math.min(1, (t - a) / ramp, (b - t) / ramp);
      v = Math.min(v, full - (full - duck) * k);
    }
  }
  if (t > total - fadeOut) v *= Math.max(0, (total - t) / fadeOut);
  if (t < 0.4) v *= t / 0.4;
  return v;
}

/** Give each timed word the punctuation that follows it in the script (the speech service drops it). */
export function punctuate(text, words) {
  let i = 0;
  return words.map(w => {
    const at = text.indexOf(w.text, i);
    if (at < 0) return w;
    let j = at + w.text.length;
    while (j < text.length && /[.,:;!?…]/.test(text[j])) j++;
    i = j;
    return { ...w, text: text.slice(at, j) };
  });
}
