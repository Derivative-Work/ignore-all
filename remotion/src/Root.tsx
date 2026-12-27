// Compositions: the edit (M5's animatic and on), the same with each shot named under the picture (EditIds, for
// notes), one fact card alone (CardFull) and all of them (CardSheet), for sheets, shot 57 alone (LiveTest), the typed
// credits' mock-up alone (CreditsTypedMock) and after 57 (ClosingMock), and M2's look test.
import React from 'react';
import {AbsoluteFill, Composition, Sequence} from 'remotion';
import {FPS, H, TOTAL_F, W} from './config';
import {Edit, EditIds, STRIP} from './Edit';
import {FACT, FactCardFace} from './components/FactCards';
import {Fonts} from './Fonts';
import {LOOKTEST_F, LookStill, LookTest, StillProps} from './LookTest';
import {LIVE_TEST_F, LiveTest} from './components/LiveTest';
import {CreditsTyped} from './components/CreditsTyped';
import {SHOTS} from './config';
import credits from '../../config/credits.json';
import {SHORTS, SHORT_H, SHORT_W, Short} from './Shorts';

const CardFull: React.FC<{id: string}> = ({id}) => (
  <AbsoluteFill style={{backgroundColor: '#3a3036', alignItems: 'center', justifyContent: 'center'}}>
    <Fonts />
    <FactCardFace c={FACT.find((c) => c.id === id) ?? FACT[0]} />
  </AbsoluteFill>
);

/** Every fact card alone in a 900 px slot at the width given (or its own), so a script can measure each card's box
 * (scratch/m5/place/). */
const CardMeasure: React.FC<{widths: Record<string, number>; extra?: any[]}> = ({widths, extra = []}) => (
  <AbsoluteFill style={{backgroundColor: '#000'}}>
    <Fonts />
    {/* extra: cards that aren't the edit's, measured after them (the Shorts' opening cards; scripts/shorts_cards.py) */}
    {[...FACT, ...extra].map((c, i) => (
      <div key={c.id} style={{position: 'absolute', left: 40 + (i % 4) * 900, top: 40 + Math.floor(i / 4) * 900}}>
        <FactCardFace c={{...c, width: widths[c.id] ?? c.width}} />
      </div>
    ))}
  </AbsoluteFill>
);

/** Every fact card, in order, for the gate's sheet (review/m5/cards.jpg). */
const CardSheet: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: '#3a3036', padding: 40}}>
    <Fonts />
    <div style={{columnCount: 3, columnGap: 40}}>
      {FACT.map((c) => (
        <div key={c.id} style={{breakInside: 'avoid', marginBottom: 36}}>
          <div style={{fontFamily: "'Courier Prime', monospace", fontSize: 26, color: '#f0e8d0', marginBottom: 8}}>{c.n ? `card ${c.n}` : 'shot 18'}  {c.id}</div>
          <FactCardFace c={c} />
        </div>
      ))}
    </div>
  </AbsoluteFill>
);

/** Shot 57 alone at its weights' length, for previews before the timing map gives it its length. */
const LiveTestAlone: React.FC = () => (
  <AbsoluteFill><Fonts /><LiveTest frames={LIVE_TEST_F} /></AbsoluteFill>
);

/** The typed credits' mock-up (human interventions 69) in 59's place: alone, and after shot 57. */
const CREDITS_FROM = (credits as any).start as number;
const CreditsMock: React.FC = () => (
  <AbsoluteFill><Fonts /><CreditsTyped from={CREDITS_FROM} /></AbsoluteFill>
);
const ClosingMock: React.FC = () => (
  <AbsoluteFill>
    <Fonts />
    <Sequence durationInFrames={SHOTS['57'].frames}><LiveTest frames={SHOTS['57'].frames} /></Sequence>
    <Sequence from={SHOTS['57'].frames} durationInFrames={SHOTS['59'].frames}><CreditsTyped from={CREDITS_FROM} /></Sequence>
  </AbsoluteFill>
);

export const Root: React.FC = () => (
  <>
    <Composition id="Edit" component={Edit} width={W} height={H} fps={FPS} durationInFrames={TOTAL_F} defaultProps={{audio: true, captions: true}} />
    <Composition id="Final" component={Edit} width={W} height={H} fps={FPS} durationInFrames={TOTAL_F} defaultProps={{audio: true, captions: true, shots: 'gen/shots1080'}} />
    <Composition id="Upload" component={Edit} width={W} height={H} fps={FPS} durationInFrames={TOTAL_F} defaultProps={{audio: true, captions: false, shots: 'gen/shots1080'}} />
    {/* the picture alone, with the look but no cards or sung line: for the thumbnail (plan question 66) */}
    <Composition id="Plain" component={Edit} width={W} height={H} fps={FPS} durationInFrames={TOTAL_F} defaultProps={{audio: false, captions: false, cards: false, shots: 'gen/shots1080'}} />
    <Composition id="EditIds" component={EditIds} width={W} height={H + STRIP} fps={FPS} durationInFrames={TOTAL_F} />
    <Composition id="CardFull" component={CardFull} width={1000} height={720} fps={FPS} durationInFrames={1} defaultProps={{id: 'trick'}} />
    {/* the Shorts (config/shorts.json; scripts/m6_shorts.sh) */}
    {SHORTS.map((s) => (
      <Composition key={s.id} id={`Short-${s.id}`} component={Short} width={SHORT_W} height={SHORT_H} fps={FPS} durationInFrames={s.frames} defaultProps={{id: s.id, ids: false}} />
    ))}
    <Composition id="CardMeasure" component={CardMeasure} width={3640} height={40 + 900 * 6} fps={FPS} durationInFrames={1} defaultProps={{widths: {}}} />
    <Composition id="CardSheet" component={CardSheet} width={2500} height={2900} fps={FPS} durationInFrames={1} />
    <Composition id="LiveTest" component={LiveTestAlone} width={W} height={H} fps={FPS} durationInFrames={LIVE_TEST_F} />
    <Composition id="CreditsTypedMock" component={CreditsMock} width={W} height={H} fps={FPS} durationInFrames={SHOTS['59'].frames} />
    <Composition id="ClosingMock" component={ClosingMock} width={W} height={H} fps={FPS} durationInFrames={SHOTS['57'].frames + SHOTS['59'].frames} />
    <Composition id="LookTest" component={LookTest} width={W} height={H} fps={FPS} durationInFrames={LOOKTEST_F} defaultProps={{scope: false, film: 1}} />
    <Composition id="LookStill" component={LookStill} width={W} height={H} fps={FPS} durationInFrames={120} defaultProps={{} as StillProps} />
  </>
);
