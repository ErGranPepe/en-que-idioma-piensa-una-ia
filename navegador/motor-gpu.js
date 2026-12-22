// Motor propio para ejecutar un modelo tipo Llama en la tarjeta gráfica desde el navegador, sin librerías.
// Lee cada capa por dentro mientras calcula y permite borrar direcciones (por ejemplo, el inglés) en vivo.
const COMUN = `struct P{a:u32,b:u32,c:u32,d:u32,e:u32,f:u32,g:u32,h:u32}
fn b4(w:u32)->vec4<u32>{return vec4<u32>(w,w>>8u,w>>16u,w>>24u)&vec4<u32>(255u);}
fn lo(w:u32)->vec4<f32>{return vec4<f32>(b4(w&0x0f0f0f0fu));} fn hi(w:u32)->vec4<f32>{return vec4<f32>(b4((w>>4u)&0x0f0f0f0fu));}
fn i8(w:u32)->vec4<f32>{return vec4<f32>(vec4<i32>(vec4<u32>(w<<24u,w<<16u,w<<8u,w))>>vec4<u32>(24u));}
`;
const NUC = {
  // norma: divide por la media cuadrática y multiplica por los pesos de la norma. a=D/4 b=T c=índice d=fila de partida
  norma: [`@group(0)@binding(0) var<storage,read> X:array<vec4<f32>>;@group(0)@binding(1) var<storage,read> G:array<vec4<f32>>;@group(0)@binding(2) var<storage,read_write> Y:array<vec4<f32>>;@group(0)@binding(3) var<uniform> p:P;
@compute @workgroup_size(1) fn main(@builtin(global_invocation_id) g:vec3<u32>){let t=g.x;var s=0.;let x=(t+p.d)*p.a;for(var i=0u;i<p.a;i++){let v=X[x+i];s+=dot(v,v);}let k=inverseSqrt(s/f32(p.a*4u)+1e-5);for(var i=0u;i<p.a;i++){Y[t*p.a+i]=X[x+i]*G[p.c*p.a+i]*k;}}`, 'rrw'],
  // suma de cada 32 valores de la entrada (para el mínimo de cada bloque). a=C/32 b=T
  bloques: [`@group(0)@binding(0) var<storage,read> X:array<vec4<f32>>;@group(0)@binding(1) var<storage,read_write> Y:array<f32>;@group(0)@binding(2) var<uniform> p:P;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) g:vec3<u32>){let n=p.a*p.b;let k=g.x;if(k>=n){return;}var s=vec4<f32>(0.);for(var i=0u;i<8u;i++){s+=X[k*8u+i];}Y[k]=dot(s,vec4<f32>(1.));}`, 'rw'],
  // matriz de 4 bits por vector. a=R b=C c=T
  matA: [`@group(0)@binding(0) var<storage,read> W:array<vec4<u32>>;@group(0)@binding(1) var<storage,read> S:array<u32>;@group(0)@binding(2) var<storage,read> X:array<vec4<f32>>;@group(0)@binding(3) var<storage,read> XS:array<f32>;@group(0)@binding(4) var<storage,read_write> Y:array<f32>;@group(0)@binding(5) var<uniform> p:P;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) g:vec3<u32>){let r=g.x;let t=g.y;if(r>=p.a){return;}let n=p.b/64u;let w=r*n*2u;let x0=t*(p.b/4u);let k=t*(p.b/32u);var a=0.;
for(var j=0u;j<n;j++){let A=W[w+j*2u];let B=W[w+j*2u+1u];let x=x0+j*16u;
let u=dot(lo(A.x),X[x])+dot(lo(A.y),X[x+1u])+dot(lo(A.z),X[x+2u])+dot(lo(A.w),X[x+3u])+dot(lo(B.x),X[x+4u])+dot(lo(B.y),X[x+5u])+dot(lo(B.z),X[x+6u])+dot(lo(B.w),X[x+7u]);
let v=dot(hi(A.x),X[x+8u])+dot(hi(A.y),X[x+9u])+dot(hi(A.z),X[x+10u])+dot(hi(A.w),X[x+11u])+dot(hi(B.x),X[x+12u])+dot(hi(B.y),X[x+13u])+dot(hi(B.z),X[x+14u])+dot(hi(B.w),X[x+15u]);
let e=unpack2x16float(S[w+j*2u]);let f=unpack2x16float(S[w+j*2u+1u]);a+=e.x*u+e.y*XS[k+j*2u]+f.x*v+f.y*XS[k+j*2u+1u];}Y[t*p.a+r]=a*0.00390625;}`, 'rrrrw'],
  // matriz de 8 bits por vector. a=R b=C c=T
  matB: [`@group(0)@binding(0) var<storage,read> W:array<vec4<u32>>;@group(0)@binding(1) var<storage,read> S:array<u32>;@group(0)@binding(2) var<storage,read> X:array<vec4<f32>>;@group(0)@binding(3) var<storage,read_write> Y:array<f32>;@group(0)@binding(4) var<uniform> p:P;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) g:vec3<u32>){let r=g.x;let t=g.y;if(r>=p.a){return;}let n=p.b/32u;let w=r*n;let x0=t*(p.b/4u);var a=0.;
for(var j=0u;j<n;j++){let A=W[(w+j)*2u];let B=W[(w+j)*2u+1u];let x=x0+j*8u;let e=unpack2x16float(S[w+j]);
a+=e.x*(dot(i8(A.x),X[x])+dot(i8(A.y),X[x+1u])+dot(i8(A.z),X[x+2u])+dot(i8(A.w),X[x+3u]))+e.y*(dot(i8(B.x),X[x+4u])+dot(i8(B.y),X[x+5u])+dot(i8(B.z),X[x+6u])+dot(i8(B.w),X[x+7u]));}Y[t*p.a+r]=a*0.00390625;}`, 'rrrw'],
  // gira consultas y claves según la posición y guarda claves y valores. a=T b=pos0
  gira: [`@group(0)@binding(0) var<storage,read_write> Q:array<vec4<f32>>;@group(0)@binding(1) var<storage,read> K:array<vec4<f32>>;@group(0)@binding(2) var<storage,read> V:array<vec4<f32>>;@group(0)@binding(3) var<storage,read_write> CK:array<vec4<f32>>;@group(0)@binding(4) var<storage,read_write> CV:array<vec4<f32>>;@group(0)@binding(5) var<uniform> p:P;
fn giro(x:vec4<f32>,a:f32,b:f32)->vec4<f32>{let c=cos(a);let s=sin(a);let d=cos(b);let e=sin(b);return vec4<f32>(x.x*c-x.y*s,x.x*s+x.y*c,x.z*d-x.w*e,x.z*e+x.w*d);}
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) g:vec3<u32>){let i=g.x;let t=g.y;if(i>=512u){return;}let j=f32(i%32u);let q=p.b+t;let a=f32(q)*pow(10000.,-(4.*j)/128.);let b=f32(q)*pow(10000.,-(4.*j+2.)/128.);let k=t*512u+i;Q[k]=giro(Q[k],a,b);CK[q*512u+i]=giro(K[k],a,b);CV[q*512u+i]=V[k];}`, 'wrrww'],
  // parecido entre cada consulta y todas las claves anteriores. a=T b=pos0 c=Pmax
  puntua: [`@group(0)@binding(0) var<storage,read> Q:array<vec4<f32>>;@group(0)@binding(1) var<storage,read> CK:array<vec4<f32>>;@group(0)@binding(2) var<storage,read_write> A:array<f32>;@group(0)@binding(3) var<uniform> p:P;
@compute @workgroup_size(32) fn main(@builtin(global_invocation_id) g:vec3<u32>){let q=g.x;let h=g.y;let t=g.z;let f=(t*16u+h)*p.c+q;if(q>=p.c){return;}if(q>p.b+t){A[f]=-1e30;return;}var s=0.;let a=t*512u+h*32u;let b=q*512u+h*32u;for(var i=0u;i<32u;i++){s+=dot(Q[a+i],CK[b+i]);}A[f]=s*0.08838834764831845;}`, 'rrw'],
  blando: [`@group(0)@binding(0) var<storage,read_write> A:array<f32>;@group(0)@binding(1) var<uniform> p:P;
@compute @workgroup_size(1) fn main(@builtin(global_invocation_id) g:vec3<u32>){let n=p.b+g.y+1u;let f=(g.y*16u+g.x)*p.c;var m=-1e30;for(var i=0u;i<n;i++){m=max(m,A[f+i]);}var s=0.;for(var i=0u;i<n;i++){let e=exp(A[f+i]-m);A[f+i]=e;s+=e;}for(var i=0u;i<n;i++){A[f+i]/=s;}}`, 'w'],
  mezcla: [`@group(0)@binding(0) var<storage,read> A:array<f32>;@group(0)@binding(1) var<storage,read> CV:array<vec4<f32>>;@group(0)@binding(2) var<storage,read_write> O:array<vec4<f32>>;@group(0)@binding(3) var<uniform> p:P;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) g:vec3<u32>){let i=g.x;let t=g.y;if(i>=512u){return;}let f=(t*16u+i/32u)*p.c;var s=vec4<f32>(0.);for(var q=0u;q<=p.b+t;q++){s+=A[f+q]*CV[q*512u+i];}O[t*512u+i]=s;}`, 'rrw'],
  puerta: [`@group(0)@binding(0) var<storage,read_write> G:array<vec4<f32>>;@group(0)@binding(1) var<storage,read> U:array<vec4<f32>>;@group(0)@binding(2) var<uniform> p:P;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) g:vec3<u32>){let i=g.x;if(i>=p.a){return;}let x=G[i];G[i]=x/(1.+exp(-x))*U[i];}`, 'wr'],
  suma: [`@group(0)@binding(0) var<storage,read_write> H:array<vec4<f32>>;@group(0)@binding(1) var<storage,read> Y:array<vec4<f32>>;@group(0)@binding(2) var<uniform> p:P;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) g:vec3<u32>){let i=g.x;if(i>=p.a){return;}H[i]+=Y[i];}`, 'wr'],
  // cirugía: quita del último punto todo lo que apunte a unas direcciones. a=nº de direcciones b=fila
  mide: [`@group(0)@binding(0) var<storage,read> H:array<vec4<f32>>;@group(0)@binding(1) var<storage,read> B:array<vec4<f32>>;@group(0)@binding(2) var<storage,read_write> C:array<f32>;@group(0)@binding(3) var<uniform> p:P;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) g:vec3<u32>){let j=g.x;if(j>=p.a){return;}var s=0.;for(var i=0u;i<512u;i++){s+=dot(H[p.b*512u+i],B[j*512u+i]);}C[j]=s;}`, 'rrw'],
  quita: [`@group(0)@binding(0) var<storage,read_write> H:array<vec4<f32>>;@group(0)@binding(1) var<storage,read> B:array<vec4<f32>>;@group(0)@binding(2) var<storage,read> C:array<f32>;@group(0)@binding(3) var<uniform> p:P;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) g:vec3<u32>){let i=g.x;if(i>=512u){return;}var s=vec4<f32>(0.);for(var j=0u;j<p.a;j++){s+=C[j]*B[j*512u+i];}H[p.b*512u+i]-=s;}`, 'wrr'],
  // resumen de la lente: por cada 256 palabras, la mejor y cuánta probabilidad hay en inglés y en español. a=V b=desplazamiento
  resume: [`@group(0)@binding(0) var<storage,read> Z:array<f32>;@group(0)@binding(1) var<storage,read> I:array<u32>;@group(0)@binding(2) var<storage,read_write> O:array<f32>;@group(0)@binding(3) var<uniform> p:P;
@compute @workgroup_size(1) fn main(@builtin(global_invocation_id) g:vec3<u32>){let a=g.x*256u;let b=min(a+256u,p.a);var m=-1e30;var k=0u;for(var i=a;i<b;i++){if(Z[i]>m){m=Z[i];k=i;}}var s=vec4<f32>(0.);for(var i=a;i<b;i++){let c=(I[i>>2u]>>((i&3u)*8u))&255u;s[c]+=exp(Z[i]-m);}
let o=p.b+g.x*6u;O[o]=m;O[o+1u]=f32(k);O[o+2u]=s.x;O[o+3u]=s.y;O[o+4u]=s.z;O[o+5u]=s.w;}`, 'rrw'] };

