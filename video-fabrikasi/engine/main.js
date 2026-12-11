// Video Fabrikası — render orkestrasyonu (tarayıcı tarafı)
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { loadFonts, clamp } from './core.js';
import { SCENES } from './scenes.js';
import { Overlay } from './overlay.js';

const TRANS = 0.5; // geçiş süresi (sn)

const TransitionShader = {
  uniforms: { tA: { value: null }, tB: { value: null }, k: { value: 0 }, mode: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);} `,
  fragmentShader: `
    uniform sampler2D tA; uniform sampler2D tB; uniform float k; uniform float mode; varying vec2 vUv;
    vec4 zoomBlur(sampler2D t, vec2 uv, float s){
      vec4 c = vec4(0.0); vec2 d = (uv-0.5);
      for(int i=0;i<8;i++){ float f = 1.0 - s*float(i)/8.0; c += texture2D(t, d*f+0.5); }
      return c/8.0;
    }
    void main(){
      if(k <= 0.0){ gl_FragColor = texture2D(tA, vUv); return; }
      float e = k*k*(3.0-2.0*k);
      vec2 uvA = (vUv-0.5)/(1.0+e*0.8)+0.5;
      vec2 uvB = (vUv-0.5)*(1.0+(1.0-e)*0.6)+0.5;
      float blur = sin(k*3.14159)*0.18;
      vec4 a = zoomBlur(tA, uvA, blur);
      vec4 b = zoomBlur(tB, uvB, blur);
      float m = smoothstep(0.35, 0.65, k);
      vec4 c = mix(a, b, m);
      float flash = exp(-pow((k-0.5)*7.0, 2.0));
      c.rgb += vec3(0.55,0.8,1.0)*flash*0.6;
      gl_FragColor = c;
    }`,
};

const FinalShader = {
  uniforms: { tDiffuse: { value: null }, time: { value: 0 }, res: { value: new THREE.Vector2() } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);} `,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform float time; uniform vec2 res; varying vec2 vUv;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + time*7.0)*43758.5453); }
    void main(){
      vec2 d = vUv-0.5; float r = length(d);
      float ca = 0.0025*r*r*4.0;
      vec3 c;
      c.r = texture2D(tDiffuse, vUv - d*ca).r;
      c.g = texture2D(tDiffuse, vUv).g;
      c.b = texture2D(tDiffuse, vUv + d*ca).b;
      c *= 1.0 - smoothstep(0.35, 0.95, r)*0.55;  // vinyet
      c += (hash(vUv*res) - 0.5)*0.035;           // film greni
      gl_FragColor = vec4(c, 1.0);
    }`,
};

class Factory {
  async init(tl) {
    this.tl = tl;
    const W = tl.width, H = tl.height;
    this.W = W; this.H = H;
    await loadFonts('../');
    await document.fonts.load('900 80px "Inter Display"');
    await document.fonts.load('800 80px "Inter Display"');
    const canvas = document.createElement('canvas');
    canvas.width = W; canvas.height = H;
    document.body.appendChild(canvas);
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    renderer.setPixelRatio(1); renderer.setSize(W, H, false);
    renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer = renderer;
    const ss = tl.supersample || 1;
    const mkRT = () => new THREE.WebGLRenderTarget(W * ss, H * ss, { type: THREE.HalfFloatType, samples: tl.msaa ?? 4 });
    this.rtA = mkRT(); this.rtB = mkRT();
    // post-processing zinciri
    const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }));
    composer.setPixelRatio(1); composer.setSize(W, H);
    this.trans = new ShaderPass(TransitionShader); this.trans.needsSwap = true;
    composer.addPass(this.trans);
    composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), tl.bloom ?? 0.55, 0.45, 0.78));
    composer.addPass(new OutputPass());
    this.final = new ShaderPass(FinalShader); this.final.uniforms.res.value.set(W, H);
    composer.addPass(this.final);
    this.composer = composer;
    // sahneleri kur
    this.scenes = tl.scenes.map((s, i) => {
      const f = SCENES[s.type] || SCENES.facts;
      const inst = f(s.params || {}, { dur: s.end - s.start, W, H, seed: i * 17 + 3 });
      inst.start = s.start; inst.end = s.end; inst.def = s;
      inst.scene.traverse(o => { if (o.isMesh && o.material && !o.material.transparent) o.receiveShadow = o.receiveShadow || false; });
      return inst;
    });
    this.overlay = new Overlay(W, H);
    this.out = document.createElement('canvas'); this.out.width = W; this.out.height = H;
    this.og = this.out.getContext('2d');
    // ses ipuçları (cue) listesi
    const cues = [];
    this.scenes.forEach((s, i) => {
      (s.cues || []).forEach(c => cues.push({ ...c, t: s.start + c.t, scene: i }));
      if (i > 0) cues.push({ t: s.start - TRANS / 2, type: 'transition', scene: i });
    });
    cues.sort((a, b) => a.t - b.t);
    return { cues: cues.filter(c => c.t >= 0 && c.t < tl.duration) };
  }

  renderScene(s, t, rt) {
    const lt = t - s.start;
    s.update(Math.max(0, lt));
    if (s.renderTo) s.renderTo(this.renderer, rt);
    else { this.renderer.setRenderTarget(rt); this.renderer.render(s.scene, s.camera); }
  }

  render(t, quality = 0.92) {
    const sc = this.scenes;
    let i = sc.findIndex(s => t >= s.start && t < s.end);
    if (i < 0) i = t < 0 ? 0 : sc.length - 1;
    const cur = sc[i];
    // geçiş penceresi
    let A = cur, B = null, k = 0;
    const next = sc[i + 1], prev = sc[i - 1];
    if (next && t > cur.end - TRANS / 2) { A = cur; B = next; k = (t - (cur.end - TRANS / 2)) / TRANS; }
    else if (prev && t < cur.start + TRANS / 2) { A = prev; B = cur; k = (t - (cur.start - TRANS / 2)) / TRANS; }
    this.renderScene(A, t, this.rtA);
    if (B) this.renderScene(B, t, this.rtB);
    this.renderer.setRenderTarget(null);
    this.trans.uniforms.tA.value = this.rtA.texture;
    this.trans.uniforms.tB.value = (B ? this.rtB : this.rtA).texture;
    this.trans.uniforms.k.value = B ? clamp(k) : 0;
    this.final.uniforms.time.value = t;
    this.composer.render();
    // 2D katman
    const ov = this.overlay; ov.clear();
    const dom = B ? (k < 0.5 ? A : B) : A;
    if (dom.draw) {
      const g = ov.g; g.save();
      if (B) g.globalAlpha = Math.abs(k - 0.5) * 2;
      dom.draw(ov, Math.max(0, t - dom.start));
      g.restore();
    }
    ov.progress(t / this.tl.duration);
    if (this.tl.brand) {
      const g = ov.g; g.save(); g.font = `800 ${34 * ov.u}px "Inter Display"`; g.fillStyle = 'rgba(255,255,255,0.55)'; g.textAlign = 'center';
      g.fillText(this.tl.brand, ov.W / 2, 160 * ov.u); g.restore();
    }
    ov.captions(this.tl.captions || [], t);
    this.og.drawImage(this.renderer.domElement, 0, 0);
    this.og.drawImage(ov.canvas, 0, 0);
    return this.out.toDataURL('image/jpeg', quality);
  }
}

window.FACTORY = new Factory();
window.FACTORY_READY = true;
