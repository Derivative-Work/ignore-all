// M6: the Shorts (config/shorts.json; docs/plan.md question 65; human interventions 78), 1080x1920, one composition each
// (Short-<id>). After Chapter One's Shorts.tsx (same author, MIT; ~/Projects/meta/reference/projects/chapter-one) and
// Twelve Months' scripts/shorts.py: each is one unbroken stretch of the edit with the edit's own sound from its first
// frame, and no end card. Top to bottom, inside the platforms' safe zone:
// - the Short's title;
// - the picture: the edit's frame with its look, without its cards or its sung line, whole at full width;
// - the sung line, larger, in the edit's caption colours (none over 48, as in the edit);
// - the card band: each of the edit's fact cards in its own frames, laid out at the width that lets its words be largest
//   in the band (card_w, scripts/shorts_cards.py) and scaled to fill it; before them, a Short's own opening card ("open");
// - the foot line.
// ids: each shot named under the safe zone (shot ID, frame within the shot, edit time), for a copy sent for notes.
import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import shorts from '../../config/shorts.json';
import {FPS, H, MAP, PAL, SANS, SLAB, SHOTS, W, clamp, smoothT} from './config';
import {Edit} from './Edit';
import {Fonts} from './Fonts';
import {captionAt, captionColour} from './components/Cards';
import {Card, FACT, FADE, FactCardFace, span} from './components/FactCards';

const C = shorts as any;
const Y = C.layout as Record<string, number>;
export const [SHORT_W, SHORT_H] = C.size as [number, number];
const [, SAFE_BOTTOM] = C.safe as [number, number];
const PIC_H = Math.round((SHORT_W * H) / W); // 608

export const SHORTS: any[] = (C.shorts as any[]).map((s) => {
  const from = SHOTS[s.from].start_frame as number;
  const to = (SHOTS[s.to].start_frame + SHOTS[s.to].frames) as number;
  return {...s, fromF: from, frames: to - from};
});
const shotAt = (ef: number): any => (MAP.shots as any[]).find((x) => ef >= x.start_frame && ef < x.start_frame + x.frames) ?? MAP.shots[MAP.shots.length - 1];

/** One card in the band, laid out at its measured width and scaled to fill the band, faded as the edit fades it. */
const BandCard: React.FC<{c: Card; op: number}> = ({c, op}) => {
  const w = (C.card_w[c.id] ?? c.width ?? 780) as number;
  const h = (C.card_h[c.id] ?? 300) as number;
  const k = Math.min(Y.band_w / w, Y.band_h / h);
  return (
    <div style={{position: 'absolute', left: (SHORT_W - w * k) / 2, top: Y.band_y + (Y.band_h - h * k) / 2, width: w, height: h,
      transformOrigin: '0 0', opacity: op, transform: smoothT(`translateY(${(1 - op) * -14}px) scale(${k})`)}}>
      <FactCardFace c={{...c, width: w}} />
    </div>
  );
};

export const Short: React.FC<{id: string; ids?: boolean}> = ({id, ids = false}) => {
  const f = useCurrentFrame();
  const s = SHORTS.find((x) => x.id === id);
  const ef = s.fromF + f;
  const shot = shotAt(ef);
  const line = captionAt(ef / FPS);
  // the cards up now: the Short's own opening card, then the edit's, each in its own frames
  const up: {c: Card; op: number}[] = [];
  if (s.open && f < s.open_f) {
    up.push({c: {n: 0, id: `open_${s.id}`, tier: s.open.label, from: '', to: '', ...s.open} as Card,
      op: interpolate(f, [0, s.open_f - FADE, s.open_f], [1, 1, 0], clamp)});
  }
  for (const c of FACT) {
    const [a, b] = span(c);
    if (ef >= a && ef < b) up.push({c, op: interpolate(ef, [a, a + FADE, b - FADE, b], [0, 1, 1, 0], clamp)});
  }
  const IN = (s.in_f ?? C.in_f) as number;
  const OUT = (s.out_f ?? C.out_f) as number;
  const sec = Math.floor(ef / FPS);
  return (
    <AbsoluteFill style={{background: `linear-gradient(180deg, #1c0a0f 0%, ${PAL.black} 45%, #1a0a0e 100%)`}}>
      <Fonts />
      <div style={{position: 'absolute', left: 0, top: Y.title_y, width: SHORT_W, height: Y.title_h, display: 'flex', alignItems: 'center',
        justifyContent: 'center', fontFamily: SLAB, fontSize: Y.title_px, lineHeight: 1, color: PAL.cream, letterSpacing: 1.5, whiteSpace: 'nowrap'}}>{s.title}</div>
      {/* the picture: the edit, standing at this frame of the Short, scaled to the Short's width */}
      <div style={{position: 'absolute', left: 0, top: Y.pic_y, width: SHORT_W, height: PIC_H, overflow: 'hidden', background: '#000',
        boxShadow: '0 14px 40px rgba(0,0,0,0.6)'}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: '0 0', transform: `scale(${SHORT_W / W})`}}>
          <Sequence from={-s.fromF} layout="none">
            <Edit audio={false} captions={false} cards={false} shots="gen/shots1080" />
          </Sequence>
        </div>
      </div>
      {line ? (
        <div style={{position: 'absolute', left: 40, right: 40, top: Y.cap_y, height: 2 * Y.cap_lh, display: 'flex', alignItems: 'flex-start',
          justifyContent: 'center', textAlign: 'center', fontFamily: SANS, fontWeight: 500, fontStyle: line.spoken ? 'italic' : 'normal',
          fontSize: Y.cap_px, lineHeight: `${Y.cap_lh}px`, color: captionColour(line), textShadow: '0 2px 5px rgba(0,0,0,0.95)',
          textWrap: 'balance'} as React.CSSProperties}>{line.text}</div>
      ) : null}
      {up.map(({c, op}) => <BandCard key={c.id} c={c} op={op} />)}
      <div style={{position: 'absolute', left: 0, top: Y.foot_y, width: SHORT_W, textAlign: 'center', fontFamily: SANS, fontSize: Y.foot_px,
        color: PAL.cream, opacity: 0.72, whiteSpace: 'nowrap'}}>{C.foot}</div>
      {ids ? (
        <div style={{position: 'absolute', left: 0, top: SAFE_BOTTOM + 70, width: SHORT_W, textAlign: 'center', fontFamily: "'Courier Prime', monospace",
          fontSize: 40, color: '#f0e8d0', whiteSpace: 'pre'}}>
          {`SHOT ${shot.id}   frame ${String(ef - shot.start_frame + 1).padStart(3, ' ')} of ${shot.frames}   ${Math.floor(sec / 60)}m${String(sec % 60).padStart(2, '0')}s`}
        </div>
      ) : null}
      <Audio src={staticFile('gen/edit.wav')} startFrom={s.fromF}
        volume={(t) => Math.min(IN ? interpolate(t, [0, IN], [0, 1], clamp) : 1, OUT ? interpolate(t, [s.frames - OUT, s.frames - 1], [1, 0], clamp) : 1)} />
    </AbsoluteFill>
  );
};
