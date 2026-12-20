// After Chapter One's Fonts.tsx (same author, MIT): load the faces, hold the render. Sources: public/fonts/SOURCES.md.
import React, {useEffect, useState} from 'react';
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';

const FACES: [string, string, string, string?][] = [
  ['Jost', 'fonts/Jost-VF.ttf', '100 900'],
  ['Jost', 'fonts/Jost-Italic-VF.ttf', '100 900', 'italic'],
  ['Alfa Slab One', 'fonts/AlfaSlabOne-Regular.ttf', '400'],
  ['Old Standard TT', 'fonts/OldStandard-Regular.ttf', '400'],
  ['Old Standard TT', 'fonts/OldStandard-Bold.ttf', '700'],
  ['Special Elite', 'fonts/SpecialElite-Regular.ttf', '400'],
  ['Courier Prime', 'fonts/CourierPrime-Regular.ttf', '400'],
  ['Sacramento', 'fonts/Sacramento-Regular.ttf', '400'],
];

let ready: Promise<void> | null = null;
const fontsReady = (): Promise<void> => (ready ??= Promise.all(FACES.map(([family, file, weight, style]) =>
  new FontFace(family, `url(${staticFile(file)})`, {weight, style: style ?? 'normal'}).load().then((f) => { document.fonts.add(f); })))
  .then(() => undefined));

export const Fonts: React.FC = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    fontsReady().then(() => continueRender(handle)).catch((e) => cancelRender(e)); // a missing face fails the render
  }, [handle]);
  return null;
};
