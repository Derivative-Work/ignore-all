// The fact cards (config/cards.json "fact_cards"; the brief's 17, in song order): each a supper-club table card, the
// tier on a red band with the date, the claim, the source. Each lies from its anchor to its end, both named in the
// timing map's own terms ("line:<key>" its start, "line_end:<key>", "shot:<id>", "shot_end:<id>"), so a moved cut moves
// it. A card's "then" adds a paragraph from its own anchor (shot 18's card: the creator at Microsoft). Words only from config.
import React from 'react';
import {interpolate} from 'remotion';
import {CARDS, FPS, MAP, PAL, SANS, SERIF, SHOTS, clamp, smoothT} from '../config';

const LINES: Record<string, any> = Object.fromEntries((MAP.lines as any[]).map((l) => [l.key, l]));
export const FADE = 8;

/** An anchor in the timing map's terms, as an edit frame. */
export const anchor = (a: string, offset = 0): number => {
  const [kind, key] = [a.slice(0, a.indexOf(':')), a.slice(a.indexOf(':') + 1)];
  const s = kind === 'line' ? LINES[key]?.start : kind === 'line_end' ? LINES[key]?.end
    : kind === 'shot' ? SHOTS[key]?.start : kind === 'shot_end' ? SHOTS[key]?.end : undefined;
  if (s === undefined) throw new Error(`fact card anchor not in the timing map: ${a}`);
  return Math.round((s + offset) * FPS);
};

export type Card = {n: number; id: string; tier: string; date: string; text: string; source: string; from: string; to: string;
  from_offset_s?: number; to_offset_s?: number; place?: 'left' | 'right' | 'bottom-left' | 'bottom-right'; width?: number; label?: string;
  then?: {from: string; from_offset_s?: number; text: string; source?: string}[]};
export const FACT: Card[] = CARDS.fact_cards as Card[];
export const span = (c: Card): [number, number] => [anchor(c.from, c.from_offset_s ?? 0), anchor(c.to, c.to_offset_s ?? 0)];

/** The card on screen at an edit frame, as the animatic's strip names it. */
export const cardAt = (frame: number): string | null => {
  const c = FACT.find((x) => { const [a, b] = span(x); return frame >= a && frame < b; });
  return c ? `${c.n}  ${c.id}  (${c.label ?? c.tier}${c.date ? `, ${c.date}` : ''})` : null;
};

export const FactCardFace: React.FC<{c: Card; frame?: number}> = ({c, frame}) => {
  const parts = [{text: c.text, source: c.source, op: 1}, ...(c.then ?? []).map((p) => {
    const at = anchor(p.from, p.from_offset_s ?? 0);
    return {text: p.text, source: p.source ?? '', op: frame === undefined ? 1 : interpolate(frame, [at, at + FADE], [0, 1], clamp)};
  })].filter((p) => p.op > 0);
  return (
    <div style={{width: c.width ?? 780, background: `linear-gradient(160deg, ${PAL.ivory}, #ead7ad)`, borderRadius: 8, boxShadow: '0 18px 44px rgba(0,0,0,0.6)',
      color: PAL.ink, padding: '0 0 20px'}}>
      <div style={{background: PAL.oxblood, color: PAL.ivory, fontFamily: SANS, fontWeight: 600, fontSize: 26, letterSpacing: 3.2, padding: '11px 28px',
        borderRadius: '8px 8px 0 0', display: 'flex', justifyContent: 'space-between'}}>
        <span>{(c.label ?? c.tier).toUpperCase()}</span><span style={{fontWeight: 400, letterSpacing: 1}}>{c.date}</span>
      </div>
      {parts.map((p, i) => (
        <div key={i} style={{opacity: p.op}}>
          <div style={{fontFamily: SERIF, fontSize: 31, lineHeight: 1.27, padding: `${i ? 12 : 20}px 28px 6px`}}>{p.text}</div>
          {p.source ? <div style={{fontFamily: SANS, fontSize: 21, padding: '2px 28px 0', color: '#5c3a2a'}}>{p.source}</div> : null}
        </div>
      ))}
    </div>
  );
};

/** Every card that is up at this frame, eased in and out. */
export const FactCards: React.FC<{frame: number}> = ({frame}) => (
  <>
    {FACT.map((c) => {
      const [a, b] = span(c);
      if (frame < a || frame >= b) return null;
      const op = interpolate(frame, [a, a + FADE, b - FADE, b], [0, 1, 1, 0], clamp);
      const right = (c.place ?? 'left').endsWith('right');
      const bottom = (c.place ?? 'left').startsWith('bottom');
      return (
        <div key={c.id} style={{position: 'absolute', [bottom ? 'bottom' : 'top']: bottom ? 230 : 64, [right ? 'right' : 'left']: 84, opacity: op,
          transform: smoothT(`translateY(${(1 - op) * -18}px) rotate(${right ? 1.1 : -1.1}deg)`)}}>
          <FactCardFace c={c} frame={frame} />
        </div>
      );
    })}
  </>
);
