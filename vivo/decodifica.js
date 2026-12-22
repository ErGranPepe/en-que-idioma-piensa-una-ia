// Descodifica los formatos comprimidos de llama.cpp a dos formatos sencillos para la tarjeta gráfica:
//   A  4 bits con escala y mínimo cada 32 pesos   (Q4_K)
//   B  8 bits con escala cada 16 pesos            (Q8_0, Q5_0 y Q6_K, exactos)
// Las escalas van multiplicadas por 256: así las más pequeñas no pierden precisión al guardarse en 16 bits.
const f16 = new Float32Array(65536); { const f = new Float32Array(1), u = new Uint32Array(f.buffer); for (let h = 0; h < 65536; h++) { const s = (h & 0x8000) << 16, e = h >> 10 & 31, m = h & 1023; if (e === 0) f16[h] = (s ? -1 : 1) * m * 2 ** -24; else { u[0] = s | (e === 31 ? 0x7f800000 : e + 112 << 23) | m << 13; f16[h] = f[0]; } } }
const _f = new Float32Array(1), _u = new Uint32Array(_f.buffer);
export function aF16(x) { _f[0] = x; const v = _u[0], s = v >>> 16 & 0x8000; let e = (v >>> 23 & 255) - 112, m = v & 0x7fffff; if (e <= 0) { if (e < -10) return s; m |= 0x800000; const d = 14 - e; return s | (m >> d) + (m >> d - 1 & 1); } if (e >= 31) return s | 0x7c00; const r = s | e << 10 | m >> 13; return r + (m >> 12 & 1); }
export function descodifica(tipo, b) {                              // b: Uint8Array del tensor -> {f, w: pesos, s: escalas}
  if (tipo === 'Q4_K') { const n = b.length / 144, w = new Uint8Array(n * 128), s = new Uint16Array(n * 16), dv = new DataView(b.buffer, b.byteOffset, b.byteLength);
    for (let i = 0; i < n; i++) { const o = i * 144, d = f16[dv.getUint16(o, true)], mn = f16[dv.getUint16(o + 2, true)], a = dv.getUint32(o + 4, true), c = dv.getUint32(o + 8, true), e = dv.getUint32(o + 12, true);
      const u0 = a & 0x3f3f3f3f, u1 = e & 0x0f0f0f0f | (a >>> 6 & 0x03030303) << 4, u2 = c & 0x3f3f3f3f, u3 = e >>> 4 & 0x0f0f0f0f | (c >>> 6 & 0x03030303) << 4;
      for (let j = 0; j < 8; j++) { const t = (j & 3) * 8; s[i * 16 + j * 2] = aF16(256 * d * ((j < 4 ? u0 : u1) >>> t & 255)); s[i * 16 + j * 2 + 1] = aF16(-256 * mn * ((j < 4 ? u2 : u3) >>> t & 255)); }
      w.set(b.subarray(o + 16, o + 144), i * 128); }
    return { f: 'A', w, s }; }
  if (tipo === 'Q8_0') { const n = b.length / 34, w = new Uint8Array(n * 32), s = new Uint16Array(n * 2); for (let i = 0; i < n; i++) { const o = i * 34; s[i * 2] = s[i * 2 + 1] = aF16(256 * f16[b[o] | b[o + 1] << 8]); w.set(b.subarray(o + 2, o + 34), i * 32); } return { f: 'B', w, s }; }
  if (tipo === 'Q5_0') { const n = b.length / 22, w = new Int8Array(n * 32), s = new Uint16Array(n * 2); for (let i = 0; i < n; i++) { const o = i * 22; s[i * 2] = s[i * 2 + 1] = aF16(256 * f16[b[o] | b[o + 1] << 8]); const h = b[o + 2] | b[o + 3] << 8 | b[o + 4] << 16 | b[o + 5] << 24; for (let j = 0; j < 16; j++) { const q = b[o + 6 + j]; w[i * 32 + j] = (q & 15 | (h >>> j & 1) << 4) - 16; w[i * 32 + 16 + j] = (q >> 4 | (h >>> j + 16 & 1) << 4) - 16; } } return { f: 'B', w: new Uint8Array(w.buffer), s }; }
  if (tipo === 'Q6_K') { const n = b.length / 210, w = new Int8Array(n * 256), s = new Uint16Array(n * 16); for (let i = 0; i < n; i++) { const o = i * 210, d = f16[b[o + 208] | b[o + 209] << 8];
      for (let k = 0; k < 16; k++) s[i * 16 + k] = aF16(256 * d * (b[o + 192 + k] << 24 >> 24));
      for (let j = 0; j < 2; j++) for (let l = 0; l < 32; l++) { const L0 = b[o + j * 64 + l], L1 = b[o + j * 64 + 32 + l], H = b[o + 128 + j * 32 + l], y = i * 256 + j * 128 + l;
        w[y] = (L0 & 15 | (H & 3) << 4) - 32; w[y + 32] = (L1 & 15 | (H >> 2 & 3) << 4) - 32; w[y + 64] = (L0 >> 4 | (H >> 4 & 3) << 4) - 32; w[y + 96] = (L1 >> 4 | (H >> 6 & 3) << 4) - 32; } }
    return { f: 'B', w: new Uint8Array(w.buffer), s }; }
  throw Error('formato ' + tipo); }
if (typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope) self.onmessage = e => { const { id, base, partes, buf } = e.data, out = {}, tr = []; for (const k in partes) { const [o, n, t] = partes[k], r = descodifica(t, new Uint8Array(buf, o - base, n)); out[k] = r; tr.push(r.w.buffer, r.s.buffer); } self.postMessage({ id, out }, tr); };
