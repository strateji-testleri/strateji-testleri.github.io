// Sahne kütüphanesi. Her sahne: build(p, ctx) -> { scene, camera, update(t), draw(ov, t), cues, renderTo? }
// p: senaryodaki parametreler, ctx: { dur, W, H, seed }
import * as THREE from 'three';
import {
  Text3D, rng, clamp, lerp, prog, smooth, easeOutCubic, easeInOutCubic, easeOutBack, easeOutExpo,
  dolly, shake, toScreen, glowSprite, CSS, PALETTE,
} from './core.js';
import { skyDome, lightRig, dust, rain, wetGround, city, streetLamp, Runner, buildEnv } from './env.js';

const cam = (ctx, fov = 40) => new THREE.PerspectiveCamera(fov, ctx.W / ctx.H, 0.05, 400);

// Başlık satırları için renk düzeni
const TITLE_COLORS = [
  { face: '#ffffff', side: '#1b6bff' },
  { face: '#ffd23f', side: '#c2410c' },
  { face: '#38e1ff', side: '#0e4f8a' },
];

// =====================================================================
// HOOK: büyük 3D başlık + isteğe bağlı karakter + ortam
// p: { title, subtitle, env, character: 'idle'|'walk'|'run'|null, header }
// =====================================================================
function hook(p, ctx) {
  const scene = new THREE.Scene();
  const updEnv = buildEnv(scene, p.env || 'abstract', ctx.seed);
  lightRig(scene);
  const camera = cam(ctx);
  const title = new Text3D(p.title || 'BAŞLIK', { size: 0.62, maxWidth: 3.3, colors: TITLE_COLORS, depth: 0.22, bevel: 0.025 });
  title.position.set(0, p.character ? 3.35 : 2.2, 0.3);
  scene.add(title);
  let runner = null;
  if (p.character) {
    runner = new Runner(); runner.position.set(0, 0, 0); runner.rotation.y = 0.35;
    scene.add(runner);
  }
  // başlık arkası ışık halkası
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1.9, 0.025, 8, 96), new THREE.MeshBasicMaterial({ color: CSS.cyan, transparent: true, opacity: 0.9 }));
  ring.position.copy(title.position).add(new THREE.Vector3(0, 0, -0.6));
  scene.add(ring);
  const glow = glowSprite('#3a7bff', 6); glow.position.copy(ring.position).add(new THREE.Vector3(0, 0, -0.4)); scene.add(glow);
  const landT = 0.25 + title.letters.length * 0.035 + 0.45;
  const cues = [{ t: 0.0, type: 'riser', dur: 0.4 }, { t: 0.2, type: 'whoosh' }, { t: landT - 0.1, type: 'impact' }];
  return {
    scene, camera, cues,
    update(t) {
      updEnv(t);
      const look = p.character ? [0, 2.0, 0] : [0, 2.2, 0];
      dolly(camera, t, ctx.dur, [0.9, 1.0, 11.5], [0.0, 1.8, 8.2], look, look);
      shake(camera, t, landT - 0.1, 0.08);
      title.animateIn(t, 0.25, 0.035, 0.55, 'flip');
      title.wobble(t, 0.02);
      title.rotation.y = Math.sin(t * 0.6) * 0.12;
      const rk = easeOutExpo(prog(t, landT - 0.15, 0.6));
      ring.scale.setScalar(Math.max(0.001, rk)); ring.rotation.z = t * 0.3; ring.material.opacity = 0.9 * rk;
      glow.material.opacity = 0.5 * rk;
      if (runner) {
        const mode = p.character;
        if (mode === 'idle') { runner.pose(t * 1.5, 0, 0.92); runner.chest.rotation.x = -0.35 * smooth(prog(t, 0.6, 0.8)); }
        else { runner.pose(t * (mode === 'run' ? 11 : 5.5), mode === 'run' ? 1 : 0); }
        runner.setWet(0.1 + t * 0.05);
      }
    },
    draw(ov, t) {
      if (p.subtitle) ov.chip(p.subtitle, ov.W / 2, ov.H * 0.465, { a: prog(t, landT, 0.4), size: 46, border: CSS.yellow });
      if (p.header) ov.header(p.header, prog(t, 0.1, 0.5));
    },
  };
}

