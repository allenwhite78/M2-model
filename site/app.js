import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';

const $ = id => document.getElementById(id), coarse = matchMedia('(pointer:coarse)').matches;
const fail = m => { $('msg').textContent = m; };
addEventListener('error', e => fail('Something went wrong: ' + (e.message || 'loading failed')));
addEventListener('unhandledrejection', e => fail('Something went wrong: ' + (e.reason?.message || e.reason)));

// ---------- renderer
const canvas = $('c');
const R = new THREE.WebGLRenderer({canvas, antialias: false, powerPreference: 'high-performance'});
R.toneMapping = THREE.AgXToneMapping; R.toneMappingExposure = 1.08;
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.shadowMap.autoUpdate = false;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, 1, .05, 900);
scene.fog = new THREE.FogExp2(0xb0a392, .0022);
const SUN = new THREE.Vector3(Math.cos(.4189) * Math.cos(.2269), Math.sin(.2269), -Math.sin(.4189) * Math.cos(.2269));

// ---------- loading helpers with real progress
let total = 0, done = 0; const step = () => { done++; $('bar').firstChild.style.width = Math.round(done / total * 100) + '%'; };
const TL = new THREE.TextureLoader();
const tex = (f, srgb = true, rep = true) => { total++; return new Promise((ok, no) => TL.load('tex/' + f, t => { if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = coarse ? 4 : 12; step(); ok(t); }, undefined, () => no(new Error('could not load ' + f)))); };
const pixels = async f => { total++; const i = new Image(); i.src = 'tex/' + f; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const x = c.getContext('2d', {willReadFrequently: true, colorSpace: 'srgb'}); x.drawImage(i, 0, 0); step(); return x.getImageData(0, 0, i.width, i.height); };
let MeshoptDecoder; try { MeshoptDecoder = (await import('three/addons/libs/meshopt_decoder.module.js')).MeshoptDecoder; await MeshoptDecoder.ready; if (!MeshoptDecoder.supported || window.__noWasm) throw 0; } catch { MeshoptDecoder = (await import('./decoder.js')).MeshoptDecoder; }
const GL = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const model = async f => { total++; const r = await fetch(f); if (!r.ok) throw new Error('could not load ' + f); const b = (await r.json())[0].b64, bin = Uint8Array.from(atob(b), c => c.charCodeAt(0)); const g = await GL.parseAsync(bin.buffer, ''); step(); return g.scene; };

const names = {asphalt: 1, asphalt_n: 0, asphalt_r: 0, grass: 1, grass_n: 0, concrete: 1, boards: 1, pit: 1};
const T = {}; const jobs = Object.entries(names).map(([n, s]) => tex(n + '.jpg', !!s).then(t => T[n] = t));
for (const [n, s] of Object.entries({rubber: 1, line: 1, fence: 1, roadpaint: 1, contact: 1, badge_rear: 1, badge_wheel: 1, plate_front: 1, plate_rear: 1, gauges: 1, screen: 1, tail_em: 1, tyre_n: 0})) jobs.push(tex(n + '.png', !!s).then(t => T[n] = t));
jobs.push(tex('engine.jpg').then(t => T.engine = t), tex('tail.jpg').then(t => T.tail = t), tex('sky.jpg').then(t => T.sky = t), tex('skygain.png', false).then(t => T.gain = t));
let car, track, eRGB, eE;
jobs.push(model('car.json').then(g => car = g), model('track.json').then(g => track = g), pixels('env_rgb.png').then(p => eRGB = p), pixels('env_e.png').then(p => eE = p));
await Promise.all(jobs);

