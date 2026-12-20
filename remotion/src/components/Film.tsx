// The look layer: late-1950s three-strip colour film (config/look.json "film"). One wrapper for every shot and card.
// In order: the dye matrix (each record pulled from the other two, rows summing to 1 so neutrals stay
// neutral; the green record gives way to the red, or warm whites drift to lime) and a
// soft S curve; the red and blue records a hair off register, drifting; halation (bright light scattering back red);
// a little lens diffusion; vignette; grain, new each frame; gate weave. Everything random is seeded.
import React, {useId} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {H, LOOK, W, seed} from '../config';
import {smooth} from '../rand';

const F = LOOK.film;
const curve = (() => {
  const s = (x: number) => x * x * (3 - 2 * x);
  return Array.from({length: 17}, (_, i) => i / 16)
    .map((x) => F.toe + (F.shoulder - F.toe) * (x * (1 - F.contrast) + s(x) * F.contrast)).map((v) => v.toFixed(4)).join(' ');
})();
const m = F.matrix;
const MATRIX = `${1 + m} ${-m * 0.6} ${-m * 0.4} 0 0  ${-m * 0.95} ${1 + m * 0.75} ${m * 0.2} 0 0  ${-m * 0.35} ${-m * 0.65} ${1 + m} 0 0  0 0 0 1 0`;
const T = F.halation_threshold;
const K = 1 / (1 - T);
const [tr, tg, tb] = F.halation_tint as number[];

/** `on` 0 leaves the picture untouched (for comparisons). */
export const Film: React.FC<{children: React.ReactNode; on?: number}> = ({children, on = 1}) => {
  const f = useCurrentFrame();
  const u = useId().replace(/[^a-zA-Z0-9]/g, '');
  if (!on) return <AbsoluteFill style={{backgroundColor: '#000'}}>{children}</AbsoluteFill>;
  const j = (stream: number) => F.registration_drift_px * smooth(seed('registration'), stream, f, F.registration_period_f);
  const wx = F.weave_px * smooth(seed('weave'), 0, f, F.weave_period_f);
  const wy = F.weave_px * 0.7 * smooth(seed('weave'), 1, f, F.weave_period_f * 1.3);
  return (
    <AbsoluteFill style={{backgroundColor: '#000', overflow: 'hidden'}}>
      <svg width={0} height={0} style={{position: 'absolute'}}>
        <defs>
          <filter id={`film-${u}`} x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB">
            <feColorMatrix in="SourceGraphic" type="matrix" values={MATRIX} result="dye" />
            <feComponentTransfer in="dye" result="tone">
              <feFuncR type="table" tableValues={curve} /><feFuncG type="table" tableValues={curve} /><feFuncB type="table" tableValues={curve} />
            </feComponentTransfer>
            <feColorMatrix in="tone" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r0" />
            <feOffset in="r0" dx={F.registration_px + j(0)} dy={-0.4 * F.registration_px + j(1)} result="r" />
            <feColorMatrix in="tone" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" result="g" />
            <feColorMatrix in="tone" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" result="b0" />
            <feOffset in="b0" dx={-0.8 * F.registration_px + j(2)} dy={0.5 * F.registration_px + j(3)} result="b" />
            <feBlend in="r" in2="g" mode="screen" result="rg" />
            <feBlend in="rg" in2="b" mode="screen" result="reg" />
            <feColorMatrix in="tone" type="matrix" result="hot"
              values={`${0.5 * K * tr} ${0.4 * K * tr} ${0.1 * K * tr} 0 ${-T * K * tr}  ${0.5 * K * tg} ${0.4 * K * tg} ${0.1 * K * tg} 0 ${-T * K * tg}  ${0.5 * K * tb} ${0.4 * K * tb} ${0.1 * K * tb} 0 ${-T * K * tb}  0 0 0 1 0`} />
            <feGaussianBlur in="hot" stdDeviation={F.halation_px} result="halo0" />
            <feComponentTransfer in="halo0" result="halo">
              <feFuncR type="linear" slope={F.halation} /><feFuncG type="linear" slope={F.halation} /><feFuncB type="linear" slope={F.halation} />
            </feComponentTransfer>
            <feBlend in="halo" in2="reg" mode="screen" result="lit" />
            <feGaussianBlur in="lit" stdDeviation={F.diffusion_px} result="soft" />
            <feComposite in="soft" in2="lit" operator="arithmetic" k1={0} k2={F.diffusion} k3={1 - F.diffusion} k4={0} />
          </filter>
          <filter id={`grain-${u}`} x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB">
            <feTurbulence type="fractalNoise" baseFrequency={F.grain_freq} numOctaves={2} seed={seed('grain') * 1000 + f} result="n" />
            {/* three records, three grains: kept partly coloured, centred on grey for overlay */}
            <feColorMatrix in="n" type="matrix" values="1.5 0.5 0.3 0 -0.65  0.4 1.5 0.4 0 -0.65  0.3 0.5 1.5 0 -0.65  0 0 0 0 1" />
          </filter>
          <radialGradient id={`vig-${u}`} cx="0.5" cy="0.5" r="0.72">
            <stop offset="0.45" stopColor="#000" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity={F.vignette} />
          </radialGradient>
        </defs>
      </svg>
      {/* scaled a hair so the weave and the shifted records never leave a bare edge */}
      <AbsoluteFill style={{transform: `translate(${wx}px, ${wy}px) scale(${1 + (2 * (F.weave_px + 2)) / H})`}}>
        <AbsoluteFill style={{filter: `url(#film-${u})`}}>{children}</AbsoluteFill>
      </AbsoluteFill>
      <svg width={W} height={H} style={{position: 'absolute'}}><rect width={W} height={H} fill={`url(#vig-${u})`} /></svg>
      <svg width={W} height={H} style={{position: 'absolute', mixBlendMode: 'overlay', opacity: F.grain * 2}}>
        <rect width={W} height={H} filter={`url(#grain-${u})`} />
      </svg>
    </AbsoluteFill>
  );
};

/** Scope bars over a 16:9 frame: the picture keeps its width and loses the top and bottom. */
export const SCOPE_BAR = Math.round((H - W / LOOK.aspect.scope) / 2);
export const ScopeBars: React.FC = () => (
  <>
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: SCOPE_BAR, background: '#000'}} />
    <div style={{position: 'absolute', left: 0, bottom: 0, width: W, height: SCOPE_BAR, background: '#000'}} />
  </>
);
