import React from 'react';
import {AbsoluteFill, Audio, Composition, OffthreadVideo, Sequence, interpolate, registerRoot, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

const FPS = 30;
const CREAM = '#fff9ec', COAL = '#17110d', GREEN = '#0b2c1b', LAMP = '#ffc857';
const FONT = 'Georgia, "Times New Roman", serif';

// Each cut of the recording: where it starts, how long it runs, how fast, and what the caption says.
const CUTS = [
  {from: 2.2, seconds: 8.6, speed: 1, words: 'Ring the bell. Walk in.'},
  {from: 11.4, seconds: 5, speed: 1, words: 'Poke them. They sing. Badly.'},
  {from: 16.6, seconds: 5.2, speed: 1, words: 'Or answer one.'},
  {from: 24.5, seconds: 8, speed: 1.75, words: 'They only leave when you write back.'},
];
const TITLE = 3.4, END = 4.6;
const frames = seconds => Math.round(seconds * FPS);
const TOTAL = frames(TITLE) + CUTS.reduce((sum, cut) => sum + frames(cut.seconds), 0) + frames(END);

function Pop({children, delay = 0, style}) {
  const frame = useCurrentFrame(), {fps} = useVideoConfig();
  const grow = spring({frame: frame - delay, fps, config: {damping: 11, mass: .7}});
  return <div style={{transform: `perspective(700px) rotateX(${(1 - grow) * -80}deg) scale(${.6 + grow * .4})`, opacity: Math.min(1, grow * 1.6), ...style}}>{children}</div>;
}

function Card({lines, small}) {
  return (
    <AbsoluteFill style={{background: `radial-gradient(circle at 50% 35%, #174a2f, ${GREEN} 70%)`, alignItems: 'center', justifyContent: 'center', fontFamily: FONT, color: CREAM, textAlign: 'center'}}>
      {lines.map((line, i) => <Pop key={line} delay={i * 14} style={{fontSize: i ? 44 : 84, fontWeight: 700, margin: 8, color: i ? CREAM : LAMP, fontStyle: 'italic'}}>{line}</Pop>)}
      {small && <Pop delay={lines.length * 14 + 10} style={{fontSize: 24, marginTop: 34, opacity: .85}}>{small}</Pop>}
    </AbsoluteFill>
  );
}

function Cut({cut}) {
  const frame = useCurrentFrame(), length = frames(cut.seconds);
  const fade = interpolate(frame, [0, 8, length - 8, length], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: COAL}}>
      <OffthreadVideo src={staticFile('stage.mp4')} startFrom={frames(cut.from)} playbackRate={cut.speed} muted style={{opacity: fade}} />
      <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 26}}>
        <Pop delay={6} style={{background: COAL, color: CREAM, fontFamily: FONT, fontSize: 40, fontWeight: 700, padding: '10px 28px', borderRadius: 16, border: `3px solid ${LAMP}`}}>{cut.words}</Pop>
      </AbsoluteFill>
    </AbsoluteFill>
  );
}

function Trailer() {
  let at = frames(TITLE);
  const frame = useCurrentFrame();
  const quiet = interpolate(frame, [TOTAL - frames(END) - 20, TOTAL - frames(END) + 10], [.55, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: COAL}}>
      {[0, 11, 22].map(start => <Sequence key={start} from={frames(start)} durationInFrames={frames(11)}><Audio src={staticFile('chorus.m4a')} volume={quiet} /></Sequence>)}
      <Sequence durationInFrames={frames(TITLE)}><Card lines={['Carol', 'Everyone you haven’t answered', 'is in a choir.']} /></Sequence>
      {CUTS.map(cut => {
        const from = at;
        at += frames(cut.seconds);
        return <Sequence key={cut.words} from={from} durationInFrames={frames(cut.seconds)}><Cut cut={cut} /></Sequence>;
      })}
      <Sequence from={at} durationInFrames={frames(END)}>
        <Card lines={['Then: silence.', 'Carol never sends mail. You do.']} small="A personal agent for a Fly.io Sprite. This is the invented cast, recorded on a laptop." />
      </Sequence>
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="Trailer" component={Trailer} durationInFrames={TOTAL} fps={FPS} width={1280} height={720} />);
