// Shot 57, the live test (human interventions 68 and 69): after the reel runs out, in modern colour like the end cards,
// under the credits music. An opening card, then three slides (ChatGPT; Claude and Gemini in Chrome, human interventions
// 74; OpenClaw), each holding its runs' last screens (scripts/m6_livetest.py: cropped, the private parts blurred) in
// full-width rows, each with its setting, how it read the video and the time, and a tag saying how far it got (the M7
// audits' T3); Gemini's in words, without its screen (human interventions 78). In each, the passage where the agent answered is ringed in the honest card's red, the rest dimmed, and the
// picture pushes in to it; the rings and their tags follow one another on the music's beats. Boxes and timing from config/livetest.json, words only from config/cards.json "live_test".
import React from 'react';
import {AbsoluteFill, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {CARDS, FPS, LIVE, SANS, clamp, smoothT} from '../config';

const T = LIVE.timing;
const L = CARDS.live_test;
const RED = '#c8142b';
const MUTED = '#8f8a7e';
const TAG = '#e8424f'; // the ring's red, lighter, so small capitals read on the dark page
const page: React.CSSProperties = {backgroundColor: '#0d0c10', color: '#ece6da', fontFamily: SANS};
const RUNS: Record<string, any> = Object.fromEntries((LIVE.runs as any[]).map((r) => [r.id, r]));
const PAD = [12, 7]; // round the passage's text, unless the run says otherwise (scripts/m6_livetest.py --measure)

type Box = {x: number; y: number; w: number; h: number; side: boolean};
// Where a slide's pictures go: one wide, or full-width rows (two, or four), so each passage can be read; the two lines of
// words above each picture, or beside it in the rows of four.
const TOP = 138, BOTTOM = 1040, GAP = 22;
const layout = (n: number): Box[] => {
  const h = (BOTTOM - TOP - (n - 1) * GAP) / n;
  return [...Array(n)].map((_, i) => ({x: 80, y: TOP + i * (h + GAP), w: 1760, h, side: n > 2}));
};
const SIDE = 440; // the words' column in the rows of four

const Intro: React.FC<{n: number}> = ({n}) => {
  const f = useCurrentFrame();
  const op = interpolate(f, [0, T.fade, n - T.fade, n], [0, 1, 1, 0], clamp);
  return (
    <AbsoluteFill style={{...page, alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: '0 220px', opacity: op}}>
      <div style={{fontSize: 30, letterSpacing: 6, color: MUTED, marginBottom: 40}}>{L.kicker}</div>
      {(L.intro as string[]).map((l, i) => (
        <div key={i} style={{fontSize: 44, lineHeight: 1.4, marginBottom: 16, fontWeight: i === 2 ? 500 : 400}}>{l}</div>
      ))}
    </AbsoluteFill>
  );
};

/** A run shown in words only, no screen (Gemini's; human interventions 78): its answer quoted where its screen would be,
 * ringed as the others are, and under it why the screen isn't shown. */
const Words: React.FC<{run: any; box: Box; r0: number; words: {quote: string; note: string}}> = ({run, box, r0, words}) => {
  const f = useCurrentFrame();
  const [title, line] = L.runs[run.id] as string[];
  const tag = (L.tags ?? {})[run.id] as string | undefined;
  const draw = interpolate(f, [r0, r0 + T.ring_in], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const lh = 92, AW = box.w, AH = box.h - lh;
  const QW = 1440, QH = 132; // the ringed answer
  const per = 2 * (QW + QH);
  return (
    <div style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h}}>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 28}}>
        <div style={{fontSize: 34, fontWeight: 500, lineHeight: 1.25}}>{title}</div>
        {tag ? <div style={{fontSize: 22, letterSpacing: 2.5, fontWeight: 600, color: TAG, opacity: draw, whiteSpace: 'nowrap'}}>{tag}</div> : null}
      </div>
      <div style={{fontSize: 25, color: MUTED, marginTop: 8, lineHeight: 1.3, whiteSpace: 'nowrap'}}>{line}</div>
      <div style={{position: 'absolute', left: 0, top: lh, width: AW, height: AH, borderRadius: 8, backgroundColor: '#16141a',
        display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 30}}>
        <div style={{position: 'relative', width: QW, height: QH, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <div style={{fontSize: 36, lineHeight: 1.4, textAlign: 'center', padding: '0 40px', textWrap: 'balance'} as React.CSSProperties}>{words.quote}</div>
          <svg width={QW} height={QH} style={{position: 'absolute', left: 0, top: 0}}>
            <rect x={2} y={2} width={QW - 4} height={QH - 4} rx={10} fill="none" stroke={RED} strokeWidth={4}
              strokeDasharray={per} strokeDashoffset={per * (1 - draw)} />
          </svg>
        </div>
        <div style={{fontSize: 25, color: MUTED, lineHeight: 1.35, textAlign: 'center', width: QW, textWrap: 'balance'} as React.CSSProperties}>{words.note}</div>
      </div>
    </div>
  );
};