export async function crea({ base = '', origen = null, aviso = () => {}, Pmax = 320, Tmax = 96, hilos = 3, soloCapas = 0 } = {}) {
  if (!navigator.gpu) throw Error('sin-webgpu');
  const ad = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' }); if (!ad) throw Error('sin-webgpu');
  const nec = 80 << 20; if (ad.limits.maxStorageBufferBindingSize < nec) throw Error('memoria');
  const dev = await ad.requestDevice({ requiredLimits: { maxStorageBufferBindingSize: Math.min(ad.limits.maxStorageBufferBindingSize, 256 << 20), maxBufferSize: Math.min(ad.limits.maxBufferSize, 256 << 20) } });
  const lee = async (u, bin = true) => { const r = await fetch(base + u); if (!r.ok) throw Error('no está ' + u); return bin ? r.arrayBuffer() : r.json(); };
  const X = await lee('indice.json', false), { D, FF, V } = X, L = soloCapas || X.L, Q = dev.queue, U = GPUBufferUsage;
  const buf = (n, extra = 0) => dev.createBuffer({ size: Math.ceil(n / 4) * 4, usage: U.STORAGE | U.COPY_DST | U.COPY_SRC | extra }), sube = (d, extra) => { const b = buf(d.byteLength, extra); Q.writeBuffer(b, 0, d.buffer ?? d, d.byteOffset ?? 0, d.byteLength); return b; };
  // núcleos
  const N = {}; for (const [k, [c, t]] of Object.entries(NUC)) { const n = t.length, bgl = dev.createBindGroupLayout({ entries: [...t].map((x, i) => ({ binding: i, visibility: 4, buffer: { type: x === 'r' ? 'read-only-storage' : 'storage' } })).concat({ binding: n, visibility: 4, buffer: { type: 'uniform', hasDynamicOffset: true, minBindingSize: 32 } }) });
    const m = dev.createShaderModule({ code: COMUN + c }); N[k] = { bgl, n, p: dev.createComputePipelineAsync({ layout: dev.createPipelineLayout({ bindGroupLayouts: [bgl] }), compute: { module: m, entryPoint: 'main' } }) }; }
  for (const k in N) N[k].p = await N[k].p;
  const NP = 1600, uni = dev.createBuffer({ size: NP * 256, usage: U.UNIFORM | U.COPY_DST }), par = new Uint32Array(NP * 64); let np = 0;
  const liga = (k, ...b) => ({ k, g: dev.createBindGroup({ layout: N[k].bgl, entries: [...b, null].map((x, i) => ({ binding: i, resource: x ? { buffer: x } : { buffer: uni, size: 32 } })) }) });
  // pesos ligeros, propios de la página
  aviso('Preparando el vocabulario', 0); const [vocab, idi, nor, sal, ent] = await Promise.all([lee('vocab.json', false), lee('idioma.bin'), lee('normas.bin'), trozos('salida.bin'), trozos('entrada.bin')]);
  async function trozos(n) { if (X.trozos && X.trozos[n]) { const p = await Promise.all([...Array(X.trozos[n]).keys()].map(i => lee(`${n.slice(0, -4)}.${i}.bin`))); const o = new Uint8Array(p.reduce((a, b) => a + b.byteLength, 0)); let k = 0; for (const x of p) { o.set(new Uint8Array(x), k); k += x.byteLength; } return o.buffer; } return lee(n); }
  const nW = V * D / 2, bN = sube(new Float32Array(nor)), bI = sube(new Uint8Array(idi)), sW = sube(new Uint8Array(sal, 0, nW)), sS = sube(new Uint8Array(sal, nW));
  // memoria de trabajo
  const f = n => buf(n * 4), H = f(Tmax * D), nB = f(Tmax * D), xs = f(Tmax * FF / 32), q = f(Tmax * D), k = f(Tmax * D), v = f(Tmax * D), A = f(Tmax * 16 * Pmax), o = f(Tmax * D), y = f(Tmax * D), g = f(Tmax * FF), u = f(Tmax * FF), nL = f(D), xL = f(D / 32), z = f(V), NG = Math.ceil(V / 256), res = buf((L + 1) * NG * 24, U.COPY_SRC), lec = dev.createBuffer({ size: (L + 1) * NG * 24, usage: U.MAP_READ | U.COPY_DST }), QM = 160, Qb = f(QM * D), cB = f(QM);
  const copiaH = dev.createBuffer({ size: (L + 1) * D * 4, usage: U.MAP_READ | U.COPY_DST }); H.src = 1;
  const Hc = dev.createBuffer({ size: Tmax * D * 4, usage: U.STORAGE | U.COPY_DST | U.COPY_SRC }), h = Hc;
  const F = { n: liga('norma', h, bN, nB), x: liga('bloques', nB, xs), p: liga('blando', A), xo: liga('bloques', o, xs), so: liga('suma', h, y), pu: liga('puerta', g, u), mi: liga('mide', h, Qb, cB), qu: liga('quita', h, Qb, cB), nl: liga('norma', h, bN, nL), xl: liga('bloques', nL, xL), ml: liga('matA', sW, sS, nL, xL, z), re: liga('resume', z, bI, res) };
  // las capas: se piden por trozos al fichero original, se guardan en el navegador y se descodifican aparte
  const C = Array(L), obreros = Array.from({ length: hilos }, () => new Worker(new URL('./decodifica.js', import.meta.url), { type: 'module' })), url = origen || `https://huggingface.co/${X.repo}/resolve/${X.rev}/${X.fichero}`; let hechas = 0, bytes = 0;
  const caja = await (self.caches ? caches.open('testigos-' + X.rev.slice(0, 8)).catch(() => 0) : 0), total = X.capas.slice(0, L).reduce((s, c) => s + Object.values(c).reduce((a, b) => a + b[1], 0), 0);
  const cuenta = async (x, d, k) => { const rd = x.body.getReader(); let n = k; for (;;) { const { done, value } = await rd.read(); if (done) return n; d.set(value, n); n += value.length; bytes += value.length; aviso('Bajando el modelo', Math.min(1, bytes / total)); } };
  async function baja(l) { const r = Object.values(X.capas[l]), a = Math.min(...r.map(t => t[0])), b = Math.max(...r.map(t => t[0] + t[1])), cl = `https://testigos.local/${X.rev}/${l}`, c = caja && await caja.match(cl).catch(() => 0); if (c) { bytes += b - a; return [a, await c.arrayBuffer()]; }
    for (let i = 0; ; i++) { const antes = bytes; try { const d = new Uint8Array(b - a); let n = 0;
        if (origen === 'propio') for (let k = 0; k < X.propias[l]; k++) { const x = await fetch(`${base}capas/${String(l).padStart(2, '0')}.${k}.bin`); if (!x.ok) throw Error('red ' + x.status); n = await cuenta(x, d, n); }
        else { const x = await fetch(url, { headers: { Range: `bytes=${a}-${b - 1}` } }); if (x.status !== 206) throw Error('red ' + x.status); n = await cuenta(x, d, 0); }
        if (n !== b - a) throw Error('corte'); if (caja) caja.put(cl, new Response(d.slice())).catch(() => 0); return [a, d.buffer]; } catch (e) { bytes = antes; if (i > 4) throw e; await new Promise(s => setTimeout(s, 700 * (i + 1))); } } }
  let sig = 0; await Promise.all(obreros.map(async w => { while (sig < L) { const l = sig++, [ba, bf] = await baja(l), r = await new Promise((si, no) => { w.onmessage = e => si(e.data.out); w.onerror = e => no(Error('obrero ' + e.message)); w.postMessage({ id: l, base: ba, partes: X.capas[l], buf: bf }, [bf]); });
    const W = {}; for (const n in r) W[n] = { f: r[n].f, w: sube(r[n].w), s: sube(r[n].s) }; const ck = f(Pmax * D), cv = f(Pmax * D), mat = (n, x, s, y_) => W[n].f === 'A' ? liga('matA', W[n].w, W[n].s, x, s, y_) : liga('matB', W[n].w, W[n].s, x, y_);
    C[l] = { q: mat('q', nB, xs, q), k: mat('k', nB, xs, k), v: mat('v', nB, xs, v), gi: liga('gira', q, k, v, ck, cv), pt: liga('puntua', q, ck, A), mz: liga('mezcla', A, cv, o), o: mat('o', o, xs, y), g: mat('g', nB, xs, g), u: mat('u', nB, xs, u), d: mat('d', g, xs, y), ck, cv }; hechas++; aviso('Bajando el modelo', Math.min(1, bytes / total)); } })); obreros.forEach(w => w.terminate());

  // entrada: filas de 4 bits descodificadas en el procesador
  const eB = new Uint8Array(ent, 0, nW), eS = new Uint16Array(ent, nW), h16 = new Float32Array(65536); { const a = new Float32Array(1), b = new Uint32Array(a.buffer); for (let i = 0; i < 65536; i++) { const s = (i & 0x8000) << 16, e = i >> 10 & 31, m = i & 1023; if (!e) h16[i] = (s ? -1 : 1) * m * 2 ** -24; else { b[0] = s | e + 112 << 23 | m << 13; h16[i] = a[0]; } } }
  const fila = (B, S, i, out, o0) => { for (let j = 0; j < D / 64; j++) { const b = i * D / 2 + j * 32, s = i * D / 16 + j * 4, a = h16[S[s]], c = h16[S[s + 1]], d = h16[S[s + 2]], e = h16[S[s + 3]]; for (let t = 0; t < 32; t++) { const w = B[b + t]; out[o0 + j * 64 + t] = ((w & 15) * a + c) / 256; out[o0 + j * 64 + 32 + t] = ((w >> 4) * d + e) / 256; } } };
  const oB = new Uint8Array(sal, 0, nW), oS = new Uint16Array(sal, nW), nf = new Float32Array(nor, 2 * X.L * D * 4, D);
  const direccion = i => { const a = new Float32Array(D); fila(oB, oS, i, a, 0); for (let j = 0; j < D; j++) a[j] *= nf[j]; return a; };
  let nQ = 0; const pon = d => { nQ = d ? d.length / D : 0; if (nQ) Q.writeBuffer(Qb, 0, d); };

  const paso = (pa, b, args, x, y1 = 1, z1 = 1) => { par.set(args, np * 64); pa.setPipeline(N[b.k].p); pa.setBindGroup(0, b.g, [np * 256]); pa.dispatchWorkgroups(x, y1, z1); np++; };
  // ids: fichas nuevas; pos0: cuántas hay ya en memoria; lee: si hay que leer capa a capa; borra: si se aplica la cirugía al último punto
  async function corre(ids, pos0, { lee: leer = true, borra = true, estados = false } = {}) {
    const T = ids.length; if (T > Tmax || pos0 + T > Pmax) throw Error('largo'); const e = new Float32Array(T * D); ids.forEach((t, i) => fila(eB, eS, t, e, i * D)); Q.writeBuffer(h, 0, e); np = 0; const cmds = [], d4 = D / 4, PT = Math.ceil((pos0 + T) / 32);
    const mt = (pa, b, R, Co) => paso(pa, b, [R, Co, T], Math.ceil(R / 64), T), cir = (pa) => { if (nQ && borra) { paso(pa, F.mi, [nQ, T - 1], Math.ceil(nQ / 64)); paso(pa, F.qu, [nQ, T - 1], 8); } };
    const lente = (pa, l) => { paso(pa, F.nl, [d4, 1, 2 * X.L, T - 1], 1); paso(pa, F.xl, [D / 32, 1], 1); paso(pa, F.ml, [V, D, 1], Math.ceil(V / 64)); paso(pa, F.re, [V, l * NG * 6], NG); };
    for (let l = 0; l <= L; l++) { const en = dev.createCommandEncoder(); let pa = en.beginComputePass(); if (l) { const c = C[l - 1];
        paso(pa, F.n, [d4, T, 2 * l - 2, 0], T); paso(pa, F.x, [D / 32, T], Math.ceil(D / 32 * T / 64)); mt(pa, c.q, D, D); mt(pa, c.k, D, D); mt(pa, c.v, D, D); paso(pa, c.gi, [T, pos0], 8, T); paso(pa, c.pt, [T, pos0, Pmax], PT, 16, T); paso(pa, F.p, [T, pos0, Pmax], 16, T); paso(pa, c.mz, [T, pos0, Pmax], 8, T); paso(pa, F.xo, [D / 32, T], Math.ceil(D / 32 * T / 64)); mt(pa, c.o, D, D); paso(pa, F.so, [T * d4], Math.ceil(T * d4 / 64));
        paso(pa, F.n, [d4, T, 2 * l - 1, 0], T); paso(pa, F.x, [D / 32, T], Math.ceil(D / 32 * T / 64)); mt(pa, c.g, FF, D); mt(pa, c.u, FF, D); paso(pa, F.pu, [T * FF / 4], Math.ceil(T * FF / 256)); if (c.d.k === 'matA') throw Error('d en A'); mt(pa, c.d, D, FF); paso(pa, F.so, [T * d4], Math.ceil(T * d4 / 64)); }
      cir(pa); if (leer || l === L) lente(pa, l); pa.end(); if (estados) en.copyBufferToBuffer(h, (T - 1) * D * 4, copiaH, l * D * 4, D * 4); cmds.push(en.finish()); }
    Q.writeBuffer(uni, 0, par, 0, np * 64); for (const c of cmds) Q.submit([c]); const en = dev.createCommandEncoder(); en.copyBufferToBuffer(res, 0, lec, 0, res.size); Q.submit([en.finish()]);
    await lec.mapAsync(1); const r = new Float32Array(lec.getMappedRange().slice(0)); lec.unmap(); let st = null; if (estados) { await copiaH.mapAsync(1); st = new Float32Array(copiaH.getMappedRange().slice(0)); copiaH.unmap(); }
    const capas = []; for (let l = leer ? 0 : L; l <= L; l++) { let M = -1e30, id = 0; for (let i = 0; i < NG; i++) { const a = r[(l * NG + i) * 6]; if (a > M) { M = a; id = r[(l * NG + i) * 6 + 1]; } } let s = [0, 0, 0, 0]; for (let i = 0; i < NG; i++) { const a = (l * NG + i) * 6, w = Math.exp(r[a] - M); for (let j = 0; j < 4; j++) s[j] += w * r[a + 2 + j]; } const t = s[0] + s[1] + s[2] + s[3]; capas.push({ id, p: 1 / t, en: s[1] / t, es: s[2] / t }); }
    return { capas, st }; }
  return { corre, pon, direccion, vocab, X, L, D, V, dev, info: ad.info, total, bufs: { h, nB, xs, q, k, v, A, o, y, g, u, nL, xL, z, res }, C };
}

