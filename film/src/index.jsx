import React from 'react';
import {AbsoluteFill, Audio, Composition, Easing, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, random, registerRoot, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

const FPS = 30, W = 1920, H = 1080;
const CREAM = '#fff9ec', COAL = '#17110d', LAMP = '#ffc857', NIGHT = '#0b1030';
const frames = seconds => Math.round(seconds * FPS);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
const smooth = {...clamp, easing: Easing.inOut(Easing.cubic)};

const waiting = delayRender('font');
new FontFace('Merienda', `url(${staticFile('Merienda.ttf')})`, {weight: '300 900'}).load().then(face => { document.fonts.add(face); continueRender(waiting); });

// Every scene, in order. `tilt` is where the screen turns from and to, in degrees. music.py is laid out to these times: 73 seconds.
const SCENES = [
  {seconds: 5, title: true},
  {seconds: 9.5, clip: 'enter', words: 'Ring the bell. Walk in.', tilt: [26, -4]},
  {seconds: 5.5, clip: 'sing', words: 'The longer you leave them, the worse they sing.', tilt: [-14, 6]},
  {seconds: 4.3, clip: 'poke', words: 'Poke them. They can take it.', tilt: [12, -6]},
  {seconds: 8.4, clip: 'conduct', words: 'Or conduct. Thirteen notes, your timing.', tilt: [-10, 10]},
  {seconds: 4, clip: 'letter', words: 'Then answer one. Out loud, or typed.', tilt: [14, 2]},
  {seconds: 8.1, clip: 'leave', words: 'Your reply lands. That singer goes home.', tilt: [-12, 4]},
  {seconds: 6, clip: 'onebyone', words: 'One by one.', tilt: [10, -10]},
  {seconds: 5, clip: 'ending', words: 'Until nobody is waiting for you.', tilt: [-8, 0]},
  {seconds: 5, pictures: true, words: 'See why each one is there. On your phone, too.'},
  {seconds: 6, rules: true},
  {seconds: 6.2, end: true},
];
const TOTAL = SCENES.reduce((sum, scene) => sum + frames(scene.seconds), 0);

function Snow({near}) {  // two sheets: one behind the screens, one in front
  const frame = useCurrentFrame();
  return <AbsoluteFill style={{pointerEvents: 'none'}}>{Array.from({length: near ? 26 : 90}, (_, i) => {
    const r = k => random(`${near}${i}${k}`), size = near ? 8 + r('s') * 18 : 2 + r('s') * 6, speed = (near ? 3.4 : 1) * (.6 + r('v'));
    return <div key={i} style={{position: 'absolute', left: r('x') * W + Math.sin(frame / 40 + i) * 24, top: (r('y') * H + frame * speed) % (H + 40) - 20,
      width: size, height: size, borderRadius: '50%', background: '#fff', opacity: near ? .28 : .7, filter: near ? 'blur(4px)' : 'none'}} />;
  })}</AbsoluteFill>;
}

function Lights() {  // a string of bulbs across the top, each on its own slow blink
  const frame = useCurrentFrame(), colours = ['#ff4d5e', '#ffc857', '#54e08a', '#5cc8ff', '#ff7ad1'];
  return <AbsoluteFill>{Array.from({length: 24}, (_, i) => {
    const x = (i + .5) * W / 24, y = 16 + Math.sin((i + .5) / 24 * Math.PI * 4) ** 2 * 26, on = .55 + .45 * Math.sin(frame / 11 + i * 1.9);
    return <div key={i} style={{position: 'absolute', left: x - 9, top: y, width: 18, height: 25, borderRadius: '50%', background: colours[i % 5], opacity: .55 + .45 * on, boxShadow: `0 0 ${16 + on * 34}px ${4 + on * 10}px ${colours[i % 5]}88`}} />;
  })}</AbsoluteFill>;
}

function Pop({children, delay = 0, style}) {
  const frame = useCurrentFrame(), {fps} = useVideoConfig();
  const grow = spring({frame: frame - delay, fps, config: {damping: 12, mass: .7}});
  return <div style={{transform: `perspective(900px) rotateX(${(1 - grow) * -80}deg) translateZ(${(1 - grow) * -300}px)`, opacity: Math.min(1, grow * 1.6), ...style}}>{children}</div>;
}

const deep = {  // thick letters, like the title on the stage door
  color: CREAM, textShadow: Array.from({length: 12}, (_, i) => `0 ${i + 1}px 0 hsl(38 ${60 - i * 2}% ${62 - i * 3}%)`).join(',') + ',0 26px 40px #0009'};

function Panel({width, turn, lean = 4, x = 0, y = 0, z = 0, children}) {  // a screen with a lit frame and a real edge, hanging in the room
  return <div style={{position: 'absolute', left: W / 2 - width / 2 + x, top: (H - width * 9 / 16) / 2 - 34 + y, width, transform: `translateZ(${z}px) rotateX(${lean}deg) rotateY(${turn}deg)`, transformStyle: 'preserve-3d'}}>
    <div style={{position: 'absolute', inset: -10, borderRadius: 30, background: '#5b3512', transform: 'translateZ(-26px)', boxShadow: '0 70px 120px 30px #000a'}} />
    <div style={{borderRadius: 22, overflow: 'hidden', border: `6px solid ${LAMP}`, boxShadow: `0 0 90px ${LAMP}55`, aspectRatio: '16 / 9', background: COAL}}>{children}</div>
  </div>;
}

function Room({children, z}) {
  return <AbsoluteFill style={{perspective: 1700, transformStyle: 'preserve-3d'}}><AbsoluteFill style={{transformStyle: 'preserve-3d', transform: `translateZ(${z}px)`}}>{children}</AbsoluteFill></AbsoluteFill>;
}

function Words({children}) {
  return <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 40}}>
    <Pop delay={8} style={{background: COAL, color: CREAM, fontSize: 48, fontWeight: 700, padding: '12px 38px 16px', borderRadius: 22, border: `4px solid ${LAMP}`}}>{children}</Pop>
  </AbsoluteFill>;
}

