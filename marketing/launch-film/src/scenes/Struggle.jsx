import React from 'react';
import { AbsoluteFill, interpolate, random } from 'remotion';
import { C, FONT } from '../theme';
import { clamp, ease, useL, useT } from '../components/ui';

// illustrative field-book numbers (a prop, not real data): 8 treatments x 3 replications
const ROWS = Array.from({ length: 8 }, (_, i) => [0, 1, 2].map(r => (22 + random(`v${i}${r}`) * 14).toFixed(1)));
const SHEET_COLS = 9, SHEET_ROWS = 14;
const ERRS = { '2,3': '#DIV/0!', '5,6': '#VALUE!', '9,2': '#####', '11,7': '#REF!', '7,4': '=AVERAGE(B2:B', '3,8': '?? check' };

/** One handwritten-looking number: revealed left to right as if written, slightly rotated and wobbly. */
function Pen({ text, t, start, size, cross }) {
  const w = interpolate(t, [start, start + 0.32], [0, 100], { ...clamp, easing: ease });
  const rot = (random(text + start) - 0.5) * 7;
  const crossP = cross ? interpolate(t, [start + 0.5, start + 0.75], [0, 1], clamp) : 0;
  return (
    <span style={{ position: 'relative', display: 'inline-block', transform: `rotate(${rot}deg) skewX(-8deg)`,
                   clipPath: `inset(0 ${100 - w}% 0 0)`, fontFamily: FONT.mono, fontStyle: 'italic', fontWeight: 500,
                   fontSize: size, color: C.ink_pen, letterSpacing: '-0.03em' }}>
      {text}
      {cross && (
        <svg viewBox="0 0 100 40" preserveAspectRatio="none" style={{ position: 'absolute', inset: '-10% -8%', width: '116%', height: '120%' }}>
          <path d="M2 28 C 20 8, 35 34, 52 14 S 80 30, 98 10" fill="none" stroke={C.ink_pen} strokeWidth="3.5"
                strokeLinecap="round" pathLength="1" strokeDasharray="1" strokeDashoffset={1 - crossP} />
        </svg>
      )}
    </span>
  );
}