// =====================================================================
// YARIŞ: Bölünmüş ekran — üstte yürüyen, altta koşan. Damla sayaçları.
// p: { distance, walkSpeed, runSpeed, topRate, frontRate, labels:[üst, alt] }
// =====================================================================
function rainRace(p, ctx) {
  const D = p.distance || 50, vw = p.walkSpeed || 1.5, vr = p.runSpeed || 5;
  const kt = p.topRate || 60, kf = p.frontRate || 30;
  const simEnd = D / vw; // yürüyenin bitirme süresi
  const t0 = 0.5, t1 = ctx.dur - 1.6; // sahne içinde simülasyon aralığı
  const simT = (t) => clamp((t - t0) / (t1 - t0)) * simEnd;
  const lanes = [];
  const mk = (run, seed) => {
    const scene = new THREE.Scene();
    scene.add(skyDome('#0d1a33', '#02050c', '#1d4a7a'));
    scene.fog = new THREE.FogExp2('#02050c', 0.03);
    lightRig(scene, { shadow: true });
    const c = city({ seed: seed, width: 140 }); c.position.x = 50; scene.add(c);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(200, 30), new THREE.MeshStandardMaterial({ color: '#0a0f1c', roughness: 0.2, metalness: 0.6 }));
    ground.rotation.x = -Math.PI / 2; ground.position.x = 40; ground.receiveShadow = true; scene.add(ground);
    // şerit çizgileri ve mesafe direkleri
    const stripe = new THREE.InstancedMesh(new THREE.BoxGeometry(1.0, 0.01, 0.08), new THREE.MeshBasicMaterial({ color: '#6b7fa8' }), 60);
    const m4 = new THREE.Matrix4();
    for (let i = 0; i < 60; i++) { m4.makeTranslation(i * 2 - 10, 0.005, 1.2); stripe.setMatrixAt(i, m4); }
    scene.add(stripe);
    for (let x = 0; x <= D; x += 10) {
      const post = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.8, 0.06), new THREE.MeshStandardMaterial({ color: '#38e1ff', emissive: '#38e1ff', emissiveIntensity: 1.5 }));
      post.position.set(x, 0.4, -1.2); scene.add(post);
    }
    for (let i = 0; i < 8; i++) scene.add(streetLamp(i * 9 - 4, -3));
    // bitiş çizgisi
    const fin = new THREE.Group();
    const chk = document.createElement('canvas'); chk.width = 64; chk.height = 256; const g = chk.getContext('2d');
    for (let y = 0; y < 16; y++) for (let x = 0; x < 4; x++) { g.fillStyle = (x + y) % 2 ? '#111' : '#fff'; g.fillRect(x * 16, y * 16, 16, 16); }
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 3.5), new THREE.MeshStandardMaterial({ map: new THREE.CanvasTexture(chk) }));
    fl.rotation.x = -Math.PI / 2; fl.position.set(D, 0.01, 0); fin.add(fl);
    const pl = new THREE.Mesh(new THREE.BoxGeometry(0.08, 2.6, 0.08), new THREE.MeshStandardMaterial({ color: '#ffd23f', emissive: '#ffd23f', emissiveIntensity: 0.25 }));
    pl.position.set(D, 1.3, -1.6); fin.add(pl);
    const banner = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.3, 1.8), new THREE.MeshStandardMaterial({ color: '#ffd23f', emissive: '#ffd23f', emissiveIntensity: 0.2 }));
    banner.position.set(D, 2.45, -0.75); fin.add(banner);
    scene.add(fin);
    const rn = new Runner({ accent: run ? CSS.yellow : CSS.cyan }); rn.rotation.y = Math.PI / 2; scene.add(rn);
    const rr = rain({ count: 1400, area: [14, 10, 8], center: [0, 4, -1.5], seed: seed + 1 }); scene.add(rr);
    const camera = new THREE.PerspectiveCamera(36, ctx.W / (ctx.H / 2), 0.05, 400);
    return { scene, camera, rn, rr, run, v: run ? vr : vw };
  };
  lanes.push(mk(false, 31), mk(true, 47));
  const finishRunT = t0 + (D / vr) / simEnd * (t1 - t0);
  const cues = [{ t: 0.3, type: 'whoosh' }, { t: t0, type: 'blip' }, { t: finishRunT, type: 'impact' }, { t: t1, type: 'impact' },
    { t: t1 + 0.35, type: 'ding' }];
  const state = lanes.map(() => ({ x: 0, drops: 0, done: false }));
  const rt = { scissor: new THREE.Vector4() };
  return {
    scene: lanes[0].scene, camera: lanes[0].camera, cues,
    update(t) {
      const st = simT(t);
      lanes.forEach((L, i) => {
        const tt = Math.min(st, D / L.v);
        const x = L.v * tt;
        const moving = st < D / L.v;
        L.rn.position.set(x, 0, 0);
        const phase = x / (L.run ? 1.9 : 0.75) * Math.PI;
        L.rn.pose(moving ? phase : t * 2, L.run ? 1 : 0, moving ? 0 : 0.9);
        const drops = kt * tt + kf * x;
        state[i] = { x, drops, done: !moving, tt };
        L.rn.setWet(drops / 4000);
        L.rr.userData.params.center[0] = x + 1;
        L.rr.userData.update(t);
        const cx = x + 0.6;
        L.camera.position.set(cx - 1.2, 1.55, 5.2);
        L.camera.lookAt(cx + 0.4, 0.95, 0);
      });
    },
    renderTo(renderer, target) {
      const W = target.width, H = target.height;
      target.scissorTest = true;
      lanes.forEach((L, i) => {
        const y = i === 0 ? H / 2 : 0; // üst = yürüyen
        target.viewport.set(0, y, W, H / 2); target.scissor.set(0, y, W, H / 2);
        renderer.setRenderTarget(target);
        renderer.render(L.scene, L.camera);
      });
      target.viewport.set(0, 0, W, H); target.scissor.set(0, 0, W, H); target.scissorTest = false;
    },
    draw(ov, t) {
      const u = ov.u;
      // ayırıcı çizgi
      const g = ov.g; g.save(); g.fillStyle = '#ffffff'; g.fillRect(0, ov.H / 2 - 3 * u, ov.W, 6 * u); g.restore();
      const labels = p.labels || ['YÜRÜYEN', 'KOŞAN'];
      const cols = [CSS.cyan, CSS.yellow];
      lanes.forEach((L, i) => {
        const top = i === 0 ? 0 : ov.H / 2;
        const a = prog(t, 0.2 + i * 0.15, 0.4);
        ov.chip(labels[i], 220 * u, top + 210 * u, { a, size: 46, border: cols[i] });
        ov.chip(`${state[i].x.toFixed(0)} m`, ov.W - 170 * u, top + 210 * u, { a, size: 40, border: null, bg: 'rgba(0,0,0,0.5)' });
        const showFinal = t > t1 + 0.3;
        ov.counter(state[i].drops, ov.W / 2, top + ov.H / 2 - 150 * u, { a: prog(t, 0.5, 0.4), color: cols[i], size: showFinal ? 64 : 54, label: 'ÇARPAN DAMLA' });
        if (state[i].done) ov.chip(`${state[i].tt.toFixed(0)} saniye`, ov.W - 210 * u, top + 320 * u, { a: prog(t, i ? finishRunT : t1, 0.3), size: 40, border: CSS.green });
      });
    },
  };
}