// ---------- sky and image-based light (sun removed; it is a real light)
const W = eRGB.width, H = eRGB.height, env = new Float32Array(W * H * 4);
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const s = ((H - 1 - y) * W + x) * 4, d = (y * W + x) * 4, k = 2 ** (eE.data[s] - 128) / 255; env[d] = eRGB.data[s] * k; env[d + 1] = eRGB.data[s + 1] * k; env[d + 2] = eRGB.data[s + 2] * k; env[d + 3] = 1; }
const envT = new THREE.DataTexture(env, W, H, THREE.RGBAFormat, THREE.FloatType); envT.mapping = THREE.EquirectangularReflectionMapping; envT.minFilter = envT.magFilter = THREE.LinearFilter; envT.needsUpdate = true;
const pm = new THREE.PMREMGenerator(R); scene.environment = pm.fromEquirectangular(envT).texture; scene.environmentIntensity = 1.5;
T.sky.generateMipmaps = false; T.sky.minFilter = THREE.LinearFilter; T.gain.minFilter = THREE.LinearFilter; T.gain.generateMipmaps = false;
const sky = new THREE.Mesh(new THREE.SphereGeometry(600, 64, 32), new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, fog: false, uniforms: {a: {value: T.sky}, g: {value: T.gain}},
  vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec3 d;uniform sampler2D a,g;void main(){vec3 n=normalize(d);vec2 u=vec2(atan(n.z,n.x)/6.2831853+.5,.5-asin(clamp(n.y,-1.,1.))/3.14159265);vec3 c=textureLod(a,u,0.).rgb*exp2(textureLod(g,u,0.).r*5.8-2.4);float s=max(dot(n,normalize(vec3(${SUN.x},.137,${SUN.z}))),0.);c=min(c,vec3(3.2));c+=vec3(1.,.72,.42)*(pow(s,900.)*9.+pow(s,60.)*.12);gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`})); sky.frustumCulled = false; sky.renderOrder = -1; scene.add(sky);
const sun = new THREE.DirectionalLight(new THREE.Color(1, .80, .58), 5.6); sun.position.copy(SUN).multiplyScalar(60); sun.castShadow = true;
Object.assign(sun.shadow.camera, {left: -13, right: 13, top: 13, bottom: -13, near: 5, far: 130}); sun.shadow.mapSize.set(coarse ? 2048 : 4096, coarse ? 2048 : 4096); sun.shadow.bias = -.00025; sun.shadow.normalBias = .018; sun.shadow.radius = 2.2; scene.add(sun, sun.target);

// ---------- track materials
const map = (n, o) => new THREE.MeshStandardMaterial({map: T[n], ...o});
const TM = {
  Asphalt: map('asphalt', {normalMap: T.asphalt_n, roughnessMap: T.asphalt_r, normalScale: new THREE.Vector2(.9, .9)}), Asphalt2: map('asphalt', {roughness: .9}),
  Grass: map('grass', {normalMap: T.grass_n, roughness: .95}), Concrete: map('concrete', {roughness: .9}), Boards: map('boards', {roughness: .35, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8}), PitFace: map('pit', {roughness: .4, side: THREE.DoubleSide}),
  RoadPaint: map('roadpaint', {roughness: .62, transparent: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2}), RoadBlack: new THREE.MeshStandardMaterial({color: 0x1c1c1c, roughness: .75, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2}),
  KerbWhite: map('roadpaint', {roughness: .6}), KerbRed: map('roadpaint', {roughness: .55, color: new THREE.Color(.62, .025, .022)}),
  Rubber: map('rubber', {roughness: .55, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3}), RaceLine: map('line', {roughness: .6, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1}),
  Fence: map('fence', {transparent: true, side: THREE.DoubleSide, depthWrite: false, metalness: .5, roughness: .4})
};
const macro = m => { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n{vec2 q=vMapUv*.137;float a=texture2D(map,q).g,b=texture2D(map,q*.31+.37).g;diffuseColor.rgb*=.62+1.5*clamp((a+b)*.5,0.,.6);}'); }; };
macro(TM.Asphalt); macro(TM.Asphalt2);
let startLamp;
track.traverse(o => { if (!o.isMesh) return; const n = o.material.name; if (TM[n]) o.material = TM[n]; else if (o.material.isMeshStandardMaterial) o.material.side = THREE.DoubleSide; if (n === 'StartLight') startLamp = o.material;
  o.receiveShadow = true; o.castShadow = n === 'Galv'; });
const order = {RaceLine: 1, Rubber: 2, RoadPaint: 3}; track.traverse(o => { if (o.isMesh) for (const k in order) if (o.material === TM[k]) o.renderOrder = order[k]; });
scene.add(track);
const contact = new THREE.Mesh(new THREE.PlaneGeometry(5.4, 2.8), new THREE.MeshBasicMaterial({map: T.contact, transparent: true, depthWrite: false, toneMapped: false, fog: false})); T.contact.flipY = true; T.contact.needsUpdate = true; contact.rotation.x = -Math.PI / 2; contact.position.y = .006; contact.renderOrder = 4; scene.add(contact);

// ---------- reflections: bake the grid as the car sees it
const cubeRT = new THREE.WebGLCubeRenderTarget(coarse ? 256 : 512, {type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter}), cc = new THREE.CubeCamera(.3, 800, cubeRT);
cc.position.set(.2, .85, 0); scene.add(cc); R.shadowMap.needsUpdate = true; const tm = R.toneMapping; R.toneMapping = THREE.NoToneMapping; contact.visible = false; cc.update(R, scene); contact.visible = true; R.toneMapping = tm;
const local = pm.fromCubemap(cubeRT.texture).texture; scene.remove(cc);

// ---------- car materials
const L = {ring: [], tail: null, inside: []};
const aoPatch = (m, extra = '') => { m.vertexColors = true; m.onBeforeCompile = s => {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vObj;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvObj=(modelMatrix*vec4(position,1.)).xyz;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vObj;\nvec3 h3(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}')
    .replace('#include <color_fragment>', '').replace('#include <aomap_fragment>', `float ao=clamp(vColor.r,0.,1.);reflectedLight.indirectDiffuse*=ao*ao;reflectedLight.indirectSpecular*=smoothstep(.12,.75,ao);reflectedLight.directDiffuse*=mix(.55,1.,ao);
#ifdef USE_CLEARCOAT
clearcoatSpecularIndirect*=smoothstep(.15,.7,ao);
#endif`).replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + extra); }; };
const FLAKE = 'float fl=smoothstep(4.5,.6,-vViewPosition.z*-1.);normal=normalize(normal+(h3(floor(vObj*1500.))-.5)*.055*fl);';
const done_ = new Map();
const glassFix = m => { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', '').replace('#include <opaque_fragment>', `float sl=max(max(totalSpecular.r,totalSpecular.g),totalSpecular.b);float al=clamp(opacity+sl*.8,0.,1.);outgoingLight=(totalDiffuse*opacity+totalSpecular)/max(al,.001);diffuseColor.a=al;
#include <opaque_fragment>`); }; };
function carMat(src, geo) {
  const n = src.name; if (done_.has(n)) return done_.get(n);
  let m;
  if (/^Glass/.test(n)) {
    m = new THREE.MeshPhysicalMaterial({color: 0x050709, roughness: .02, metalness: 0, transparent: true, depthWrite: false, opacity: {GlassSide: .16, GlassWS: .10, GlassTint: .66, GlassLamp: .03}[n], ior: 1.5}); glassFix(m);
  } else {
    m = new THREE.MeshPhysicalMaterial({color: src.color, roughness: src.roughness, metalness: src.metalness, clearcoat: src.clearcoat || 0, clearcoatRoughness: .02, emissive: src.emissive, emissiveIntensity: 0, side: n === 'Paint' || n === 'AlloyFace' ? THREE.FrontSide : THREE.DoubleSide});
    if (/Leather|DashSoft|Tyre|Carpet|Mat$|Gap|Wiper/.test(n)) m.specularIntensity = .3;
    if (n === 'Paint') { m.color.setRGB(.0040, .108, .355); aoPatch(m, FLAKE); m.side = THREE.DoubleSide; } else aoPatch(m);
    const set = (a, e) => { m.map = T[a]; m.color.set(0xffffff); if (e) { m.emissiveMap = T[e]; m.emissive.set(0xffffff); } };
    if (n === 'BadgeRear') set('badge_rear'); if (n === 'BadgeWheel') set('badge_wheel'); if (n === 'PlateFront') set('plate_front'); if (n === 'PlateRear') set('plate_rear');
    if (n === 'Gauges') { set('gauges', 'gauges'); L.inside.push(m); } if (n === 'Screen') { set('screen', 'screen'); L.inside.push(m); }
    if (n === 'TailLamp') { set('tail', 'tail_em'); L.tail = m; } if (n === 'Tyre') { m.normalMap = T.tyre_n; m.normalScale.set(1.2, 1.2); }
    if (/LightRing|LightBrow/.test(n)) { m.emissive.setRGB(1, .97, .92); L.ring.push([m, n === 'LightRing' ? 7 : 1.1]); }
    if (/^Engine/.test(n)) { set('engine'); m.color.setScalar(1.45); }
    if (n === 'MirrorGlass') m.color.setRGB(.8, .83, .86);
  }
  m.name = n; m.envMap = local; m.envMapIntensity = 1.0; done_.set(n, m); return m;
}
let hood; const doors = {}; car.traverse(o => { if (o.name === 'HOOD') hood = o; if (/^DOOR_/.test(o.name)) doors[o.name.slice(5)] = o; if (!o.isMesh) return; const g = /^Glass/.test(o.material.name); o.material = carMat(o.material, o.geometry); o.castShadow = !g; o.receiveShadow = !g; if (g) o.renderOrder = 10; });
scene.add(car);
const base = {}; for (const k in doors) base[k] = doors[k].quaternion.clone();
const hoodP = hood.position.clone(), hoodQ = hood.quaternion.clone(), struts = [1, -1].map(s => { const g = new THREE.Group(), a = new THREE.Mesh(new THREE.CylinderGeometry(.0105, .0105, 1, 14), done_.get('BlackSatin')), b = new THREE.Mesh(new THREE.CylinderGeometry(.005, .005, 1, 10), new THREE.MeshStandardMaterial({color: 0xb8bcc0, metalness: 1, roughness: .25, envMap: local})); g.add(a, b); g.visible = false; scene.add(g); return {g, a, b, p: new THREE.Vector3(.93, .83, -s * .655), q: new THREE.Vector3(.44, -.05, -s * .64)}; });
for (const s of struts) { const m = s.a.material.clone(); m.onBeforeCompile = () => {}; m.vertexColors = false; s.a.material = m; }
const poseHood = k => { hood.position.set(hoodP.x + .05 * k, hoodP.y + .075 * k, hoodP.z); hood.quaternion.setFromAxisAngle(new THREE.Vector3(0, 0, 1), k * 1.012).multiply(hoodQ); hood.updateMatrixWorld(true); for (const s of struts) { s.g.visible = k > .05; const e = s.q.clone(); hood.localToWorld(e); const d = e.clone().sub(s.p), l = d.length(); d.normalize(); const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); const body = Math.min(.21, l * .8); s.a.quaternion.copy(q); s.b.quaternion.copy(q); s.a.scale.y = body; s.a.position.copy(s.p).addScaledVector(d, body / 2); s.b.scale.y = Math.max(.01, l - body * .5); s.b.position.copy(s.p).addScaledVector(d, body * .5 + s.b.scale.y / 2); } };
const spots = [.6, -.6].map(z => { const s = new THREE.SpotLight(0xfff2dc, 0, 26, .42, .7, 1.4); s.position.set(1.95, .62, z); s.target.position.set(12, -.2, z * 1.6); scene.add(s, s.target); return s; });
const red = new THREE.PointLight(0xff2010, 0, 3.4, 2); red.position.set(-3.5, .3, 0); scene.add(red);
const cabin = new THREE.PointLight(0xffe2c0, 0, 2.6, 1.6); cabin.position.set(.05, 1.2, 0); scene.add(cabin);

// ---------- state
let lightsOn = true, wantDoor = 0, door = 0, wantHood = 0, hoodK = 0, mode = 'walk', sitting = false;
const setLights = v => { lightsOn = v; $('blights').setAttribute('aria-pressed', v); for (const [m, k] of L.ring) m.emissiveIntensity = v ? k : .05; L.tail.emissiveIntensity = v ? 3.2 : 0; L.inside.forEach(m => m.emissiveIntensity = v ? 1.1 : .15); spots.forEach(s => s.intensity = v ? 26 : 0); red.intensity = v ? .22 : 0; if (startLamp) { startLamp.emissive.set(0xff1408); startLamp.emissiveIntensity = v ? 7 : 0; } };
const setDoors = v => { wantDoor = v; $('bdoors').setAttribute('aria-pressed', !!v); };
const setHood = v => { wantHood = v; $('bhood').setAttribute('aria-pressed', !!v); };
setLights(true);

// ---------- cameras
const pos = new THREE.Vector3(5.6, 1.5, -3.3); let yaw = 0, pitch = 0; const eye = {h: 1.5};
const look = (p, t) => { pos.set(...p); const d = new THREE.Vector3(...t).sub(pos); yaw = Math.atan2(-d.x, -d.z); pitch = Math.atan2(d.y, Math.hypot(d.x, d.z)); eye.h = p[1]; };
const orbit = new OrbitControls(cam, canvas); orbit.enabled = false; orbit.enableDamping = true; orbit.target.set(0, .65, 0); orbit.minDistance = 2.6; orbit.maxDistance = 13; orbit.maxPolarAngle = 1.53; orbit.enablePan = false;
const V = {'Front left': [[5.3, 1.25, -3.1], [.5, .6, 0]], 'Front': [[5.9, .95, 1.1], [.6, .65, 0]], 'Side': [[.2, 1.2, -5.8], [0, .65, 0]], 'Rear left': [[-5.2, 1.35, -2.9], [-.4, .62, 0]], 'Rear': [[-5.6, 1.15, 1.6], [-.5, .65, 0]], 'Wheel': [[-2.35, .72, -2.5], [-1.3, .4, -.85]], 'Headlight': [[3.2, .95, -1.65], [1.85, .66, -.5]], 'Engine': [[3.0, 1.62, .42], [1.38, .8, .02]], 'Driver seat': [[-.27, 1.115, .37], [2, .80, .27]]};
const lim = () => coarse && innerWidth < innerHeight;
const goto = k => { const [p, t] = V[k]; sitting = k === 'Driver seat'; if (k === 'Engine') setHood(1); if (sitting) setHood(0); if (mode === 'orbit') setMode('walk'); const q = [...p]; if (lim() && !sitting && !/Wheel|Head|Eng/.test(k)) { q[0] *= 1.35; q[2] *= 1.35; } look(q, t); };
const setMode = m => { mode = m; orbit.enabled = m === 'orbit'; $('bmode').setAttribute('aria-pressed', m === 'orbit'); $('stick').classList.toggle('on', m === 'walk'); if (m === 'orbit') { sitting = false; if (Math.hypot(cam.position.x, cam.position.z) < 3) cam.position.set(5.3, 1.4, -3.1); } else { const p = cam.position; look([p.x, Math.min(1.75, Math.max(.6, p.y)), p.z], [0, .65, 0]); } hint(); };
const hint = () => { const h = $('hint'); h.textContent = mode === 'orbit' ? (coarse ? 'Drag to spin round the car, pinch to zoom' : 'Drag to spin round the car, scroll to zoom') : (coarse ? 'Thumb stick to walk, drag to look. Tap a door or the bonnet to open it' : 'W A S D to walk, drag to look, C to crouch. Click a door or the bonnet to open it'); h.style.opacity = 1; clearTimeout(hint.t); hint.t = setTimeout(() => h.style.opacity = 0, 6500); };
goto('Front left');

// ---------- input
const keys = {}, mv = {x: 0, y: 0}; let crouch = false;
addEventListener('keydown', e => { if (e.target.closest?.('button') && (e.code === 'Space' || e.code === 'Enter')) return; if (!$('gal').hidden) { if (e.code === 'Escape') $('gx').click(); if (e.code === 'ArrowRight') $('gn').click(); if (e.code === 'ArrowLeft') $('gp').click(); return; } keys[e.code] = 1; if (e.code === 'KeyC') crouch = !crouch; if (/Arrow|Space/.test(e.code)) e.preventDefault(); });
addEventListener('keyup', e => keys[e.code] = 0); addEventListener('blur', () => { for (const k in keys) keys[k] = 0; });
let drag = null; const ray = new THREE.Raycaster();
canvas.addEventListener('pointerdown', e => { canvas.focus({preventScroll: true}); if (drag) return; drag = {id: e.pointerId, x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: performance.now()}; if (mode === 'walk') canvas.setPointerCapture(e.pointerId); $('views').hidden = true; $('bviews').setAttribute('aria-expanded', false); });
canvas.addEventListener('pointermove', e => { if (!drag || drag.id !== e.pointerId) return; if (mode === 'walk') { const k = coarse ? .0052 : .0034; yaw += (e.clientX - drag.x) * k; pitch = Math.max(-1.35, Math.min(1.25, pitch + (e.clientY - drag.y) * k)); } drag.x = e.clientX; drag.y = e.clientY; });
const up = e => { if (!drag || drag.id !== e.pointerId) return; if (Math.hypot(e.clientX - drag.sx, e.clientY - drag.sy) < 7 && performance.now() - drag.t < 450) { ray.setFromCamera(new THREE.Vector2(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2), cam); const h = ray.intersectObject(car, true)[0]; let o = h?.object; while (o && !/^DOOR_/.test(o.name)) o = o.parent; if (o) setDoors(wantDoor ? 0 : 1); else { let q = h?.object; const eng = /^Engine|HoodPad|PaintInner/.test(q?.material?.name || ''); while (q && q !== hood) q = q.parent; if (q || eng) setHood(wantHood ? 0 : 1); } } drag = null; };
canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', () => drag = null);
const st = $('stick'), kn = st.firstElementChild; const stm = e => { const r = st.getBoundingClientRect(); let x = (e.clientX - r.left - 58) / 42, y = (e.clientY - r.top - 58) / 42; const l = Math.max(1, Math.hypot(x, y)); x /= l; y /= l; mv.x = x; mv.y = -y; kn.style.transform = `translate(${x * 36}px,${y * 36}px)`; };
st.addEventListener('pointerdown', e => { st.setPointerCapture(e.pointerId); stm(e); }); st.addEventListener('pointermove', e => { if (st.hasPointerCapture(e.pointerId)) stm(e); }); const stu = () => { mv.x = mv.y = 0; kn.style.transform = ''; }; st.addEventListener('pointerup', stu); st.addEventListener('pointercancel', stu);

// ---------- UI
for (const k in V) { const b = document.createElement('button'); b.textContent = k; b.onclick = () => { goto(k); $('views').hidden = true; $('bviews').setAttribute('aria-expanded', false); }; $('views').append(b); }
$('bviews').onclick = () => { const h = $('views').hidden = !$('views').hidden; $('bviews').setAttribute('aria-expanded', !h); };
$('bmode').onclick = () => setMode(mode === 'orbit' ? 'walk' : 'orbit'); $('bdoors').onclick = () => setDoors(wantDoor ? 0 : 1); $('bhood').onclick = () => setHood(wantHood ? 0 : 1); $('blights').onclick = () => setLights(!lightsOn);
const G = $('gal'), GS = G.querySelector('.s'); const stills = [['hero', 'Front three-quarter, lights on'], ['front', 'Front'], ['side', 'Side'], ['rear', 'Rear three-quarter, lights on'], ['rear2', 'Rear, into the sun'], ['bay', 'Engine bay'], ['hoodup', 'Bonnet up'], ['nose', 'Nose and headlight'], ['lamp', 'Tail light'], ['cab', 'Cabin'], ['high', 'On the grid']];
$('bstills').onclick = () => { if (!GS.children.length) for (const [f, a] of stills) { const g = document.createElement('figure'), i = new Image(); i.src = `stills/${f}.jpg`; i.alt = a; i.loading = 'lazy'; g.append(i); GS.append(g); } G.hidden = false; $('gx').focus(); };
$('gx').onclick = () => { G.hidden = true; }; const gs = d => GS.scrollBy({left: d * GS.clientWidth, behavior: 'smooth'}); $('gp').onclick = () => gs(-1); $('gn').onclick = () => gs(1);

// ---------- post: bloom, contrast, vignette, fine grain
let dpr = Math.min(devicePixelRatio, coarse ? 1.75 : 2);
const rt = new THREE.WebGLRenderTarget(4, 4, {type: THREE.HalfFloatType, samples: 4}), comp = new EffectComposer(R, rt);
comp.addPass(new RenderPass(scene, cam)); const bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), coarse ? .035 : .04, .5, 2.4); comp.addPass(bloom); comp.addPass(new OutputPass());
const grade = new ShaderPass({uniforms: {tDiffuse: {value: null}, t: {value: 0}, r: {value: new THREE.Vector2()}}, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader: `varying vec2 v;uniform sampler2D tDiffuse;uniform float t;uniform vec2 r;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+t)*43758.5453);}
void main(){vec3 c=texture2D(tDiffuse,v).rgb;c=mix(c,c*c*(3.-2.*c),.62);float l=dot(c,vec3(.21,.72,.07));c=mix(vec3(l),c,1.18);c*=mix(vec3(.985,.995,1.02),vec3(1.02,1.,.975),l);vec2 q=v-.5;c*=1.-dot(q,q)*.42;c+=(h(gl_FragCoord.xy)-.5)*.016;gl_FragColor=vec4(c,1.);}`}); comp.addPass(grade);
const size = () => { const w = innerWidth, h = innerHeight; cam.aspect = w / h; cam.fov = w < h ? 62 : 48; cam.updateProjectionMatrix(); R.setPixelRatio(dpr); R.setSize(w, h, false); comp.setPixelRatio(dpr); comp.setSize(w, h); }; addEventListener('resize', size); size();

