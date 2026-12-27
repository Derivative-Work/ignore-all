// The credits typed on the Volunteer's teletype, a MOCK-UP (human interventions 69): close on the page printer's paper
// as in shot 48's last view, the type head running along the print line, one character on each sixteenth of the
// credits music, the paper feeding a line at each return, the bell on the last character as the last chord lands. The
// typing's times are scripts/credits_typing.py's (timing/credits_typing.json), the page's measures config/credits.json,
// the words config/cards.json "credits_typed". The real credits are to be rendered on the teletype itself in Blender,
// once the audits are in; this only shows the format and the timing against the music and the sound.
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, Easing} from 'remotion';
import credits from '../../../config/credits.json';
import typing from '../../../timing/credits_typing.json';
import {FPS, clamp} from '../config';

const P = (credits as any).page;
const EV = (typing as any).events as any[];
const TYPED = EV.filter((e) => e.kind === 'char' || e.kind === 'space');
const FEEDS = EV.filter((e) => e.kind === 'cr' || e.kind === 'lf');
const FEED_S = 0.12; // the paper's feed, after the carriage starts back
const ADV = P.size * 0.6; // Courier Prime's advance
const PAPER_W = P.columns * ADV + 2 * 150;
const PX = (1920 - PAPER_W) / 2;
const PRINT_Y = 760; // the print line's baseline on screen
const TEXT_X = PX + 150;
const IRON = '#1d1a24', IRON2 = '#373448', BRASS = '#a88a4c', PAPER = '#efe6cf', INK = '#24201f';

/** A small steady wobble per character, as a type bar inks unevenly (from its row and column, no randomness). */
const jitter = (r: number, c: number, k: number) => {
  const s = Math.sin(r * 127.1 + c * 311.7 + k * 74.7) * 43758.5453;
  return s - Math.floor(s) - 0.5;
};

export const CreditsTyped: React.FC<{from: number}> = ({from}) => {
  const f = useCurrentFrame();
  const t = from + f / FPS;
  // The paper's travel, in lines: whole feeds done, and the one under way.
  let rows = 0;
  for (const e of FEEDS) rows += interpolate(t, [e.t + 0.04, e.t + 0.04 + FEED_S], [0, 1], {...clamp, easing: Easing.out(Easing.quad)});
  const shown = TYPED.filter((e) => e.t <= t);
  // The type head: one column past the last character typed, or running back with the carriage.
  const last = shown[shown.length - 1];
  const cr = [...FEEDS].reverse().find((e) => e.kind === 'cr' && e.t <= t);
  let col = last ? last.col + 1 : 0;
  if (cr && (!last || cr.t >= last.t)) col = interpolate(t, [cr.t, cr.t + cr.dur * 0.8], [cr.from_col, 0], {...clamp, easing: Easing.in(Easing.quad)});
  const headX = TEXT_X + col * ADV;
  const yOf = (row: number) => PRINT_Y - (rows - row) * P.pitch;
  const holes = [...Array(40)].map((_, i) => i);
  const scroll = rows * P.pitch;
  return (
    <AbsoluteFill style={{backgroundColor: '#120f16', overflow: 'hidden'}}>
      {/* The cabinet's sides, either side of the paper. */}
      <div style={{position: 'absolute', left: 0, top: 0, width: PX - 30, height: 1080, background: `linear-gradient(90deg, #0d0b10, ${IRON} 70%, ${IRON2})`}} />
      <div style={{position: 'absolute', right: 0, top: 0, width: PX - 30, height: 1080, background: `linear-gradient(270deg, #0d0b10, ${IRON} 70%, ${IRON2})`}} />
      {[PX - 44, 1920 - PX + 34].map((x) => <div key={x} style={{position: 'absolute', left: x, top: 0, width: 10, height: 1080, background: BRASS, opacity: 0.8}} />)}
      {/* The paper, lit from above. */}
      <div style={{position: 'absolute', left: PX, top: 0, width: PAPER_W, height: PRINT_Y + 70,
        background: `linear-gradient(180deg, #cfc4a8 0%, ${PAPER} 35%, ${PAPER} 80%, #ddd2b6 100%)`, boxShadow: '0 0 40px rgba(0,0,0,0.6)'}} />
      {/* The tractor feed's holes, travelling with the paper. */}
      {[PX + 34, PX + PAPER_W - 34].map((x) => holes.map((i) => {
        const y = ((i * 48 - scroll) % (40 * 48) + 40 * 48) % (40 * 48) - 60;
        return y < PRINT_Y + 60 ? <div key={`${x}-${i}`} style={{position: 'absolute', left: x - 9, top: y, width: 18, height: 18, borderRadius: 9, background: '#16131a', opacity: 0.85}} /> : null;
      }))}
      {/* The typed characters. */}
      {shown.map((e) => {
        if (e.kind === 'space') return null;
        const y = yOf(e.row);
        if (y < -80) return null;
        const age = t - e.t;
        return (
          <div key={`${e.row}-${e.col}`} style={{position: 'absolute', left: TEXT_X + e.col * ADV + jitter(e.row, e.col, 1) * 1.6,
            top: y - P.size * 0.8 + jitter(e.row, e.col, 2) * 1.6, fontFamily: "'Courier Prime', monospace", fontSize: P.size,
            lineHeight: 1, color: INK, opacity: 0.9 + jitter(e.row, e.col, 3) * 0.16 - (age < 0.03 ? 0.3 : 0)}}>{e.ch}</div>
        );
      })}
      {/* The platen and the machine's front under the print line. */}
      <div style={{position: 'absolute', left: PX - 60, top: PRINT_Y + 40, width: PAPER_W + 120, height: 70, borderRadius: 30,
        background: 'linear-gradient(180deg, #2a2630, #08070a 60%, #1c1922)'}} />
      <div style={{position: 'absolute', left: 0, top: PRINT_Y + 100, width: 1920, height: 1080 - PRINT_Y - 100,
        background: `linear-gradient(180deg, ${IRON2}, ${IRON} 30%, #0f0d13)`}} />
      <div style={{position: 'absolute', left: 120, top: PRINT_Y + 150, width: 1680, height: 8, background: BRASS, opacity: 0.85}} />
      {/* The type head, riding just under the line it prints. */}
      <div style={{position: 'absolute', left: headX - 38, top: PRINT_Y + 6, width: 76 + ADV, height: 54, borderRadius: 6,
        background: `linear-gradient(180deg, ${IRON2}, ${IRON})`, border: `2px solid ${BRASS}`}}>
        <div style={{position: 'absolute', left: 38 + 2, top: -4, width: ADV - 4, height: 10, background: '#3c2a2a', opacity: 0.9}} />
        {[0, 1, 2, 3, 4].map((i) => <div key={i} style={{position: 'absolute', left: 12 + i * ((52 + ADV) / 5), top: 22, width: 6, height: 22, background: '#0c0a0e'}} />)}
      </div>
      <div style={{position: 'absolute', left: 40, bottom: 26, fontFamily: "'Jost', sans-serif", fontSize: 22, color: '#8f8a7e', letterSpacing: 4}}>MOCK-UP</div>
    </AbsoluteFill>
  );
};