// =====================================================================
// FİZİK: kutu-beden modeli. focus: 'both' | 'front' | 'top'
// =====================================================================
function rainPhysics(p, ctx) {
  const focus = p.focus || 'both';
  const scene = new THREE.Scene();
  scene.add(skyDome('#0b1838', '#02040b', '#1d3f7a'));
  scene.fog = new THREE.FogExp2('#02040b', 0.03);
  lightRig(scene, { keyI: 1.8 });
  const grid = new THREE.GridHelper(60, 60, '#1d4a7a', '#1d4a7a'); grid.material.transparent = true; grid.material.opacity = 0.35; scene.add(grid);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({ color: '#04060d', roughness: 0.3, metalness: 0.6 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.01; floor.receiveShadow = true; scene.add(floor);
  const rr = rain({ count: 2200, area: [12, 9, 9], center: [0, 4.5, -1.5], seed: 9, opacity: 0.6 }); scene.add(rr);
  const updDust = dust(150, [14, 8, 10], '#38e1ff', 0.05, 4); scene.add(updDust);

  // beden kutusu
  const bw = 0.5, bh = 1.8, bd = 0.32;
  const mkBody = (z, accent) => {
    const g = new THREE.Group();
    const glass = new THREE.Mesh(new THREE.BoxGeometry(bd, bh, bw), new THREE.MeshPhysicalMaterial({ color: '#cfe6ff', transparent: true, opacity: 0.28, roughness: 0.1, metalness: 0, clearcoat: 1 }));
    glass.position.y = bh / 2; g.add(glass);
    const edges = new THREE.LineSegments(new THREE.EdgesGeometry(glass.geometry), new THREE.LineBasicMaterial({ color: '#ffffff' }));
    edges.position.y = bh / 2; g.add(edges);
    const topF = new THREE.Mesh(new THREE.PlaneGeometry(bd, bw), new THREE.MeshBasicMaterial({ color: CSS.cyan, transparent: true, opacity: 0.9, side: THREE.DoubleSide }));
    topF.rotation.x = -Math.PI / 2; topF.position.y = bh + 0.005; g.add(topF);
    const frontF = new THREE.Mesh(new THREE.PlaneGeometry(bw, bh), new THREE.MeshBasicMaterial({ color: CSS.yellow, transparent: true, opacity: 0.85, side: THREE.DoubleSide }));
    frontF.rotation.y = Math.PI / 2; frontF.position.set(bd / 2 + 0.005, bh / 2, 0); g.add(frontF);
    const topGlow = glowSprite(CSS.cyan, 0.8); topGlow.position.y = bh + 0.1; g.add(topGlow);
    const frontGlow = glowSprite(CSS.yellow, 1.0); frontGlow.position.set(bd / 2 + 0.1, bh / 2, 0); g.add(frontGlow);
    // üstte biriken su sütunu
    const col = new THREE.Mesh(new THREE.BoxGeometry(bd * 0.9, 1, bw * 0.9), new THREE.MeshPhysicalMaterial({ color: CSS.cyan, transparent: true, opacity: 0.75, roughness: 0.05, emissive: CSS.cyan, emissiveIntensity: 0.35 }));
    col.position.y = bh; col.scale.y = 0.001; g.add(col);
    // süpürülen tünel (önden çarpan damlaların hacmi)
    const tunnel = new THREE.Mesh(new THREE.BoxGeometry(1, bh, bw), new THREE.MeshBasicMaterial({ color: CSS.yellow, transparent: true, opacity: 0.11, depthWrite: false }));
    tunnel.position.y = bh / 2; g.add(tunnel); tunnel.visible = false;
    const tEdges = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1, bh, bw)), new THREE.LineBasicMaterial({ color: CSS.yellow, transparent: true, opacity: 0.8 }));
    tEdges.position.y = bh / 2; g.add(tEdges); tEdges.visible = false;
    g.position.z = z;
    scene.add(g);
    return { g, topF, frontF, topGlow, frontGlow, col, tunnel, tEdges };
  };
  const bodies = focus === 'both' ? [mkBody(0)] : [mkBody(-1.1), mkBody(1.1)];
  const camera = cam(ctx, 42);
  const L = 2.6; // yol uzunluğu
  const cues = [{ t: 0.15, type: 'whoosh' }];
  if (focus === 'both') { cues.push({ t: 0.9, type: 'pop' }, { t: 2.2, type: 'pop' }); }
  else { cues.push({ t: 0.6, type: 'riser', dur: 1.2 }, { t: 2.2, type: 'blip' }, { t: ctx.dur - 1.6, type: 'impact' }); }
  const state = { pos: [0, 0], time: [0, 0] };
  return {
    scene, camera, cues,
    update(t) {
      rr.userData.update(t); updDust.userData.update(t);
      const pulse = 0.6 + 0.4 * Math.sin(t * 6);
      if (focus === 'both') {
        const b = bodies[0];
        const bx = -0.2 + t * 0.12;
        b.g.position.x = bx;
        const k = easeInOutCubic(clamp(t / ctx.dur));
        camera.position.set(bx + lerp(2.6, 1.9, k), lerp(2.9, 2.4, k), lerp(6.6, 5.6, k));
        camera.lookAt(bx + 0.1, 1.05, 0);
        const kTop = prog(t, 0.8, 0.5), kFront = prog(t, 2.1, 0.5);
        b.topF.material.opacity = 0.25 + 0.7 * kTop * pulse; b.topGlow.material.opacity = kTop * pulse;
        b.frontF.material.opacity = 0.2 + 0.7 * kFront * pulse; b.frontGlow.material.opacity = kFront * pulse;
      } else {
        // iki kutu: üstteki yavaş (yürüyen), alttaki hızlı (koşan)
        const speeds = [1, 3.2];
        const tStart = 0.8, span = ctx.dur - 2.2;
        bodies.forEach((b, i) => {
          const tt = clamp(t - tStart, 0, span);
          const x = Math.min(L, speeds[i] * tt * (L / (speeds[0] * span)));
          state.pos[i] = x; state.time[i] = x >= L ? state.time[i] : tt;
          b.g.position.x = x - L / 2;
          if (focus === 'front') {
            b.tunnel.visible = b.tEdges.visible = x > 0.02;
            b.tunnel.scale.x = Math.max(0.001, x); b.tunnel.position.x = -x / 2 - bd / 2 + 0.02;
            b.tEdges.scale.x = b.tunnel.scale.x; b.tEdges.position.x = b.tunnel.position.x;
            b.frontF.material.opacity = 0.5 + 0.45 * pulse; b.frontGlow.material.opacity = pulse;
            b.topF.material.opacity = 0.15; b.topGlow.material.opacity = 0;
          } else {
            const h = state.time[i] * 0.22;
            b.col.scale.y = Math.max(0.001, h); b.col.position.y = bh + h / 2;
            b.topF.material.opacity = 0.5 + 0.45 * pulse; b.topGlow.material.opacity = pulse;
            b.frontF.material.opacity = 0.15; b.frontGlow.material.opacity = 0;
          }
        });
        dolly(camera, t, ctx.dur, [0.3, 8.6, 9.6], [0.0, 7.8, 8.6], [0, 1.2, 0.3], [0, 1.2, 0.3]);
      }
    },
    draw(ov, t) {
      const u = ov.u;
      if (focus === 'both') {
        const b = bodies[0];
        const pt = toScreen(new THREE.Vector3(b.g.position.x, bh + 0.15, 0), camera, ov.W, ov.H);
        const pf = toScreen(new THREE.Vector3(b.g.position.x + bd / 2 + 0.05, bh * 0.55, 0), camera, ov.W, ov.H);
        ov.arrow(pt.x - 260 * u, pt.y - 200 * u, pt.x - 40 * u, pt.y - 20 * u, { color: CSS.cyan, a: prog(t, 0.9, 0.4) });
        ov.chip(p.topLabel || 'ÜSTTEN', pt.x - 300 * u, pt.y - 240 * u, { a: prog(t, 0.9, 0.4), border: CSS.cyan, size: 50 });
        ov.arrow(pf.x + 280 * u, pf.y + 120 * u, pf.x + 40 * u, pf.y + 10 * u, { color: CSS.yellow, a: prog(t, 2.2, 0.4) });
        ov.chip(p.frontLabel || 'ÖNDEN', pf.x + 250 * u, pf.y + 190 * u, { a: prog(t, 2.2, 0.4), border: CSS.yellow, size: 50 });
      } else {
        const labels = p.labels || ['YAVAŞ', 'HIZLI'];
        bodies.forEach((b, i) => {
          const s = toScreen(new THREE.Vector3(b.g.position.x, bh + (focus === 'top' ? state.time[i] * 0.22 : 0) + 0.45, b.g.position.z), camera, ov.W, ov.H);
          ov.chip(labels[i], s.x, s.y - 20 * u, { a: prog(t, 0.4 + i * 0.15, 0.4), size: 40, border: i ? CSS.yellow : CSS.cyan });
        });
        if (p.caption) ov.chip(p.caption, ov.W / 2, ov.H * 0.53, { a: prog(t, ctx.dur - 1.6, 0.4), size: 50, border: focus === 'front' ? CSS.yellow : CSS.cyan, color: focus === 'front' ? CSS.yellow : CSS.cyan });
      }
      if (p.header) ov.header(p.header, prog(t, 0.1, 0.5), focus === 'top' ? CSS.cyan : CSS.yellow);
    },
  };
}

