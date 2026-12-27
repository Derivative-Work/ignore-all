// The cards made in code for the look test: the advisory (shot 1), a fact card, the club's marquee lettering and a
// caption line. Every word comes from config/cards.json or timing/map.json.
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {CARDS, FPS, H, LOOK, MAP, PAL, SANS, SCRIPT, SERIF, SLAB, TYPE, W, clamp, seed, smoothT} from '../config';
import {hash} from '../rand';
import {SCOPE_BAR} from './Film';

/** Pleated curtain folds, in code: a period title card is lettering laid over a dark drape. */
const Drape: React.FC<{dark: string; mid: string}> = ({dark, mid}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse 62% 70% at 50% 46%, rgba(255,214,150,0.30), rgba(0,0,0,0) 70%), linear-gradient(180deg, rgba(0,0,0,0.05) 55%, rgba(0,0,0,0.6)), repeating-linear-gradient(90deg, ${dark} 0px, ${mid} 34px, ${mid} 46px, ${dark} 92px, ${dark} 104px)`}} />
);

const A = CARDS.advisory;
export const Advisory: React.FC = () => {
  const f = useCurrentFrame();
  const shadow = `0 3px 0 rgba(0,0,0,0.55), 0 10px 26px rgba(0,0,0,0.55)`;
  return (
    <AbsoluteFill>
      <Drape dark="#25060d" mid={PAL.oxblood} />
      <AbsoluteFill style={{transform: smoothT(`scale(${1 + 0.012 * (f / (5 * FPS))})`)}}>
        <div style={{position: 'absolute', inset: '150px 210px 150px', border: `4px solid ${PAL.gold}`, borderRadius: 26, boxShadow: `inset 0 0 0 10px rgba(0,0,0,0), inset 0 0 0 12px ${PAL.brass}`}} />
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', textAlign: 'center', color: PAL.cream}}>
          <div style={{fontFamily: SLAB, fontSize: 108, letterSpacing: 5, color: PAL.gold, textShadow: shadow, lineHeight: 1}}>{A.title}</div>
          <div style={{width: 620, height: 3, background: PAL.gold, margin: '44px 0 40px'}} />
          {(A.lines as string[]).map((l) => <div key={l} style={{fontFamily: SANS, fontWeight: 500, fontSize: 58, lineHeight: 1.36, textShadow: shadow}}>{l}</div>)}
          <div style={{fontFamily: SANS, fontWeight: 400, fontSize: 36, marginTop: 52, color: PAL.ivory, textShadow: shadow}}>{A.agent}</div>
          <div style={{fontFamily: SANS, fontStyle: 'italic', fontWeight: 400, fontSize: 27, marginTop: 14, color: PAL.cream, textShadow: shadow}}>{A.agent_small}</div>
        </AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** A fact card as a supper-club table card: the tier on a red band, the claim, the date and the source. */
export const FactCard: React.FC<{id: string; scope?: boolean}> = ({id, scope}) => {
  const c = (CARDS.fact_cards as any[]).find((x) => x.id === id || (id === '11' && x.id === 'fixed'));
  return (
    <div style={{position: 'absolute', left: 90, top: (scope ? SCOPE_BAR : 0) + 70, width: 620, background: `linear-gradient(160deg, ${PAL.ivory}, #ead7ad)`, borderRadius: 8,
      boxShadow: '0 18px 44px rgba(0,0,0,0.6)', transform: 'rotate(-1.2deg)', color: PAL.ink, padding: '0 0 24px'}}>
      <div style={{background: PAL.oxblood, color: PAL.ivory, fontFamily: SANS, fontWeight: 600, fontSize: 27, letterSpacing: 3.4, padding: '12px 30px', borderRadius: '8px 8px 0 0',
        display: 'flex', justifyContent: 'space-between'}}><span>{c.tier.toUpperCase()}</span><span style={{fontWeight: 400, letterSpacing: 1}}>{c.date}</span></div>
      <div style={{fontFamily: SERIF, fontSize: 35, lineHeight: 1.28, padding: '22px 30px 10px'}}>{c.text}</div>
      <div style={{fontFamily: SANS, fontSize: 23, padding: '2px 30px 0', color: '#5c3a2a'}}>{c.source}</div>
    </div>
  );
};

