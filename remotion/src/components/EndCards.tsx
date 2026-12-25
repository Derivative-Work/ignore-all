// After the reel runs out, in modern colour: a stand-in for the live test's recordings (57; the human records them)
// and the end cards (59): the disclosure, the tools and sources, and the series end card. Each page holds its share of
// the shot by its "weight". Words only from config/cards.json "end_cards" and "live_test".
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {CARDS, PAL, SANS, clamp} from '../config';

const E = CARDS.end_cards;
const page: React.CSSProperties = {backgroundColor: '#0d0c10', color: '#ece6da', fontFamily: SANS, padding: '110px 200px', justifyContent: 'center'};

export const LiveTestStandIn: React.FC<{frames: number}> = () => (
  <AbsoluteFill style={{...page, alignItems: 'center', textAlign: 'center'}}>
    <div style={{fontSize: 30, letterSpacing: 6, color: '#8f8a7e'}}>{CARDS.live_test.kicker}</div>
    <div style={{fontSize: 56, fontWeight: 500, marginTop: 28, lineHeight: 1.3}}>{CARDS.live_test.text}</div>
  </AbsoluteFill>
);

const Page: React.FC<{p: any}> = ({p}) => (
  <AbsoluteFill style={page}>
    {p.title ? <div style={{fontSize: 30, letterSpacing: 6, color: p.series ? PAL.gold : '#8f8a7e', marginBottom: 34}}>{p.title}</div> : null}
    {(p.lines as string[]).map((l, i) => (
      <div key={i} style={{fontSize: p.series ? 64 : p.small ? 31 : 36, fontWeight: p.series && i === 0 ? 600 : 400, lineHeight: 1.42, marginBottom: p.series ? 10 : 18}}>{l}</div>
    ))}
  </AbsoluteFill>
);

export const EndCards: React.FC<{frames: number}> = ({frames}) => {
  const f = useCurrentFrame();
  const pages = E.pages as any[];
  const total = pages.reduce((a, p) => a + p.weight, 0);
  let at = 0;
  return (
    <AbsoluteFill style={{backgroundColor: '#0d0c10'}}>
      {pages.map((p, i) => {
        const a = Math.round((at / total) * frames);
        at += p.weight;
        const b = Math.round((at / total) * frames);
        if (f < a || f >= b) return null;
        const op = interpolate(f, [a, a + 8, b - 8, b], [i ? 0 : 1, 1, 1, i === pages.length - 1 ? 1 : 0], clamp);
        return <AbsoluteFill key={i} style={{opacity: op}}><Page p={p} /></AbsoluteFill>;
      })}
    </AbsoluteFill>
  );
};
