// The hall and the street, with real depth. A WebGL picture behind the page: the singers, captions and buttons stay
// ordinary HTML on top of it. The paintings from scenery.js are projected onto sheets that stand at different
// distances, so nothing moves until you do. Then come light beams, snow, dust and the glow of the fairy lights.
// Decoration only. show.js loads this late, and never for reduced motion. If WebGL is missing, start() returns null
// and the page keeps its flat picture.
import {WebGLRenderer, Scene, Camera, Mesh, Points, PlaneGeometry, BufferGeometry, BufferAttribute, ShaderMaterial, CanvasTexture, Color,
  AdditiveBlending, CustomBlending, NoBlending, OneFactor, OneMinusSrcAlphaFactor, DoubleSide, LinearFilter, NoColorSpace, LinearSRGBColorSpace} from './vendor/three.min.js';
import {hearth} from './scenery.js';

const LAMP = [1, .78, .45], TACKY = [[1, .37, .64], [.91, .66, .13], [1, .96, .89], [.49, .88, 1], [1, .31, .25]];
const NOISE = `
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }`;
const PLAIN = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }';

function shader(uniforms, vertexShader, fragmentShader, blending = AdditiveBlending) {
  const look = blending === AdditiveBlending ? {blending} : {blending: CustomBlending, blendSrc: OneFactor, blendDst: OneMinusSrcAlphaFactor};
  return new ShaderMaterial({uniforms, vertexShader, fragmentShader, ...look, transparent: true, depthTest: false, depthWrite: false, side: DoubleSide});
}

function corners(points) {  // four corners, in world units
  const shape = new BufferGeometry();
  shape.setAttribute('position', new BufferAttribute(new Float32Array(points.flat()), 3));
  shape.setIndex([0, 1, 2, 2, 1, 3]);
  return shape;
}