export function Struggle({ end }) {
  const t = useT();
  const { u, width, height, portrait, square } = useL();
  const bookOut = interpolate(t, [3.7, 4.6], [0, 1], { ...clamp, easing: ease });   // paper -> spreadsheet
  const dark = interpolate(t, [end - 1.0, end - 0.05], [0, 1], { ...clamp, easing: Easing2 });
  const cam = interpolate(t, [0, end], [1.02, 1.16], clamp);
  const pageW = portrait ? width * 0.9 : square ? width * 0.84 : Math.min(width * 0.62, height * 1.25);
  const rowH = pageW * 0.068;
  const numSize = rowH * 0.62;

  return (
    <AbsoluteFill style={{ background: '#2a2219', overflow: 'hidden' }}>
      {/* desk light */}
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 70% 70% at 45% 40%, #5a4a35, #1c1610 75%)' }} />
      <AbsoluteFill style={{ transform: `scale(${cam}) rotate(${interpolate(t, [0, end], [-1.2, 0.6])}deg)` }}>
        {/* ---- the field book page ---- */}
        <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: 1 - bookOut,
                               filter: `blur(${bookOut * 6}px)` }}>
          <div style={{
            width: pageW, padding: `${rowH * 0.9}px ${rowH * 0.9}px ${rowH * 0.6}px ${rowH * 1.6}px`, background: C.paper,
            borderRadius: 6 * u, boxShadow: `0 ${30 * u}px ${80 * u}px rgba(0,0,0,.55)`, position: 'relative',
            backgroundImage: `repeating-linear-gradient(180deg, transparent 0 ${rowH - 2}px, rgba(70,110,170,.28) ${rowH - 2}px ${rowH}px)`,
            backgroundPosition: `0 ${rowH * 0.9 + rowH * 0.15}px`, transform: 'rotate(-2deg)',
          }}>
            {/* red margin line and a coffee ring */}
            <div style={{ position: 'absolute', left: rowH * 1.2, top: 0, bottom: 0, width: 2 * u, background: 'rgba(200,60,60,.55)' }} />
            <div style={{ position: 'absolute', right: rowH * 0.7, bottom: rowH * 0.8, width: rowH * 2.6, height: rowH * 2.6,
                          borderRadius: '50%', border: `${rowH * 0.12}px solid rgba(120,80,40,.18)`, filter: 'blur(1px)' }} />
            <div style={{ height: rowH, display: 'flex', alignItems: 'center', gap: rowH * 0.5 }}>
              <Pen text="Trt" t={t} start={0.15} size={numSize * 0.9} />
              {['R-I', 'R-II', 'R-III'].map((r, i) => <div key={r} style={{ width: rowH * 2.2 }}><Pen text={r} t={t} start={0.3 + i * 0.12} size={numSize * 0.9} /></div>)}
            </div>
            {ROWS.map((vals, i) => (
              <div key={i} style={{ height: rowH, display: 'flex', alignItems: 'center', gap: rowH * 0.5 }}>
                <Pen text={`T${i + 1}`} t={t} start={0.55 + i * 0.28} size={numSize} />
                {vals.map((v, r) => (
                  <div key={r} style={{ width: rowH * 2.2 }}>
                    <Pen text={v} t={t} start={0.62 + i * 0.28 + r * 0.09} size={numSize} cross={i === 2 && r === 1 || i === 5 && r === 0} />
                  </div>
                ))}
              </div>
            ))}
          </div>
        </AbsoluteFill>

        {/* ---- the messy spreadsheet ---- */}
        <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: bookOut }}>
          <Sheet t={t} u={u} w={portrait ? width * 1.25 : width * 0.92} />
        </AbsoluteFill>
      </AbsoluteFill>
      {/* vignette closing to the brand dark */}
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 50%, transparent ${Math.max(0, 70 - dark * 90)}%, ${C.bg} ${Math.max(8, 100 - dark * 80)}%)` }} />
      <AbsoluteFill style={{ background: C.bg, opacity: dark * 0.95 }} />
    </AbsoluteFill>
  );
}

const Easing2 = t => t * t;

function Sheet({ t, u, w }) {
  const cw = w / (SHEET_COLS + 0.6), ch = cw * 0.34;
  const shake = interpolate(t, [5.2, 7.2], [0, 1], clamp);
  return (
    <div style={{ width: w, background: '#fbfbf8', borderRadius: 8 * u, overflow: 'hidden', boxShadow: `0 ${30 * u}px ${80 * u}px rgba(0,0,0,.6)`,
                  transform: `rotate(${(random(Math.floor(t * 12)) - 0.5) * shake * 1.2}deg) translate(${(random('x' + Math.floor(t * 12)) - 0.5) * shake * 10 * u}px, 0)` }}>
      <div style={{ height: ch * 1.1, background: '#e9ece6', display: 'flex', alignItems: 'center', gap: 14 * u, padding: `0 ${14 * u}px`,
                    fontFamily: FONT.body, fontSize: ch * 0.42, color: '#4d5a50' }}>
        <b style={{ color: '#217346' }}>▦</b> trial_data_FINAL_v3 (2).xlsx
        <span style={{ marginLeft: 'auto', fontFamily: FONT.mono, background: '#fff', padding: `${2 * u}px ${10 * u}px`, border: '1px solid #ccc' }}>
          fx&nbsp; =AVERAGE(B2:B{Math.min(14, 2 + Math.floor(Math.max(0, t - 4.4) * 5))}
        </span>
      </div>
      {Array.from({ length: SHEET_ROWS }, (_, r) => (
        <div key={r} style={{ display: 'flex', height: ch }}>
          <div style={{ width: cw * 0.6, background: '#eef0ec', borderRight: '1px solid #d4d8d0', borderBottom: '1px solid #d4d8d0',
                        fontFamily: FONT.body, fontSize: ch * 0.4, color: '#7a857c', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{r + 1}</div>
          {Array.from({ length: SHEET_COLS }, (_, c) => {
            const k = `${r},${c}`;
            const appear = 4.0 + (r * SHEET_COLS + c) * 0.017 + random(k) * 0.4;
            const on = t >= appear;
            const err = ERRS[k];
            const hl = random('h' + k) > 0.86;
            const val = r === 0 ? ['Trt', 'R1', 'R2', 'R3', 'Total', 'Mean', 'SE?', 'CD??', 'notes'][c]
                                : (random('v' + k) * 30 + 15).toFixed(random('d' + k) > 0.5 ? 2 : 1);
            return (
              <div key={c} style={{
                width: cw, borderRight: '1px solid #e1e4dd', borderBottom: '1px solid #e1e4dd', fontFamily: err ? FONT.mono : FONT.body,
                fontSize: ch * 0.44, display: 'flex', alignItems: 'center', justifyContent: c === 8 || r === 0 ? 'flex-start' : 'flex-end',
                padding: `0 ${8 * u}px`, color: err ? '#c62828' : r === 0 ? '#14261b' : '#333', fontWeight: r === 0 ? 700 : 400,
                background: err ? '#fde7e7' : hl ? '#fff59d' : 'transparent', opacity: on ? 1 : 0, whiteSpace: 'nowrap', overflow: 'hidden',
              }}>{err || val}</div>
            );
          })}
        </div>
      ))}
    </div>
  );
}