// =====================================================================
// GRAFİK: hız - ıslanma (yığılmış 3D çubuklar + eğri)
// =====================================================================
function rainGraph(p, ctx) {
  const scene = new THREE.Scene();
  scene.add(skyDome('#0c1736', '#02040b', '#203f8a'));
  lightRig(scene, { keyI: 2.2 });
  const g = new THREE.Group(); scene.add(g);
  const speeds = p.speeds || [1, 2, 3, 4, 5, 6, 7, 8];
  const front = 1.0, topK = 2.4;
  const n = speeds.length, gap = 0.42, w = 0.3;
  const x0 = -((n - 1) * gap) / 2;
  const bars = [];
  const mFront = new THREE.MeshStandardMaterial({ color: CSS.yellow, emissive: CSS.yellow, emissiveIntensity: 0.25, roughness: 0.35 });
  const mTop = new THREE.MeshStandardMaterial({ color: CSS.cyan, emissive: CSS.cyan, emissiveIntensity: 0.3, roughness: 0.35 });
  speeds.forEach((v, i) => {
    const hf = front, ht = topK / v;
    const bf = new THREE.Mesh(new THREE.BoxGeometry(w, 1, w), mFront); bf.castShadow = true;
    const bt = new THREE.Mesh(new THREE.BoxGeometry(w, 1, w), mTop); bt.castShadow = true;
    g.add(bf, bt);
    bars.push({ bf, bt, hf, ht, x: x0 + i * gap, v });
  });
  // eksenler
  const axM = new THREE.MeshBasicMaterial({ color: '#ffffff' });
  const ax = new THREE.Mesh(new THREE.BoxGeometry(n * gap + 0.3, 0.025, 0.025), axM); ax.position.set(0, 0, 0.3); g.add(ax);
  const ay = new THREE.Mesh(new THREE.BoxGeometry(0.025, 3.8, 0.025), axM); ay.position.set(x0 - 0.35, 1.9, 0.3); g.add(ay);
  // eğri (toplam)
  const pts = []; for (let k = 0; k <= 60; k++) { const v = lerp(speeds[0], speeds[n - 1], k / 60); pts.push(new THREE.Vector3(x0 + (v - speeds[0]) / (speeds[1] - speeds[0]) * gap, front + topK / v + 0.12, 0)); }
  const curve = new THREE.CatmullRomCurve3(pts);
  const tubeGeo = new THREE.TubeGeometry(curve, 120, 0.03, 8, false);
  const tube = new THREE.Mesh(tubeGeo, new THREE.MeshBasicMaterial({ color: '#ffffff' })); g.add(tube);
  const marker = new THREE.Mesh(new THREE.SphereGeometry(0.09, 20, 14), new THREE.MeshBasicMaterial({ color: CSS.pink })); g.add(marker);
  const mg = glowSprite(CSS.pink, 1.0); marker.add(mg);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({ color: '#05070f', roughness: 0.35, metalness: 0.5 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
  const dd = dust(200, [10, 8, 8], '#38e1ff', 0.05, 2); scene.add(dd);
  g.position.set(0, 0.2, 0);
  const camera = cam(ctx, 40);
  const barStart = 0.5, barStag = 0.17;
  const curveT = barStart + n * barStag + 0.5;
  const cues = [{ t: 0.1, type: 'whoosh' }];
  bars.forEach((b, i) => cues.push({ t: barStart + i * barStag, type: 'pop', pitch: 1 + i * 0.08 }));
  cues.push({ t: curveT, type: 'riser', dur: 1.2 }, { t: curveT + 1.3, type: 'ding' });
  return {
    scene, camera, cues,
    update(t) {
      dd.userData.update(t);
      dolly(camera, t, ctx.dur, [-0.8, 2.3, 10.6], [0.8, 2.1, 9.8], [0, 1.45, 0], [0, 1.45, 0]);
      bars.forEach((b, i) => {
        const k = easeOutBack(prog(t, barStart + i * barStag, 0.5), 1.5);
        const hf = Math.max(0.001, b.hf * k), ht = Math.max(0.001, b.ht * k);
        b.bf.scale.y = hf; b.bf.position.set(b.x, hf / 2, 0);
        b.bt.scale.y = ht; b.bt.position.set(b.x, hf + ht / 2, 0);
      });
      const ck = prog(t, curveT, 0.8);
      tube.geometry.setDrawRange(0, Math.floor(tubeGeo.index.count * ck / 3) * 3);
      const mk = easeInOutCubic(prog(t, curveT + 0.2, ctx.dur - curveT - 1.0));
      marker.visible = ck > 0.05;
      marker.position.copy(curve.getPointAt(clamp(mk, 0, 1)));
    },
    draw(ov, t) {
      const u = ov.u;
      const a = prog(t, 0.3, 0.4);
      const o = toScreen(new THREE.Vector3(x0 - 0.35, 3.9, 0.3).add(g.position), camera, ov.W, ov.H);
      ov.chip(p.yLabel || 'ISLANMA', o.x + 60 * u, o.y - 30 * u, { a, size: 38, border: null, bg: 'rgba(0,0,0,0.55)' });
      // lejant
      const la = prog(t, 1.0, 0.4);
      ov.chip(p.topLabel || 'Üstten (süreye bağlı)', ov.W / 2, 380 * u, { a: la, size: 40, border: CSS.cyan, color: CSS.cyan });
      ov.chip(p.frontLabel || 'Önden (hep aynı)', ov.W / 2, 470 * u, { a: prog(t, 1.25, 0.4), size: 38, border: CSS.yellow, color: CSS.yellow });
      const m = toScreen(marker, camera, ov.W, ov.H);
      if (marker.visible) ov.chip(marker.position.x < 0 ? (p.walkTag || 'YÜRÜ') : (p.runTag || 'KOŞ!'), m.x, m.y - 90 * u, { a: prog(t, curveT + 0.2, 0.3), size: 44, border: CSS.pink });
      if (p.header) ov.header(p.header, prog(t, 0.1, 0.5));
    },
  };
}

// =====================================================================
// RÜZGÂR: arkadan rüzgâr; koşucu rüzgâr hızına ulaşınca yağmur dikey görünür
// =====================================================================
function rainWind(p, ctx) {
  const scene = new THREE.Scene();
  scene.add(skyDome('#0d1a33', '#02050c', '#1d4a7a'));
  scene.fog = new THREE.FogExp2('#02050c', 0.03);
  lightRig(scene);
  const c = city({ seed: 5, width: 160 }); c.position.x = 50; scene.add(c);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(240, 30), new THREE.MeshStandardMaterial({ color: '#0a0f1c', roughness: 0.2, metalness: 0.6 }));
  ground.rotation.x = -Math.PI / 2; ground.position.x = 60; ground.receiveShadow = true; scene.add(ground);
  for (let i = 0; i < 14; i++) scene.add(streetLamp(i * 8 - 4, -3));
  const stripe = new THREE.InstancedMesh(new THREE.BoxGeometry(1.0, 0.01, 0.08), new THREE.MeshBasicMaterial({ color: '#6b7fa8' }), 90);
  const m4 = new THREE.Matrix4(); for (let i = 0; i < 90; i++) { m4.makeTranslation(i * 2 - 10, 0.005, 1.2); stripe.setMatrixAt(i, m4); } scene.add(stripe);
  const rn = new Runner({ accent: CSS.yellow }); rn.rotation.y = Math.PI / 2; scene.add(rn);
  const wind = p.wind || 4;
  const rr = rain({ count: 2000, area: [16, 10, 10], center: [0, 4, 0], seed: 12, wind, speed: 8 }); scene.add(rr);
  const camera = cam(ctx, 40);
  const tMatch = ctx.dur * 0.45;
  const cues = [{ t: 0.1, type: 'wind', dur: ctx.dur }, { t: tMatch, type: 'riser', dur: 0.8 }, { t: tMatch + 0.8, type: 'ding' }];
  let x = 0, v = 0, lastT = 0;
  const speedAt = (t) => lerp(1.2, wind, smooth(prog(t, tMatch - 0.4, 1.2)));
  return {
    scene, camera, cues,
    update(t) {
      // konumu analitik olarak hesapla (deterministik)
      const steps = 80; x = 0;
      for (let i = 0; i < steps; i++) x += speedAt((i + 0.5) / steps * t) * (t / steps);
      v = speedAt(t);
      rn.position.set(x, 0, 0);
      rn.pose(x / lerp(0.75, 1.9, clamp((v - 1.2) / (wind - 1.2))) * Math.PI, clamp((v - 1.2) / (wind - 1.2)));
      rn.setWet(0.4 - 0.2 * clamp((v - 1.2) / (wind - 1.2)));
      rr.userData.params.center[0] = x + 1;
      rr.userData.update(t);
      // kamera koşucuyla aynı hızda: rüzgâra eşitlenince damlalar dikey görünür
      camera.position.set(x - 0.4, 1.6, 6.4);
      camera.lookAt(x + 0.5, 1.4, 0);
    },
    draw(ov, t) {
      const u = ov.u;
      const ra = prog(t, 0.3, 0.6);
      ov.arrow(140 * u, ov.H * 0.36, 520 * u, ov.H * 0.36, { a: ra, color: CSS.cyan, width: 14 });
      ov.chip(p.windLabel || 'RÜZGÂR', 330 * u, ov.H * 0.36 - 90 * u, { a: ra, size: 44, border: CSS.cyan });
      ov.arrow(ov.W - 520 * u, ov.H * 0.43, ov.W - 140 * u, ov.H * 0.43, { a: prog(t, 0.8, 0.6), color: CSS.yellow, width: 14 });
      ov.chip(`${p.runLabel || 'SEN'}: ${(v * 3.6).toFixed(0)} km/sa`, ov.W - 330 * u, ov.H * 0.43 + 90 * u, { a: prog(t, 0.8, 0.4), size: 42, border: CSS.yellow });
      if (p.caption) ov.chip(p.caption, ov.W / 2, ov.H * 0.56, { a: prog(t, tMatch + 0.8, 0.4), size: 48, border: CSS.green, color: CSS.green });
      if (p.header) ov.header(p.header, prog(t, 0.1, 0.5));
    },
  };
}

// =====================================================================
// VERSUS: iki değer, iki 3D sütun
// p: { left:{label,value,display}, right:{...}, header, env }
// =====================================================================
function versus(p, ctx) {
  const scene = new THREE.Scene();
  const updEnv = buildEnv(scene, p.env || 'abstract', ctx.seed);
  lightRig(scene);
  const L = p.left || { label: 'A', value: 100 }, R = p.right || { label: 'B', value: 60 };
  const maxV = Math.max(L.value, R.value);
  const mk = (x, color, side) => {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 1, 48), new THREE.MeshPhysicalMaterial({ color, emissive: color, emissiveIntensity: 0.25, roughness: 0.2, clearcoat: 1 }));
    m.castShadow = true; m.position.x = x; scene.add(m);
    const cap = new THREE.Mesh(new THREE.TorusGeometry(0.58, 0.035, 8, 64), new THREE.MeshBasicMaterial({ color: '#ffffff' })); cap.rotation.x = Math.PI / 2; m.add(cap);
    return m;
  };
  const a = mk(-0.75, L.color || CSS.cyan), b = mk(0.75, R.color || CSS.yellow);
  const vs = new Text3D('VS', { size: 0.42, colors: [{ face: '#ffffff', side: '#ff4f8b' }] });
  vs.position.set(0, 3.0, 1.2); scene.add(vs);
  const camera = cam(ctx, 40);
  const H = 3.0;
  const cues = [{ t: 0.1, type: 'whoosh' }, { t: 0.5, type: 'riser', dur: 1.0 }, { t: 1.5, type: 'impact' }, { t: 2.1, type: 'impact' }];
  const vals = [0, 0];
  return {
    scene, camera, cues,
    update(t) {
      updEnv(t);
      dolly(camera, t, ctx.dur, [0, 2.0, 9.5], [0, 2.3, 8.2], [0, 1.6, 0], [0, 1.7, 0]);
      shake(camera, t, 1.5, 0.06); shake(camera, t, 2.1, 0.06);
      const ka = easeOutBack(prog(t, 0.5, 1.0), 1.2), kb = easeOutBack(prog(t, 1.1, 1.0), 1.2);
      vals[0] = L.value * clamp(ka, 0, 1.2); vals[1] = R.value * clamp(kb, 0, 1.2);
      const ha = Math.max(0.001, H * L.value / maxV * ka), hb = Math.max(0.001, H * R.value / maxV * kb);
      a.scale.y = ha; a.position.y = ha / 2 - 0.2; b.scale.y = hb; b.position.y = hb / 2 - 0.2;
      a.children[0].scale.set(1, 1 / ha, 1); a.children[0].position.y = 0.5; b.children[0].scale.set(1, 1 / hb, 1); b.children[0].position.y = 0.5;
      vs.animateIn(t, 0.2, 0.08, 0.5, 'zoom'); vs.wobble(t, 0.03);
    },
    draw(ov, t) {
      const u = ov.u;
      const sa = toScreen(new THREE.Vector3(-0.75, a.scale.y - 0.2, 0), camera, ov.W, ov.H);
      const sb = toScreen(new THREE.Vector3(0.75, b.scale.y - 0.2, 0), camera, ov.W, ov.H);
      const fmt = (side, v) => side.display ? side.display.replace('{v}', Math.round(v)) : Math.round(v).toLocaleString('tr-TR');
      ov.bigText(fmt(L, Math.min(vals[0], L.value)), sa.x, sa.y - 70 * u, { a: prog(t, 0.6, 0.3), size: 84, color: L.color || CSS.cyan });
      ov.bigText(fmt(R, Math.min(vals[1], R.value)), sb.x, sb.y - 70 * u, { a: prog(t, 1.2, 0.3), size: 84, color: R.color || CSS.yellow });
      const base = toScreen(new THREE.Vector3(0, -0.2, 0.6), camera, ov.W, ov.H);
      ov.chip(L.label, sa.x, base.y + 70 * u, { a: prog(t, 0.4, 0.4), size: 42, border: L.color || CSS.cyan });
      ov.chip(R.label, sb.x, base.y + 70 * u, { a: prog(t, 1.0, 0.4), size: 42, border: R.color || CSS.yellow });
      if (p.header) ov.header(p.header, prog(t, 0.1, 0.5));
    },
  };
}