export function start({scenery, gsap, gone}) {
  const canvas = Object.assign(document.createElement('canvas'), {id: 'hall'});
  canvas.setAttribute('aria-hidden', 'true');
  const gl = canvas.getContext('webgl2', {alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance'});
  if (!gl) return null;
  const renderer = new WebGLRenderer({canvas, context: gl});
  renderer.outputColorSpace = LinearSRGBColorSpace;  // the paintings go through untouched
  renderer.setClearColor(0x1a1018);
  scenery.after(canvas);
  document.body.classList.add('hall3d');

  const layers = [document.createElement('canvas'), document.createElement('canvas')];
  const stage = new Scene(), camera = new Camera(), clock = {value: 0};
  const view = {s: 1, ox: 0, oy: 0, light: 1};
  let W = 1, H = 1, dist = 800, eyeY = 300, floorY = 0, wallZ = 0, scene = '', door = null, quality = 1, small = false;
  const eye = {value: [0, 0, 1]}, size = {value: [1, 1]}, tint = {value: new Color(1, 1, 1)};

  // ---- The paintings, as sheets at different distances. Each shows the part of the painting the resting eye sees through it
  const pictures = [scenery, ...layers].map(source => {
    const picture = new CanvasTexture(source);
    Object.assign(picture, {colorSpace: NoColorSpace, generateMipmaps: false, minFilter: LinearFilter, magFilter: LinearFilter, premultiplyAlpha: true});
    return picture;
  });
  const sheets = [];
  function sheet(picture, points, order) {
    const mesh = new Mesh(corners(points), shader({map: {value: picture}, uEye: eye, uSize: size, uTint: tint},
      'varying vec3 vAt; void main() { vec4 at = modelMatrix * vec4(position, 1.); vAt = at.xyz; gl_Position = projectionMatrix * viewMatrix * at; }',
      `uniform sampler2D map; uniform vec3 uEye, uTint; uniform vec2 uSize; varying vec3 vAt;
      void main() { vec2 s = uEye.xy + (vAt.xy - uEye.xy) * uEye.z / (uEye.z - vAt.z);
        vec4 c = texture2D(map, vec2(s.x / uSize.x, 1. + s.y / uSize.y)); gl_FragColor = vec4(c.rgb * uTint, c.a); }`, CustomBlending));
    if (picture === pictures[0]) mesh.material.blending = NoBlending;  // the back sheet hides everything behind it
    mesh.renderOrder = order;
    mesh.frustumCulled = false;
    stage.add(mesh);
    sheets.push(mesh);
  }
  // The point at depth z that the resting eye sees at this place on the page
  const at = (x, y, z) => [W / 2 + (x - W / 2) * (dist - z) / dist, -(eyeY + (y - eyeY) * (dist - z) / dist), z];
  const flat = (z, top = -.3 * H, bottom = 1.3 * H) => [at(-.3 * W, top, z), at(1.3 * W, top, z), at(-.3 * W, bottom, z), at(1.3 * W, bottom, z)];

  // ---- Soft lights: one square each, drawn with a shader
  function glowing(fragment, order = 6) {
    const mesh = new Mesh(new PlaneGeometry(1, 1), shader({uLevel: {value: 0}, uColor: {value: new Color(...LAMP)}, uTime: clock, uSeed: {value: Math.random() * 9}}, PLAIN, fragment));
    Object.assign(mesh, {renderOrder: order, frustumCulled: false, visible: false});
    stage.add(mesh);
    return mesh;
  }
  const ROUND = `uniform float uLevel; uniform vec3 uColor; varying vec2 vUv;
    void main() { float d = length(vUv - .5) * 2.; float a = pow(max(0., 1. - d), 2.2) + .5 * pow(max(0., 1. - d * 3.), 2.); gl_FragColor = vec4(uColor * a * uLevel, 1.); }`;
  const BEAM = `uniform float uLevel, uTime, uSeed; uniform vec3 uColor; varying vec2 vUv; ${NOISE}
    void main() { float v = 1. - vUv.y, wide = mix(.04, .5, v), d = abs(vUv.x - .5) / wide;
      float beam = (1. - smoothstep(.55, 1., d)) * .55 + (1. - smoothstep(0., .3, d)) * .6;
      float along = smoothstep(0., .05, v) * mix(1., .5, v) * (1. - smoothstep(.86, 1., v));
      float dust = noise(vec2((vUv.x - .5) / wide * 2.5 + uSeed, v * 5. - uTime * .09)) * .6 + noise(vec2((vUv.x - .5) / wide * 9. + uSeed, v * 2. + uTime * .05)) * .4;
      gl_FragColor = vec4(uColor * beam * along * (.5 + .7 * dust) * uLevel, 1.); }`;
  const RING = `uniform float uLevel; uniform vec3 uColor; varying vec2 vUv;
    void main() { float d = length(vUv - .5) * 2., r = 1. - uLevel; float a = (1. - smoothstep(0., .2, abs(d - r * .9))) * uLevel * 1.6 * step(d, 1.);
      gl_FragColor = vec4(uColor * a, 1.); }`;
  const SPILL = `uniform float uLevel; uniform vec3 uColor; varying vec2 vUv;
    void main() { float v = 1. - vUv.y, wide = mix(.2, .5, v), d = abs(vUv.x - .5) / wide;
      gl_FragColor = vec4(uColor * (1. - smoothstep(.2, 1., d)) * smoothstep(0., .08, v) * (1. - v) * (1. - v) * uLevel, 1.); }`;
  const FIRE = `uniform float uLevel, uTime; varying vec2 vUv; ${NOISE}
    void main() { vec2 p = vec2((vUv.x - .5) * 2., vUv.y);
      float lick = noise(vec2(p.x * 3.2, p.y * 2.4 - uTime * 1.9)) * .65 + noise(vec2(p.x * 7. + 9., p.y * 5. - uTime * 3.1)) * .35;
      float heat = (1. - p.y * 1.15) * (1. - p.x * p.x * 1.25) + (lick - .5) * 1.1 * (.35 + p.y);
      float a = smoothstep(.3, .78, heat) * smoothstep(0., .1, p.y) * (1. - smoothstep(.75, 1., p.y));
      gl_FragColor = vec4(mix(vec3(.85, .2, .03), vec3(1., .72, .24), smoothstep(.45, .95, heat)) * a * uLevel, 1.); }`;
  const POOL = `uniform float uLevel; uniform vec3 uColor; varying vec2 vUv;
    void main() { float d = length(vUv - .5) * 2.; gl_FragColor = vec4(uColor * (1. - smoothstep(.25, 1., d)) * uLevel, 1.); }`;

  const spots = new Map();  // one beam and one pool of light for each singer
  function spotFor(id) {
    if (!spots.has(id)) {
      const beam = glowing(BEAM, 5), pool = glowing(POOL, 4), lamp = glowing(ROUND, 5);
      beam.geometry.translate(0, -.5, 0);  // it hangs from the lamp
      pool.rotation.x = -Math.PI / 2;
      spots.set(id, {beam, pool, lamp, level: 0, kick: 0, x: 0, top: 0, feet: 0, tall: 100, seen: true});
    }
    return spots.get(id);
  }
  const drop = id => { const {beam, pool, lamp} = spots.get(id); stage.remove(beam, pool, lamp); spots.delete(id); };
  const ripples = [0, 1, 2].map(() => Object.assign(glowing(RING, 4), {age: 9}));
  ripples.forEach(ripple => { ripple.rotation.x = -Math.PI / 2; });
  const aunt = glowing(ROUND, 4), doorGlow = glowing(ROUND, 4), spill = glowing(SPILL, 4), lanterns = [glowing(ROUND, 4), glowing(ROUND, 4)];
  const fire = glowing(FIRE, 2), fireLight = glowing(ROUND, 2);
  fireLight.material.uniforms.uColor.value.setRGB(1, .5, .16);
  aunt.material.uniforms.uColor.value.setRGB(1, .55, .7);
  spill.geometry.translate(0, -.5, 0);
  let auntLevel = 0, doorLevel = 0;
  // Conducting: the next few notes of the refrain hang in the air as lamps, each over the singer who has it. The next one is
  // on them, and the rest wait up by the ceiling and come down as you play
  const lamps = [0, 1, 2, 3, 4, 5].map(() => glowing(ROUND, 6)), notes = new Map();
  let coming = [], comingFrom = 0, dusk = 1;

  // ---- Snow outside, dust inside: the same specks, moved by the shader
  const specks = small => {
    const count = small ? 240 : 460, seeds = new Float32Array(count * 4).map(Math.random);
    const shape = new BufferGeometry();
    shape.setAttribute('position', new BufferAttribute(new Float32Array(count * 3), 3));
    shape.setAttribute('aSeed', new BufferAttribute(seeds, 4));
    return shape;
  };
  const air = {uTime: clock, uBox: {value: [1, 1, -1, 1]}, uDist: {value: 800}, uPx: {value: 1}, uInside: {value: 0}, uLevel: {value: 1},
    uSpots: {value: new Float32Array(12)}, uHigh: {value: 1}, uWords: {value: 0}};
  const weather = new Points(specks(innerWidth < 700), shader(air, `
    attribute vec4 aSeed; uniform float uTime, uDist, uPx, uInside, uHigh, uWords; uniform vec4 uBox; uniform vec3 uSpots[4];
    varying float vSoft, vShine;
    void main() {
      float fast = .5 + aSeed.w, tall = uBox.y + 80.;
      float fall = mix(26. + 46. * fast, -5. * fast, uInside);
      vec3 p = vec3(mix(-.35, 1.35, aSeed.x) * uBox.x, mod(aSeed.y * tall + uTime * fall, tall) - 40., mix(uBox.z, uBox.w, aSeed.z));
      p.x += sin(uTime * mix(.5, .16, uInside) * fast + aSeed.z * 40.) * mix(34., 22., uInside);
      p.y += uInside * sin(uTime * .21 * fast + aSeed.x * 50.) * 14.;
      vec4 seen = viewMatrix * vec4(p.x, -p.y, p.z, 1.);
      gl_Position = projectionMatrix * seen;
      float near = uDist / max(-seen.z, 40.), blur = abs(near - 1.) * mix(5., 3., uInside);
      float wide = mix(2.5 + 7. * aSeed.w * aSeed.w, 1.6 + 2.6 * aSeed.w, uInside) * near + blur;
      float over = 0.;
      if (uInside < .5) {  // no fat flakes, and fewer and fainter ones over the words
        over = 1. - smoothstep(uWords * .8, uWords, (gl_Position.x / gl_Position.w * .5 + .5) * uBox.x);
        wide = min(wide, mix(16., 7., over)) * (1. - over * step(.4, fract(aSeed.x * 7.3 + aSeed.w)));
      }
      gl_PointSize = min(wide * uPx, 96.);
      vSoft = clamp(blur / wide, .25, .95);
      float shine = mix(.5 + .45 * aSeed.w, .1 + .16 * sin(uTime * (.6 + fast) + aSeed.x * 60.), uInside) / (1. + blur * mix(.22, .1, uInside));
      if (uInside > .5) {  // dust shows where a beam passes through it
        vec2 on = (gl_Position.xy / gl_Position.w * .5 + .5) * vec2(uBox.x, uHigh);
        float lit = 0.;
        for (int i = 0; i < 4; i++) lit += uSpots[i].y * (1. - smoothstep(0., uSpots[i].z, abs(on.x - uSpots[i].x)));
        shine = max(shine, 0.) * (1. + 7. * lit);
      }
      vShine = shine * (1. - .6 * over);
    }`, `uniform float uInside, uLevel; varying float vSoft, vShine;
    void main() { float d = length(gl_PointCoord - .5) * 2.; float a = (1. - smoothstep(1. - vSoft, 1., d)) * vShine * uLevel;
      gl_FragColor = mix(vec4(vec3(.93, .96, 1.) * a, a), vec4(vec3(1., .82, .55) * a, 0.), uInside); }`, CustomBlending));
  Object.assign(weather, {renderOrder: 7, frustumCulled: false});
  stage.add(weather);

  // ---- Sparks when you poke a singer
  const SPARKS = 180, spark = {from: new Float32Array(SPARKS * 3), go: new Float32Array(SPARKS * 3), born: new Float32Array(SPARKS).fill(-9), tone: new Float32Array(SPARKS * 3)};
  const sparkShape = new BufferGeometry();
  for (const [name, data, n] of [['position', spark.from, 3], ['aGo', spark.go, 3], ['aBorn', spark.born, 1], ['aTone', spark.tone, 3]]) sparkShape.setAttribute(name, new BufferAttribute(data, n));
  const sparks = new Points(sparkShape, shader({uTime: clock, uPx: air.uPx, uDist: air.uDist}, `
    attribute vec3 aGo, aTone; attribute float aBorn; uniform float uTime, uPx, uDist; varying vec4 vTone;
    void main() { float age = uTime - aBorn, life = 1.15, k = age / life;
      vec3 p = position + aGo * age * (1. - .35 * k) + vec3(0., -420. * age * age, 0.);
      vec4 seen = viewMatrix * vec4(p, 1.);
      gl_Position = projectionMatrix * seen;
      float alive = step(0., age) * step(age, life);
      gl_PointSize = alive * min((11. + 17. * fract(aBorn * 7.3 + aGo.x)) * uDist / max(-seen.z, 40.) * (1. - .5 * k) * uPx, 80.);
      vTone = vec4(aTone, alive * (1. - k * k)); }`, `varying vec4 vTone;
    void main() { vec2 q = abs(gl_PointCoord - .5) * 2.; float a = max(0., 1. - (q.x + q.y)) + pow(max(0., 1. - length(q)), 3.);  // a four-pointed twinkle
      gl_FragColor = vec4(vTone.rgb * a * vTone.a, 1.); }`));
  Object.assign(sparks, {renderOrder: 8, frustumCulled: false});
  stage.add(sparks);
  let nextSpark = 0;

  // ---- The fairy lights are HTML. Here is only the glow they throw
  const bulbs = [...document.querySelectorAll('#lights i')], lightsBox = document.getElementById('lights');
  const halo = {place: new Float32Array(bulbs.length * 3), tone: new Float32Array(bulbs.length * 3), phase: new Float32Array(bulbs.length)};
  const haloShape = new BufferGeometry();
  for (const [name, data, n] of [['position', halo.place, 3], ['aTone', halo.tone, 3], ['aPhase', halo.phase, 1]]) haloShape.setAttribute(name, new BufferAttribute(data, n));
  const halos = new Points(haloShape, shader({uTime: clock, uPx: air.uPx, uShift: {value: [0, 0]}, uLevel: {value: 1}, uWide: {value: 150}}, `
    attribute vec3 aTone; attribute float aPhase; uniform float uTime, uPx, uLevel, uWide; uniform vec2 uShift; varying vec3 vTone;
    void main() { float p = fract(aPhase + uTime / 3.1);  // the same blink as the bulb's own, in style.css
      float lit = p < .52 ? 1. : p < .68 ? mix(1., .1, (p - .52) / .16) : p < .84 ? .1 : mix(.1, 1., (p - .84) / .16);
      gl_Position = projectionMatrix * viewMatrix * vec4(position.x + uShift.x, position.y - uShift.y, 0., 1.);
      gl_PointSize = min(position.z * uWide * uPx, 240.);
      vTone = aTone * lit * uLevel; }`, `varying vec3 vTone;
    void main() { float d = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(vTone * pow(max(0., 1. - d), 2.4), 1.); }`));
  Object.assign(halos, {renderOrder: 9, frustumCulled: false});
  stage.add(halos);
  const ink = document.createElement('canvas').getContext('2d');

  function findBulbs() {  // where each lit bulb hangs, measured from the corner of #lights
    const box = lightsBox.getBoundingClientRect(), now = clock.value;
    bulbs.forEach((bulb, i) => {
      const r = bulb.getBoundingClientRect();
      halo.place.set([r.x + r.width / 2 - box.x, r.y + r.height / 2 - box.y, r.width ? 1 : 0], i * 3);
      ink.fillStyle = '#000';
      ink.fillStyle = getComputedStyle(bulb).getPropertyValue('--c').trim() || '#fff';
      const hex = ink.fillStyle;
      halo.tone.set([1, 3, 5].map(k => parseInt(hex.slice(k, k + 2), 16) / 255 * .34), i * 3);
      const blink = bulb.getAnimations({subtree: true}).find(a => a.effect?.pseudoElement === '::after');
      halo.phase[i] = (blink?.effect.getComputedTiming().progress ?? i * .37) - now / 3.1;
    });
    for (const name of ['position', 'aTone', 'aPhase']) haloShape.attributes[name].needsUpdate = true;
  }

  // ---- Where everything stands
  function arrange() {
    W = scenery.clientWidth;
    H = scenery.clientHeight;
    small = W < 700;
    dist = Math.max(620, innerHeight * 1.15);
    sheets.splice(0).forEach(mesh => { stage.remove(mesh); mesh.geometry.dispose(); mesh.material.dispose(); });
    if (scene === 'show') {
      eyeY = floorY * .56;
      wallZ = -dist * .34;
      const [left, right] = flat(wallZ, -.3 * H, floorY).slice(2), low = left[1], front = dist * .82;
      sheet(pictures[0], flat(wallZ, -.3 * H, floorY), 0);
      sheet(pictures[0], [left, right, [W / 2 - 2.5 * W, low, front], [W / 2 + 2.5 * W, low, front]], 1);
      // The trees stand on the boards, 34 px below the wall on the painting
      sheet(pictures[2], flat(Math.max(wallZ, Math.min(0, dist * (1 - (floorY - eyeY) * (dist - wallZ) / dist / (floorY + 34 - eyeY))))), 3);
      air.uBox.value = [W, H, wallZ, dist * .7];
    } else {
      eyeY = door.y + door.h * .45;
      sheet(pictures[0], flat(-dist * 1.5), 0);
      sheet(pictures[1], flat(-dist * .5), 1);
      sheet(pictures[2], flat(0), 3);
      air.uBox.value = [W, H, -dist * 1.3, dist * .72];
    }
    eye.value = [W / 2, -eyeY, dist];
    size.value = [W, H];
    air.uDist.value = dist;
    air.uInside.value = scene === 'show' ? 1 : 0;
    air.uHigh.value = H;
    halos.material.uniforms.uLevel.value = scene === 'silence' ? 0 : 1;
    halos.material.uniforms.uWide.value = small ? 84 : scene === 'show' ? 150 : 96;  // outside there are words to read
    air.uWords.value = scene === 'show' ? 0 : W * (innerWidth >= 1024 ? .41 : 1.4);
    resize();
    findBulbs();
  }

  function resize() {
    const sharp = Math.min(devicePixelRatio || 1, 2, Math.sqrt(6e6 / (W * H))) * quality;
    renderer.setPixelRatio(sharp);
    renderer.setSize(W, H, false);
    air.uPx.value = sharp;
  }

  function painted(now, where) {  // show.js has just repainted the canvases
    const changed = now !== scene;
    scene = now;
    if (where.floor) floorY = where.floor;
    if (where.door) door = where.door;
    pictures.forEach(picture => { picture.dispose(); picture.needsUpdate = true; });  // their size may have changed
    arrange();
    if (changed) {
      gsap.killTweensOf(view);
      view.s = 1;
      gsap.fromTo(view, {light: .2}, {light: 1, duration: .7, ease: 'power1.out'});
      for (const id of spots.keys()) drop(id);
      for (const [n, {lamp}] of notes) { lamp.visible = false; lamps.push(lamp); notes.delete(n); }
      coming = [];
      doorLevel = auntLevel = 0;
    }
  }

  // ---- Every frame
  function place(mesh, x, y, wide, high, level, z = 0) {
    mesh.visible = level > .004;
    mesh.position.set(x, -y, z);
    mesh.scale.set(wide, high, 1);
    mesh.material.uniforms.uLevel.value = level;
  }
  const towards = (value, goal, rate, dt) => value + (goal - value) * (1 - Math.exp(-rate * dt));
  let ex = 0, ey = 0, ez = 1;

  function onFloor(x, y) {  // the place on the boards that is behind this point of the page, from where the eye is now
    const low = sheets[1].geometry.attributes.position.getY(0), t = (low - ey) / Math.min(-y - ey, -1);
    return [ex + t * (x - ex), low + .5, ez * (1 - t)];
  }

  function lightSingers(dt) {
    let brightest = 0, n = 0;
    for (const spot of spots.values()) spot.seen = false;
    for (const item of document.querySelectorAll('.singer')) {
      const spot = spotFor(item.id), box = item.getBoundingClientRect(), tall = item.firstElementChild.clientHeight;
      const goal = item.matches('.leaving') ? 0 : item.matches('.singing, .bowing, .glad') ? 1 : item.matches('.together') ? .7
        : item.matches('.hushed') ? 0 : item.id === coming[0] ? .9 : item.matches(':hover, :focus-within') ? .42 : item.hasAttribute('data-easy') ? .26 : 0;
      Object.assign(spot, {seen: true, goal, slow: item.matches('.leaving'), x: box.x + box.width / 2 + scrollX, top: box.y + scrollY, tall, feet: box.y + scrollY + tall * .97 * box.width / item.offsetWidth});
    }
    for (const [id, spot] of spots) {
      if (!spot.seen) spot.goal = 0;
      spot.level = towards(spot.level, spot.goal, spot.slow ? .9 : spot.goal > spot.level ? 7 : 3.5, dt);
      spot.kick = Math.max(0, spot.kick - dt * 2.2);
      const level = Math.min(1.5, spot.level + spot.kick * .8);
      if (!spot.seen && level < .01) { drop(id); continue; }
      brightest = Math.max(brightest, spot.level);
      const lampX = spot.x + (W / 2 - spot.x) * .3, lampY = Math.min(spot.top - spot.tall * .5, scrollY - 14), dx = spot.x - lampX, dy = spot.feet - lampY;
      place(spot.beam, lampX, lampY, spot.tall * (small ? 1.5 : 1.9), Math.hypot(dx, dy) * 1.06, level * .85);
      place(spot.lamp, lampX, lampY, spot.tall * .9, spot.tall * .5, level * .9);
      spot.beam.rotation.z = Math.atan2(dx, dy);
      const [px, py, pz] = onFloor(spot.x, spot.feet + 4);
      place(spot.pool, px, -py, spot.tall * 1.5, spot.tall * 1.3, level * .42, pz);
      if (n < 4) air.uSpots.value.set([spot.x, level, spot.tall * .45], n++ * 3);
    }
    air.uSpots.value.fill(0, n * 3);
    const speaker = document.querySelector('#aunt.speaking'), box = (speaker || auntLevel > .01) && document.getElementById('aunt').getBoundingClientRect();
    auntLevel = towards(auntLevel, speaker ? 1 : 0, 5, dt);
    if (box) place(aunt, box.x + box.width / 2 + scrollX, box.y + box.height / 2 + scrollY, box.width * 3.2, box.width * 3.2, auntLevel * (.3 + .05 * Math.sin(clock.value * 9)));
    else aunt.visible = false;
    for (const ripple of ripples) {
      ripple.age += dt * 1.25;
      ripple.visible = ripple.age < 1;
      ripple.material.uniforms.uLevel.value = Math.max(0, 1 - ripple.age);
    }
    for (const [n, note] of notes) {
      const rank = n - comingFrom, spot = spots.get(coming[rank]), live = !!spot;
      if (live) {
        const goal = [spot.x + (rank && rank - 1) * 36, rank ? scrollY + 76 : spot.top + spot.tall * .16, -rank * dist * .1];  // waiting up by the ceiling, then down to the singer
        note.at = note.at ? note.at.map((v, i) => towards(v, goal[i], 5, dt)) : [goal[0], goal[1] - 60, goal[2] - dist * .5];
        note.wide = spot.tall;
      }
      note.level = towards(note.level, live ? [1.15, 1.25, 1.15, 1][rank] : 0, live ? 5 : 10, dt);
      if (!live && (note.level < .01 || !note.at)) { note.lamp.visible = false; lamps.push(note.lamp); notes.delete(n); continue; }
      const beat = rank ? .5 - rank * .08 : 1.3 + .1 * Math.sin(clock.value * 7);
      place(note.lamp, note.at[0], note.at[1], note.wide * beat, note.wide * beat, note.level, note.at[2]);
    }
    const house = 1 - .34 * Math.min(1, Math.max(0, (brightest - .5) * 2));  // the house lights go down for a solo
    dusk = towards(dusk, coming.length ? .62 : 1, 4, dt);  // and for conducting, so the lamps show
    tint.value.setScalar(view.light * house * dusk);
  }

  function lightFire() {  // on the wall, over the painted flames
    const {x, wide, fireW, fireH} = hearth(W, floorY), far = (dist - wallZ) / dist, t = clock.value;
    const put = (mesh, px, py, wide, high, level) => { const [ax, ay, az] = at(px, py, wallZ); place(mesh, ax, -ay, wide * far, high * far, level * view.light, az); };
    put(fire, x, floorY - fireH * .53, fireW * .8, fireH * .86, .5);
    put(fireLight, x, floorY - fireH * .3, wide * 3, wide * 2.4, .16 + .035 * Math.sin(t * 7.3) * Math.sin(t * 3.1) + .025 * Math.sin(t * 11.7));
  }

  function lightDoor(dt) {
    const open = scene === 'door' && document.getElementById('doorway').classList.contains('open'), lit = scene === 'door' ? 1 : 0, d = door.w;
    doorLevel = towards(doorLevel, open ? 1 : 0, open ? 1.6 : 6, dt);
    const flicker = i => .82 + .18 * Math.sin(clock.value * (7 + i * 2.3) + i * 4) * Math.sin(clock.value * 3.1 + i);
    lanterns.forEach((lantern, i) => place(lantern, door.x + d / 2 + (i ? 1 : -1) * d * .88, door.y + door.h * .27, d * 1.5, d * 1.5, lit * .2 * flicker(i)));
    place(doorGlow, door.x + d / 2, door.y + door.h * .55, d * 3.6, door.h * 2.3, doorLevel * .7);
    place(spill, door.x + d / 2, door.y + door.h * .98, d * 4.6, door.h * 1.3, doorLevel);
    aunt.visible = false;
    tint.value.setScalar(view.light);
  }

  let last = 0, frame = 0, slow = 0, counted = 0, since = 0, strikes = 0;
  function draw(now) {
    frame = requestAnimationFrame(draw);
    if (!scene) return;  // nothing has been painted yet
    const dt = Math.min(.05, (now - last) / 1000 || 0);
    watch(now - last);
    last = now;
    clock.value += dt;
    // The page is a window. The eye stays still, except when it walks up to the door
    const s = view.s, ox = view.ox, oy = -view.oy;
    ex = ox + (W / 2 - ox) / s;
    ey = oy + (-eyeY - oy) / s;
    ez = dist / s;
    const k = 10 / ez, x0 = ox - ox / s, x1 = ox + (W - ox) / s, top = oy - oy / s, bottom = oy + (-H - oy) / s;
    camera.position.set(ex, ey, ez);
    camera.projectionMatrix.makePerspective((x0 - ex) * k, (x1 - ex) * k, (top - ey) * k, (bottom - ey) * k, 10, dist * 30);
    camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    const box = lightsBox.getBoundingClientRect();
    halos.material.uniforms.uShift.value = [box.x + scrollX, box.y + scrollY];
    air.uLevel.value = view.light;
    if (scene === 'show') { lightSingers(dt); lightFire(); } else { lightDoor(dt); fire.visible = fireLight.visible = false; }
    for (const mesh of [doorGlow, spill, ...lanterns]) if (scene === 'show') mesh.visible = false;
    renderer.render(stage, camera);
  }

  function watch(ms) {  // too slow for this machine: draw fewer pixels, but never fewer than the page has. Still under 30 frames a second: the flat picture comes back
    if (!(ms > 0) || ms > 400) return;
    since += ms;
    slow += ms;
    if (++counted < 50) return;
    const mean = slow / counted, least = 1 / Math.min(devicePixelRatio || 1, 2);
    slow = counted = 0;
    if (since < 2500 || mean < 24) { strikes = 0; return; }
    if (quality > least) { quality = Math.max(least, quality * .75); resize(); } else if (mean > 34 && ++strikes > 1) stop();
  }

  function run() {
    cancelAnimationFrame(frame);
    if (document.hidden) return;  // nothing is drawn while the tab is hidden
    last = performance.now();
    frame = requestAnimationFrame(draw);
  }

  function stop() {
    cancelAnimationFrame(frame);
    document.removeEventListener('visibilitychange', run);
    document.body.classList.remove('hall3d');
    canvas.remove();
    gsap.killTweensOf(view);
    renderer.dispose();
    gone();
  }
  canvas.addEventListener('webglcontextlost', stop);
  document.addEventListener('visibilitychange', run);
  run();

  return {
    layers, painted,
    through(x, y) {  // the same walk as depth.js gives the porch, so the door stays under the HTML door
      Object.assign(view, {ox: x, oy: y});
      gsap.to(view, {s: 3.4, duration: .85, ease: 'power3.in'});
      gsap.to(view, {light: 0, duration: .15, delay: .85});
    },
    arrive() {
      Object.assign(view, {ox: W / 2, oy: floorY});
      gsap.fromTo(view, {s: 1.3, light: 0}, {s: 1, light: 1, duration: 1.4, ease: 'power2.out', overwrite: true});
    },
    cue(ids, from) {  // the singers who have the next notes, soonest first. `from` counts the notes, so each lamp keeps its own
      coming = ids;
      comingFrom = from;
      ids.forEach((id, i) => {
        if (notes.has(from + i) || !lamps.length) return;
        const lamp = lamps.pop();
        lamp.material.uniforms.uColor.value.setRGB(...TACKY[(from + i) % TACKY.length]);
        notes.set(from + i, {lamp, level: 0, at: null, wide: 100});
      });
    },
    poke(item) {
      const spot = spots.get(item.id);
      if (!spot || scene !== 'show') return;
      spot.kick = 1;
      const ripple = ripples.reduce((a, b) => (b.age > a.age ? b : a)), [px, py, pz] = onFloor(spot.x, spot.feet + 4);
      ripple.age = 0;
      ripple.position.set(px, py, pz);
      ripple.scale.set(spot.tall * 2.6, spot.tall * 2, 1);
      ripple.material.uniforms.uColor.value.setRGB(...TACKY[Math.floor(Math.random() * 3)]);
      for (let i = 0; i < 34; i++) {
        const n = nextSpark++ % SPARKS, turn = Math.random() * 6.283, out = 260 + Math.random() * 420;
        spark.from.set([spot.x + (Math.random() - .5) * spot.tall * .3, -(spot.top + spot.tall * (.35 + Math.random() * .3)), 0], n * 3);
        spark.go.set([Math.cos(turn) * out, Math.abs(Math.sin(turn)) * out * .9 + 160, (Math.random() - .25) * 520], n * 3);
        spark.tone.set(TACKY[Math.floor(Math.random() * TACKY.length)], n * 3);
        spark.born[n] = clock.value + Math.random() * .05;
      }
      for (const name of ['position', 'aGo', 'aBorn', 'aTone']) sparkShape.attributes[name].needsUpdate = true;
    },
  };
}