const fill = {width: '100%', height: '100%', objectFit: 'cover', objectPosition: 'top', display: 'block'};

function Clip({scene, length}) {
  const frame = useCurrentFrame();
  const turn = interpolate(frame, [0, length], scene.tilt, smooth), arrive = interpolate(frame, [0, 22], [-1500, 0], {...clamp, easing: Easing.out(Easing.cubic)});
  const push = interpolate(frame, [0, length], [0, 90], clamp), go = interpolate(frame, [length - 9, length], [0, 900], {...clamp, easing: Easing.in(Easing.quad)});
  return <Room z={arrive + push + go}><Panel width={1480} turn={turn} lean={3 + Math.sin(frame / 34) * 1.6}><OffthreadVideo src={staticFile(`${scene.clip}.mp4`)} muted style={fill} /></Panel></Room>;
}

function Pictures() {
  const frame = useCurrentFrame(), slide = interpolate(frame, [0, 150], [120, -60], clamp), rise = interpolate(frame, [0, 24], [-1100, 0], {...clamp, easing: Easing.out(Easing.cubic)});
  return <Room z={rise}>
    <Panel width={1040} turn={22} x={-430 + slide * .5}><Img src={staticFile('stage-door.jpg')} style={fill} /></Panel>
    <div style={{position: 'absolute', left: 930 + slide * .5, top: 220, width: 760, transform: 'translateZ(120px) rotateY(-16deg)', borderRadius: 26, overflow: 'hidden', border: `6px solid ${LAMP}`, boxShadow: '0 60px 110px #000a', background: '#fff'}}><Img src={staticFile('phones.jpg')} style={{width: '100%', display: 'block'}} /></div>
  </Room>;
}

