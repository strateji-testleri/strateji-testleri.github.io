// 2D katman: altyazılar, etiketler, sayaçlar, ilerleme çubuğu
import { clamp, easeOutBack, easeOutCubic, prog, CSS } from './core.js';

export const FONT = '"Inter Display", "Inter", sans-serif';

export class Overlay {
  constructor(W, H) {
    this.W = W; this.H = H;
    this.canvas = document.createElement('canvas');
    this.canvas.width = W; this.canvas.height = H;
    this.g = this.canvas.getContext('2d');
    this.u = W / 1080; // ölçek birimi
  }
  clear() { this.g.clearRect(0, 0, this.W, this.H); }

  roundRect(x, y, w, h, r) {
    const g = this.g; g.beginPath();
    g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
  }

  // Etiket (hap şeklinde), x,y merkez. a: 0..1 giriş animasyonu
  chip(text, x, y, opts = {}) {
    const o = Object.assign({ size: 44, color: '#ffffff', bg: 'rgba(8,14,32,0.78)', border: CSS.cyan, a: 1, weight: 800, pad: 26 }, opts);
    if (o.a <= 0) return;
    const g = this.g, u = this.u;
    const s = easeOutBack(clamp(o.a), 2.0);
    g.save();
    g.translate(x, y); g.scale(s, s);
    g.globalAlpha = clamp(o.a * 2);
    g.font = `${o.weight} ${o.size * u}px ${FONT}`;
    const w = g.measureText(text).width + o.pad * 2 * u, h = o.size * 1.6 * u;
    g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 24 * u; g.shadowOffsetY = 6 * u;
    this.roundRect(-w / 2, -h / 2, w, h, h / 2);
    g.fillStyle = o.bg; g.fill();
    g.shadowBlur = 0; g.shadowOffsetY = 0;
    if (o.border) { g.lineWidth = 4 * u; g.strokeStyle = o.border; g.stroke(); }
    g.fillStyle = o.color; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(text, 0, 2 * u);
    g.restore();
  }

  // Büyük kalın metin (konturlu), x,y merkez
  bigText(text, x, y, opts = {}) {
    const o = Object.assign({ size: 90, color: '#ffffff', stroke: '#000000', a: 1, weight: 900, align: 'center', glow: null }, opts);
    if (o.a <= 0) return;
    const g = this.g, u = this.u;
    const s = easeOutBack(clamp(o.a), 1.8);
    g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha = clamp(o.a * 2);
    g.font = `${o.weight} ${o.size * u}px ${FONT}`;
    g.textAlign = o.align; g.textBaseline = 'middle';
    g.lineJoin = 'round';
    if (o.glow) { g.shadowColor = o.glow; g.shadowBlur = 30 * u; }
    if (o.stroke) { g.lineWidth = o.size * 0.16 * u; g.strokeStyle = o.stroke; g.strokeText(text, 0, 0); }
    g.shadowBlur = 0;
    g.fillStyle = o.color; g.fillText(text, 0, 0);
    g.restore();
  }

  // Su damlası ikonu
  drop(x, y, r, color = CSS.cyan) {
    const g = this.g; g.save(); g.translate(x, y);
    g.beginPath(); g.moveTo(0, -r * 1.5);
    g.bezierCurveTo(r * 0.9, -r * 0.3, r, r * 0.1, r, r * 0.35);
    g.arc(0, r * 0.35, r, 0, Math.PI); g.bezierCurveTo(-r, r * 0.1, -r * 0.9, -r * 0.3, 0, -r * 1.5);
    g.fillStyle = color; g.fill(); g.restore();
  }

  // Damla sayacı: [damla] 1.234
  counter(value, x, y, opts = {}) {
    const o = Object.assign({ size: 54, color: CSS.cyan, a: 1, label: '' }, opts);
    if (o.a <= 0) return;
    const g = this.g, u = this.u;
    const txt = Math.round(value).toLocaleString('tr-TR');
    g.save(); g.globalAlpha = clamp(o.a * 2);
    g.font = `900 ${o.size * u}px ${FONT}`;
    const tw = g.measureText(txt).width;
    const w = tw + 120 * u, h = o.size * 1.55 * u;
    const s = easeOutBack(clamp(o.a), 2); g.translate(x, y); g.scale(s, s);
    this.roundRect(-w / 2, -h / 2, w, h, 22 * u);
    g.fillStyle = 'rgba(6,12,28,0.82)'; g.fill(); g.lineWidth = 4 * u; g.strokeStyle = o.color; g.stroke();
    this.drop(-w / 2 + 44 * u, 4 * u, 15 * u, o.color);
    g.fillStyle = '#fff'; g.textAlign = 'left'; g.textBaseline = 'middle';
    g.fillText(txt, -w / 2 + 80 * u, 3 * u);
    if (o.label) {
      g.font = `900 ${o.size * 0.62 * u}px ${FONT}`; g.fillStyle = o.color; g.textAlign = 'center';
      g.lineWidth = 8 * u; g.strokeStyle = '#000'; g.strokeText(o.label, 0, -h / 2 - 30 * u); g.fillText(o.label, 0, -h / 2 - 30 * u);
    }
    g.restore();
  }

