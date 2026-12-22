// El modelo de 2.000 millones de parámetros, funcionando en esta pestaña: contesta la pista y deja ver lo que se lee en cada capa.
import { crea, fichas } from './motor-gpu.js';
const CLASE = ['', 'en', 'es', 'xx'];
export const puede = async () => { if (!navigator.gpu || matchMedia('(pointer:coarse)').matches && innerWidth < 900) return false; const a = await navigator.gpu.requestAdapter().catch(() => null); return !!a && a.limits.maxStorageBufferBindingSize >= 80 << 20; };
export async function abre({ base = './', origen, aviso }) {
  const M = await crea({ base, origen, aviso, Pmax: 256, Tmax: 96 }), json = async f => (await fetch(base + f)).json(), bin = async f => new Float32Array(await (await fetch(base + f)).arrayBuffer());
  const [ej, entero, media, qen, qes, idi] = await Promise.all([json('ejemplos.json'), json('vocab-entero.json'), bin('media.bin'), bin('quita_en.bin'), bin('quita_es.bin'), fetch(base + 'idioma.bin').then(r => r.arrayBuffer()).then(b => new Uint8Array(b))]);
  const F = fichas(M.vocab, entero), D = M.D; let memo = [];
  // direcciones que se borran: las de un idioma entero, o las de una palabra en todas sus formas
  const ortonormal = vs => { const o = []; for (const v of vs) { for (const u of o) { let s = 0; for (let i = 0; i < D; i++) s += u[i] * v[i]; for (let i = 0; i < D; i++) v[i] -= s * u[i]; } let n = 0; for (let i = 0; i < D; i++) n += v[i] * v[i]; n = Math.sqrt(n); if (n > 1e-3) { for (let i = 0; i < D; i++) v[i] /= n; o.push(v); } } const r = new Float32Array(o.length * D); o.forEach((v, i) => r.set(v, i * D)); return r; };
  const formas = w => { const M_ = w[0].toUpperCase() + w.slice(1), o = new Set(); for (const x of [w, M_, w + 's', w + 'es', M_ + 's', w.replace(/e?s$/, '')]) for (const p of ['▁', '']) if (x.length > 1 && F.m.has(p + x)) o.add(F.m.get(p + x)); return [...o]; };
  function borra(q) {                                               // null, 'en', 'es' o una lista de palabras
    if (!q || !q.length) return M.pon(null); if (q === 'en') return M.pon(qen); if (q === 'es') return M.pon(qes);
    const vs = q.flatMap(formas).slice(0, 48).map(i => { const v = M.direccion(i); for (let j = 0; j < D; j++) v[j] -= media[j]; return v; }); M.pon(vs.length ? ortonormal(vs) : null); }
  const igual = (a, b) => { let k = 0; while (k < a.length && k < b.length && a[k] === b[k]) k++; return k; };
  async function contesta(pista, q = null, cada = () => {}) {
    const ids = [1, ...F.parte(ej.prefijo + pista.trim().replace(/[:."«»]+$/g, '') + ': "', true)]; if (ids.length > 200) throw Error('largo');
    const corte = [1, ...F.parte(ej.prefijo, true)], fijo = Math.min(igual(ids, corte), ids.length - 1); let k = Math.min(igual(memo, ids), fijo);      // los ejemplos solo se calculan una vez
    borra(null); while (k < fijo) { const n = Math.min(96, fijo - k); await M.corre(ids.slice(k, k + n), k, { lee: false, borra: false }); k += n; } memo = ids.slice(0, fijo);
    borra(q); let r; while (k < ids.length) { const n = Math.min(96, ids.length - k); r = await M.corre(ids.slice(k, k + n), k, { lee: k + n === ids.length }); k += n; }
    const capas = r.capas.map(c => ({ w: M.vocab[c.id].replace('▁', ''), cl: CLASE[idi[c.id]], p: c.p, en: c.en, es: c.es })); const sal = []; let id = r.capas.at(-1).id; cada({ capas, texto: '' });
    for (let i = 0; i < 12; i++) { const s = M.vocab[id]; if (s.includes('"') || s === '<0x0A>' || id < 3) break; sal.push(id); cada({ capas, texto: F.junta(sal) }); r = await M.corre([id], k++, { lee: false }); id = r.capas.at(-1).id; }
    return { capas, texto: F.junta(sal).trim() }; }
  return { contesta, ejemplos: ej.pistas, total: M.total, info: M.info };
}
