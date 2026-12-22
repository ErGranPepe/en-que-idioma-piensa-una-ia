// Testigos de perforación: cada modelo es una columna de roca; cada capa, un estrato.
// Azul (lapislázuli) = inglés, rojo (cinabrio) = español, verde (malaquita) = lengua de salida. El área de cada mineral es la probabilidad.
import * as T from './three.module.min.js';
const R0 = 2.8, LARGO = 62, PASO = 7.3, K = 64;
const carga = u => new Promise((si, no) => new T.TextureLoader().load(u, si, undefined, no));

export async function crea(canvas, modelos, { movil = false, dpr = Math.min(devicePixelRatio || 1, 2), conserva = false } = {}) {
  const r = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: conserva, powerPreference: 'high-performance' });
  r.toneMapping = T.AgXToneMapping; r.toneMappingExposure = 1.5; r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.shadowMap.autoUpdate = false;
  r.setPixelRatio(dpr); r.setClearColor(0x15181a);
  const esc = new T.Scene(), cam = new T.PerspectiveCamera(26, 1, 5, 700);
  esc.fog = new T.Fog(0x15181a, 190, 420);
  const [vetas, roca, rocaN, madera, maderaN] = await Promise.all(['vetas.webp', 'roca.jpg', 'roca-n.jpg', 'madera.jpg', 'madera-n.jpg'].map(carga));
  for (const t of [vetas, roca, rocaN, madera, maderaN]) { t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = Math.min(8, r.capabilities.getMaxAnisotropy()); }
  roca.colorSpace = madera.colorSpace = T.SRGBColorSpace;
  vetas.generateMipmaps = false; vetas.minFilter = T.LinearFilter;

  // ---- luz: un taller con un ventanal y dos paneles
  { const s = new T.Scene(), p = (w, h, x, y, z, i, c = 0xffffff) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(i), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
    s.background = new T.Color(0x0c0d0e).multiplyScalar(1.4);
    p(3.2, 26, -17, 12, -4, 7.0, 0xf2f6ff); p(2.6, 26, 15, 12, 2, 3.4, 0xffe6c4); p(24, 5, 0, 10, -22, 1.6, 0xdfe9ff); p(16, 26, -2, 24, 0, .55, 0xffffff); p(30, 30, 0, -14, 0, .25, 0x6b5236);
    const g = new T.PMREMGenerator(r); esc.environment = g.fromScene(s, .035).texture; esc.environmentIntensity = .72; g.dispose(); }
  const sol = new T.DirectionalLight(0xfff1dc, 2.7); sol.position.set(-46, 78, -34); sol.castShadow = true; sol.shadow.mapSize.set(movil ? 1024 : 2048, movil ? 1024 : 2048); sol.shadow.bias = -.0006; sol.shadow.normalBias = .12; sol.shadow.radius = 5;
  Object.assign(sol.shadow.camera, { left: -48, right: 48, top: 52, bottom: -52, near: 20, far: 190 }); esc.add(sol, sol.target);
  const n = modelos.length, ancho = n * PASO + 1.2, x0 = i => (i - (n - 1) / 2) * PASO;

  // ---- el cajón de madera
  const mat = (rep, tinte = 0xffffff, ro = .62) => { const a = madera.clone(), b = maderaN.clone(); a.repeat.set(...rep); b.repeat.set(...rep); a.needsUpdate = b.needsUpdate = true; return new T.MeshStandardMaterial({ map: a, normalMap: b, normalScale: new T.Vector2(.7, .7), roughness: ro, color: tinte }); };
  const caja = (w, h, d, x, y, z, m, giro) => { const g = new T.BoxGeometry(w, h, d), u = g.attributes.uv, p = g.attributes.position, q = g.attributes.normal;
    for (let i = 0; i < p.count; i++) { const arriba = Math.abs(q.getY(i)) > .5, lado = Math.abs(q.getX(i)) > .5; let a = arriba ? p.getX(i) : lado ? p.getY(i) : p.getX(i), b = arriba || lado ? p.getZ(i) : p.getY(i); if (giro) [a, b] = [b, a]; u.setXY(i, a / 42 + x * .137, b / 84 + z * .091 + x * .31); }
    const o = new T.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; esc.add(o); return o; };
  const M1 = mat([1, 1], 0xc9a77c), M2 = mat([1, 1], 0xd8b68a), M3 = mat([1, 1], 0x93744f);
  const zA = -LARGO / 2 - 1.6, zB = LARGO / 2 + 8.6, zM = (zA + zB) / 2, zL = zB - zA;
  caja(ancho, .8, zL, 0, -3.3, zM, M3);
  for (let i = 0; i <= n; i++) if (i && i < n) caja(.55, 3.1, LARGO + 2.4, x0(i) - PASO / 2, -1.55, -.4, M1);
  caja(1.7, 6.2, zL + 3.4, -ancho / 2 - .85, -.6, zM, M2); caja(1.7, 6.2, zL + 3.4, ancho / 2 + .85, -.6, zM, M2);
  caja(ancho, 6.2, 1.7, 0, -.6, zA - .85, M2, true); caja(ancho, 6.2, 1.7, 0, -.6, zB + .85, M2, true); caja(ancho, 3.1, .6, 0, -1.55, LARGO / 2 + 1.1, M1, true);
  { const m = new T.Mesh(new T.PlaneGeometry(900, 900), new T.MeshStandardMaterial({ color: 0x2b3033, roughness: .82, metalness: 0 })); m.rotation.x = -Math.PI / 2; m.position.y = -3.8; m.receiveShadow = true; esc.add(m); }

  // ---- datos por estrato, en dos texturas para poder fundir de una a otra
  const nueva = () => { const t = new T.DataTexture(new Float32Array(K * 8 * 4), K, 8, T.RGBAFormat, T.FloatType); t.minFilter = t.magFilter = T.NearestFilter; t.needsUpdate = true; return t; };
  const P0 = nueva(), P1 = nueva(), comun = { tP0: { value: P0 }, tP1: { value: P1 }, mezcla: { value: 0 }, tV: { value: vetas }, tR: { value: roca } };
  const pon = (t, i, filas) => { const L = modelos[i].capas; for (let l = 0; l < L; l++) for (let k = 0; k < 4; k++) t.image.data[(i * K + l) * 4 + k] = filas[l][k] || 0; t.needsUpdate = true; };

  // ---- testigos
  const geo = new T.CylinderGeometry(R0, R0, LARGO, 88, 1, true, 0, Math.PI * 2); geo.rotateX(-Math.PI / 2);
  { const p = geo.attributes.position, u = geo.attributes.uv, son = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { let a = Math.atan2(p.getX(i), p.getY(i)) / (2 * Math.PI) + .5; const k = i % 89; a = .5 + ((k / 88) - .5); const v = .5 - p.getZ(i) / LARGO; son[i * 2] = a; son[i * 2 + 1] = v; u.setXY(i, a, v * LARGO / (2 * Math.PI * R0)); }
    // giro para que la mitad (.5) mire hacia arriba
    geo.setAttribute('son', new T.BufferAttribute(son, 2)); const q = geo.attributes.position, nn = geo.attributes.normal; for (let i = 0; i < q.count; i++) { const a = (son[i * 2] - .5) * 2 * Math.PI, s = Math.sin(a), c = Math.cos(a); q.setX(i, s * R0); q.setY(i, c * R0); nn.setXYZ(i, s, c, 0); } }
  const TX = movil ? 512 : 768, lienzos = [];
  const testigos = modelos.map((m, i) => {
    const cv = document.createElement('canvas'); cv.width = 8; cv.height = 8; const tx = new T.CanvasTexture(cv); tx.anisotropy = 8; lienzos.push({ cv, tx });
    const u = { fila: { value: i }, nC: { value: m.capas }, tT: { value: tx }, hueco: { value: 0 }, letra: { value: 1 }, sonda: { value: 2 }, ...comun };
    const ma = new T.MeshPhysicalMaterial({ roughness: .4, normalMap: rocaN, normalScale: new T.Vector2(.55, .55), clearcoat: .55, clearcoatRoughness: .13 });
    ma.onBeforeCompile = s => { Object.assign(s.uniforms, u);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 son; varying vec2 vS;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvS=son;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec2 vS; uniform sampler2D tP0,tP1,tV,tR,tT; uniform float fila,nC,mezcla,hueco,letra,sonda; float gAz,gRo,gVe,gHu,gTx,gRa;
float az(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
vec4 dato(sampler2D t,float l){return texture2D(t,vec2((l+.5)/64.,(fila+.5)/8.));}
vec3 abulta(vec3 p,vec3 N,float h,float dir){vec3 a=dFdx(p),b=dFdy(p),r1=cross(b,N),r2=cross(N,a);float d=dot(a,r1)*dir;vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*N-g);}`)
        .replace('#include <map_fragment>', `
float LL=vS.y*nC, l=clamp(floor(LL),0.,nC-1.), fr=LL-l; vec4 pA=dato(tP0,l), pB=dato(tP1,l), p=mix(pA,pB,mezcla);
vec2 uv=vec2(mod(fila,2.)>.5?1.-vS.x:vS.x, vS.y+fila*.2371); vec4 V=texture2D(tV,uv); vec3 ro=texture2D(tR,vec2(vS.x,vS.y*3.524+fila*.31)).rgb; float fi=(texture2D(tR,vS*vec2(2.3,8.1)+.37).g-.42)*.030; V.r=clamp(V.r+fi*step(.02,V.r)*step(V.r,.98),0.,1.); V.g=clamp(V.g-fi*step(.02,V.g)*step(V.g,.98),0.,1.); float w1=fwidth(V.r)*.75+.004, w2=fwidth(V.g)*.75+.004;
#define UMB(v,q,w) (smoothstep((q)+w,(q)-w,v)*smoothstep(0.,.012,q))
gHu=UMB(V.r,pA.r,w1)*hueco; gAz=UMB(V.r,p.r,w1)*(1.-hueco); gVe=UMB(1.-V.r,p.b,w1)*(1.-gAz); gRo=UMB(V.g,p.g/max(.02,1.-p.r-p.b),w2)*(1.-gAz)*(1.-gVe)*(1.-gHu*.0);
float tono=.62+.26*az(vec2(l,fila*3.1))+.42*(V.b-.5);
ro=ro*ro*mix(vec3(.50,.53,.57),vec3(.60,.55,.49),az(vec2(fila*7.7,l*.37)))*tono; float gr=dot(ro,vec3(.33)); float ch=az(floor(vS*vec2(420.,1480.)));
vec3 laz=vec3(.006,.022,.300)*(.55+1.7*gr)+vec3(.004,.020,.120)*V.b; laz=mix(laz,vec3(.72,.52,.16),step(.9915,ch)); laz=mix(laz,vec3(.55,.62,.74),smoothstep(.62,.9,texture2D(tR,vS*vec2(1.7,6.1)).g)*.16);
vec3 cin=vec3(.520,.010,.006)*(.55+1.7*gr)+vec3(.09,.0,.0)*V.b; vec3 mal=vec3(.018,.26,.13)*(.55+1.6*gr);
vec3 c=ro; c=mix(c,mal,gVe); c=mix(c,cin,gRo); c=mix(c,laz,gAz); c=mix(c,ro*.13,gHu);
gRa=smoothstep(.050,.0,min(fr,1.-fr)*62./nC-.02*V.b)*(l<.5&&fr<.5||l>nC-1.5&&fr>.5?0.:1.); c*=1.-.72*gRa;
vec2 te=vec2((vS.x-.24)/.52,vS.y); gTx=(te.x>0.&&te.x<1.)?texture2D(tT,te).r*letra:0.; c=mix(c,vec3(.90,.90,.86),gTx*.96);
float cer=smoothstep(1.6/62.,0.,abs(vS.y-sonda)); c*=1.+.55*cer;
diffuseColor.rgb=c;`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(mix(.50,.30,max(gAz,max(gRo,gVe))),.78,max(gTx,gHu));')
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
normal=abulta(-vViewPosition,normal,-.085*gRa-.20*gHu-.035*gTx+.02*max(gAz,gRo),faceDirection);`)
        .replace('#include <clearcoat_normal_fragment_begin>', '#include <clearcoat_normal_fragment_begin>\nclearcoatNormal=normalize(mix(clearcoatNormal,normal,.55));')
        .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat*=1.-.85*max(max(gTx,gHu),gRa);'); };
    const o = new T.Mesh(geo, ma); o.position.set(x0(i), -.05, 0); o.castShadow = o.receiveShadow = true; esc.add(o);
    const tapa = new T.Mesh(new T.CircleGeometry(R0, 48), new T.MeshStandardMaterial({ map: roca, color: 0x6a6f73, roughness: .7 })); tapa.position.set(x0(i), -.05, LARGO / 2); esc.add(tapa);
    return { o, u, m, x: x0(i) }; });

  // ---- anillo de latón: la sonda
  const lat = new T.MeshStandardMaterial({ color: 0xd9a441, metalness: 1, roughness: .24 }), anillo = new T.Group();
  for (const [ra, tu] of [[R0 + .22, .16]]) { const t = new T.Mesh(new T.TorusGeometry(ra, tu, 14, 72), lat); t.castShadow = true; anillo.add(t); } anillo.visible = false; esc.add(anillo);

  // ---- palabras grabadas: una por estrato
  function palabras(i, lista, alto = 4096) {                    // lista: [texto, clase, prob] por capa
    const { cv, tx } = lienzos[i], L = modelos[i].capas, H = movil ? 2048 : alto; if (cv.width !== TX || cv.height !== H) { cv.width = TX; cv.height = H; tx.dispose(); }
    const x = cv.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, TX, H); x.textAlign = 'center'; x.textBaseline = 'middle';
    const h = H / L, ex = (TX / (.52 * 2 * Math.PI * R0)) / (H / LARGO);       // píxeles por cm a lo ancho / a lo largo
    lista.forEach(([t, c], l) => { if (!t) return; const cm = Math.min(1.02, LARGO / L * .62), py = cm * H / LARGO; x.save(); x.translate(TX / 2, H - (l + .5) * h); x.scale(ex, 1);
      x.font = `${c ? 700 : 500} ${py}px Archivo, sans-serif`; const mx = TX / ex * .80, w = x.measureText(t).width; if (w > mx) x.scale(mx / w, Math.max(.62, mx / w)); x.fillStyle = c ? '#fff' : 'rgba(255,255,255,.34)'; x.fillText(t, 0, py * .04); x.restore(); });
    tx.needsUpdate = true; }
  function rotula(i, a, b, desde = 2.2) {                       // desde: a qué distancia del pie empieza el nombre
    const { cv, tx } = lienzos[i], H = 2048, X = 384; if (cv.width !== X || cv.height !== H) { cv.width = X; cv.height = H; tx.dispose(); }
    const x = cv.getContext('2d'), sx = X / (.52 * 2 * Math.PI * R0), sy = H / LARGO; x.fillStyle = '#000'; x.fillRect(0, 0, X, H); x.save(); x.translate(X / 2, H - desde * sy); x.scale(sx, sy); x.rotate(-Math.PI / 2); x.scale(.01, .01);
    x.textBaseline = 'middle'; x.fillStyle = '#fff'; x.font = '800 250px Archivo, sans-serif'; const w = x.measureText(a).width; x.font = '500 185px Archivo, sans-serif'; const w2 = x.measureText(b).width, k = Math.min(1, 3350 / (w + 90 + w2)); x.scale(k, k);
    x.font = '800 250px Archivo, sans-serif'; x.fillText(a, 0, 8); x.font = '500 185px Archivo, sans-serif'; x.fillText(b, w + 90, 14); x.restore(); tx.needsUpdate = true; }
  function letra(i, t, desde = 7) {                              // una letra sola, grande y derecha, cerca del pie
    const { cv, tx } = lienzos[i], H = 2048, X = 384; if (cv.width !== X || cv.height !== H) { cv.width = X; cv.height = H; tx.dispose(); }
    const x = cv.getContext('2d'), sx = X / (.52 * 2 * Math.PI * R0), sy = H / LARGO; x.fillStyle = '#000'; x.fillRect(0, 0, X, H); x.save(); x.translate(X / 2, H - desde * sy); x.scale(sx * .01, sy * .01); x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#fff'; x.font = '800 420px Archivo, sans-serif'; x.fillText(t, 0, 0); x.restore(); tx.needsUpdate = true; }
  const sinPalabras = i => { const { cv, tx } = lienzos[i]; if (cv.width === 8) return; tx.dispose(); cv.width = cv.height = 8; tx.needsUpdate = true; };

  // ---- cámara: se dice qué hay que ver (centro x,z, ancho visible y alto visible) y desde qué inclinación
  const pose = { x: 0, z: zM, w: ancho + 7, h: zL + 9, inc: .30, giro: 0 }; let W = 1, Hh = 1, mar = { ar: 0, ab: 0, iz: 0 };
  function camara(q = pose) { const util = Math.max(80, Hh - mar.ar - mar.ab), tan = Math.tan(cam.fov * Math.PI / 360); const d = Math.max(q.h * Math.cos(q.inc * .6) / 2 / (tan * util / Hh), q.w / 2 / (tan * (W - mar.iz) / Hh));
    esc.fog.near = Math.max(190, d * 1.25); esc.fog.far = Math.max(420, d * 2.7);                    // la niebla empieza siempre detrás del cajón, esté la cámara cerca o lejos
    const desp = (mar.ab - mar.ar) / 2 / Hh * 2 * d * tan; cam.position.set(q.x + Math.sin(q.giro) * d * .5, Math.cos(q.inc) * d, q.z + Math.sin(q.inc) * d); cam.up.set(0, 0, -1); cam.lookAt(q.x, 0, q.z); cam.updateMatrixWorld();
    cam.setViewOffset(W, Hh, -mar.iz / 2, (mar.ab - mar.ar) / 2, W, Hh); return desp; }
  function medida(w, h, m = {}) { W = w; Hh = h; mar = { ar: 0, ab: 0, iz: 0, ...m }; r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
  const proyecta = (x, y, z) => { const v = new T.Vector3(x, y, z).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * Hh]; };
  let sombra = true;
  function pinta() { camara(); if (sombra) { r.shadowMap.needsUpdate = true; sombra = false; } r.render(esc, cam); }
  const vista = { todo: () => ({ x: 0, z: zM, w: ancho * 1.07 + 5.5, h: zL + 6, inc: .30, giro: 0 }), uno: (i, z = 0, w = 10.5) => ({ x: x0(i), z, w, h: 1, inc: .34, giro: 0 }), juntos: (z, w = ancho + .5) => ({ x: 0, z, w, h: 1, inc: .34, giro: 0 }) };
  const zDe = (i, l) => LARGO / 2 - (l + .5) / modelos[i].capas * LARGO;
  return { r, esc, cam, pose, testigos, comun, P0, P1, pon, palabras, rotula, letra, sinPalabras, medida, pinta, proyecta, vista, zDe, x0, anillo, LARGO, R0, zA, zB, ancho, sombrea: () => sombra = true, prepara: () => r.compileAsync ? r.compileAsync(esc, cam) : 0 };
}
