// Depth and play. The hall leans with your pointer, the choir stands in an arc, and you can poke a singer.
// Everything here is decoration: with reduced motion, or if GSAP did not load, each function does nothing.
const gsap = window.gsap;
export const on = !!gsap && !matchMedia('(prefers-reduced-motion: reduce)').matches;
const figures = () => [...document.querySelectorAll('.singer > svg')];
let look = {x: 0, y: 0}, hall = null;

export function stage(built) {  // hall.js draws the scenery now. Or null: it has given up, and the flat picture is back
  hall = built;
  if (!built && gsap) gsap.set('h1', {clearProps: 'transform'});
}


export function title() {  // the letters of "Carol" tumble into place
  const h1 = document.querySelector('h1');
  if (!on || h1.querySelector('span')) return;
  const word = h1.textContent;
  h1.setAttribute('aria-label', word);
  h1.replaceChildren(...[...word].map(letter => Object.assign(document.createElement('span'), {textContent: letter, ariaHidden: 'true'})));
  gsap.from(h1.children, {rotationX: -100, y: -50, opacity: 0, transformOrigin: '50% 0', duration: 1.1, stagger: .09, ease: 'back.out(2.2)'});
}

function lean() {  // each singer turns toward the middle of the hall, then a little toward you
  figures().forEach(figure => {
    const at = figure.parentElement.getBoundingClientRect(), side = (at.x + at.width / 2) / innerWidth * 2 - 1;
    gsap.to(figure, {rotationY: -side * 16 + look.x * 12, rotationX: -look.y * 6, x: -look.x * 10, duration: .7, ease: 'power2.out', overwrite: 'auto'});
  });
  // One owner for the scenery: the WebGL hall moves its own eye, the flat picture is slid by hand
  if (hall) {
    hall.look(look.x, look.y);
    gsap.to('h1', {rotationY: look.x * 10, rotationX: -look.y * 7, transformPerspective: 900, duration: .9, ease: 'power2.out', overwrite: 'auto'});  // the title is a sign you can look around
  } else gsap.to('#scenery', {x: document.body.dataset.scene === 'show' ? look.x * 12 : 0, duration: .9, ease: 'power2.out', overwrite: 'auto'});
  gsap.to('#lights', {x: look.x * -16, y: look.y * -8, duration: .9, ease: 'power2.out', overwrite: 'auto'});
  gsap.to('#aunt', {x: look.x * -8, rotation: look.x * 4, duration: .9, ease: 'power2.out', overwrite: 'auto'});
}

export function follow() {  // a mouse, or a phone tilted in the hand
  if (!on) return;
  addEventListener('pointermove', event => {
    if (event.pointerType === 'touch') return;
    look = {x: event.clientX / innerWidth * 2 - 1, y: event.clientY / innerHeight * 2 - 1};
    lean();
  });
  addEventListener('deviceorientation', event => {
    if (event.gamma === null) return;
    look = {x: Math.max(-1, Math.min(1, event.gamma / 30)), y: Math.max(-1, Math.min(1, (event.beta - 45) / 40))};
    lean();
  });
  addEventListener('resize', lean);
}

export async function through() {  // you walk in through the door
  if (!on) return;
  const at = document.getElementById('doorway').getBoundingClientRect();
  const origin = el => { const box = el.getBoundingClientRect(); return `${at.x + at.width / 2 - box.x}px ${at.y + at.height * .55 - box.y}px`; };
  const parts = ['#porch', '#scenery', 'header'].map(q => document.querySelector(q));
  hall?.through(at.x + at.width / 2 + scrollX, at.y + at.height * .55 + scrollY);
  parts.forEach(el => gsap.set(el, {transformOrigin: origin(el)}));
  await gsap.to(parts, {scale: 3.4, duration: .85, ease: 'power3.in'});
  await gsap.to(parts, {opacity: 0, duration: .15});
  gsap.set(parts, {clearProps: 'transform,transformOrigin,opacity,scale'});
}

export function arrive() {  // the hall settles and the choir steps out of the dark, one by one
  if (!on) return;
  if (hall) hall.arrive();
  else gsap.fromTo('#scenery', {opacity: 0, scale: 1.2, transformOrigin: '50% 70%'}, {opacity: 1, scale: 1.03, duration: .9, ease: 'power2.out'});
  gsap.from(figures(), {z: -900, y: -40, rotationY: 70, opacity: 0, duration: 1, stagger: .14, ease: 'back.out(1.3)', onComplete: lean});
  gsap.from('.singer .panel', {rotationX: -90, opacity: 0, transformOrigin: '50% 0', duration: .7, stagger: .14, delay: .35, ease: 'back.out(1.6)', clearProps: 'transform,opacity'});
  gsap.from('#talk', {y: -30, opacity: 0, duration: .6, ease: 'power2.out', clearProps: 'transform,opacity'});
}

export function leave() {  // back outside: the hall's lean is undone
  if (gsap) gsap.set('#scenery', {clearProps: 'transform,transformOrigin,opacity'});
}

export function poke(item, bend) {  // a jump, and a note that flies out at you
  if (!on) return;
  const figure = item.querySelector('svg'), note = document.createElement('i');
  gsap.timeline({onComplete: lean})
    .to(figure, {scaleY: .86, scaleX: 1.08, transformOrigin: '50% 100%', duration: .09})
    .to(figure, {y: -46, scaleY: 1.08, scaleX: .95, rotation: bend / 6, duration: .2, ease: 'power2.out'})
    .to(figure, {y: 0, scaleY: .92, scaleX: 1.05, rotation: 0, duration: .22, ease: 'power2.in'})
    .to(figure, {scaleY: 1, scaleX: 1, duration: .3, ease: 'elastic.out(1.2, .4)'});
  hall?.poke(item);
  note.className = 'la';
  note.textContent = ['♪', '♫', '♩'][Math.floor(Math.random() * 3)];
  note.setAttribute('aria-hidden', 'true');
  item.append(note);
  gsap.fromTo(note, {z: 0, y: 0, x: 0, scale: .6, opacity: 1},
    {z: 420, y: -150 - Math.random() * 60, x: (Math.random() - .5) * 120, rotation: bend * 2 + (Math.random() - .5) * 60, scale: 1.5, opacity: 0, duration: 1.1, ease: 'power1.out', onComplete: () => note.remove()});
}

let folding = null;
export function unfold(letter) {  // the reply opens like a letter from its top fold
  if (!on) return;
  letter.style.animation = 'none';  // the plain CSS entrance stands down
  folding = null;
  gsap.fromTo(letter, {rotationX: -80, y: 36, opacity: 0, transformPerspective: 1100, transformOrigin: '50% 0'},
    {rotationX: 0, y: 0, opacity: 1, duration: .55, ease: 'back.out(1.5)', overwrite: true, clearProps: 'transform,transformOrigin,opacity'});
  gsap.from(letter.children, {y: 16, opacity: 0, duration: .3, stagger: .03, delay: .18, ease: 'power2.out', clearProps: 'transform,opacity'});
}

export function fold(letter) {  // and folds shut before it goes. Resolves when it may be closed
  if (!on || !letter.open) return Promise.resolve();
  folding ||= gsap.to(letter, {rotationX: 70, y: 30, opacity: 0, transformPerspective: 1100, transformOrigin: '50% 100%', duration: .22, ease: 'power2.in', overwrite: true})
    .then(() => { folding = null; gsap.set(letter, {clearProps: 'transform,transformOrigin,opacity'}); });
  return folding;
}
