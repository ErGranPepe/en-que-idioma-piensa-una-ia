// Cuatro IA gemelas: la roca del primer estudio, ahora con la misma IA de partida y cuatro lecturas distintas.
import { crea } from './escena.js';
import D from './datos-gemelas.js';
import { estudio } from './gemelas-estudio.js';
const $ = s => document.querySelector(s), q = new URLSearchParams(location.search), quieto = matchMedia('(prefers-reduced-motion:reduce)').matches;
const n1 = (v, d = 0) => v.toLocaleString('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d });
const LEN = ['eu', 'ca', 'gl', 'es'], NOM = { eu: 'euskera', ca: 'catalán', gl: 'gallego', es: 'español' }, LET = 'ABCD', COLS = ['gl', 'es', 'eu', 'ca'], BUENA = COLS.indexOf('eu');
const F = id => D.familias.find(f => f.id === id), movil = () => innerWidth < 900, ex = v => Math.exp(Math.abs(v));
const S = { paso: 0, fam: 'llama', l: 'eu', w: 'milk', dicho: null, libre: false }, ms = COLS.map(g => ({ id: g, capas: F('llama').capas }));
await Promise.all([document.fonts.load('800 40px Archivo'), document.fonts.load('500 40px Archivo')]).catch(() => 0);
$('#estudio').innerHTML = estudio(D);
const E = await crea($('#c'), ms, { movil: movil(), dpr: +(q.get('dpr') || Math.min(devicePixelRatio || 1, movil() ? 2 : 1.75)), conserva: q.has('film') }).catch(() => null);
if (!E) { $('#ficha').innerHTML = `<p>La que ha leído euskera es la C. Este navegador no puede mover la roca en 3D, pero el estudio entero está aquí debajo.</p><div class="fila"><button class="boton" id="baja">Ver el estudio</button></div>`; $('#baja').onclick = () => $('#estudio').scrollIntoView(); window.listo = 2; await new Promise(() => 0); }      // sin 3D se queda la foto y el estudio se lee igual
window.E = E; window.S = S;

// ---- datos de cada testigo
const capas = v => ms.forEach((m, i) => { m.capas = v[i]; E.testigos[i].u.nC.value = v[i]; });
function familia(id) { S.fam = id; capas(COLS.map(() => F(id).capas)); }
function delPrimero(t) { capas(D.otras.map(m => m.capas)); D.otras.forEach((m, i) => { E.pon(t, i, m.en.map((v, k) => [v / 100, m.es[k] / 100, (m.zh ? m.zh[k] : 0) / 100, 0])); movil() ? E.sinPalabras(i) : E.rotula(i, m.nombre, m.tam); }); rotulos(D.otras.map(m => m.nombre.split(' ')[0].replace('3', ''))); }
const media = (t, l = S.l, de = g => g) => COLS.forEach((g, i) => { const c = F(S.fam).curva[l][de(g)]; E.pon(t, i, c.en.map((v, k) => [v / 100, c.sal[k] / 100, (c.zh ? c.zh[k] : 0) / 100, 0])); });
function palabra(t, w = S.w, l = S.l) { const f = F(S.fam), d0 = f.desde - 1; COLS.forEach((g, i) => { const v = f.vis[w][l][g], de = (k, no, si) => k < d0 ? no : si(k - d0), K = [...Array(f.capas).keys()]; E.pon(t, i, K.map(k => de(k, [0, 0, 0, 0], j => [v.v[j][0], v.v[j][1], v.v[j][2] || 0, 0]))); E.palabras(i, K.map(k => de(k, ['', ''], j => v.w[j]))); }); }
const entera = () => { E.comun.mezcla.value = 0; E.testigos.forEach(t => t.u.hueco.value = 0); };
const rotulos = v => { $('#nombres').innerHTML = v.map(t => `<span>${t}</span>`).join(''); };
const nombres = () => { rotulos(COLS.map(g => NOM[g])); COLS.forEach((g, i) => movil() ? E.sinPalabras(i) : E.rotula(i, 'Leyó', NOM[g])); };      // en el móvil el nombre va encima, no grabado

// ---- animación: solo se pinta cuando algo cambia
let anim = [], pide = true, T_ = 0; const reloj = () => q.has('film') ? T_ : performance.now() / 1000, suave = t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
function va(dur, f, luego, curva = suave) { if (quieto && !q.has('film')) { f(1); pide = true; luego && luego(); return; } anim.push({ t0: reloj(), dur, f, luego, curva }); }
function pulso() { const t = reloj(), hay = anim.length; for (const a of [...anim]) { const u = Math.min(1, (t - a.t0) / a.dur); a.f(a.curva(u)); if (u >= 1) { anim.splice(anim.indexOf(a), 1); a.luego && a.luego(); } } if (hay || pide) { pide = false; E.pinta(); etiquetas(); } }
function camara(v, dur = 1.5, luego) { const a = { ...E.pose }; anim = anim.filter(x => !x.cam); va(dur, u => { for (const k in v) E.pose[k] = a[k] + (v[k] - a[k]) * u; }, luego); if (anim.length) anim[anim.length - 1].cam = 1; }
const uni = (o, v, dur) => { const a = o.value; va(dur, u => o.value = a + (v - a) * u); };
// en el móvil se ve solo la mitad de arriba de la roca, que es donde pasa todo, y ocupa el ancho entero
const margen = () => !movil() ? 20 : S.paso || S.libre ? 46 : Math.max(0, $('#titulo').getBoundingClientRect().height - 40);
const alto = w => { const c = $('#sala').getBoundingClientRect(); return (c.height - $('#ficha').getBoundingClientRect().height - margen()) * w / c.width / .93; };
const arriba = w => E.vista.juntos(-E.LARGO / 2 - .6 + alto(w) / 2, w);
const cerca = () => movil() ? arriba(E.ancho - .4) : E.vista.juntos(E.zDe(0, F(S.fam).capas * .785), E.ancho + 2.2);
const lejos = () => movil() ? arriba(S.paso ? E.ancho - .4 : E.ancho + 2.4) : E.vista.todo();

// ---- pasos del recorrido
const ley = (zh, l = S.l) => `<div class="ley"><span><i style="background:var(--en)"></i>inglés</span><span><i style="background:var(--es)"></i>${NOM[l]}</span>${zh ? '<span><i style="background:var(--ob)"></i>chino</span>' : ''}<span><i style="background:var(--roca)"></i>aún ilegible</span></div>`;
const boton = (t, id, c = '') => `<button class="boton ${c}" id="${id}">${t}</button>`;
const nav = (sig = 'Seguir') => `<div class="fila">${S.paso ? boton('Atrás', 'atras', 'b') : ''}${boton(sig, 'sigue')}<span class="pasos">${S.paso + 1} de ${PASOS.length}</span></div>`;
const barra = (n, v, max, c, t) => `<span>${n}</span><i style="width:${Math.max(1, v / max * 100)}%;background:${c}"></i><b>${t}</b>`;
const col = (M, l = 'eu') => { const j = LEN.indexOf(l), suya = M[j + 1][j], otras = COLS.filter(g => g !== l).map(g => M[LEN.indexOf(g) + 1][j]).sort((a, b) => a - b); return [suya, otras.slice(0, -1).map(v => n1(v)).join(', ') + ' y ' + n1(otras.at(-1))]; };
const PASOS = window.PASOS = [
  { todo: 1, pon() { familia('llama'); S.l = 'eu'; entera(); LET.split('').forEach((t, i) => E.letra(i, t, movil() ? Math.max(7, E.LARGO + .6 - alto(E.ancho + 2.4) + 3.4) : 7)); media(E.P0, 'eu', () => 'orig'); media(E.P1); camara(lejos(), 1.2, () => uni(E.comun.mezcla, 1, 1.8)); },
    html: () => `<div><h2>¿Cuál de las cuatro ha leído euskera?</h2><p>Son copias de la misma IA. Después, cada una ha leído una sola lengua. Aquí las cuatro escriben en euskera.</p></div>${ley()}<div class="letras" role="group" aria-label="Elige una columna">${LET.split('').map((t, i) => `<button class="boton b" data-e="${i}">${t}</button>`).join('')}</div>` },
  { todo: 1, pon() { familia('llama'); S.l = 'eu'; entera(); media(E.P0); nombres(); camara(lejos(), 1.2); },
    html: () => { const f = F('llama'), [a, b] = col(f.ingles.tabla), [c, d] = col(f.acierto); return `<div><h2>${S.dicho === null ? 'Es la' : S.dicho === BUENA ? 'Sí, es la' : 'No, es la'} ${LET[BUENA]}</h2><p>Y no es la que menos inglés lleva dentro. Es la que más: la palabra inglesa llega al ${n1(a)} %, y en las otras al ${b}.</p><p>Lo que la delata es el final, en rojo: acierta ${n1(c)} de cada 100 palabras en euskera. Las otras, ${d}.</p></div>${nav()}`; } },
  { pon() { familia('llama'); S.l = 'eu'; S.w = 'milk'; entera(); rotulos(COLS.map(g => NOM[g])); palabra(E.P0); camara(cerca(), 1.8); },
    html: () => `<div><h2>Las cuatro piensan «milk»</h2><p>Les doy «lait» y les pido la palabra en euskera. Por dentro, las cuatro llevan escrito «milk». Solo la que ha leído euskera sabe acabar: «esne».</p></div>${nav()}` },
  { todo: 1, pon() { familia('llama'); S.l = 'eu'; entera(); media(E.P0); nombres(); camara(lejos(), 1.6); va(1.1, () => 0, () => E.testigos.forEach(t => uni(t.u.hueco, 1, 1.6))); },
    html: () => { const v = F('llama').ventaja85, a = ex(v.dentro[0]), b = ex(v.fuera[0]); return `<div><h2>Les borro la palabra inglesa. A todas les duele casi igual</h2><p>Sus opciones de acertar se dividen, de media, entre:</p></div><div class="mini">${barra('En la lengua que ha leído', a, b, 'var(--en)', n1(a, 1))}${barra('En las otras tres', b, b, 'var(--roca)', n1(b, 1))}</div><p class="nota">Media de las cuatro lenguas. Si comparo respuestas igual de seguras, queda una diferencia pequeña en dos familias de copias y ninguna en la tercera.</p>${nav()}`; } },
  { todo: 1, pon() { familia('llama'); S.l = 'eu'; entera(); media(E.P0); nombres(); camara(lejos(), .8); },
    html: () => { const f = F('llama'), g = f.gana, k = ex(f.partida.D[0]); return `<div><h2>Lo que cambia es la seguridad</h2><p>En la lengua que ha leído, cada copia parte con ${k > 2.7 && k < 3.3 ? 'el triple de' : n1(k, 1) + ' veces más'} opciones. Por eso aguanta mejor el golpe. En las otras, empeora. Aciertos de cada 100:</p></div><div class="mini">${barra('Antes de leer', g.antes[0], 100, 'var(--roca)', n1(g.antes[0]))}${barra('Después, en la suya', g.suya[0], 100, 'var(--es)', n1(g.suya[0]))}${barra('Después, en las otras', g.otras[0], 100, 'var(--es)', n1(g.otras[0]))}</div>${nav()}`; } },
  { todo: 1, pon() { familia('qwen'); S.l = 'eu'; entera(); nombres(); media(E.P0, 'eu', () => 'orig'); media(E.P1); camara(lejos(), .8, () => va(.7, () => 0, () => uni(E.comun.mezcla, 1, 2.2))); },
    html: () => { const f = F('qwen'), v = f.ventaja85, c = f.chino; return `<div><h2>Con la IA china pasa lo mismo. Y algo más raro</h2><p>Qwen tampoco se suelta del inglés: sus opciones se dividen entre ${n1(ex(v.dentro[0]))} en la lengua que ha leído y entre ${n1(ex(v.fuera[0]))} en las otras.</p><p>Y después de leer lenguas de aquí, por dentro se le lee más chino: del ${n1(c.antes[0])} al ${n1(c.despues[0])} %. No sé por qué.</p></div>${ley(1)}${nav()}`; } },
  { todo: 1, pon() { entera(); delPrimero(E.P0); camara(lejos(), .8); va(1.3, () => 0, () => E.testigos.forEach(t => uni(t.u.hueco, 1, 1.6))); },
    html: () => { const V = D.vara, L = D.otras.map(m => [m, -V[m.id].pierde[0]]), mx = Math.max(...L.map(v => v[1])); return `<div><h2>¿Hay alguna suelta? Sí, ALIA</h2><p>Estas ya no son gemelas. Son cuatro IA del primer estudio, en español. Sin la palabra inglesa, sus opciones se dividen entre:</p></div><div class="mini">${L.map(([m, v]) => barra(`${m.nombre} ${m.tam}`, v, mx, 'var(--en)', n1(Math.exp(v)))).join('')}</div><p class="nota">Barras en escala logarítmica. Llama 70B, casi nueve veces más grande que la de 8B: entre ${n1(ex(V.llama70.pierde[0]))}. Crecer tampoco la suelta.</p>${nav()}`; } },
  { todo: 1, pon() { familia('llama'); S.l = 'eu'; entera(); media(E.P0); nombres(); camara(lejos(), 1); },
    html: () => `<div><h2>Enseñarle una lengua no le cambia el camino</h2><p>La hace más segura en lo que ha leído y peor en lo demás. El inglés le hace casi la misma falta que antes.</p><p>Si entrenas una IA con tus documentos, mide también lo que ya hacía bien.</p></div><div class="fila">${boton('Explorar', 'explora')}${boton('Ver el estudio', 'baja', 'b')}</div>` }];

function paso(k) { S.paso = Math.max(0, Math.min(PASOS.length - 1, k)); S.libre = false; anim = []; $('#sala').classList.toggle('dentro', S.paso > 0); $('#ficha').innerHTML = PASOS[S.paso].html(); une(); encaja(); PASOS[S.paso].pon(); pide = true; }
function elige(i) { S.dicho = i; paso(1); }
function une() { const on = (i, f) => { const b = document.getElementById(i); if (b) b.onclick = f; }; on('sigue', () => paso(S.paso + 1)); on('atras', () => paso(S.paso - 1)); on('explora', () => libre()); on('otra', () => paso(0)); on('baja', () => $('#estudio').scrollIntoView()); $('#ficha').querySelectorAll('[data-e]').forEach(b => b.onclick = () => elige(+b.dataset.e)); }

// ---- exploración libre: familia, lengua y palabra
function libre() { S.libre = true; anim = []; entera(); $('#sala').classList.add('dentro'); const f = F(S.fam), p = D.palabras[S.w], si = LEN.filter(g => f.vis[S.w][S.l][g].ok), ch = (k, v, t) => `<button class="chip" aria-pressed="${S[k] === v}" data-k="${k}" data-v="${v}">${t}</button>`, y = v => v.length < 2 ? v.join('') : v.slice(0, -1).join(', ') + ' y ' + v.at(-1);
  rotulos(COLS.map(g => NOM[g])); palabra(E.P0); $('#ficha').innerHTML = `<p>Les doy «${p.fr}» y les pido ${S.l === 'es' ? 'la palabra' : `«${p.es}»`} en ${NOM[S.l]}: <b>${p[S.l]}</b>. ${si.length === 4 ? 'Aciertan las cuatro.' : si.length ? `Acierta${si.length > 1 ? 'n' : ''} ${y(si.map(g => 'la de ' + NOM[g]))}.` : 'No acierta ninguna.'}</p><div class="chips" role="group" aria-label="Palabra">${Object.keys(D.palabras).map(w => ch('w', w, D.palabras[w].es)).join('')}</div><div class="chips" role="group" aria-label="Lengua en la que escriben">${LEN.map(l => ch('l', l, 'en ' + NOM[l])).join('')}</div><div class="chips" role="group" aria-label="IA de partida">${D.familias.filter(x => x.id !== 'llama2').map(x => ch('fam', x.id, x.nombre)).join('')}</div>${ley(S.fam === 'qwen')}<div class="fila">${boton('Volver a empezar', 'otra', 'b')}</div>`;
  $('#ficha').querySelectorAll('[data-k]').forEach(b => b.onclick = () => { if (b.dataset.k === 'fam') familia(b.dataset.v); else S[b.dataset.k] = b.dataset.v; libre(); }); $('#ficha').querySelectorAll('[aria-pressed=true]').forEach(b => { const c = b.parentElement; c.scrollLeft = b.offsetLeft - c.clientWidth / 2 + b.offsetWidth / 2; }); une(); encaja(); camara(cerca(), .7); }
$('#c').addEventListener('click', e => { if (S.libre || S.paso) return; let b = -1, d = 1e9; ms.forEach((_, i) => { const x = Math.abs(E.proyecta(E.x0(i), 2, 6)[0] - e.offsetX); if (x < d) { d = x; b = i; } }); elige(b); });

// ---- encaje y nombres encima de cada columna cuando se mira de cerca
function etiquetas() { const si = S.libre || S.paso === 2 || (S.paso > 0 && movil()), o = $('#nombres'); o.classList.toggle('ve', si); if (si) [...o.children].forEach((s, i) => s.style.left = E.proyecta(E.x0(i), E.R0, movil() ? -E.LARGO / 2 : E.pose.z - 14)[0].toFixed(1) + 'px'); }
function encaja() { const s = $('#sala').getBoundingClientRect(), f = $('#ficha').getBoundingClientRect(); if (movil()) E.medida(s.width, s.height, { ar: margen(), ab: f.height }); else E.medida(s.width, s.height, { iz: Math.min(560, s.width * .42), ar: 20, ab: 20 }); pide = true; }
addEventListener('resize', () => { encaja(); Object.assign(E.pose, PASOS[S.paso].todo && !S.libre ? lejos() : cerca()); });
Object.assign(E.pose, lejos()); paso(+(q.get('paso') || 0)); if (q.has('libre')) { if (q.get('fam')) familia(q.get('fam')); S.l = q.get('l') || 'eu'; S.w = q.get('w') || 'milk'; libre(); }
if (!q.has('film')) { const rueda = () => { if (scrollY < innerHeight) pulso(); requestAnimationFrame(rueda); }; rueda(); } else window.cuadro = t => { T_ = t; pide = true; pulso(); };
if (q.has('film')) window.TALLER = { familia, media, palabra, entera, delPrimero, COLS, NOM, D, E, S };
if (q.has('film')) $('#c').style.transition = 'none'; $('#sala').classList.add('lista'); window.paso = paso; window.listo = 1;
