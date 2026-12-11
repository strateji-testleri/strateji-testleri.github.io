// Video Fabrikası — çekirdek yardımcılar: easing, rastgelelik, 3D metin, renk paleti
import * as THREE from 'three';
import { Font } from 'three/addons/loaders/FontLoader.js';

// CFF (OTF) fontlarda dış konturlar saat yönünün tersinedir: delikli harfler (O, R, A...) doğru çıksın
const _toShapes = THREE.ShapePath.prototype.toShapes;
THREE.ShapePath.prototype.toShapes = function () { return _toShapes.call(this, true); };

// ---------- Deterministik rastgelelik ----------
export function rng(seed = 1) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------- Easing ----------
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
export const easeOutCubic = t => 1 - Math.pow(1 - clamp(t), 3);
export const easeInCubic = t => Math.pow(clamp(t), 3);
export const easeInOutCubic = t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
export const easeOutExpo = t => { t = clamp(t); return t === 1 ? 1 : 1 - Math.pow(2, -10 * t); };
export const easeOutBack = (t, s = 1.70158) => { t = clamp(t); const c3 = s + 1; return 1 + c3 * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2); };
export const easeOutElastic = t => {
  t = clamp(t); if (t === 0 || t === 1) return t;
  return Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * (2 * Math.PI) / 3) + 1;
};
// t anının [a, a+d] aralığındaki ilerlemesi
export const prog = (t, a, d) => clamp((t - a) / d);

// ---------- Palet ----------
export const PALETTE = {
  bgTop: new THREE.Color('#0b1430'),
  bgBottom: new THREE.Color('#02040b'),
  cyan: new THREE.Color('#38e1ff'),
  yellow: new THREE.Color('#ffd23f'),
  pink: new THREE.Color('#ff4f8b'),
  green: new THREE.Color('#4dff9a'),
  white: new THREE.Color('#f4f7ff'),
  rain: new THREE.Color('#9fd4ff'),
};
export const CSS = { cyan: '#38e1ff', yellow: '#ffd23f', pink: '#ff4f8b', green: '#4dff9a', white: '#ffffff' };

// ---------- 3D Metin (harf bazlı, önbellekli) ----------
let FONTS = {};
export async function loadFonts(base) {
  const j = await (await fetch(base + 'assets/fonts/inter-black.typeface.json')).json();
  FONTS.black = new Font(j);
}
const glyphCache = new Map();
function glyphGeometry(ch, depth, bevel) {
  const key = ch + '|' + depth + '|' + bevel;
  if (glyphCache.has(key)) return glyphCache.get(key);
  const font = FONTS.black;
  const shapes = font.generateShapes(ch, 1);
  const geo = new THREE.ExtrudeGeometry(shapes, {
    depth, curveSegments: 6, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel * 0.6,
    bevelSegments: 3,
  });
  geo.computeVertexNormals();
  glyphCache.set(key, geo);
  return geo;
}
function advance(ch) {
  const g = FONTS.black.data.glyphs[ch] || FONTS.black.data.glyphs['?'];
  return g.ha / FONTS.black.data.resolution;
}

const matCache = new Map();
export function textMaterials(face = '#ffffff', side = '#1b6bff', emissive = 0) {
  const key = face + side + emissive;
  if (matCache.has(key)) return matCache.get(key);
  const f = new THREE.MeshStandardMaterial({ color: face, roughness: 0.32, metalness: 0.05, emissive: face, emissiveIntensity: emissive });
  const s = new THREE.MeshStandardMaterial({ color: side, roughness: 0.45, metalness: 0.2 });
  const m = [f, s];
  matCache.set(key, m);
  return m;
}

/**
 * Text3D: Çok satırlı, ortalanmış, harf harf animasyon yapılabilen 3D metin.
 * opts: { size, depth, bevel, face, side, maxWidth, lineGap, emissive, colors: [satır başına {face, side}] }
 */