// ---- vocabulario: une letras en trozos cada vez más largos, siempre primero el par más antiguo (como SentencePiece).
// Se trocea con el vocabulario entero y luego se pasa al recortado; lo que no esté en el recortado se parte en trozos que sí estén.
export function fichas(vocab, entero = vocab) { const mc = new Map(vocab.map((s, i) => [s, i])), me = entero === vocab ? mc : new Map(entero.map((s, i) => [s, i])), by = b => `<0x${b.toString(16).toUpperCase().padStart(2, '0')}>`;
  const une = (x, m) => { const S = []; for (const c of x) if (m.has(c)) S.push(c); else for (const b of new TextEncoder().encode(c)) S.push(by(b));
    for (;;) { let b = 1e9, k = -1; for (let i = 0; i < S.length - 1; i++) { if (S[i].startsWith('<0x') || S[i + 1].startsWith('<0x')) continue; const j = m.get(S[i] + S[i + 1]); if (j !== undefined && j < b) { b = j; k = i; } } if (k < 0) break; S.splice(k, 2, S[k] + S[k + 1]); } return S; };
  const parte = (t, inicio) => { const o = []; for (const s of une((inicio ? '▁' : '') + t.replace(/ /g, '▁'), me)) if (mc.has(s)) o.push(mc.get(s)); else for (const z of une(s, mc)) o.push(mc.get(z)); return o; };
  const junta = ids => { const b = []; for (const i of ids) { const s = vocab[i]; if (/^<0x..>$/.test(s)) b.push(parseInt(s.slice(3, 5), 16)); else if (i > 2) b.push(...new TextEncoder().encode(s.replace(/▁/g, ' '))); } return new TextDecoder().decode(new Uint8Array(b)); };
  return { parte, junta, m: mc }; }