// ---------- loop
const box = (x, z, hx, hz) => { const dx = pos.x - x, dz = pos.z - z, ox = hx - Math.abs(dx), oz = hz - Math.abs(dz); if (ox > 0 && oz > 0) { if (ox < oz) pos.x = x + Math.sign(dx || 1) * hx; else pos.z = z + Math.sign(dz || 1) * hz; } };
const v = new THREE.Vector2(); let last = performance.now(), slow = 0, fr = 0; const up_ = new THREE.Vector3(0, 1, 0), dq = new THREE.Quaternion();
function frame(now) {
  requestAnimationFrame(frame); if (!G.hidden || document.hidden) { last = now; return; }
  const dt = Math.min(.05, (now - last) / 1000); const raw = now - last; last = now;
  if (Math.abs(door - wantDoor) > .001) { door += (wantDoor - door) * (1 - Math.exp(-dt * 5)); if (Math.abs(door - wantDoor) < .002) door = wantDoor; for (const k in doors) { dq.setFromAxisAngle(up_, (k === 'L' ? -1 : 1) * door * 1.02); doors[k].quaternion.copy(dq).multiply(base[k]); } R.shadowMap.needsUpdate = true; }
  if (Math.abs(hoodK - wantHood) > .0005) { hoodK += (wantHood - hoodK) * (1 - Math.exp(-dt * 3.6)); if (Math.abs(hoodK - wantHood) < .002) hoodK = wantHood; poseHood(hoodK); R.shadowMap.needsUpdate = true; }
  cabin.intensity += ((door > .2 || sitting ? 1.5 : 0) - cabin.intensity) * .08;
  if (mode === 'walk') {
    let x = mv.x + ((keys.KeyD || keys.ArrowRight || 0) - (keys.KeyA || keys.ArrowLeft || 0)), y = mv.y + ((keys.KeyW || keys.ArrowUp || 0) - (keys.KeyS || keys.ArrowDown || 0)); const m = Math.hypot(x, y); if (m > 1) { x /= m; y /= m; }
    if (m > .05 && sitting) { sitting = false; pos.set(.1, 1.5, 2.1); eye.h = 1.5; }
    const sp = (keys.ShiftLeft || keys.ShiftRight ? 4.4 : 1.9), s = Math.sin(yaw), c = Math.cos(yaw), tx = (x * c - y * s) * sp, ty = (-x * s - y * c) * sp, k = 1 - Math.exp(-dt * 9); v.x += (tx - v.x) * k; v.y += (ty - v.y) * k;
    if (!sitting) { pos.x += v.x * dt; pos.z += v.y * dt; box(0, 0, 2.62, 1.26); if (door > .3) { box(.15, -1.45, .85, .75); box(.15, 1.45, .85, .75); } box(13.2, 11.15, .8, .8); box(13.2, -5.8, .8, .8); pos.x = Math.max(-42, Math.min(48, pos.x)); pos.z = Math.max(-9.1, Math.min(11.9, pos.z)); if (m > .05 && eye.h !== 1.6 && !crouch) eye.h += (1.6 - eye.h) * dt * 2; const h = crouch ? .75 : eye.h; pos.y += (h - pos.y) * (1 - Math.exp(-dt * 8)); }
    cam.position.copy(pos); cam.rotation.set(pitch, yaw, 0, 'YXZ');
  } else orbit.update();
  cam.near = sitting ? .03 : .06; cam.updateProjectionMatrix(); sky.position.copy(cam.position); grade.uniforms.t.value = (now * .001) % 10; comp.render();
  if (++fr > 30 && raw > 30 && raw < 400) { if (++slow > 40 && dpr > .8) { dpr = Math.max(.8, dpr * .82); slow = 0; size(); if (dpr < 1.05) bloom.enabled = false; } } else if (slow > 0) slow -= .5;
}
$('stick').classList.toggle('on', true); hint(); R.shadowMap.needsUpdate = true; requestAnimationFrame(t => { frame(t); $('load').style.opacity = 0; setTimeout(() => $('load').remove(), 800); });
window.__m2 = {goto, setDoors, setHood, setLights, setMode, R, scene, cam, keys, pos: () => pos.toArray()};