// =====================================================================
// BÜYÜK SAYI: 3D sayaç
// p: { value, prefix, suffix, decimals, label, env }
// =====================================================================
function bigNumber(p, ctx) {
  const scene = new THREE.Scene();
  const updEnv = buildEnv(scene, p.env || 'abstract', ctx.seed);
  lightRig(scene);
  const camera = cam(ctx, 40);
  const holder = new THREE.Group(); holder.position.set(0, 2.1, 0); scene.add(holder);
  let current = null, currentStr = '';
  const ring = new THREE.Mesh(new THREE.TorusGeometry(2.0, 0.03, 8, 120), new THREE.MeshBasicMaterial({ color: CSS.yellow })); ring.position.set(0, 2.1, -0.8); scene.add(ring);
  const ring2 = new THREE.Mesh(new THREE.TorusGeometry(2.25, 0.012, 8, 120), new THREE.MeshBasicMaterial({ color: CSS.cyan })); ring2.position.set(0, 2.1, -0.9); scene.add(ring2);
  const glow = glowSprite('#ffb02e', 7); glow.position.set(0, 2.1, -1.2); scene.add(glow);
  const countEnd = Math.min(2.0, ctx.dur * 0.5);
  const cues = [{ t: 0.05, type: 'riser', dur: countEnd }, { t: countEnd, type: 'impact', big: true }];
  for (let k = 0; k < 10; k++) cues.push({ t: 0.2 + (countEnd - 0.2) * Math.sqrt(k / 10), type: 'tick' });
  const dec = p.decimals || 0;
  return {
    scene, camera, cues,
    update(t) {
      updEnv(t);
      dolly(camera, t, ctx.dur, [0, 1.8, 10], [0, 2.1, 7.6], [0, 2.1, 0], [0, 2.1, 0], easeOutCubic);
      shake(camera, t, countEnd, 0.12, 0.45);
      const k = easeOutExpo(prog(t, 0.1, countEnd - 0.1));
      const v = (p.value || 0) * k;
      const str = (p.prefix || '') + v.toLocaleString('tr-TR', { minimumFractionDigits: dec, maximumFractionDigits: dec }) + (p.suffix || '');
      if (str !== currentStr) {
        if (current) holder.remove(current);
        current = new Text3D(str, { size: 1.25, maxWidth: 3.4, depth: 0.35, bevel: 0.03, colors: [{ face: '#ffd23f', side: '#c2410c' }] });
        holder.add(current); currentStr = str;
      }
      const pop = 1 + 0.25 * (1 - easeOutCubic(prog(t, countEnd, 0.4))) * (t > countEnd ? 1 : 0);
      holder.scale.setScalar(easeOutBack(prog(t, 0, 0.4)) * pop);
      holder.rotation.y = Math.sin(t * 0.8) * 0.15;
      const rk = easeOutExpo(prog(t, countEnd - 0.1, 0.6));
      ring.scale.setScalar(Math.max(0.001, rk)); ring2.scale.setScalar(Math.max(0.001, rk * 1.02));
      ring.rotation.z = t * 0.4; ring2.rotation.z = -t * 0.3;
      glow.material.opacity = 0.2 + 0.5 * rk;
    },
    draw(ov, t) {
      if (p.label) ov.chip(p.label, ov.W / 2, ov.H * 0.48, { a: prog(t, countEnd, 0.4), size: 52, border: CSS.yellow });
      if (p.header) ov.header(p.header, prog(t, 0.1, 0.5));
    },
  };
}

