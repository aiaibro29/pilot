// Генерирует PNG-иконку без зависимостей: тёмный фон + зелёная галочка в круге
const zlib = require('zlib'), fs = require('fs');
function png(size, file) {
  const raw = Buffer.alloc((size * 4 + 1) * size);
  const c = size / 2, R = size * 0.34, w = size * 0.055;
  const segs = [[0.34, 0.52, 0.45, 0.63], [0.45, 0.63, 0.67, 0.39]].map(s => s.map(v => v * size));
  const distSeg = (px, py, [x1, y1, x2, y2]) => {
    const dx = x2 - x1, dy = y2 - y1, t = Math.max(0, Math.min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)));
    return Math.hypot(px - x1 - t * dx, py - y1 - t * dy);
  };
  for (let y = 0; y < size; y++) {
    raw[y * (size * 4 + 1)] = 0;
    for (let x = 0; x < size; x++) {
      const i = y * (size * 4 + 1) + 1 + x * 4;
      const k = y / size;
      let r = 20 + 10 * k, g = 22 + 8 * k, b = 40 + 30 * k;
      const d = Math.hypot(x - c, y - c);
      const ring = Math.abs(d - R);
      const chk = Math.min(...segs.map(s => distSeg(x, y, s)));
      const a = Math.max(Math.max(0, Math.min(1, w - ring + 0.5)), Math.max(0, Math.min(1, w * 1.1 - chk + 0.5)));
      r = r * (1 - a) + 52 * a; g = g * (1 - a) + 211 * a; b = b * (1 - a) + 153 * a;
      raw[i] = r; raw[i + 1] = g; raw[i + 2] = b; raw[i + 3] = 255;
    }
  }
  const crcT = []; for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; crcT[n] = c >>> 0; }
  const crc = b => { let c = 0xffffffff; for (const x of b) c = crcT[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
  const chunk = (t, d) => { const l = Buffer.alloc(4); l.writeUInt32BE(d.length); const td = Buffer.concat([Buffer.from(t), d]); const cc = Buffer.alloc(4); cc.writeUInt32BE(crc(td)); return Buffer.concat([l, td, cc]); };
  const ih = Buffer.alloc(13); ih.writeUInt32BE(size, 0); ih.writeUInt32BE(size, 4); ih[8] = 8; ih[9] = 6;
  fs.writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]));
}
png(180, 'icon-180.png'); png(512, 'icon-512.png');