function Rules() {
  const frame = useCurrentFrame();
  const cards = [['Code decides', 'who sings, how badly, and when they leave'], ['The model has no tools', 'it reads text and fills in a form'], ['It can’t send mail', 'it saves a draft, and you press Send']];
  return <Room z={interpolate(frame, [0, 180], [-60, 60])}>{cards.map(([head, text], i) => {
    const grow = spring({frame: frame - i * 22, fps: FPS, config: {damping: 13}});
    return <div key={head} style={{position: 'absolute', left: 130 + i * 565, top: 330, width: 530, height: 370, transform: `translateZ(${(1 - grow) * -900 + (i === 1 ? 90 : 0)}px) rotateY(${(1 - i) * 16 + (1 - grow) * 90}deg)`, opacity: Math.min(1, grow * 1.5),
      background: CREAM, color: COAL, borderRadius: 30, padding: '46px 40px', boxSizing: 'border-box', textAlign: 'center', boxShadow: '0 60px 100px #000a', border: `6px solid ${LAMP}`}}>
      <div style={{fontSize: 50, fontWeight: 800, lineHeight: 1.15, color: '#0f5132'}}>{head}</div><div style={{fontSize: 35, lineHeight: 1.35, marginTop: 24}}>{text}</div></div>;
  })}</Room>;
}

function Title() {
  const frame = useCurrentFrame();
  return <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', textAlign: 'center'}}>
    <div style={{display: 'flex', fontSize: 300, fontWeight: 800, lineHeight: 1.2, transform: `perspective(1200px) rotateY(${Math.sin(frame / 30) * 10}deg)`}}>{[...'Carol'].map((letter, i) => <Pop key={i} delay={i * 4} style={deep}>{letter}</Pop>)}</div>
    <Pop delay={40} style={{fontSize: 62, fontWeight: 700, color: CREAM, marginTop: 40}}>Everyone you haven’t answered</Pop>
    <Pop delay={62} style={{fontSize: 62, fontWeight: 700, color: LAMP}}>is in a choir.</Pop>
  </AbsoluteFill>;
}

function End() {
  return <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', textAlign: 'center', color: CREAM}}>
    <Pop style={{fontSize: 118, fontWeight: 800, ...deep}}>Carol never sends mail.</Pop>
    <Pop delay={20} style={{fontSize: 118, fontWeight: 800, color: LAMP, marginTop: 14}}>You do.</Pop>
    <Pop delay={48} style={{fontSize: 38, marginTop: 70, lineHeight: 1.5}}>A personal agent, written for a Fly.io Sprite.<br />Filmed on a local stage with an invented choir. Not yet deployed.</Pop>
  </AbsoluteFill>;
}

function Film() {
  const frame = useCurrentFrame();
  let at = 0;
  return <AbsoluteFill style={{background: `radial-gradient(circle at ${50 + Math.sin(frame / 150) * 14}% 30%, #35408c, ${NIGHT} 68%)`, fontFamily: 'Merienda', fontStyle: 'italic'}}>
    <Audio src={staticFile('music.m4a')} />
    <Snow />
    <Lights />
    {SCENES.map(scene => {
      const from = at, length = frames(scene.seconds);
      at += length;
      return <Sequence key={from} from={from} durationInFrames={length}>
        {scene.title ? <Title /> : scene.rules ? <Rules /> : scene.end ? <End /> : scene.pictures ? <Pictures /> : <Clip scene={scene} length={length} />}
        {scene.words && <Words>{scene.words}</Words>}
      </Sequence>;
    })}
    <Snow near />
    <AbsoluteFill style={{background: '#000', opacity: interpolate(frame, [0, 12, TOTAL - 14, TOTAL - 1], [1, 0, 0, 1], clamp)}} />
  </AbsoluteFill>;
}

registerRoot(() => <Composition id="Film" component={Film} durationInFrames={TOTAL} fps={FPS} width={W} height={H} />);
