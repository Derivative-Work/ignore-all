// M2's look test. LookTest: the opening as edited (shots 1 to 4, edit 0:00 to 0:14.54, with the edit's sound), in 16:9
// or scope. LookStill: one picture with the film finish on or off, a fact card, a caption and scope bars, for
// comparisons. Assets are staged under remotion/public/gen/m2/ (scripts/m2_stage.py).
import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {FPS, H, SHOTS, W} from './config';
import {Fonts} from './Fonts';
import {Film, ScopeBars} from './components/Film';
import {Advisory, Caption, FactCard, Marquee} from './components/Cards';

export const LOOKTEST_F = SHOTS['4'].end_frame as number;
const fill: React.CSSProperties = {width: W, height: H, objectFit: 'cover'};

const Shot: React.FC<{id: string; children: React.ReactNode}> = ({id, children}) => (
  <Sequence from={SHOTS[id].start_frame} durationInFrames={SHOTS[id].frames} name={id}>{children}</Sequence>
);

export const LookTest: React.FC<{scope?: boolean; film?: number}> = ({scope = false, film = 1}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Fonts />
      <Film on={film}>
        <Shot id="1"><Advisory /></Shot>
        <Shot id="2"><Marquee /></Shot>
        <Shot id="3"><OffthreadVideo muted src={staticFile('gen/m2/shot3.mp4')} style={fill} /></Shot>
        <Shot id="4"><OffthreadVideo muted src={staticFile('gen/m2/shot4.mp4')} style={fill} /></Shot>
      </Film>
      <Caption t={f / FPS} scope={scope} />
      {scope ? <ScopeBars /> : null}
      <Audio src={staticFile('gen/m2/edit.wav')} />
    </AbsoluteFill>
  );
};

export type StillProps = {src?: string; code?: 'advisory' | 'marquee'; film?: number; scope?: boolean; card?: string; t?: number};
export const LookStill: React.FC<StillProps> = ({src, code, film = 1, scope = false, card, t}) => (
  <AbsoluteFill style={{backgroundColor: '#000'}}>
    <Fonts />
    <Film on={film}>
      {code === 'advisory' ? <Advisory /> : code === 'marquee' ? <Marquee /> : src ? <Img src={staticFile(src)} style={fill} /> : null}
      {card ? <FactCard id={card} scope={scope} /> : null}
    </Film>
    {t === undefined ? null : <Caption t={t} scope={scope} />}
    {scope ? <ScopeBars /> : null}
  </AbsoluteFill>
);