// =====================================================================
// ÇUBUK GRAFİK: sıralama (örn. en yüksek dağlar)
// p: { items:[{label, value, display}], header, env, unit }
// =====================================================================
function bars(p, ctx) {
  const scene = new THREE.Scene();
  const updEnv = buildEnv(scene, p.env || 'abstract', ctx.seed);
  lightRig(scene);
  const items = (p.items || []).slice(0, 7);
  const n = Math.max(1, items.length);
  const maxV = Math.max(...items.map(i => i.value), 1);
  const minV = Math.min(...items.map(i => i.value));
  const base = p.baseline != null ? p.baseline : Math.max(0, minV - (maxV - minV) * 1.5);
  const gap = 3.2 / n, w = gap * 0.62;
  const colors = [CSS.yellow, CSS.cyan, CSS.pink, CSS.green, '#a78bfa', '#fb923c', '#60a5fa'];
  const meshes = items.map((it, i) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, 1, w), new THREE.MeshPhysicalMaterial({ color: colors[i % colors.length], emissive: colors[i % colors.length], emissiveIntensity: 0.2, roughness: 0.25, clearcoat: 1 }));
    m.castShadow = true; scene.add(m); return m;
  });
  const camera = cam(ctx, 40);
  const st = 0.5, stag = Math.min(0.6, (ctx.dur - 2) / n);
  const cues = [{ t: 0.1, type: 'whoosh' }];
  items.forEach((_, i) => cues.push({ t: st + i * stag, type: 'pop', pitch: 1 + i * 0.07 }));
  const H = 3.2;
  return {
    scene, camera, cues,
    update(t) {
      updEnv(t);
      dolly(camera, t, ctx.dur, [-1.0, 2.4, 8.6], [0.8, 2.0, 7.6], [0, 1.5, 0], [0, 1.5, 0]);
      meshes.forEach((m, i) => {
        const k = easeOutBack(prog(t, st + i * stag, 0.6), 1.3);
        const h = Math.max(0.001, (0.15 + H * (items[i].value - base) / (maxV - base)) * k);
        m.scale.y = h; m.position.set(-1.6 + gap / 2 + i * gap, h / 2 - 0.3, 0);
      });
    },
    draw(ov, t) {
      const u = ov.u;
      meshes.forEach((m, i) => {
        const a = prog(t, st + i * stag + 0.2, 0.3);
        const top = toScreen(new THREE.Vector3(m.position.x, m.scale.y - 0.3, 0), camera, ov.W, ov.H);
        const bot = toScreen(new THREE.Vector3(m.position.x, -0.3, w), camera, ov.W, ov.H);
        ov.bigText(items[i].display || String(items[i].value), top.x, top.y - 40 * u, { a, size: Math.min(54, 300 / n * 1.3), color: '#fff' });
        const g = ov.g; g.save(); g.globalAlpha = clamp(a * 2);
        g.translate(bot.x, bot.y + 30 * u); g.rotate(-Math.PI / 5);
        g.font = `800 ${Math.min(40, 260 / n)}px "Inter Display"`; g.textAlign = 'right'; g.fillStyle = '#fff';
        g.lineWidth = 8 * u; g.strokeStyle = '#000'; g.strokeText(items[i].label, 0, 0); g.fillText(items[i].label, 0, 0);
        g.restore();
      });
      if (p.header) ov.header(p.header, prog(t, 0.1, 0.5));
    },
  };
}

