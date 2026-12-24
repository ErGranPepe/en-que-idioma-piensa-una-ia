// Seis IA, seis dietas: la misma IA de OpenEuroLLM, entrenada seis veces desde cero con más o menos inglés.
import { crea } from './escena.js';
import D from './datos-mezclas.js';
import { estudio } from './mezclas-estudio.js';
const $ = s => document.querySelector(s), q = new URLSearchParams(location.search), quieto = matchMedia('(prefers-reduced-motion:reduce)').matches;
const n1 = (v, d = 0) => v.toLocaleString('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d }), veces = v => v >= 10 ? n1(v) : n1(v, 1);
const M = id => D.modelos.find(m => m.id === id), P1 = id => D.primero.find(m => m.id === id), SEIS = ['en', '9010', '8020', '7030', '6040', '5050'], MULTI = SEIS.slice(1);
const movil = () => innerWidth < 900, ing = id => M(id).ingles, pct = p => Math.max(1, Math.round(100 * p / 953675));
const com = D.extra['cruc_es|en'], comFr = D.extra['cruc_es|fr'], divCom = id => Math.exp(com.pierde[id]);
const mejor = MULTI.reduce((a, b) => com.pierde[b] < com.pierde[a] ? b : a), peor = MULTI.reduce((a, b) => com.pierde[b] > com.pierde[a] ? b : a);
const S = { paso: 0, w: 'water', dicho: null, libre: false }, ms = SEIS.map(id => ({ id, capas: M(id).capas }));
await Promise.all([document.fonts.load('800 40px Archivo'), document.fonts.load('500 40px Archivo')]).catch(() => 0);
$('#estudio').innerHTML = estudio(D);
const E = await crea($('#c'), ms, { movil: movil(), dpr: +(q.get('dpr') || Math.min(devicePixelRatio || 1, movil() ? 2 : 1.75)), conserva: q.has('film') }).catch(() => null);
if (!E) { $('#ficha').innerHTML = `<p>A la que menos inglés leyó le duele más perderlo. Este navegador no puede mover la roca en 3D, pero el estudio entero está aquí debajo.</p><div class="fila"><button class="boton" id="baja">Ver el estudio</button></div>`; $('#baja').onclick = () => $('#estudio').scrollIntoView(); window.listo = 2; await new Promise(() => 0); }      // sin 3D se queda la foto y el estudio
window.E = E; window.S = S;

// ---- lo que enseña cada testigo
let vis = SEIS.map(M);
function carga(lista) { vis = lista; lista.forEach((m, i) => { ms[i].capas = m.capas; E.testigos[i].u.nC.value = m.capas; }); }
const media = (t, lista = vis) => lista.forEach((m, i) => E.pon(t, i, m.curva.en.map((v, k) => [v / 100, m.curva.es[k] / 100, 0, 0])));
function palabra(t, w = S.w) { vis.forEach((m, i) => { const v = m.vis[w], d0 = v.d0 - 1, de = (k, no, si) => k < d0 ? no : si(k - d0), K = [...Array(m.capas).keys()]; E.pon(t, i, K.map(k => de(k, [0, 0, 0, 0], j => [v.v[j][0], v.v[j][1], 0, 0]))); E.palabras(i, K.map(k => de(k, ['', ''], j => v.w[j]))); }); }
const entera = () => { E.comun.mezcla.value = 0; E.testigos.forEach(t => t.u.hueco.value = 0); };
const rotulos = v => { $('#nombres').innerHTML = v.map(t => `<span>${t}</span>`).join(''); };
// cada etiqueta: [grabado grueso, grabado fino, encima en el móvil]
const deMezcla = m => [`${m.ingles} %`, m.tam === '9B' ? 'de inglés · 9B' : 'de inglés', m.tam === '9B' ? `${m.ingles} % 9B` : `${m.ingles} %`];
const dePaso = p => [`${pct(p.paso)} %`, 'del entrenamiento', `${pct(p.paso)} %`];
const deVara = m => m.ingles ? ['OpenEuroLLM', `${m.tam} · ${m.ingles} %`, `Euro ${m.tam}`] : [m.nombre, m.tam, m.nombre === 'Salamandra' ? `Sal. ${m.tam}` : m.nombre];
function nombres(et = deMezcla) { const v = vis.map(et); rotulos(v.map(x => x[2])); v.forEach((x, i) => movil() ? E.sinPalabras(i) : E.rotula(i, x[0], x[1])); }

// ---- animación: solo se pinta cuando algo cambia
let anim = [], pide = true, T_ = 0; const reloj = () => q.has('film') ? T_ : performance.now() / 1000, suave = t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
function va(dur, f, luego, curva = suave) { if (quieto && !q.has('film')) { f(1); pide = true; luego && luego(); return; } anim.push({ t0: reloj(), dur, f, luego, curva }); }
function pulso() { const t = reloj(), hay = anim.length; for (const a of [...anim]) { const u = Math.min(1, (t - a.t0) / a.dur); a.f(a.curva(u)); if (u >= 1) { anim.splice(anim.indexOf(a), 1); a.luego && a.luego(); } } if (hay || pide) { pide = false; E.pinta(); etiquetas(); } }
function camara(v, dur = 1.5, luego) { const a = { ...E.pose }; anim = anim.filter(x => !x.cam); va(dur, u => { for (const k in v) E.pose[k] = a[k] + (v[k] - a[k]) * u; }, luego); if (anim.length) anim[anim.length - 1].cam = 1; }
const uni = (o, v, dur) => { const a = o.value; va(dur, u => o.value = a + (v - a) * u); };
const borra = (dur = 1.6, tras = 1) => va(tras, () => 0, () => E.testigos.forEach(t => uni(t.u.hueco, 1, dur)));
// en el móvil se ve solo la mitad de arriba de la roca, que es donde pasa todo, y ocupa el ancho entero
const margen = () => !movil() ? 20 : S.paso || S.libre ? 46 : Math.max(0, $('#titulo').getBoundingClientRect().height - 40);
const alto = w => { const c = $('#sala').getBoundingClientRect(); return (c.height - $('#ficha').getBoundingClientRect().height - margen()) * w / c.width / .93; };
const arriba = w => E.vista.juntos(-E.LARGO / 2 - .6 + alto(w) / 2, w);
const cerca = () => movil() ? arriba(E.ancho - .4) : E.vista.juntos(E.zDe(0, 24 * .785), E.ancho + 2.2);
const lejos = () => movil() ? arriba(S.paso ? E.ancho - .4 : E.ancho + 2.4) : E.vista.todo();

// ---- pasos del recorrido
const ley = () => `<div class="ley"><span><i style="background:var(--en)"></i>palabra inglesa</span><span><i style="background:var(--es)"></i>palabra española</span><span><i style="background:var(--roca)"></i>aún ilegible</span></div>`;
const boton = (t, id, c = '') => `<button class="boton ${c}" id="${id}">${t}</button>`;
const nav = (sig = 'Seguir') => `<div class="fila">${S.paso ? boton('Atrás', 'atras', 'b') : ''}${boton(sig, 'sigue')}<span class="pasos">${S.paso + 1} de ${PASOS.length}</span></div>`;
const barra = (n, v, max, c, t) => `<span>${n}</span><i style="width:${Math.max(1, v / max * 100)}%;background:${c}"></i><b>${t}</b>`;
const barras = (v, c = 'var(--en)', fmt = veces) => { const mx = Math.max(...v.map(x => x[1])); return `<div class="mini">${v.map(([n, x]) => barra(n, x, mx, c, fmt(x))).join('')}</div>`; };
const PUNTOS = D.puntos['5050'] || [], PS = PUNTOS.length >= 6 ? PUNTOS.slice(-6) : null;
const PASOS = window.PASOS = [
  { todo: 1, pon() { carga(SEIS.map(M)); entera(); media(E.P0); vis.forEach((m, i) => movil() ? E.letra(i, `${m.ingles}`, Math.max(7, E.LARGO + .6 - alto(E.ancho + 2.4) + 3.4)) : E.rotula(i, `${m.ingles} %`, 'de inglés')); camara(lejos(), 1.2); },
    html: () => `<div><h2>Si les quito el inglés, ¿a cuál le dolerá menos?</h2><p>Son la misma IA, entrenada seis veces desde cero. Solo cambia cuánto inglés leyó: del ${ing('en')} % al ${ing('5050')} % de todo lo que leyó. Aquí las seis rellenan un crucigrama en español.</p></div>${ley()}<div class="letras" role="group" aria-label="Elige una: cuánto inglés leyó">${SEIS.map(id => `<button class="boton b" data-e="${id}" aria-label="La que leyó un ${ing(id)} % de inglés">${ing(id)} %</button>`).join('')}</div>` },
  { todo: 1, pon() { carga(SEIS.map(M)); entera(); media(E.P0); nombres(); camara(lejos(), 1.2); borra(); },
    html: () => { const r = S.dicho === null ? '' : S.dicho === mejor ? `<p><b>Acertaste.</b> A la de ${ing(mejor)} % es a la que menos le duele.</p>` : S.dicho === 'en' ? `<p>La de ${ing('en')} % casi no sabe español: acierta ${n1(M('en').aciertos.cruc_es)} de cada 100. La dejo aparte.</p>` : S.dicho === peor ? `<p><b>Es justo al revés.</b> Es a la que más le duele.</p>` : `<p><b>No.</b> A la que menos le duele es a la de ${ing(mejor)} %.</p>`;
      return `<div><h2>A la que menos inglés leyó le duele más</h2>${r}<p>Les borro la palabra inglesa de dentro. Sus opciones de acertar se dividen, de media, entre:</p></div>${barras(MULTI.map(id => [`${ing(id)} % de inglés`, divCom(id)]))}<p class="nota">En las ${com.n} palabras que aciertan las cinco${S.dicho === 'en' ? '' : `. La de ${ing('en')} % casi no sabe español y la dejo aparte`}.</p>${nav()}`; } },
  { cerca: 1, pon() { carga(SEIS.map(M)); S.w = 'water'; entera(); rotulos(vis.map(m => `${m.ingles} %`)); palabra(E.P0); camara(cerca(), 1.8); },
    html: () => { const p = D.palabras.water; return `<div><h2>Las seis piensan «${p.en}»</h2><p>Les doy «${p.pista_es}». Por dentro, las seis llevan escrito «${p.en}» varias capas antes de decir «${p.es}». También la que leyó menos inglés.</p></div>${nav()}`; } },
  { todo: 1, pon() { carga(SEIS.map(M)); entera(); media(E.P0); nombres(); camara(lejos(), 1); },
    html: () => `<div><h2>Lo que cambia es la seguridad</h2><p>Las que leyeron menos inglés leyeron más español, y en general llegan más seguras a la respuesta. Antes de borrar nada, sus opciones a favor son:</p></div>${barras(MULTI.map(id => [`${ing(id)} % de inglés`, Math.exp(com.parte[id])]), 'var(--es)', x => `${veces(x)} a 1`)}<p>Cuanto más segura, más cae al quitarle el apoyo. Si comparo respuestas que parten igual de seguras, la diferencia entre las cinco casi desaparece.</p>${nav()}` },
  { todo: 1, pon() { carga(SEIS.map(M)); entera(); media(E.P0); nombres(); camara(lejos(), 1); },
    html: () => { const sc = D.solape_cuenta.fr; return `<div><h2>Con la palabra francesa sí hay orden</h2><p>Si en vez de la inglesa les borro la francesa, duele menos. Pero cuanto menos inglés leyó, más le duele: sus opciones se dividen entre</p></div>${barras(MULTI.map(id => [`${ing(id)} % de inglés`, Math.exp(comFr.pierde[id])]), 'var(--ob)')}${sc ? `<p class="nota">No es solo que dentro de ellas el francés se parezca más al español: eso explica poco. Parece que se apoyan más en la palabra francesa por el camino.</p>` : `<p class="nota">En las ${comFr.n} palabras que aciertan las cinco.</p>`}${nav()}`; } },
  { todo: 1, pon() { carga(['en', '9010', '9b8020', '7030', '9b6040', '5050'].map(M)); entera(); media(E.P0); nombres(); camara(lejos(), 1.2); },
    html: () => `<div><h2>Más grande tampoco se suelta</h2><p>Cambio dos por sus hermanas grandes, más de cuatro veces mayores. Sin la palabra inglesa, sus opciones se dividen entre:</p></div>${barras([['8020', '9b8020'], ['6040', '9b6040']].flat().map(id => [`${ing(id)} % de inglés <small>${M(id).tam}</small>`, M(id).cruc_es_95.divide]))}<p>Les duele más, no menos, porque van más seguras. Comparando respuestas igual de seguras, la diferencia cabe en el azar.</p>${nav()}` },
  ...(PS ? [{ todo: 1, pon() { carga(PS.map(p => ({ ...p, capas: 24 }))); entera(); media(E.P0); nombres(dePaso); camara(lejos(), 1.2); },
    html: () => { const pe = D.extra.puntos?.['5050'] || [], f = it => pe.find(e => e.paso === it), con = PS.filter(p => f(p.paso)?.pierde != null), ini = con[0], fin = PS.at(-1); return `<div><h2>El inglés llega con el español</h2><p>Abro la de ${ing('5050')} % en seis momentos de su entrenamiento. Al principio no acierta casi nada: ${n1(PS[0].aciertos)} de cada 100. La palabra inglesa aparece por dentro a la vez que aprende a contestar en español.</p></div>${barras(PS.map(p => [`Al ${pct(p.paso)} %`, p.aciertos]), 'var(--es)', x => `${n1(x)} aciertos`)}${ini ? `<p class="nota">Y en cuanto acierta, perder el inglés ya le duele: sus opciones se dividen entre ${veces(Math.exp(f(ini.paso).pierde))} al ${pct(ini.paso)} % del camino y entre ${veces(Math.exp(f(fin.paso)?.pierde ?? M('5050').cruc_es_95.pierde[0]))} al final.</p>` : ''}${nav()}`; } }] : []),
  { todo: 1, pon() { carga([...['alia40', 's2', 's7', 'llama8'].map(P1), M('5050'), M('9b6040')]); entera(); media(E.P0); nombres(deVara); camara(lejos(), 1.2); borra(); },
    html: () => { const O = D.otras, v = [...['alia40', 's2', 's7', 'llama8'].map(id => [`${O[id].nombre}`, O[id].divide]), ...['5050', '9b6040'].map(id => [`OpenEuroLLM ${M(id).tam} <small>${ing(id)} %</small>`, M(id).cruc_es_95.divide])];
      return `<div><h2>Entonces, ¿qué tiene ALIA?</h2><p>Con la misma vara de los estudios anteriores, sin la palabra inglesa sus opciones se dividen entre:</p></div>${barras(v)}<p>Leer menos inglés no explica lo de ALIA, ni crecer. Quedan otras pistas: cuánto español leyó, cómo trocea las palabras o cuánto entrenó. Es lo siguiente que voy a mirar.</p>${nav()}`; } },
  { todo: 1, pon() { carga(SEIS.map(M)); entera(); media(E.P0); nombres(); camara(lejos(), 1); },
    html: () => { const v = D.pre.veredicto, si = Object.values(v).filter(Boolean).length; return `<div><h2>Leer menos inglés no la suelta</h2><p>Ni leer menos de la mitad en inglés ni crecer sueltan a una IA del inglés. Lo que cambia es lo segura que está.</p><p>Acerté ${si} de mis ${Object.keys(v).length} predicciones. Las escribí antes de medir y están abajo, con las que fallé.</p></div><div class="fila">${boton('Explorar', 'explora')}${boton('Ver el estudio', 'baja', 'b')}</div>`; } }];

function paso(k) { S.paso = Math.max(0, Math.min(PASOS.length - 1, k)); S.libre = false; anim = []; $('#sala').classList.toggle('dentro', S.paso > 0); $('#ficha').innerHTML = PASOS[S.paso].html(); une(); encaja(); PASOS[S.paso].pon(); pide = true; }
function elige(id) { S.dicho = id; paso(1); }
function une() { const on = (i, f) => { const b = document.getElementById(i); if (b) b.onclick = f; }; on('sigue', () => paso(S.paso + 1)); on('atras', () => paso(S.paso - 1)); on('explora', () => libre()); on('baja', () => $('#estudio').scrollIntoView()); $('#ficha').querySelectorAll('[data-e]').forEach(b => b.onclick = () => elige(b.dataset.e)); }

// ---- exploración libre: una palabra, las seis
function libre() { S.libre = true; anim = []; carga(SEIS.map(M)); entera(); $('#sala').classList.add('dentro'); const p = D.palabras[S.w], si = vis.filter(m => m.vis[S.w].ok);
  rotulos(vis.map(m => `${m.ingles} %`)); palabra(E.P0);
  $('#ficha').innerHTML = `<p>Les doy «${p.pista_es}». La respuesta es <b>${p.es}</b>. ${si.length === 6 ? 'Aciertan las seis.' : si.length ? `Acierta${si.length > 1 ? 'n' : ''} ${si.length} de seis.` : 'No acierta ninguna.'}</p><div class="chips" role="group" aria-label="Palabra">${Object.keys(D.palabras).map(w => `<button class="chip" aria-pressed="${S.w === w}" data-w="${w}">${D.palabras[w].es}</button>`).join('')}</div>${ley()}<div class="fila">${boton('Volver al principio', 'otra', 'b')}${boton('Ver el estudio', 'baja', 'b')}</div>`;
  $('#ficha').querySelectorAll('[data-w]').forEach(b => b.onclick = () => { S.w = b.dataset.w; libre(); }); $('#ficha').querySelectorAll('[aria-pressed=true]').forEach(b => { const c = b.parentElement; c.scrollLeft = b.offsetLeft - c.clientWidth / 2 + b.offsetWidth / 2; });
  une(); const o = document.getElementById('otra'); if (o) o.onclick = () => paso(0); encaja(); camara(cerca(), .7); }
$('#c').addEventListener('click', e => { if (S.libre || S.paso) return; let b = -1, d = 1e9; ms.forEach((_, i) => { const x = Math.abs(E.proyecta(E.x0(i), 2, 6)[0] - e.offsetX); if (x < d) { d = x; b = i; } }); elige(SEIS[b]); });

// ---- encaje y nombres encima de cada columna
function etiquetas() { const si = S.libre || PASOS[S.paso].cerca || (S.paso > 0 && movil()), o = $('#nombres'); o.classList.toggle('ve', !!si); if (si) [...o.children].forEach((s, i) => s.style.left = E.proyecta(E.x0(i), E.R0, movil() ? -E.LARGO / 2 : E.pose.z - 14)[0].toFixed(1) + 'px'); }
function encaja() { const s = $('#sala').getBoundingClientRect(), f = $('#ficha').getBoundingClientRect(); if (movil()) E.medida(s.width, s.height, { ar: margen(), ab: f.height }); else E.medida(s.width, s.height, { iz: Math.min(560, s.width * .42), ar: 20, ab: 20 }); pide = true; }
addEventListener('resize', () => { encaja(); Object.assign(E.pose, PASOS[S.paso].todo && !S.libre ? lejos() : cerca()); });
Object.assign(E.pose, lejos()); paso(+(q.get('paso') || 0)); if (q.has('libre')) { S.w = q.get('w') || 'water'; libre(); }
if (!q.has('film')) { const rueda = () => { if (scrollY < innerHeight) pulso(); requestAnimationFrame(rueda); }; rueda(); } else window.cuadro = t => { T_ = t; pide = true; pulso(); };
if (q.has('film')) window.TALLER = { carga, media, palabra, entera, nombres, SEIS, D, E, S };
if (q.has('film')) $('#c').style.transition = 'none'; $('#sala').classList.add('lista'); window.paso = paso; window.listo = 1;
