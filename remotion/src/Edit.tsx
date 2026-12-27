// The whole edit, M5's animatic: every shot at its frames from timing/map.json. The pictures are staged by
// scripts/m5_stage.py (public/gen/shots/s<id>.mp4, 960x540); the shots made in code are the advisory (1), the black
// (56), the live test's last screens (57) and the end cards (59). Shot 18's door gives way to the human's
// X-ray and photo (decisions 12). Through the look layer up to 56; 57 and 59 are modern, after the reel has run out.
// The fact cards (config/cards.json "fact_cards") lie over the picture, inside the look, each from its anchor to its
// end (FactCards.tsx); the sung line is captioned under it, outside the look. After Chapter One's Edit.tsx (same
// author, MIT).
import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {CARDS, FPS, H, MAP, PAL, SANS, SERIF, SHOTS, SLAB, W, clamp, smoothT} from './config';
import {Fonts} from './Fonts';
import {Film} from './components/Film';
import {Advisory, Caption} from './components/Cards';
import {FactCards, cardAt} from './components/FactCards';
import {LiveTest} from './components/LiveTest';
import {CreditsTyped} from './components/CreditsTyped';
import credits from '../../config/credits.json';
const CREDITS = credits as any;

const MODERN = new Set(['57', '59']); // after the reel runs out: no film look
const fill: React.CSSProperties = {width: W, height: H, objectFit: 'cover'};
const R = CARDS.real_18;

/** Where the staged pictures are: gen/shots (960x540, the animatic) or gen/shots1080 (the live test's upload). */
const ShotsDir = React.createContext('gen/shots');

/** A staged picture: the shot's own frames. */
const Picture: React.FC<{id: string}> = ({id}) => {
  const dir = React.useContext(ShotsDir);
  return <AbsoluteFill><OffthreadVideo src={staticFile(`${dir}/s${id}.mp4`)} muted style={fill} /></AbsoluteFill>;
};

/** A still moved from one crop to another over its time: crops are [x, y, width] in the still's pixels, 16:9. */
const Moving: React.FC<{src: string; size: [number, number]; from: number[]; to: number[]; frames: number}> = ({src, size, from, to, frames}) => {
  const f = useCurrentFrame();
  const k = interpolate(f, [0, frames - 1], [0, 1], {...clamp, easing: Easing.inOut(Easing.sin)});
  const [x, y, w] = from.map((v, i) => v + (to[i] - v) * k);
  const s = W / w;
  return (
    <AbsoluteFill style={{backgroundColor: '#000', overflow: 'hidden'}}>
      <Img src={staticFile(src)} style={{position: 'absolute', left: 0, top: 0, width: size[0], height: size[1], transformOrigin: '0 0',
        transform: smoothT(`scale(${s}) translate(${-x}px, ${-y}px)`)}} />
    </AbsoluteFill>
  );
};

/** 18: the door opens (M3's preview), then the X-ray close on the break, then the photo from the hand out. */
const Real18: React.FC = () => {
  const n = SHOTS['18'].frames as number;
  const [door, xray] = R.frames as number[];
  return (
    <AbsoluteFill>
      <Sequence durationInFrames={door}><Picture id="18" /></Sequence>
      <Sequence from={door} durationInFrames={xray}><Moving {...R.xray} frames={xray} /></Sequence>
      <Sequence from={door + xray} durationInFrames={n - door - xray}><Moving {...R.photo} frames={n - door - xray} /></Sequence>
    </AbsoluteFill>
  );
};

export const ShotBody: React.FC<{shot: any}> = ({shot}) => {
  const id = shot.id as string;
  if (id === '1') return <Advisory />;
  if (id === '56') return <AbsoluteFill style={{backgroundColor: '#000'}} />;
  if (id === '57') return <LiveTest frames={shot.frames} />;
  if (id === '59') return <CreditsTyped from={CREDITS.start} />; // the typed credits (human interventions 69 and 72)
  if (id === '18') return <Real18 />;
  return <Picture id={id} />;
};

const LAST_FILM = SHOTS['57'].start_frame as number;

export const Edit: React.FC<{audio?: boolean; captions?: boolean; shots?: string}> = ({audio = true, captions = true, shots: dir = 'gen/shots'}) => {
  const frame = useCurrentFrame();
  const shots = MAP.shots as any[];
  const film = shots.filter((s) => !MODERN.has(s.id));
  const modern = shots.filter((s) => MODERN.has(s.id));
  return (
    <ShotsDir.Provider value={dir}>
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Fonts />
      {frame < LAST_FILM ? (
        <Film>
          {film.map((s) => (
            <Sequence key={s.id} from={s.start_frame} durationInFrames={s.frames} name={`${s.id} ${s.type}`}><ShotBody shot={s} /></Sequence>
          ))}
          <FactCards frame={frame} />
        </Film>
      ) : (
        modern.map((s) => (
          <Sequence key={s.id} from={s.start_frame} durationInFrames={s.frames} name={`${s.id} ${s.type}`}><ShotBody shot={s} /></Sequence>
        ))
      )}
      {captions ? <Caption t={frame / FPS} /> : null}
      {audio ? <Audio src={staticFile('gen/edit.wav')} /> : null}
    </AbsoluteFill>
    </ShotsDir.Provider>
  );
};

/** The edit with each shot named under the picture: shot ID, frame within the shot, edit time, what the shot is and
 * the card on screen, for notes (as Chapter One's animatic, its human interventions 34). */
export const STRIP = 120;
export const EditIds: React.FC = () => {
  const frame = useCurrentFrame();
  const shots = MAP.shots as any[];
  const s = shots.find((x) => frame >= x.start_frame && frame < x.start_frame + x.frames) ?? shots[shots.length - 1];
  const t = frame / FPS;
  const card = cardAt(frame);
  const mono = "'Courier Prime', monospace";
  return (
    <AbsoluteFill style={{backgroundColor: '#14131a'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, overflow: 'hidden'}}><Edit /></div>
      <div style={{position: 'absolute', left: 36, top: H + 14, fontFamily: mono, fontSize: 44, color: '#f0e8d0', whiteSpace: 'pre'}}>
        {`SHOT ${s.id.padEnd(3, ' ')}  frame ${String(frame - s.start_frame + 1).padStart(3, ' ')} of ${String(s.frames).padEnd(3, ' ')}  ${Math.floor(t / 60)}:${(t % 60).toFixed(2).padStart(5, '0')}  ${s.type}  ${s.section}`}
      </div>
      <div style={{position: 'absolute', left: 36, top: H + 68, fontFamily: mono, fontSize: 30, color: card ? PAL.gold : '#8f8a7e', whiteSpace: 'pre'}}>
        {card ? `card: ${card}` : ' '}
      </div>
    </AbsoluteFill>
  );
};
