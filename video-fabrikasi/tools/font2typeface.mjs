// OTF/TTF -> three.js typeface JSON (Türkçe karakterler dahil)
import opentype from 'opentype.js';
import fs from 'fs';
const [,, src, dst] = process.argv;
const font = opentype.loadSync(src);
const chars = ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~' +
  'ÇĞİÖŞÜçğıöşüÂâÎîÛûÉéÀàÄäß°%’‘“”…–—•×÷±≈→←↑↓€₺²³½¼¾·';
const scale = 1000 / font.unitsPerEm;
const r = v => Math.round(v * scale);
const glyphs = {};
for (const ch of chars) {
  const g = font.charToGlyph(ch);
  if (!g || g.index === 0) continue;
  let o = '';
  for (const c of g.path.commands) {
    if (c.type === 'M') o += `m ${r(c.x)} ${r(c.y)} `;
    else if (c.type === 'L') o += `l ${r(c.x)} ${r(c.y)} `;
    else if (c.type === 'Q') o += `q ${r(c.x)} ${r(c.y)} ${r(c.x1)} ${r(c.y1)} `;
    else if (c.type === 'C') o += `b ${r(c.x)} ${r(c.y)} ${r(c.x1)} ${r(c.y1)} ${r(c.x2)} ${r(c.y2)} `;
  }
  const bb = g.getBoundingBox();
  glyphs[ch] = { ha: r(g.advanceWidth), x_min: r(bb.x1), x_max: r(bb.x2), o: o.trim() };
}
const out = {
  glyphs, familyName: font.names.fontFamily.en, ascender: r(font.ascender), descender: r(font.descender),
  underlinePosition: -100, underlineThickness: 50, resolution: 1000,
  boundingBox: { yMin: r(font.tables.head.yMin), xMin: r(font.tables.head.xMin), yMax: r(font.tables.head.yMax), xMax: r(font.tables.head.xMax) },
  original_font_information: { format: 0 }, cssFontWeight: 'normal', cssFontStyle: 'normal'
};
fs.writeFileSync(dst, JSON.stringify(out));
console.log(dst, Object.keys(glyphs).length, 'glyph');
