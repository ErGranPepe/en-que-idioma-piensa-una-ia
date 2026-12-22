// Gráficos en SVG a partir de los mismos datos que la roca. Cada uno lleva su tabla.
const f = (v, d = 0) => v == null ? '–' : v.toLocaleString('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d }).replace(/^-(0(,0+)?)$/, '$1').replace('-', '−');
const COL = { en: 'var(--en)', es: 'var(--es)', ob: 'var(--ob)', gris: '#7d868b' };
const tabla = (cab, filas, t = 'Ver los números') => `<details><summary>${t}</summary><div class="tabla"><table><thead><tr>${cab.map(c => `<th scope="col">${c}</th>`).join('')}</tr></thead><tbody>${filas.map(r => `<tr>${r.map((c, i) => i ? `<td>${c}</td>` : `<th scope="row">${c}</th>`).join('')}</tr>`).join('')}</tbody></table></div></details>`;
export const icTxt = (v, d = 0) => v ? `${f(v[0], d)} <small>(${f(v[1], d)} a ${f(v[2], d)})</small>` : '–';

// 1. qué se lee en cada capa, un recuadro por modelo
const movil = innerWidth < 700;                                // en el móvil se dibuja más estrecho para que la letra no encoja
export function curvas(ms, g = 'cruc_es') {
  const W = movil ? 166 : 230, H = movil ? 138 : 150, iz = 26, ab = 22, ar = 6, tope = Math.max(...ms.flatMap(m => [...m.curva[g].en, ...m.curva[g].es])), Y = Math.ceil(tope / 20) * 20;
  const X = (i, L) => iz + (i + 1) / L * (W - iz - 4), y = v => ar + (1 - v / Y) * (H - ar - ab), linea = (v, c, w) => `<path d="M${v.map((a, i) => `${X(i, v.length).toFixed(1)} ${y(a).toFixed(1)}`).join('L')}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"/>`;
  return `<div class="rejilla g">${ms.map((m, k) => { const c = m.curva[g], ctl = c.en.map((_, i) => Math.max(c.fr[i], c.de[i], c.pt[i], c.it[i])), j = c.en.indexOf(Math.max(...c.en));
    return `<div><h5>${m.nombre} ${m.tam} <span>${m.pais}</span></h5><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${m.nombre} ${m.tam}: el inglés llega al ${f(c.en[j])} % en la capa ${j + 1} de ${m.capas}; el español acaba en el ${f(c.es.at(-1))} %">
    ${[0, Y / 2, Y].map(v => `<line x1="${iz}" x2="${W - 4}" y1="${y(v)}" y2="${y(v)}" stroke="#d5dadc"/><text x="${iz - 5}" y="${y(v) + 4}" font-size="12" text-anchor="end" fill="#5b6469">${v}</text>`).join('')}
    ${linea(ctl, COL.gris, 1.6)}${linea(c.es, COL.es, 2.4)}${linea(c.en, COL.en, 2.4)}<circle cx="${X(j, c.en.length)}" cy="${y(c.en[j])}" r="4.5" fill="${COL.en}" stroke="#fff" stroke-width="2"/><text x="${X(j, c.en.length) - 8}" y="${Math.max(14, y(c.en[j]) - 7)}" font-size="13" font-weight="700" text-anchor="end">${f(c.en[j])} %</text>
    <text x="${iz}" y="${H - 5}" font-size="12" fill="#5b6469">entrada</text><text x="${W - 4}" y="${H - 5}" font-size="12" fill="#5b6469" text-anchor="end">respuesta</text></svg></div>`; }).join('')}</div>`;
}
export const claveCurvas = `<div class="ley"><span><i style="background:${COL.en}"></i>palabra inglesa</span><span><i style="background:${COL.es}"></i>palabra española</span><span><i style="background:${COL.gris}"></i>la mejor entre francés, alemán, portugués e italiano</span></div>`;

// 2. tiras de puntos: una fila por condición, un punto por modelo y la media en negro
export function tiras({ filas, max = 100, min = 0, uni = '%', dec = 0, destaca = 'alia40', cab }) {
  const W = 640, aF = 46, iz = 178, de = 54, H = filas.length * aF + 26, X = v => iz + (v - min) / (max - min) * (W - iz - de), pasos = [0, .25, .5, .75, 1].map(t => min + t * (max - min));
  const s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${filas.map(r => `${r.t}: media ${f(r.v.reduce((a, b) => a + b.v[0], 0) / r.v.length, dec)}`).join('; ')}">
  ${pasos.map(v => `<line x1="${X(v)}" x2="${X(v)}" y1="4" y2="${H - 22}" stroke="#d5dadc"/><text x="${X(v)}" y="${H - 4}" font-size="15" text-anchor="middle" fill="#5b6469">${f(v, max - min < 8 ? 1 : 0)}${v === max && uni ? ' ' + uni : ''}</text>`).join('')}
  ${filas.map((r, i) => { const y = i * aF + 24, md = r.v.reduce((a, b) => a + b.v[0], 0) / r.v.length; const us = []; return `<text x="0" y="${y + 5}" font-size="17" font-weight="${r.n ? 750 : 450}">${r.t}</text><line x1="${iz}" x2="${W - de}" y1="${y}" y2="${y}" stroke="#eceff0"/>
  ${r.v.map(p => { let dy = 0; const x = X(p.v[0]); for (const [ux, uy] of us) if (Math.abs(ux - x) < 11 && uy === dy) dy = dy <= 0 ? -dy + 9 : -dy; us.push([x, dy]); return `<circle cx="${x.toFixed(1)}" cy="${y + Math.max(-14, Math.min(14, dy))}" r="6" fill="${r.c}" fill-opacity="${r.c === COL.gris ? .75 : .85}" stroke="#fff" stroke-width="1.5"><title>${p.m}: ${f(p.v[0], dec)} ${uni} (intervalo ${f(p.v[1], dec)}–${f(p.v[2], dec)}, n = ${p.v[3]})</title></circle>`; }).join('')}
  <line x1="${X(md)}" x2="${X(md)}" y1="${y - 17}" y2="${y + 17}" stroke="#15181a" stroke-width="3"/><text x="${W}" y="${y + 6}" font-size="18" font-weight="800" text-anchor="end">${f(md, dec)}</text>`; }).join('')}</svg>`;
  const mods = filas[0].v.map(p => p.m); return s + tabla(cab || ['', ...mods], filas.map(r => [r.t, ...mods.map(m => icTxt(r.v.find(p => p.m === m)?.v, dec))]));
}
// 3. una fila por modelo y un punto por condición, unidos por una línea; cada punto lleva su cifra
export function halteras(filas, { max = 100 } = {}) {
  const W = movil ? 350 : 640, aF = 74, iz = 4, de = 10, H = filas.length * aF + 28, X = v => iz + v / max * (W - iz - de), cl = filas[0].v.map(([n, , c]) => [n, c]);
  const s = `<div class="ley">${cl.map(([n, c]) => `<span><i style="background:${c};border-radius:50%"></i>${n}</span>`).join('')}</div><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${filas.map(r => `${r.t}: ${r.v.map(([n, v]) => `${n} ${v ? f(v[0]) : 'sin dato'}`).join(', ')}`).join('; ')}">
  ${[0, 25, 50, 75, 100].map(v => `<line x1="${X(v)}" x2="${X(v)}" y1="0" y2="${H - 24}" stroke="#e3e7e8"/><text x="${X(v)}" y="${H - 5}" font-size="15" text-anchor="${v ? v === 100 ? 'end' : 'middle' : 'start'}" fill="#5b6469">${v}</text>`).join('')}
  ${filas.map((r, i) => { const y = i * aF + 52, v = r.v.filter(p => p[1]).map(p => [...p]).sort((a, b) => a[1][0] - b[1][0]), xs = v.map(p => X(p[1][0])), lx = [...xs]; for (let k = 1; k < lx.length; k++) lx[k] = Math.max(lx[k], lx[k - 1] + 27); const pas = lx.at(-1) - (W - 14); if (pas > 0) for (let k = lx.length - 1, t = W - 14; k >= 0; k--, t -= 27) lx[k] = Math.min(lx[k], t);
    return `<text x="0" y="${y - 34}" font-size="16.5" font-weight="700">${r.t}<tspan dx="7" font-weight="450" font-size="15" fill="#5b6469">${r.s}</tspan></text><line x1="${xs[0]}" x2="${xs.at(-1)}" y1="${y}" y2="${y}" stroke="#aab2b6" stroke-width="2"/>
    ${v.map((p, k) => `<circle cx="${xs[k].toFixed(1)}" cy="${y}" r="7" fill="${p[2]}" stroke="#fff" stroke-width="2"><title>${r.t} · ${p[0]}: ${f(p[1][0])} % (intervalo ${f(p[1][1])}–${f(p[1][2])}, n = ${p[1][3]})</title></circle>`).join('')}
    ${v.map((p, k) => `<text x="${lx[k].toFixed(1)}" y="${y - 12}" font-size="15" font-weight="700" text-anchor="middle">${f(p[1][0])}</text>`).join('')}`; }).join('')}</svg>`;
  return s + tabla(['', ...cl.map(c => c[0])], filas.map(r => [r.t, ...r.v.map(p => icTxt(p[1]))]));
}
// 4. cuántas respuestas aguantan según hasta qué capa se borra; un recuadro por modelo
export function caidas(ms, g = 'cruc_es') {
  const W = movil ? 166 : 230, H = movil ? 138 : 150, iz = 26, ab = 22, ar = 8, X = t => iz + t * (W - iz - 4), y = v => ar + (1 - v / 100) * (H - ar - ab), cl = [['control', COL.gris, 1.8], ['es', COL.es, 2.4], ['en', COL.en, 2.4]];
  const pts = (m, l) => [[0, 100], ...m.puntos.map(k => [k / m.capas, m.borrar[g][l][String(k)][0]]), [1, m.borrar[g][l].fin[0]]];
  return `<div class="ley"><span><i style="background:${COL.en}"></i>sin la inglesa</span><span><i style="background:${COL.es}"></i>sin la española</span><span><i style="background:${COL.gris}"></i>sin la de otro idioma</span></div><div class="rejilla g">${ms.map(m => { const pk = m.pico[g].en[1] / m.capas, r = l => m.borrar[g][l][String(m.capa95)][0];
    return `<div><h5>${m.nombre} ${m.tam} <span>${m.pais}</span></h5><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${m.nombre} ${m.tam}: borrando hasta el 95 % de las capas aguantan ${f(r('en'))} de cada 100 sin la inglesa, ${f(r('control'))} sin la de otro idioma y ${f(r('es'))} sin la española">
    ${[0, 50, 100].map(v => `<line x1="${iz}" x2="${W - 4}" y1="${y(v)}" y2="${y(v)}" stroke="#d5dadc"/><text x="${iz - 5}" y="${y(v) + 4}" font-size="12" text-anchor="end" fill="#5b6469">${v}</text>`).join('')}
    <line x1="${X(pk)}" x2="${X(pk)}" y1="${y(100)}" y2="${y(0)}" stroke="${COL.en}" stroke-width="1.2" stroke-dasharray="2 3"/>
    ${cl.map(([l, c, w]) => { const p = pts(m, l); return `<path d="M${p.map(([a, b]) => `${X(a).toFixed(1)} ${y(b).toFixed(1)}`).join('L')}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"/>${p.slice(1).map(([a, b]) => `<circle cx="${X(a).toFixed(1)}" cy="${y(b).toFixed(1)}" r="${l === 'control' ? 2.4 : 3}" fill="${c}"/>`).join('')}`; }).join('')}
    <text x="${iz}" y="${H - 5}" font-size="12" fill="#5b6469">entrada</text><text x="${W - 4}" y="${H - 5}" font-size="12" fill="#5b6469" text-anchor="end">respuesta</text></svg></div>`; }).join('')}</div>`;
}
// 5. un modelo solo, en grande: chino, inglés y español capa a capa
export function tres(m) {
  const W = movil ? 350 : 640, H = movil ? 210 : 250, iz = 30, ab = 24, ar = 10, c = m.curva.cruc_es, l = [['chino', m.chino.curva, COL.ob], ['inglés', c.en, COL.en], ['español', c.es, COL.es]], L = m.capas, Y = 60, X = i => iz + (i + 1) / L * (W - iz - 6), y = v => ar + (1 - v / Y) * (H - ar - ab);
  return `<div class="ley">${l.map(([n, , k]) => `<span><i style="background:${k}"></i>palabra ${n === 'chino' ? 'china' : n === 'inglés' ? 'inglesa' : 'española'}</span>`).join('')}</div><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${m.nombre} ${m.tam}: ${l.map(([n, v]) => `el ${n} llega al ${f(Math.max(...v))} % en la capa ${v.indexOf(Math.max(...v)) + 1}`).join('; ')}">
  ${[0, 20, 40, 60].map(v => `<line x1="${iz}" x2="${W - 6}" y1="${y(v)}" y2="${y(v)}" stroke="#d5dadc"/><text x="${iz - 6}" y="${y(v) + 5}" font-size="14" text-anchor="end" fill="#5b6469">${v}</text>`).join('')}
  ${l.map(([n, v, k]) => { const j = v.indexOf(Math.max(...v)); return `<path d="M${v.map((a, i) => `${X(i).toFixed(1)} ${y(a).toFixed(1)}`).join('L')}" fill="none" stroke="${k}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${X(j)}" cy="${y(v[j])}" r="4.5" fill="${k}" stroke="#fff" stroke-width="2"/>`; }).join('')}
  <text x="${iz}" y="${H - 5}" font-size="14" fill="#5b6469">entrada</text><text x="${W - 6}" y="${H - 5}" font-size="14" fill="#5b6469" text-anchor="end">respuesta</text></svg>`;
}
export { COL, f, tabla };
