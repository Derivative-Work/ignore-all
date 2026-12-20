// Compositions: M2's look test. The edit itself comes at M5.
import React from 'react';
import {Composition} from 'remotion';
import {FPS, H, W} from './config';
import {LOOKTEST_F, LookStill, LookTest, StillProps} from './LookTest';

export const Root: React.FC = () => (
  <>
    <Composition id="LookTest" component={LookTest} width={W} height={H} fps={FPS} durationInFrames={LOOKTEST_F} defaultProps={{scope: false, film: 1}} />
    <Composition id="LookStill" component={LookStill} width={W} height={H} fps={FPS} durationInFrames={120} defaultProps={{} as StillProps} />
  </>
);