// =====================================================================
// MADDELER: 3D cam kartlar, sırayla gelir
// p: { items: [metin], header, env }
// =====================================================================
function facts(p, ctx) {
  const scene = new THREE.Scene();
  const updEnv = buildEnv(scene, p.env || 'abstract', ctx.seed);
  lightRig(scene);
  const items = (p.items || []).slice(0, 4);
  const cards = items.map((_, i) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(3.3, 0.7, 0.08), new THREE.MeshPhysicalMaterial({ color: '#16224a', roughness: 0.15, metalness: 0.1, clearcoat: 1, transparent: true, opacity: 0.92 }));
    const edge = new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry), new THREE.LineBasicMaterial({ color: [CSS.cyan, CSS.yellow, CSS.pink, CSS.green][i] }));
    m.add(edge); scene.add(m); return m;
  });
  const camera = cam(ctx, 40);
  const stag = Math.min(1.2, (ctx.dur - 1) / Math.max(1, items.length));
  const cues = [{ t: 0.1, type: 'whoosh' }];
  items.forEach((_, i) => cues.push({ t: 0.4 + i * stag, type: 'pop', pitch: 1 + i * 0.1 }));
  return {
    scene, camera, cues,
    update(t) {
      updEnv(t);
      dolly(camera, t, ctx.dur, [0, 2.2, 8.0], [0, 2.2, 7.3], [0, 2.2, 0], [0, 2.2, 0]);
      cards.forEach((c, i) => {
        const k = easeOutBack(prog(t, 0.4 + i * stag, 0.6), 1.4);
        c.position.set((1 - k) * 5 * (i % 2 ? 1 : -1), 3.4 - i * 0.95, 0);
        c.rotation.y = (1 - k) * 1.2 + Math.sin(t + i) * 0.04;
        c.visible = k > 0.001;
      });
    },
    draw(ov, t) {
      const u = ov.u;
      cards.forEach((c, i) => {
        if (!c.visible) return;
        const s = toScreen(c, camera, ov.W, ov.H);
        const a = prog(t, 0.6 + i * stag, 0.3);
        const g = ov.g; g.save(); g.globalAlpha = clamp(a * 2);
        g.font = `800 ${44 * u}px "Inter Display"`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff';
        g.fillText(items[i], s.x, s.y + 2 * u, ov.W * 0.8);
        g.restore();
      });
      if (p.header) ov.header(p.header, prog(t, 0.1, 0.5));
    },
  };
}

