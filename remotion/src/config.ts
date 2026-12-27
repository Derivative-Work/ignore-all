// Shared settings: the frame and the look (config/look.json), the seeds, the timing map, and every word on screen
// (config/cards.json), and the live test's boxes (config/livetest.json). After Chapter One's config.ts (same author,
// MIT), smooth() included.
import look from '../../config/look.json';
import seeds from '../../config/seeds.json';
import tmap from '../../timing/map.json';
import cards from '../../config/cards.json';
import livetest from '../../config/livetest.json';

export const LOOK = look as any;
export const MAP = tmap as any;
export const CARDS = cards as any;
export const LIVE = livetest as any;
export const PAL = LOOK.palette as Record<string, string>;
export const W = LOOK.frame.width as number;
export const H = LOOK.frame.height as number;
export const FPS = LOOK.frame.fps as number;
export const TOTAL_F = MAP.frames as number;
/** A named seed: main plus the offset in config/seeds.json "remotion". */
export const seed = (name: string): number => ((seeds as any).main as number) + ((seeds as any).remotion[name] as number);
export const SHOTS: Record<string, any> = Object.fromEntries(MAP.shots.map((s: any) => [s.id, s]));
export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const SANS = "'Jost', sans-serif";
export const SLAB = "'Alfa Slab One', serif";
export const SERIF = "'Old Standard TT', serif";
export const TYPE = "'Special Elite', 'Courier Prime', monospace";
export const SCRIPT = "'Sacramento', cursive";
/** Smooth movement for a layer that is scaled or moved slowly, so type doesn't snap to whole pixels (Chapter One,
 * production log 103). Usage: transform: smoothT(`translate(...) scale(...)`). */
export const smoothT = (t: string): string => `perspective(40000px) ${t} rotateX(0.05deg)`;