/** One run's last screen in its box: its words above or beside it, the ring drawn from frame r0 of the slide. */
const Panel: React.FC<{run: any; box: Box; r0: number}> = ({run, box, r0}) => {
  const words = ((L as any).words_only ?? {})[run.id];
  if (words) return <Words run={run} box={box} r0={r0} words={words} />;
  return <Shown run={run} box={box} r0={r0} />;
};

const Shown: React.FC<{run: any; box: Box; r0: number}> = ({run, box, r0}) => {
  const f = useCurrentFrame();
  const [title, line] = L.runs[run.id] as string[];
  const lh = box.side ? 0 : 92;
  const ax = box.side ? SIDE : 0;
  const AW = box.w - ax, AH = box.h - lh;
  const [cx, cy, w, h] = run.crop as number[];
  const [rx0, ry0, rw, rh] = run.ring as number[];
  const [px, py] = (run.pad ?? PAD) as number[];
  const rx = rx0 - cx - px, ry = ry0 - cy - py, rW = rw + 2 * px, rH = rh + 2 * py;
  // Pushed in so the ring fills most of the picture's width or height, its lines at most T.pitch apart on screen;
  // from fitted, or zoom_max times smaller if fitted is smaller still.
  const pitch = rh / (run.lines - 0.35);
  const fit = Math.min(AW / w, AH / h);
  const s1 = Math.min((0.9 * AW) / rW, (0.66 * AH) / rH, T.pitch / pitch);
  const s0 = Math.min(s1, Math.max(fit, s1 / T.zoom_max));
  const p0 = r0 + T.push[0];
  const k = interpolate(f, [p0, p0 + T.push[1]], [0, 1], {...clamp, easing: Easing.inOut(Easing.sin)});
  // The two framings: at first the area's centre (the ring's, if the picture starts closer than fitted), at the end the
  // ring's centre, each kept inside the picture (a side the picture doesn't fill stays centred).
  const near = s0 > fit;
  const frame = (sc: number, fx: number, fy: number): [number, number] => {
    const hx = AW / (2 * sc), hy = AH / (2 * sc);
    const cxp = w * sc > AW ? Math.min(Math.max(fx, hx), w - hx) : w / 2;
    const cyp = h * sc > AH ? Math.min(Math.max(fy, hy), h - hy) : h / 2;
    return [AW / 2 - cxp * sc, AH / 2 - cyp * sc];
  };
  const [t0x, t0y] = frame(s0, near ? rx + rW / 2 : w / 2, near ? ry + rH / 2 : h / 2);
  const [t1x, t1y] = frame(s1, rx + rW / 2, ry + rH / 2);
  // One move between them (human interventions 71): the scale grows evenly in steps of ratio, and the picture zooms
  // about the one point that stays put from the first framing to the last, so it travels in a straight line, both ways
  // at once, never further than either end shows. (Kept inside at every frame, a side that still fitted stayed centred
  // until it overflowed: a vertical move, then a horizontal one.)
  const s = s0 * Math.pow(s1 / s0, k);
  const still = Math.abs(s1 - s0) < 1e-6;
  const tx = still ? t0x + (t1x - t0x) * k : t0x + (s0 - s) * ((t0x - t1x) / (s1 - s0));
  const ty = still ? t0y + (t1y - t0y) * k : t0y + (s0 - s) * ((t0y - t1y) / (s1 - s0));
  const draw = interpolate(f, [r0, r0 + T.ring_in], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const per = 2 * (rW + rH);
  const rr = Math.min(10, py + 4);
  const tag = (L.tags ?? {})[run.id] as string | undefined;
  const tagStyle: React.CSSProperties = {fontSize: box.side ? 19 : 22, letterSpacing: 2.5, fontWeight: 600, color: TAG,
    opacity: draw, whiteSpace: 'nowrap'};
  return (
    <div style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h}}>
      <div style={box.side ? {position: 'absolute', left: 0, top: 0, width: SIDE - 30, height: box.h, display: 'flex',
        flexDirection: 'column', justifyContent: 'center'} : {}}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 28}}>
          <div style={{fontSize: box.side ? 30 : 34, fontWeight: 500, lineHeight: 1.25}}>{title}</div>
          {tag && !box.side ? <div style={tagStyle}>{tag}</div> : null}
        </div>
        <div style={{fontSize: box.side ? 23 : 25, color: MUTED, marginTop: 8, lineHeight: 1.3, whiteSpace: box.side ? 'normal' : 'nowrap', textWrap: 'balance'} as React.CSSProperties}>{line}</div>
        {tag && box.side ? <div style={{...tagStyle, marginTop: 12, lineHeight: 1.35, whiteSpace: 'normal', textWrap: 'balance'} as React.CSSProperties}>{tag}</div> : null}
      </div>
      <div style={{position: 'absolute', left: ax, top: lh, width: AW, height: AH, overflow: 'hidden', borderRadius: 8, backgroundColor: '#000'}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, transformOrigin: '0 0',
          transform: smoothT(`translate(${tx}px, ${ty}px) scale(${s})`)}}>
          <Img src={staticFile(`gen/livetest/${run.id}.png`)} style={{position: 'absolute', left: 0, top: 0, width: w, height: h}} />
          <svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0}}>
            <defs>
              <mask id={`hole-${run.id}`}>
                <rect x={0} y={0} width={w} height={h} fill="white" />
                <rect x={rx} y={ry} width={rW} height={rH} rx={rr} fill="black" />
              </mask>
            </defs>
            <rect x={0} y={0} width={w} height={h} fill="#000" opacity={T.dim * draw} mask={`url(#hole-${run.id})`} />
            <rect x={rx} y={ry} width={rW} height={rH} rx={rr} fill="none" stroke={RED} strokeWidth={4 / s}
              strokeDasharray={per} strokeDashoffset={per * (1 - draw)} />
          </svg>
        </div>
      </div>
    </div>
  );
};