export class Text3D extends THREE.Group {
  constructor(text, opts = {}) {
    super();
    const o = Object.assign({ size: 0.6, depth: 0.18, bevel: 0.02, face: '#ffffff', side: '#1b6bff', maxWidth: 3.4, lineGap: 1.12, emissive: 0 }, opts);
    this.letters = [];
    const lines = String(text).split('\n');
    const lineGroups = [];
    let maxW = 0;
    lines.forEach((line, li) => {
      const lg = new THREE.Group();
      const col = (o.colors && o.colors[li]) || o;
      const mats = textMaterials(col.face || o.face, col.side || o.side, o.emissive);
      let x = 0;
      for (const ch of line) {
        const adv = advance(ch);
        if (ch !== ' ') {
          const geo = glyphGeometry(ch, o.depth, o.bevel);
          const mesh = new THREE.Mesh(geo, mats);
          mesh.castShadow = true;
          const piv = new THREE.Group();
          // harf merkezini pivot yap
          piv.position.set(x + adv / 2, 0.36, 0);
          mesh.position.set(-adv / 2, -0.36, -o.depth / 2);
          piv.add(mesh);
          piv.userData = { line: li, index: this.letters.length, base: piv.position.clone() };
          lg.add(piv);
          this.letters.push(piv);
        }
        x += adv;
      }
      lg.userData.width = x;
      maxW = Math.max(maxW, x);
      lineGroups.push(lg);
    });
    const scale = Math.min(o.size, o.maxWidth / Math.max(0.001, maxW));
    const lineH = o.lineGap;
    const totalH = lineH * (lines.length - 1);
    lineGroups.forEach((lg, i) => {
      lg.position.set(-lg.userData.width / 2, totalH / 2 - i * lineH - 0.36, 0);
      this.add(lg);
    });
    this.inner = new THREE.Group();
    this.scale.setScalar(scale);
    this.fontScale = scale;
    this.width = maxW * scale;
    this.height = (totalH + 1) * scale;
    this.lineCount = lines.length;
  }
  // Harf harf giriş animasyonu (t: saniye, sahne zamanı)
  animateIn(t, start = 0, stagger = 0.035, dur = 0.55, style = 'flip') {
    const n = this.letters.length;
    this.letters.forEach((p, i) => {
      const k = prog(t, start + i * stagger, dur);
      const e = easeOutBack(k, 2.2);
      const b = p.userData.base;
      if (style === 'flip') {
        p.rotation.x = (1 - easeOutCubic(k)) * -Math.PI * 0.9;
        p.position.set(b.x, b.y + (1 - e) * -0.8, b.z + (1 - easeOutCubic(k)) * 2.5);
      } else if (style === 'drop') {
        p.position.set(b.x, b.y + (1 - easeOutCubic(k)) * 3, b.z);
        p.rotation.z = (1 - e) * 0.6 * (i % 2 ? 1 : -1);
      } else if (style === 'zoom') {
        p.position.set(b.x, b.y, b.z + (1 - easeOutExpo(k)) * 8);
      }
      p.scale.setScalar(Math.max(0.0001, k > 0 ? e : 0));
      p.visible = k > 0;
    });
    return prog(t, start, n * stagger + dur);
  }
  animateOut(t, start, dur = 0.35) {
    const k = easeInCubic(prog(t, start, dur));
    this.letters.forEach((p, i) => {
      const s = Math.max(0.0001, 1 - k);
      p.scale.multiplyScalar(s);
      p.position.z += k * 3;
    });
  }
  // Hafif dalgalanma (hayat katar)
  wobble(t, amp = 0.04) {
    this.letters.forEach((p, i) => {
      p.position.y += Math.sin(t * 2.2 + i * 0.45) * amp;
      p.rotation.y += Math.sin(t * 1.7 + i * 0.3) * amp * 1.5;
    });
  }
}

// ---------- Ortak yardımcılar ----------
export function glowSprite(color = '#ffffff', size = 1) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(c);
  const m = new THREE.SpriteMaterial({ map: tex, color, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
  const s = new THREE.Sprite(m); s.scale.setScalar(size);
  return s;
}

// Basit kamera hareketi: from->to arasında, ease ile
export function dolly(camera, t, dur, from, to, lookFrom, lookTo, ease = easeInOutCubic) {
  const k = ease(clamp(t / dur));
  camera.position.set(lerp(from[0], to[0], k), lerp(from[1], to[1], k), lerp(from[2], to[2], k));
  const lf = lookFrom, lt = lookTo || lookFrom;
  camera.lookAt(lerp(lf[0], lt[0], k), lerp(lf[1], lt[1], k), lerp(lf[2], lt[2], k));
}

// Kamera sarsıntısı (vurgu anlarında)
export function shake(camera, t, at, strength = 0.06, dur = 0.35) {
  const k = prog(t, at, dur);
  if (k <= 0 || k >= 1) return;
  const a = (1 - k) * strength;
  camera.position.x += Math.sin(t * 91) * a;
  camera.position.y += Math.cos(t * 77) * a;
}

// Dünya koordinatını ekran pikseline çevir
const _v = new THREE.Vector3();
export function toScreen(obj3dOrVec, camera, W, H) {
  if (obj3dOrVec.isObject3D) obj3dOrVec.getWorldPosition(_v); else _v.copy(obj3dOrVec);
  _v.project(camera);
  return { x: (_v.x * 0.5 + 0.5) * W, y: (-_v.y * 0.5 + 0.5) * H, behind: _v.z > 1 };
}