  // Ok (iki nokta arası), a ile çizim ilerlemesi
  arrow(x1, y1, x2, y2, opts = {}) {
    const o = Object.assign({ color: CSS.yellow, width: 10, a: 1, head: 34 }, opts);
    if (o.a <= 0) return;
    const g = this.g, u = this.u, k = easeOutCubic(o.a);
    const xe = x1 + (x2 - x1) * k, ye = y1 + (y2 - y1) * k;
    g.save(); g.strokeStyle = o.color; g.fillStyle = o.color; g.lineWidth = o.width * u; g.lineCap = 'round';
    g.shadowColor = o.color; g.shadowBlur = 18 * u;
    g.beginPath(); g.moveTo(x1, y1); g.lineTo(xe, ye); g.stroke();
    const ang = Math.atan2(ye - y1, xe - x1), hl = o.head * u;
    g.beginPath(); g.moveTo(xe + Math.cos(ang) * hl * 0.3, ye + Math.sin(ang) * hl * 0.3);
    g.lineTo(xe - Math.cos(ang - 0.5) * hl, ye - Math.sin(ang - 0.5) * hl);
    g.lineTo(xe - Math.cos(ang + 0.5) * hl, ye - Math.sin(ang + 0.5) * hl); g.closePath(); g.fill();
    g.restore();
  }

  // Üst başlık bandı (sahne başlığı)
  header(text, a = 1, color = CSS.cyan) {
    if (!text || a <= 0) return;
    const g = this.g, u = this.u;
    const y = 250 * u;
    g.save(); g.globalAlpha = clamp(a * 1.5);
    g.font = `900 ${58 * u}px ${FONT}`;
    const tw = g.measureText(text).width;
    const k = easeOutCubic(a);
    const w = (tw + 80 * u) * k, h = 96 * u;
    this.roundRect(this.W / 2 - w / 2, y - h / 2, w, h, 20 * u);
    g.fillStyle = color; g.fill();
    g.save(); g.clip();
    g.fillStyle = '#06101f'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(text, this.W / 2, y + 3 * u);
    g.restore(); g.restore();
  }

  // İlerleme çubuğu (izleyicinin videoda kalmasını destekler)
  progress(p) {
    const g = this.g, u = this.u;
    const y = 96 * u, x = 90 * u, w = this.W - 180 * u, h = 10 * u;
    g.save();
    this.roundRect(x, y, w, h, h / 2); g.fillStyle = 'rgba(255,255,255,0.16)'; g.fill();
    if (p > 0.002) {
      this.roundRect(x, y, Math.max(h, w * p), h, h / 2);
      const gr = g.createLinearGradient(x, 0, x + w, 0); gr.addColorStop(0, CSS.cyan); gr.addColorStop(1, CSS.yellow);
      g.fillStyle = gr; g.shadowColor = CSS.cyan; g.shadowBlur = 16 * u; g.fill();
    }
    g.restore();
  }

  // TikTok tarzı altyazı: kelime kelime vurgulu
  captions(caps, t) {
    const cur = caps.find(c => t >= c.start && t < c.end + 0.05);
    if (!cur) return;
    const g = this.g, u = this.u;
    const size = 74 * u;
    g.save();
    g.font = `900 ${size}px ${FONT}`;
    g.textBaseline = 'middle'; g.lineJoin = 'round';
    const words = cur.words.map(w => ({ ...w, text: w.w.toLocaleUpperCase('tr-TR') }));
    // satırlara böl (maks genişlik)
    const maxW = this.W - 160 * u, space = g.measureText(' ').width;
    const lines = [[]]; let lw = 0;
    for (const w of words) {
      const ww = g.measureText(w.text).width;
      if (lines[lines.length - 1].length && lw + space + ww > maxW) { lines.push([]); lw = 0; }
      lines[lines.length - 1].push({ ...w, width: ww }); lw += (lw ? space : 0) + ww;
    }
    const lineH = size * 1.18;
    const baseY = this.H * 0.715 - (lines.length - 1) * lineH / 2;
    const appear = easeOutBack(prog(t, cur.start, 0.22), 2.2);
    lines.forEach((line, li) => {
      const total = line.reduce((s, w) => s + w.width, 0) + space * (line.length - 1);
      let x = this.W / 2 - total / 2;
      const y = baseY + li * lineH;
      for (const w of line) {
        const active = t >= w.start && t < w.end + 0.08;
        const said = t >= w.start;
        const pop = active ? 1 + 0.12 * (1 - easeOutCubic(prog(t, w.start, 0.18))) : 1;
        g.save();
        g.translate(x + w.width / 2, y);
        g.scale(pop * appear, pop * appear);
        g.lineWidth = size * 0.2; g.strokeStyle = '#000';
        g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 20 * u; g.shadowOffsetY = 6 * u;
        g.strokeText(w.text, -w.width / 2, 0);
        g.shadowBlur = 0; g.shadowOffsetY = 0;
        if (active) {
          // vurgulu kelime arkasına renkli kutu
          g.fillStyle = w.emph ? CSS.pink : CSS.yellow;
          this.roundRect(-w.width / 2 - 10 * u, -size * 0.62, w.width + 20 * u, size * 1.2, 16 * u);
          g.fill();
          g.fillStyle = '#0a0a12';
        } else {
          g.fillStyle = said ? '#ffffff' : 'rgba(255,255,255,0.92)';
          if (w.emph) g.fillStyle = CSS.yellow;
        }
        g.textAlign = 'left';
        g.fillText(w.text, -w.width / 2, 2 * u);
        g.restore();
        x += w.width + space;
      }
    });
    g.restore();
  }
}