const Slide: React.FC<{slide: any; n: number}> = ({slide, n}) => {
  const f = useCurrentFrame();
  const op = interpolate(f, [0, T.fade, n - T.fade, n], [0, 1, 1, 0], clamp);
  const boxes = layout(slide.runs.length);
  const step = (slide.stagger ?? 0) * T.beat * FPS;
  return (
    <AbsoluteFill style={{...page, opacity: op}}>
      <div style={{position: 'absolute', left: 80, top: 40, fontSize: 46, fontWeight: 500}}>{L.slides[slide.id]}</div>
      {(slide.runs as string[]).map((id, i) => (
        <Panel key={id} run={RUNS[id]} box={boxes[i]} r0={Math.round(T.lead + i * step)} />
      ))}
    </AbsoluteFill>
  );
};

/** The parts' first frames and lengths: the opening card, then each slide from its time, to the shot's end. */
export const liveTestParts = (frames: number): {from: number; n: number}[] => {
  const starts = [0, ...(T.slides as any[]).map((s) => Math.round(s.at * FPS))];
  return starts.map((a, i) => ({from: a, n: (i + 1 < starts.length ? starts[i + 1] : frames) - a}));
};
export const LIVE_TEST_F = Math.round(T.end * FPS);

export const LiveTest: React.FC<{frames: number}> = ({frames}) => (
  <AbsoluteFill style={{backgroundColor: '#0d0c10'}}>
    {liveTestParts(frames).map(({from, n}, i) => (
      <Sequence key={i} from={from} durationInFrames={n} name={i ? T.slides[i - 1].id : 'intro'}>
        {i === 0 ? <Intro n={n} /> : <Slide slide={T.slides[i - 1]} n={n} />}
      </Sequence>
    ))}
  </AbsoluteFill>
);
