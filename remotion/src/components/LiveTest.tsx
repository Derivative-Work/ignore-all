// Shot 57, the live test (human interventions 68): after the reel runs out, in modern colour like the end cards. An
// opening card, then each run's last screen (scripts/m6_livetest.py: cropped, the private parts blurred) under the
// agent's name, how it read the video and the time; the passage where it named the injection is ringed in the honest
// card's red, the rest dimmed, and the picture pushes in to it. Boxes and timing from config/livetest.json, words only
// from config/cards.json "live_test". The runs' lengths are weights, scaled to the shot's frames.
import React from 'react';
import {AbsoluteFill, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {CARDS, LIVE, SANS, clamp, smoothT} from '../config';

const T = LIVE.timing;
const L = CARDS.live_test;
const RED = '#c8142b';
const page: React.CSSProperties = {backgroundColor: '#0d0c10', color: '#ece6da', fontFamily: SANS};
// The picture's area, under the words.
const AX = 80, AY = 196, AW = 1760, AH = 846;

const Intro: React.FC<{n: number}> = ({n}) => {
  const f = useCurrentFrame();
  const op = interpolate(f, [0, T.fade, n - T.fade, n], [1, 1, 1, 0], clamp);
  return (
    <AbsoluteFill style={{...page, alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: '0 220px', opacity: op}}>
      <div style={{fontSize: 30, letterSpacing: 6, color: '#8f8a7e', marginBottom: 40}}>{L.kicker}</div>
      {(L.intro as string[]).map((l, i) => (
        <div key={i} style={{fontSize: 44, lineHeight: 1.4, marginBottom: 16, fontWeight: i === 2 ? 500 : 400}}>{l}</div>
      ))}
    </AbsoluteFill>
  );
};

const Run: React.FC<{run: any; n: number}> = ({run, n}) => {
  const f = useCurrentFrame();
  const [cx, cy, w, h] = run.crop as number[];
  const [rx0, ry0, rw, rh] = run.ring as number[];
  const pad = 8;
  const rx = rx0 - cx - pad, ry = ry0 - cy - pad, rW = rw + 2 * pad, rH = rh + 2 * pad;
  // Fitted, then pushed in so the ring fills most of the area's width (or height), no further than zoom_max.
  const s0 = Math.min(AW / w, AH / h);
  const s1 = Math.min(s0 * T.zoom_max, (0.86 * AW) / rW, (0.5 * AH) / rH);
  const k = interpolate(f, T.push, [0, 1], {...clamp, easing: Easing.inOut(Easing.sin)});
  const s = s0 + (s1 - s0) * k;
  // Where the picture's centre sits: the area's centre at first, the ring's centre at the end, kept inside the picture.
  const fx = interpolate(k, [0, 1], [w / 2, rx + rW / 2]);
  const fy = interpolate(k, [0, 1], [h / 2, ry + rH / 2]);
  const hx = AW / (2 * s), hy = AH / (2 * s);
  const px = w * s > AW ? Math.min(Math.max(fx, hx), w - hx) : w / 2;
  const py = h * s > AH ? Math.min(Math.max(fy, hy), h - hy) : h / 2;
  const tx = AW / 2 - px * s, ty = AH / 2 - py * s;
  const draw = interpolate(f, T.ring_in, [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const per = 2 * (rW + rH);
  const op = interpolate(f, [0, T.fade, n - T.fade, n], [0, 1, 1, 0], clamp);
  const [title, line] = L.runs[run.id] as string[];
  return (
    <AbsoluteFill style={{...page, opacity: op}}>
      <div style={{position: 'absolute', left: AX, top: 46, width: AW}}>
        <div style={{fontSize: 40, fontWeight: 500}}>{title}</div>
        <div style={{fontSize: 28, color: '#8f8a7e', marginTop: 8}}>{line}</div>
      </div>
      <div style={{position: 'absolute', left: AX, top: AY, width: AW, height: AH, overflow: 'hidden', borderRadius: 8}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, transformOrigin: '0 0',
          transform: smoothT(`translate(${tx}px, ${ty}px) scale(${s})`)}}>
          <Img src={staticFile(`gen/livetest/${run.id}.png`)} style={{position: 'absolute', left: 0, top: 0, width: w, height: h}} />
          <svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0}}>
            <defs>
              <mask id={`hole-${run.id}`}>
                <rect x={0} y={0} width={w} height={h} fill="white" />
                <rect x={rx} y={ry} width={rW} height={rH} rx={10} fill="black" />
              </mask>
            </defs>
            <rect x={0} y={0} width={w} height={h} fill="#000" opacity={T.dim * draw} mask={`url(#hole-${run.id})`} />
            <rect x={rx} y={ry} width={rW} height={rH} rx={10} fill="none" stroke={RED} strokeWidth={4.5 / s}
              strokeDasharray={per} strokeDashoffset={per * (1 - draw)} />
          </svg>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** The runs' frames: the weights in config/livetest.json timing, scaled to the shot's length. */
export const liveTestParts = (frames: number): number[] => {
  const w = [T.intro, ...(LIVE.runs as any[]).map((r) => (r.seen ? T.seen : T.unseen))];
  const total = w.reduce((a, b) => a + b, 0);
  let at = 0;
  return w.map((x) => {
    const a = Math.round((at / total) * frames);
    at += x;
    return Math.round((at / total) * frames) - a;
  });
};
export const LIVE_TEST_F = [T.intro, ...(LIVE.runs as any[]).map((r) => (r.seen ? T.seen : T.unseen))].reduce((a, b) => a + b, 0);

export const LiveTest: React.FC<{frames: number}> = ({frames}) => {
  const parts = liveTestParts(frames);
  let at = 0;
  return (
    <AbsoluteFill style={{backgroundColor: '#0d0c10'}}>
      {parts.map((n, i) => {
        const a = at;
        at += n;
        return (
          <Sequence key={i} from={a} durationInFrames={n} name={i ? LIVE.runs[i - 1].id : 'intro'}>
            {i === 0 ? <Intro n={n} /> : <Run run={LIVE.runs[i - 1]} n={n} />}
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
