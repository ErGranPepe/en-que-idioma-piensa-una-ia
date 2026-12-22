import { crea } from './escena.js';
import D from './datos.js';
import { estudio } from './estudio.js';
const $ = s => document.querySelector(s), ms = D.modelos, q = new URLSearchParams(location.search);
const n1 = (v, d = 0) => v.toLocaleString('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d }), quieto = matchMedia('(prefers-reduced-motion:reduce)').matches;
const NUM = ['cero', 'una', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho'], NOM = { es: 'español', en: 'inglés', fr: 'francés', de: 'alemán', pt: 'portugués', it: 'italiano', ca: 'catalán', gl: 'gallego', eu: 'euskera' };
const med = v => v.reduce((a, b) => a + b, 0) / v.length, cap = (m, g = 'cruc_es') => m.curva[g];
const cual = id => ms.findIndex(m => m.id === id), LL = cual('llama8'), QW = ms.findIndex(m => m.chino), LX = cual('latxa8'), ES = cual('alia40') >= 0 ? cual('alia40') : cual('s7'), est = LL;
await Promise.all([document.fonts.load('800 40px Archivo'), document.fonts.load('500 40px Archivo')]).catch(() => 0);
const movil = () => innerWidth < 900;
$('#estudio').innerHTML = estudio(D);
const E = await crea($('#c'), ms, { movil: movil(), dpr: +(q.get('dpr') || Math.min(devicePixelRatio || 1, movil() ? 2 : 1.75)), conserva: q.has('film') }).catch(() => null);
if (!E) { $('#ficha').innerHTML = `<p>Este navegador no puede mover la roca en 3D. El estudio entero está aquí debajo.</p><div class="fila"><button class="boton" id="baja">Ver el estudio</button></div>`; $('#baja').onclick = () => $('#estudio').scrollIntoView(); window.listo = 2; await new Promise(() => 0); }      // sin 3D se queda la foto y el estudio se lee igual
const VV = window.VIVO ? await import(VIVO.base + 'vivo.js').catch(() => null) : null, hayVivo = !!VV && await VV.puede();
const S = { paso: 0, m: est, p: 'wedding', l: 0, quita: 0, libre: false };
window.E = E; window.S = S;

// ---- datos de cada testigo
const filas = (m, g = 'cruc_es') => { const c = cap(m, g), o = g.slice(-2); return c.en.map((_, l) => [c.en[l] / 100, c.es[l] / 100, (o === 'es' ? m.chino ? m.chino.curva[l] : 0 : c[o][l]) / 100, 0]); };
const filasPista = (m, p) => m.pistas[p].p;
const sinEn = m => cap(m).en.map((_, l) => [0, (m.sin_en.es[l] ?? cap(m).es[l]) / 100, (m.chino?.sin_en ? m.chino.sin_en[l] : 0) / 100, 0]);
const media = (t, g) => ms.forEach((m, i) => E.pon(t, i, filas(m, g)));
const nombres = () => ms.forEach((m, i) => E.rotula(i, `${m.nombre} ${m.tam}`, m.pais));

// ---- animación: solo se pinta cuando algo cambia
let anim = [], pide = true;
const suave = t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
function va(dur, f, luego, curva = suave) { if (quieto || q.has('film')) { if (!q.has('film')) { f(1); pide = true; luego && luego(); return; } } anim.push({ t0: reloj(), dur, f, luego, curva }); }
let T_ = 0; const reloj = () => q.has('film') ? T_ : performance.now() / 1000;
function pulso() { const t = reloj(), hay = anim.length; for (const a of [...anim]) { const u = Math.min(1, (t - a.t0) / a.dur); a.f(a.curva(u)); if (u >= 1) { anim.splice(anim.indexOf(a), 1); a.luego && a.luego(); } } if (hay || pide) { pide = false; E.pinta(); etiquetas(); } }
function camara(v, dur = 1.5, luego) { const a = { ...E.pose }; anim = anim.filter(x => !x.cam); va(dur, u => { for (const k in v) E.pose[k] = a[k] + (v[k] - a[k]) * u; }, luego); if (anim.length) anim[anim.length - 1].cam = 1; }
const uni = (o, v, dur) => { const a = o.value; va(dur, u => o.value = a + (v - a) * u); };

// ---- sonda: recorre las capas de abajo arriba
function sonda(l) { const m = ms[S.m], i = Math.max(0, Math.min(m.capas - 1, Math.round(l))); S.l = l; const z = E.LARGO / 2 - (Math.max(-.5, Math.min(m.capas - .5, l)) + .5) / m.capas * E.LARGO; E.anillo.visible = true; E.anillo.position.set(E.x0(S.m), -.05, z);
  E.testigos.forEach((t, k) => t.u.sonda.value = k === S.m ? .5 - z / E.LARGO : 2); if (S.sigue) E.pose.z = Math.max(-E.LARGO / 2 + 6.2, Math.min(E.LARGO / 2 - 7, z - 1.2)); lee(i); pide = true; }
function fuera() { E.anillo.visible = false; E.testigos.forEach(t => t.u.sonda.value = 2); S.sigue = false; }
let ultima = -1; function lee(i) { const o = $('#lectura'); if (!o || i === ultima) return; ultima = i; const m = ms[S.m], w = m.pistas[S.p].w[i], p = m.pistas[S.p].p[i]; if (S.p === '_vivo') ofrece(w);
  o.innerHTML = `<b class="${w[1]}">${w[1] || /…$/.test(w[0]) ? w[0] : 'ilegible'}</b><span>${p[0] >= .005 || p[1] >= .005 || p[2] >= .005 ? `${m.chino && S.p !== '_vivo' ? `chino ${n1((p[2] || 0) * 100)} % · ` : ''}inglés ${n1(p[0] * 100)} % · español ${n1(p[1] * 100)} %` : w[1] === 'es' && /…$/.test(w[0]) ? `empieza a escribir «${(vis(S.p) || { es: VR.texto }).es}»` : w[1] ? 'se empieza a leer' : 'todavía no hay palabra'}</span><span class="cap">Capa ${i + 1} de ${m.capas}</span>`; }

// ---- pasos del recorrido
const leyenda = `<div class="ley"><span><i style="background:var(--en)"></i>inglés</span><span><i style="background:var(--es)"></i>español</span>${QW >= 0 ? '<span><i style="background:var(--ob)"></i>chino</span>' : ''}<span><i style="background:var(--roca)"></i>aún ilegible</span></div>`;
const boton = (t, id, c = '') => `<button class="boton ${c}" id="${id}">${t}</button>`;
const nav = (sig = 'Seguir') => `<div class="fila">${S.paso ? boton('Atrás', 'atras', 'b') : ''}${boton(sig, 'sigue')}<span class="pasos">${S.paso + 1} de ${PASOS.length}</span></div>`;
const barra = (n, v, c) => `<span>${n}</span><i style="width:${Math.max(1, v)}%;background:${c}"></i><b>${n1(v)}</b>`;
const picoEn = m => m.pico.cruc_es.en[0][0], ctl = m => Math.max(...['fr', 'de', 'pt', 'it'].map(l => m.pico.cruc_es[l][0][0]));
const b95 = (m, l) => m.borrar.cruc_es[l][String(m.capa95)][0], tra = (m, f) => { const t = m.tras[`concepto|${f}`]; return (t.primera || t.plan).B_es; };
const nm = m => `${m.nombre} ${m.tam}`, vis = id => D.vis.find(x => x.id === id);
// la columna de un trasplante: hasta la capa del injerto, la palabra de siempre; a partir de ahí, lo que se lee con el concepto nuevo
const injerto = (m, p, f) => { const d = m.demo.de[f][p], c = m.demo.capa; return { b: d[0], ok: d[2], w: m.pistas[p].w.map((x, l) => l < c ? x : d[1][l - c] || x), p: m.pistas[p].p.map((x, l) => l < c ? x : d[1][l - c] ? d[1][l - c].slice(3) : [0, 0]), c }; };
const PASOS = window.PASOS = [
  { todo: 1, pon() { fuera(); nombres(); media(E.P0); E.comun.mezcla.value = 0; uni(E.testigos[0].u.hueco, 0, .4); E.testigos.forEach(t => t.u.hueco.value = 0); camara(E.vista.todo(), 1.4); },
    html: () => `<div><h2>${NUM[ms.length][0].toUpperCase() + NUM[ms.length].slice(1)} IA, perforadas capa a capa</h2><p>Cada columna es una IA resolviendo un crucigrama en español. El texto entra por abajo y la respuesta sale por arriba.</p></div>${leyenda}${nav('Mirar dentro')}` },
  { pon() { const m = ms[S.m = est]; S.p = 'wedding'; E.pon(E.P0, S.m, filasPista(m, S.p)); E.palabras(S.m, m.pistas[S.p].w); S.sigue = false; ultima = -1; const v = E.vista.uno(S.m, E.LARGO / 2 - 7, movil() ? 9.6 : 21); camara(v, 1.7, () => { S.sigue = true; va(m.capas * .19, u => sonda(-.5 + u * (m.capas - .5)), null, u => u); }); },
    html: () => `<div><h2>Le pregunto en español. Por dentro contesta en inglés</h2><p>${nm(ms[est])}, pista: «${vis('wedding').pista}». Esto es lo que se lee en cada capa.</p></div><div id="lectura"></div>${nav()}` },
  ...(QW < 0 ? [] : [{ pon() { const m = ms[S.m = QW]; S.p = 'wedding'; E.testigos.forEach(t => t.u.hueco.value = 0); media(E.P0); nombres(); E.pon(E.P0, S.m, filasPista(m, S.p)); E.palabras(S.m, m.pistas[S.p].w); S.sigue = false; ultima = -1; const l0 = m.capas * .55; camara(E.vista.uno(S.m, E.zDe(S.m, l0) - 1.2, movil() ? 9.6 : 21), 1.7, () => { S.sigue = true; if (quieto) sonda(m.capas * .8); else va(m.capas * .17, u => sonda(l0 + u * (m.capas - .5 - l0)), null, u => u); }); },
    html: () => { const m = ms[QW]; return `<div><h2>La IA china lo piensa antes en chino</h2><p>${nm(m)}, la misma pista. ${vis('wedding').zh} es boda en chino. Después sale «wedding» y al final, «boda».</p></div><div id="lectura"></div>${nav()}`; } }]),
  { todo: 1, pon() { fuera(); media(E.P1); uni(E.comun.mezcla, 1, 1.2); nombres(); camara(E.vista.todo(), 1.6, () => { media(E.P0); E.comun.mezcla.value = 0; pide = true; }); },
    html: () => { const a = ms[LL], e = ms[ES]; return `<div><h2>La veta inglesa está en ${ms.length > 2 ? 'las ' + NUM[ms.length] : 'todas'}</h2><p>Con ${D.n} palabras, la inglesa llega dentro de ${a.nombre} al ${n1(picoEn(a))} % cuando la española aún no pasa del ${n1(Math.max(1, a.pico.cruc_es.en_su_capa.es))} %. En ${nm(e)}, al ${n1(picoEn(e))} %. La francesa, la alemana, la portuguesa o la italiana, nunca más del ${n1(Math.max(...ms.map(ctl)), 1)} %.</p></div>${leyenda}${nav()}`; } },
  { todo: 1, pon() { fuera(); media(E.P0); ms.forEach((m, i) => E.pon(E.P1, i, sinEn(m))); nombres(); camara(E.vista.todo(), .8); va(.5, () => 0, () => { E.testigos.forEach(t => uni(t.u.hueco, 1, 1.6)); uni(E.comun.mezcla, 1, 1.6); }); },
    html: () => { const a = ms[LL], e = ms[ES], G = D.grande, v = m => (m.borrar.cruc_es || m.borrar)[ 'en'][String(m.capa95)][0], c = ms.map(m => m.borrar.cruc_es.control[String(m.capa95)][0]), l = [...ms, ...(G ? [G] : [])].sort((x, y) => v(x) - v(y));
      return `<div><h2>${v(e) - v(a) > 15 ? `Les borro la palabra inglesa. ${a.nombre.split(' ')[0]} falla, ${e.nombre} aguanta` : 'Les borro la palabra inglesa y empiezan a fallar'}</h2><p>De cada 100 respuestas que acertaban en español, sobreviven:</p></div><div class="mini">${l.map(m => barra(nm(m), v(m), 'var(--en)')).join('')}</div><p class="nota">Si borro la francesa, la alemana, la portuguesa o la italiana, entre ${n1(Math.min(...c))} y ${n1(Math.max(...c))}.</p>${nav()}`; } },
  ...(D.latxa && LX >= 0 ? [{ todo: 1, pon() { fuera(); E.testigos.forEach(t => t.u.hueco.value = 0); E.comun.mezcla.value = 0; ms.forEach((m, i) => { const c = cap(m, 'fr>eu'); E.pon(E.P0, i, c.en.map((_, l) => i === LL || i === LX ? [c.en[l] / 100, c.eu[l] / 100, 0, 0] : [0, 0, 0, 0])); }); nombres(); camara(E.vista.todo(), .8); },
    html: () => { const e = D.latxa['fr>eu']; return `<div><h2>Llama lee euskera y aguanta mejor sin el inglés</h2><p>Latxa 8B es Llama 8B después de leer 4,3 millones de documentos en euskera. Escriben en euskera, les borro la palabra inglesa y sobreviven, de cada 100 respuestas:</p></div><div class="mini">${barra('Llama 3.1 8B', e.a[0], 'var(--en)')}${barra('Latxa 8B', e.b[0], 'var(--en)')}</div><p class="nota">Casi todo es que va más segura: el inglés le hace casi la misma falta. Lo comprobé después con <a href="gemelas/">copias gemelas</a>.</p><div class="ley"><span><i style="background:var(--en)"></i>inglés</span><span><i style="background:var(--es)"></i>euskera</span></div>${nav()}`; } }] : []),
  { pon() { fuera(); E.testigos.forEach(t => t.u.hueco.value = 0); E.comun.mezcla.value = 0; const m = ms[S.m = est], j = injerto(m, 'cat', 'fr>eu'); E.pon(E.P0, S.m, j.p); E.palabras(S.m, j.w); camara(E.vista.uno(S.m, E.zDe(S.m, m.demo.capa) + 1.5, movil() ? 9.6 : 21), 1.6); },
    html: () => { const m = ms[est], v = tra(m, 'fr>eu'); return `<div><h2>Le meto «luna» en euskera y contesta «luna»</h2><p>Saco el concepto de «ilargi» de otro texto y lo injerto en la capa ${m.demo.capa}, mientras resuelve la pista del gato. Se lee 月, luna en chino, y contesta «luna». Con conceptos del euskera sale ${n1(v[0])} de cada 100 veces.</p></div>${nav()}`; } },
  { todo: 1, pon() { fuera(); media(E.P0); E.comun.mezcla.value = 0; E.testigos.forEach(t => t.u.hueco.value = 0); nombres(); camara(E.vista.todo(), 1.6); },
    html: () => `<div><h2>Piensa en conceptos, pero pasa por el inglés</h2><p>El concepto vale en cualquier idioma. Al ponerle palabra, todas pasan por el inglés: ${ms[LL].nombre.split(' ')[0]} se apoya en él y ${ms[ES].nombre} casi no. Yo había apostado a que a ninguna le hacía falta.</p></div><div class="fila">${boton('Explorar', 'explora')}<a class="boton b" style="display:grid;place-items:center;text-decoration:none" href="#estudio">Ver el estudio</a></div>` }];

function paso(k) { S.paso = Math.max(0, Math.min(PASOS.length - 1, k)); S.libre = false; anim = []; $('#sala').classList.toggle('dentro', S.paso > 0); const f = $('#ficha'); f.innerHTML = PASOS[S.paso].html(); une(); encaja(); PASOS[S.paso].pon(); pide = true; }
function une() { const on = (i, f) => { const b = document.getElementById(i); if (b) b.onclick = f; }; on('sigue', () => paso(S.paso + 1)); on('atras', () => paso(S.paso - 1)); on('explora', () => libre(est)); on('otra', () => paso(0)); on('vivo', vivo); }

// ---- exploración libre
function libre(i, p = S.p) { S.libre = true; anim = []; fuera(); E.testigos.forEach(t => t.u.hueco.value = 0); E.comun.mezcla.value = 0; const cambia = S.m !== i || S.p !== p; S.m = i; S.p = p; $('#sala').classList.add('dentro'); const m = ms[i], x = D.vis.find(v => v.id === p); ultima = -1;
  media(E.P0); ms.forEach((_, k) => k !== i && E.rotula(k, `${ms[k].nombre} ${ms[k].tam}`, ms[k].pais)); E.pon(E.P0, i, filasPista(m, p)); E.palabras(i, m.pistas[p].w);
  $('#ficha').innerHTML = `<div class="chips" role="group" aria-label="Modelo">${ms.map((o, k) => `<button class="chip" aria-pressed="${k === i}" data-m="${k}">${o.nombre} ${o.tam}</button>`).join('')}</div><p>«${x.pista}»${m.pistas[p].ok ? '' : ' <b>Esta no la acierta.</b>'}</p><div id="lectura"></div><div class="chips" role="group" aria-label="Palabra">${D.vis.map(o => `<button class="chip" aria-pressed="${o.id === p}" data-p="${o.id}">${o.es}</button>`).join('')}</div><div class="fila">${boton('Volver al recorrido', 'otra', 'b')}${hayVivo ? boton('Ejecutar una aquí', 'vivo') : '<span class="pasos">Arrastra la roca</span>'}</div>`;
  $('#ficha').querySelectorAll('[data-m]').forEach(b => b.onclick = () => libre(+b.dataset.m, S.p)); $('#ficha').querySelectorAll('[data-p]').forEach(b => b.onclick = () => libre(S.m, b.dataset.p)); $('#ficha').querySelectorAll('[aria-pressed=true]').forEach(b => b.scrollIntoView({ block: 'nearest', inline: 'center' })); une(); encaja();
  camara(E.vista.uno(i, -E.LARGO / 2 + 7, movil() ? 9.6 : 21), cambia ? 1.1 : .6, () => { S.sigue = true; sonda(m.capas * .8); }); }
// ---- en vivo: la misma roca, grabada con lo que el modelo lee ahora mismo en este ordenador
let V = null, VR = { texto: '' }, VQ = null, ocupado = false;
async function vivo() {
  const i = cual('s2'), m = ms[i]; S.libre = true; anim = []; fuera(); S.m = i; S.p = '_vivo'; m.pistas._vivo = { w: Array(m.capas).fill(['', '', 0]), p: Array(m.capas).fill([0, 0]), ok: true }; E.comun.mezcla.value = 0; E.testigos.forEach(t => t.u.hueco.value = 0); media(E.P0); ms.forEach((o, k) => k !== i && E.rotula(k, nm(o), o.pais));
  const pinta = () => { E.pon(E.P0, i, m.pistas._vivo.p.map(p => [p[0], p[1], 0, 0])); E.palabras(i, m.pistas._vivo.w); ultima = -1; pide = true; }; pinta(); camara(E.vista.uno(i, -E.LARGO / 2 + 7, movil() ? 9.6 : 21), 1.1);
  const f = $('#ficha'); f.innerHTML = `<div><h2>${nm(m)}, funcionando aquí</h2><p id="est"></p></div><form id="fv" class="fila"><input id="pv" maxlength="110" autocomplete="off" aria-label="Escribe una pista" value="Ceremonia en la que dos personas se casan"><button class="boton" id="kv">Preguntar</button></form><div class="chips" role="group" aria-label="Qué se borra"><button class="chip" data-q="" aria-pressed="true">Sin tocar</button><button class="chip" data-q="en" aria-pressed="false">Sin inglés</button><button class="chip" data-q="es" aria-pressed="false">Sin español</button><button class="chip" data-q="w" aria-pressed="false" id="tw" hidden></button></div><div id="lectura"></div><div class="fila">${boton('Salir', 'otra', 'b')}<span class="pasos" id="tv"></span></div>`; une(); encaja();
  const est = t => { const e = $('#est'); if (e) e.textContent = t; }, activa = v => { ocupado = !v; const k = $('#kv'); if (k) k.disabled = !v; }; activa(false);
  if (!V) try { est('Descargando la IA: 0 %'); V = await VV.abre({ ...VIVO, aviso: (t, p) => est(`${t === 'Bajando el modelo' ? 'Descargando la IA' : t}: ${n1(p * 100)} %. Son 900 MB y se quedan guardados en tu navegador.`) }); } catch (e) { est(e.message === 'memoria' || e.message === 'sin-webgpu' ? 'La tarjeta gráfica de este equipo no puede con ella.' : 'No se ha podido descargar. Vuelve a intentarlo.'); console.error(e); return; }
  const pregunta = async () => { if (ocupado || S.p !== '_vivo') return; const t = $('#pv').value.trim(); if (!t) return; activa(false); est('Pensando…'); const t0 = performance.now(); let t1 = 0;
    try { VR = await V.contesta(t, VQ, x => { if (t1) { est(`Contesta: ${x.texto}`); return; } t1 = performance.now(); const c = x.capas.slice(1); m.pistas._vivo.w = c.map((k, l) => [k.w, l === c.length - 1 ? k.cl || 'es' : k.cl === 'xx' ? '' : k.cl, k.p]); m.pistas._vivo.p = c.map(k => [k.en, k.es]); pinta(); });
      est(`Contesta: ${VR.texto || '(nada)'}`); $('#tv').textContent = `${n1(t1 - t0)} ms en leer las ${m.capas} capas`; S.sigue = true; va(1.6, u => sonda(-.5 + u * (m.capas - .5)), null, u => u); } catch (e) { est(e.message === 'largo' ? 'Demasiado larga. Prueba con una pista más corta.' : 'Algo ha fallado. Prueba otra vez.'); console.error(e); }
    activa(true); };
  f.querySelectorAll('[data-q]').forEach(b => b.onclick = () => { if (ocupado) return; f.querySelectorAll('[data-q]').forEach(o => o.setAttribute('aria-pressed', o === b)); VQ = b.dataset.q === 'w' ? [b.dataset.w] : b.dataset.q || null; pregunta(); });
  $('#fv').onsubmit = e => { e.preventDefault(); pregunta(); }; activa(true); pregunta(); }
// la palabra que hay bajo el anillo se puede tachar
function ofrece(w) { const b = $('#tw'); if (!b) return; const s = w[0].replace('…', ''); if (w[1] && s.length > 2 && b.getAttribute('aria-pressed') !== 'true') { b.hidden = false; b.dataset.w = s; b.textContent = `Borrar «${s}»`; } }
{ let y0 = null, l0 = 0; const c = $('#c'); const hay = () => E.anillo.visible && !anim.length;
  c.addEventListener('pointerdown', e => { if (hay()) { y0 = e.clientY; l0 = S.l; c.style.touchAction = 'none'; c.setPointerCapture(e.pointerId); } else if (S.libre || (PASOS[S.paso].todo && (S.paso === 0 || S.paso === PASOS.length - 1))) { let b = -1, d = 40; ms.forEach((_, i) => { const p = E.proyecta(E.x0(i), 2, 0); const dx = Math.abs(p[0] - e.clientX); if (dx < d) { d = dx; b = i; } }); if (b >= 0) libre(b); } });
  c.addEventListener('pointermove', e => { if (y0 === null) return; const m = ms[S.m]; sonda(Math.max(0, Math.min(m.capas - 1, l0 + (y0 - e.clientY) / innerHeight * m.capas * .62))); });
  for (const t of ['pointerup', 'pointercancel']) c.addEventListener(t, () => y0 = null);
  c.addEventListener('wheel', e => { if (!hay()) return; const m = ms[S.m], l = S.l - e.deltaY * .012; if (l > -.5 && l < m.capas - .5) { e.preventDefault(); sonda(l); } }, { passive: false }); }

// ---- encaje
function etiquetas() { }
function encaja() { const s = $('#sala').getBoundingClientRect(), f = $('#ficha').getBoundingClientRect(), t = $('#titulo').getBoundingClientRect(); if (movil()) E.medida(s.width, s.height, { ar: S.paso || S.libre ? 6 : Math.max(0, t.height - 44), ab: f.height }); else E.medida(s.width, s.height, { iz: Math.min(560, s.width * .42), ar: 20, ab: 20 }); pide = true; }
$('#sub').textContent = `He abierto ${NUM[ms.length]} mientras contestan en español.`;
addEventListener('resize', () => { encaja(); Object.assign(E.pose, PASOS[S.paso].todo ? (S.libre ? {} : E.vista.todo()) : { w: movil() ? 9.6 : 21 }); });
Object.assign(E.pose, E.vista.todo()); const ini = +(q.get('paso') || 0); paso(ini); if (q.has('libre')) libre(+q.get('libre'), q.get('p') || 'wedding');
if (!q.has('film')) { const rueda = () => { if (scrollY < innerHeight) pulso(); requestAnimationFrame(rueda); }; rueda(); } else window.cuadro = t => { T_ = t; pide = true; pulso(); };
window.salta = l => { anim = []; const m = ms[S.m]; Object.assign(E.pose, E.vista.uno(S.m, 0, movil() ? 9.6 : 21)); S.sigue = true; sonda(l); };
if (q.has('film')) $('#c').style.transition = 'none'; $('#sala').classList.add('lista'); window.listo = 1;
