// Ortamlar: gökyüzü, ışık, parçacıklar, yağmur, zemin, şehir, karakter
import * as THREE from 'three';
import { rng, clamp, lerp, PALETTE, glowSprite } from './core.js';

// ---------- Gradyan gökyüzü küresi ----------
export function skyDome(top = '#0b1430', bottom = '#02040b', glow = '#1a3a7a') {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: { top: { value: new THREE.Color(top) }, bottom: { value: new THREE.Color(bottom) }, glow: { value: new THREE.Color(glow) }, time: { value: 0 } },
    vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);} `,
    fragmentShader: `uniform vec3 top; uniform vec3 bottom; uniform vec3 glow; uniform float time; varying vec3 vP;
      void main(){ float h = vP.y*0.5+0.5; vec3 c = mix(bottom, top, smoothstep(0.2,0.9,h));
        float g = exp(-pow((vP.y-0.02)*5.0,2.0)); c += glow*g*0.55;
        gl_FragColor = vec4(c,1.0); }`,
  });
  const m = new THREE.Mesh(new THREE.SphereGeometry(200, 32, 16), mat);
  m.renderOrder = -10;
  return m;
}

// ---------- Standart ışık düzeni ----------
export function lightRig(scene, opts = {}) {
  const o = Object.assign({ key: '#ffffff', keyI: 2.4, rim: '#38e1ff', rimI: 3.0, amb: '#4a5a9a', ambI: 0.7, shadow: true }, opts);
  const hemi = new THREE.HemisphereLight(o.amb, '#05070f', o.ambI);
  scene.add(hemi);
  const key = new THREE.DirectionalLight(o.key, o.keyI);
  key.position.set(4, 8, 6);
  if (o.shadow) {
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    key.shadow.camera.left = -8; key.shadow.camera.right = 8; key.shadow.camera.top = 8; key.shadow.camera.bottom = -8;
    key.shadow.bias = -0.0008; key.shadow.radius = 4;
  }
  scene.add(key);
  const rim = new THREE.DirectionalLight(o.rim, o.rimI);
  rim.position.set(-6, 3, -6);
  scene.add(rim);
  return { hemi, key, rim };
}

// ---------- Uçuşan toz/ışık parçacıkları ----------
export function dust(count = 260, spread = [14, 12, 14], color = '#9fd4ff', size = 0.05, seed = 7) {
  const r = rng(seed);
  const geo = new THREE.BufferGeometry();
  const base = new Float32Array(count * 3), pos = new Float32Array(count * 3), ph = new Float32Array(count);
  for (let i = 0; i < count; i++) {
    base[i * 3] = (r() - 0.5) * spread[0]; base[i * 3 + 1] = (r() - 0.3) * spread[1]; base[i * 3 + 2] = (r() - 0.7) * spread[2];
    ph[i] = r() * 100;
  }
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, '#fff'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
  const mat = new THREE.PointsMaterial({ size, map: new THREE.CanvasTexture(c), color, transparent: true, opacity: 0.8, blending: THREE.AdditiveBlending, depthWrite: false });
  const pts = new THREE.Points(geo, mat);
  pts.frustumCulled = false;
  pts.userData.update = (t) => {
    for (let i = 0; i < count; i++) {
      const p = ph[i];
      pos[i * 3] = base[i * 3] + Math.sin(t * 0.3 + p) * 0.4;
      pos[i * 3 + 1] = base[i * 3 + 1] + ((t * 0.15 + p) % 3) * 0.3 + Math.sin(t * 0.5 + p * 2) * 0.2;
      pos[i * 3 + 2] = base[i * 3 + 2] + Math.cos(t * 0.25 + p) * 0.4;
    }
    geo.attributes.position.needsUpdate = true;
  };
  return pts;
}

// ---------- Yağmur (instanced çizgiler) ----------
export function rain(opts = {}) {
  const o = Object.assign({ count: 1800, area: [16, 14, 16], center: [0, 5, -2], speed: 9, wind: 0, length: 0.35, color: '#a9d8ff', opacity: 0.55, seed: 3 }, opts);
  const r = rng(o.seed);
  const geo = new THREE.BoxGeometry(0.012, o.length, 0.012);
  const mat = new THREE.MeshBasicMaterial({ color: o.color, transparent: true, opacity: o.opacity, depthWrite: false, blending: THREE.AdditiveBlending });
  const mesh = new THREE.InstancedMesh(geo, mat, o.count);
  mesh.frustumCulled = false;
  const seeds = [];
  for (let i = 0; i < o.count; i++) seeds.push([r(), r(), r(), 0.8 + r() * 0.4]);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(1, 1, 1), p = new THREE.Vector3(), e = new THREE.Euler();
  mesh.userData.params = o;
  mesh.userData.update = (t) => {
    const P = mesh.userData.params;
    const H = P.area[1];
    const tilt = Math.atan2(P.wind, P.speed);
    e.set(0, 0, tilt); q.setFromEuler(e);
    for (let i = 0; i < P.count; i++) {
      const sd = seeds[i];
      const fall = (sd[1] * H + t * P.speed * sd[3]) % H;
      const y = P.center[1] + H / 2 - fall;
      const x = P.center[0] + (sd[0] - 0.5) * P.area[0] + (fall / P.speed) * P.wind;
      const z = P.center[2] + (sd[2] - 0.5) * P.area[2];
      p.set(((x - P.center[0] + P.area[0] * 1.5) % P.area[0]) - P.area[0] / 2 + P.center[0], y, z);
      m4.compose(p, q, s);
      mesh.setMatrixAt(i, m4);
    }
    mesh.instanceMatrix.needsUpdate = true;
  };
  return mesh;
}

// ---------- Islak zemin + su halkaları ----------
export function wetGround(opts = {}) {
  const o = Object.assign({ size: 60, color: '#0a0f1c', ripples: 40, seed: 11, area: 10 }, opts);
  const g = new THREE.Group();
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(o.size, o.size),
    new THREE.MeshStandardMaterial({ color: o.color, roughness: 0.18, metalness: 0.6 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true;
  g.add(ground);
  const r = rng(o.seed);
  const ringGeo = new THREE.RingGeometry(0.9, 1, 32);
  const rings = [];
  for (let i = 0; i < o.ripples; i++) {
    const m = new THREE.Mesh(ringGeo, new THREE.MeshBasicMaterial({ color: '#bfe6ff', transparent: true, opacity: 0.4, depthWrite: false, blending: THREE.AdditiveBlending }));
    m.rotation.x = -Math.PI / 2;
    m.userData = { x: (r() - 0.5) * o.area * 1.6, z: (r() - 0.6) * o.area, ph: r() * 10, per: 0.7 + r() * 0.6 };
    g.add(m); rings.push(m);
  }
  g.userData.update = (t) => {
    rings.forEach(m => {
      const u = m.userData; const k = ((t + u.ph) % u.per) / u.per;
      m.position.set(u.x, 0.01, u.z);
      m.scale.setScalar(0.02 + k * 0.35);
      m.material.opacity = (1 - k) * 0.5;
    });
  };
  return g;
}

// ---------- Gece şehri (arka plan binalar + ışıklı pencereler) ----------
export function city(opts = {}) {
  const o = Object.assign({ seed: 21, rows: 2, z: -14, width: 40 }, opts);
  const r = rng(o.seed);
  const g = new THREE.Group();
  const bMat = new THREE.MeshStandardMaterial({ color: '#0c1324', roughness: 0.9, metalness: 0.1 });
  const winGeo = new THREE.PlaneGeometry(0.18, 0.26);
  const winMats = ['#ffd27a', '#8fd7ff', '#ffb36b', '#ffffff'].map(c => new THREE.MeshBasicMaterial({ color: c }));
  for (let row = 0; row < o.rows; row++) {
    let x = -o.width / 2;
    while (x < o.width / 2) {
      const w = 1.4 + r() * 2.2, h = 3 + r() * (row ? 12 : 8), d = 2 + r() * 2;
      const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), bMat);
      const z = o.z - row * 6 - r() * 2;
      b.position.set(x + w / 2, h / 2, z);
      g.add(b);
      // pencereler
      const cols = Math.floor(w / 0.42), rows = Math.floor(h / 0.6);
      const count = Math.floor(cols * rows * 0.33);
      for (let m = 0; m < winMats.length; m++) {
        const inst = new THREE.InstancedMesh(winGeo, winMats[m], Math.ceil(count / winMats.length));
        const m4 = new THREE.Matrix4();
        for (let i = 0; i < inst.count; i++) {
          const cx = Math.floor(r() * cols), cy = Math.floor(r() * rows);
          m4.makeTranslation(x + 0.3 + cx * 0.42, 0.5 + cy * 0.6, z + d / 2 + 0.01);
          inst.setMatrixAt(i, m4);
        }
        g.add(inst);
      }
      x += w + 0.2 + r() * 0.6;
    }
  }
  return g;
}

// ---------- Sokak lambası ----------
export function streetLamp(x, z, color = '#ffcf7a') {
  const g = new THREE.Group();
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 3.2, 8), new THREE.MeshStandardMaterial({ color: '#222a3a', metalness: 0.8, roughness: 0.3 }));
  pole.position.y = 1.6; g.add(pole);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.08, 0.2), new THREE.MeshStandardMaterial({ color: '#222a3a' }));
  head.position.set(0.2, 3.2, 0); g.add(head);
  const bulb = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.03, 0.15), new THREE.MeshBasicMaterial({ color }));
  bulb.position.set(0.2, 3.15, 0); g.add(bulb);
  const glow = glowSprite(color, 2.2); glow.position.set(0.2, 3.1, 0); g.add(glow);
  const light = new THREE.PointLight(color, 8, 7, 1.6); light.position.set(0.2, 3.0, 0); g.add(light);
  g.position.set(x, 0, z);
  return g;
}

// ---------- Stilize manken karakter ----------
export class Runner extends THREE.Group {
  constructor(opts = {}) {
    super();
    const o = Object.assign({ color: '#e9eefc', accent: '#38e1ff', scale: 1 }, opts);
    this.mat = new THREE.MeshPhysicalMaterial({ color: o.color, roughness: 0.35, metalness: 0.0, clearcoat: 0.6, clearcoatRoughness: 0.3 });
    this.accentMat = new THREE.MeshStandardMaterial({ color: o.accent, emissive: o.accent, emissiveIntensity: 0.6, roughness: 0.4 });
    this.baseColor = new THREE.Color(o.color);
    this.wetColor = new THREE.Color('#2b5fa8');
    const M = this.mat;
    const cap = (r, l) => { const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 6, 12), M); m.castShadow = true; return m; };
    this.root = new THREE.Group(); this.add(this.root);
    this.hips = new THREE.Group(); this.hips.position.y = 0.95; this.root.add(this.hips);
    const torso = cap(0.17, 0.42); torso.position.y = 0.33; this.hips.add(torso);
    this.torso = torso;
    const chest = new THREE.Group(); chest.position.y = 0.55; this.hips.add(chest); this.chest = chest;
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.135, 24, 16), M); head.position.y = 0.2; head.castShadow = true; chest.add(head);
    // vizör (yüz yönünü belirtir)
    const visor = new THREE.Mesh(new THREE.CapsuleGeometry(0.045, 0.12, 4, 8), this.accentMat);
    visor.rotation.z = Math.PI / 2; visor.position.set(0, 0.215, 0.115); chest.add(visor);
    const limb = (parent, x, y, len1, len2, r) => {
      const upper = new THREE.Group(); upper.position.set(x, y, 0); parent.add(upper);
      const u = cap(r, len1); u.position.y = -len1 / 2 - r * 0.4; upper.add(u);
      const lower = new THREE.Group(); lower.position.y = -len1 - r * 0.6; upper.add(lower);
      const l = cap(r * 0.85, len2); l.position.y = -len2 / 2 - r * 0.3; lower.add(l);
      return { upper, lower };
    };
    this.armL = limb(chest, 0.25, 0.0, 0.26, 0.24, 0.055);
    this.armR = limb(chest, -0.25, 0.0, 0.26, 0.24, 0.055);
    this.legL = limb(this.hips, 0.1, 0.0, 0.4, 0.38, 0.075);
    this.legR = limb(this.hips, -0.1, 0.0, 0.4, 0.38, 0.075);
    // ayakkabılar
    [this.legL, this.legR].forEach(leg => {
      const shoe = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.07, 0.22), this.accentMat);
      shoe.position.set(0, -0.42, 0.05); shoe.castShadow = true; leg.lower.add(shoe);
    });
    this.scale.setScalar(o.scale);
    this.wet = 0;
  }
  // phase: adım fazı (radyan), run: 0=yürüme 1=koşma
  pose(phase, run = 0, idle = 0) {
    const amp = lerp(0.45, 0.95, run) * (1 - idle);
    const s = Math.sin(phase), c = Math.cos(phase);
    this.legL.upper.rotation.x = s * amp;
    this.legR.upper.rotation.x = -s * amp;
    this.legL.lower.rotation.x = Math.max(0, -c) * lerp(0.5, 1.6, run) * (1 - idle) + 0.05;
    this.legR.lower.rotation.x = Math.max(0, c) * lerp(0.5, 1.6, run) * (1 - idle) + 0.05;
    const aamp = lerp(0.35, 0.9, run) * (1 - idle);
    this.armL.upper.rotation.x = -s * aamp;
    this.armR.upper.rotation.x = s * aamp;
    this.armL.upper.rotation.z = 0.12; this.armR.upper.rotation.z = -0.12;
    this.armL.lower.rotation.x = -lerp(0.25, 1.5, run) * (1 - idle * 0.8);
    this.armR.lower.rotation.x = -lerp(0.25, 1.5, run) * (1 - idle * 0.8);
    this.hips.position.y = 0.95 + Math.abs(Math.sin(phase)) * lerp(0.025, 0.08, run) * (1 - idle) - run * 0.03;
    this.hips.rotation.x = lerp(0.02, 0.22, run) * (1 - idle);
    this.hips.rotation.y = s * 0.08 * (1 - idle);
    this.chest.rotation.y = -s * 0.12 * (1 - idle);
  }
  setWet(w) {
    this.wet = clamp(w);
    this.mat.color.copy(this.baseColor).lerp(this.wetColor, this.wet * 0.85);
    this.mat.roughness = lerp(0.35, 0.08, this.wet);
  }
}

// ---------- Basit ortam kurucu (generic sahneler için) ----------
export function buildEnv(scene, env = 'abstract', seed = 1) {
  const updaters = [];
  const add = (o) => { scene.add(o); if (o.userData.update) updaters.push(o.userData.update); return o; };
  const themes = {
    abstract: ['#0e1a44', '#03050d', '#2a3f9a'],
    rain: ['#0d1a33', '#02050c', '#1d4a7a'],
    city: ['#101a36', '#02040a', '#3a2a6a'],
    space: ['#05061a', '#000000', '#2a1460'],
    mountains: ['#173a6a', '#060b18', '#ff9a5a'],
    ocean: ['#06385a', '#01070f', '#1aa3c9'],
    desert: ['#5a2f1a', '#120804', '#ffb35a'],
    nature: ['#0f3a2a', '#020a06', '#4dff9a'],
  };
  const th = themes[env] || themes.abstract;
  add(skyDome(...th));
  scene.fog = new THREE.FogExp2(th[1], 0.035);
  if (env === 'rain' || env === 'city') {
    add(city({ seed: seed + 3 }));
    add(wetGround());
    add(rain({ seed: seed + 5 }));
    add(streetLamp(-2.6, -3)); add(streetLamp(2.8, -6));
  } else if (env === 'space') {
    add(dust(900, [60, 40, 40], '#ffffff', 0.08, seed));
  } else {
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({ color: '#05070f', roughness: 0.35, metalness: 0.5 }));
    floor.rotation.x = -Math.PI / 2; floor.position.y = -2.2; floor.receiveShadow = true;
    scene.add(floor);
    const grid = new THREE.GridHelper(80, 80, th[2], th[2]);
    grid.position.y = -2.19; grid.material.transparent = true; grid.material.opacity = 0.18;
    scene.add(grid);
    add(dust(260, [14, 10, 14], th[2], 0.06, seed));
  }
  return (t) => updaters.forEach(u => u(t));
}