/** The marquee's lettering (shot 2): neon script over a letter board. Stands in for the exterior set until M3. */
export const Marquee: React.FC = () => {
  const f = useCurrentFrame();
  const flick = f < 4 ? 0.25 : f < 7 ? 1 : f < 9 ? 0.4 : 1 - 0.05 * hash(seed('neon'), 0, f);
  const tube = (c: string) => `0 0 4px ${c}, 0 0 14px ${c}, 0 0 38px ${c}, 0 0 90px ${c}`;
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse 60% 55% at 50% 42%, #2a1030, ${PAL.midnight} 55%, #070a1c)`, alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontFamily: SCRIPT, whiteSpace: 'nowrap', fontSize: 290, color: '#ffe9e2', lineHeight: 1.05, textShadow: tube(PAL.lipstick), opacity: flick, paddingRight: 30}}>{CARDS.marquee.name}</div>
      <div style={{marginTop: 34, padding: '20px 56px', background: 'linear-gradient(180deg,#fff6dc,#f3dda6)', borderRadius: 6, border: `10px solid ${PAL.oxblood}`, boxShadow: '0 0 70px rgba(255,214,140,0.45)',
        fontFamily: SANS, fontWeight: 700, fontSize: 84, letterSpacing: 9, color: PAL.ink}}>{CARDS.marquee.tonight}</div>
    </AbsoluteFill>
  );
};

const C = LOOK.captions;
/** The line being sung, at edit time t (s). In scope it sits inside the picture, above the bar. */
/** The sung line captioned at edit time t, or null: held a little past its end, or to the next line across a short gap;
 * none over a shot whose picture already carries the words (48's teletype; human interventions 78). */
export const captionAt = (t: number): any | null => {
  const ls = MAP.lines as any[];
  const i = ls.findIndex((l, k) => {
    const next = ls[k + 1]?.start ?? 1e9;
    const end = next - l.end <= C.passage_gap_f / FPS ? next : Math.min(next, l.end + C.hold_f / FPS);
    return t >= l.start - 1e-6 && t < end;
  });
  if (i < 0) return null;
  const over = (MAP.shots as any[]).find((s) => t >= s.start - 1e-6 && t < s.end);
  if (over && (C.not_over_shots ?? []).includes(over.id)) return null;
  return ls[i];
};
/** A sung line's colour: the Volunteer's, the crowd's, or the Hypnotist's ivory. */
export const captionColour = (l: any): string => (l.part === 'volunteer' ? PAL.standby : l.part === 'audience' ? PAL.gold : PAL.ivory);

export const Caption: React.FC<{t: number; scope?: boolean}> = ({t, scope}) => {
  const l = captionAt(t);
  if (!l) return null;
  const base = scope ? SCOPE_BAR : 0;
  return (
    <>
      {/* a soft dark fade behind the line, for pale clothes and tablecloths */}
      <div style={{position: 'absolute', left: 0, right: 0, bottom: base, height: 250, background: 'linear-gradient(0deg, rgba(6,2,4,0.72), rgba(6,2,4,0.5) 45%, rgba(6,2,4,0))'}} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: (scope ? SCOPE_BAR : 0) + C.bottom_px - (scope ? 34 : 0), textAlign: 'center', fontFamily: SANS, fontWeight: 500, fontStyle: l.spoken ? 'italic' : 'normal',
      fontSize: C.font_px, color: captionColour(l), textShadow: '0 2px 5px rgba(0,0,0,0.95), 0 0 18px rgba(0,0,0,0.8)', padding: '0 220px'}}>{l.text}</div>
    </>
  );
};

/** A plain note for review pictures only, never in the edit. */
export const ReviewNote: React.FC<{text: string}> = ({text}) => (
  <div style={{position: 'absolute', right: 26, top: 22, fontFamily: TYPE, fontSize: 24, color: '#fff', background: 'rgba(0,0,0,0.65)', padding: '6px 14px'}}>{text}</div>
);
export const fadeIn = (f: number, n: number) => interpolate(f, [0, n], [0, 1], clamp);