// =====================================================================
// KAPANIŞ: büyük 3D cevap + takip et çağrısı
// p: { title, cta, env, character }
// =====================================================================
function outro(p, ctx) {
  const scene = new THREE.Scene();
  const updEnv = buildEnv(scene, p.env || 'abstract', ctx.seed);
  lightRig(scene);
  const title = new Text3D(p.title || 'TAKİP ET', { size: 1.1, maxWidth: 3.4, depth: 0.32, colors: [{ face: '#ffd23f', side: '#c2410c' }, TITLE_COLORS[0]] });
  title.position.set(0, 3.0, 0.3); scene.add(title);
  let runner = null;
  if (p.character) { runner = new Runner({ accent: CSS.yellow }); scene.add(runner); }
  const burst = new THREE.Group(); burst.position.copy(title.position); scene.add(burst);
  const r = rng(5);
  const shards = [];
  for (let i = 0; i < 40; i++) {
    const m = new THREE.Mesh(new THREE.TetrahedronGeometry(0.06 + r() * 0.06), new THREE.MeshBasicMaterial({ color: [CSS.cyan, CSS.yellow, CSS.pink][i % 3] }));
    const d = new THREE.Vector3(r() - 0.5, r() - 0.5, r() * 0.5).normalize();
    m.userData = { d, s: 2 + r() * 3 };
    burst.add(m); shards.push(m);
  }
  const camera = cam(ctx, 40);
  const landT = 0.15 + title.letters.length * 0.05 + 0.4;
  const cues = [{ t: 0.05, type: 'whoosh' }, { t: landT - 0.1, type: 'impact', big: true }, { t: landT + 0.9, type: 'ding' }];
  return {
    scene, camera, cues,
    update(t) {
      updEnv(t);
      dolly(camera, t, ctx.dur, [0, 2.0, 10.5], [0, 2.0, 8.0], [0, 2.1, 0], [0, 2.1, 0], easeOutCubic);
      shake(camera, t, landT - 0.1, 0.12);
      title.animateIn(t, 0.15, 0.05, 0.5, 'drop'); title.wobble(t, 0.025);
      const bk = prog(t, landT - 0.1, 1.4);
      shards.forEach(s => {
        s.visible = bk > 0 && bk < 1;
        s.position.copy(s.userData.d).multiplyScalar(easeOutCubic(bk) * s.userData.s);
        s.rotation.set(t * 3, t * 2, 0); s.scale.setScalar(1 - bk);
      });
      if (runner) { runner.position.set(0, 0, 0.5); runner.rotation.y = 0; runner.pose(t * 11, 1); runner.position.z = 0.6; }
    },
    draw(ov, t) {
      if (p.cta) ov.chip(p.cta, ov.W / 2, ov.H * 0.5, { a: prog(t, landT + 0.4, 0.4), size: 44, border: CSS.pink });
      if (p.follow) ov.chip(p.follow, ov.W / 2, ov.H * 0.5 + 110 * ov.u, { a: prog(t, landT + 0.9, 0.4), size: 40, bg: CSS.pink, border: null });
    },
  };
}

export const SCENES = { hook, rainRace, rainPhysics, rainGraph, rainWind, versus, bigNumber, bars, facts, outro };
