import React from 'react';
import { Composition } from 'remotion';
import './theme';
import { Film } from './Film';
import { Teaser } from './Teaser';

// fps comes from the props, so the rough cut can render at 30 and the final at 60
const meta = seconds => ({ props }) => ({ fps: props.fps, durationInFrames: Math.round(seconds * props.fps) });
const filmProps = { take: 'A', fps: 30, captions: true };

export function Root() {
  return (
    <>
      <Composition id="Film-16x9" component={Film} width={1920} height={1080} fps={30} durationInFrames={1800}
                   defaultProps={filmProps} calculateMetadata={meta(60)} />
      <Composition id="Film-9x16" component={Film} width={1080} height={1920} fps={30} durationInFrames={1800}
                   defaultProps={filmProps} calculateMetadata={meta(60)} />
      <Composition id="Film-1x1" component={Film} width={1080} height={1080} fps={30} durationInFrames={1800}
                   defaultProps={filmProps} calculateMetadata={meta(60)} />
      <Composition id="Teaser-16x9" component={Teaser} width={1920} height={1080} fps={30} durationInFrames={450}
                   defaultProps={{ take: 'A', fps: 30 }} calculateMetadata={meta(15)} />
      <Composition id="Teaser-9x16" component={Teaser} width={1080} height={1920} fps={30} durationInFrames={450}
                   defaultProps={{ take: 'A', fps: 30 }} calculateMetadata={meta(15)} />
    </>
  );
}
