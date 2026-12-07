// Gera um mapa histórico em SVG (1920x1080) a partir de um JSON simples, para o elemento "mapa" do guerra.html.
// Uso: node ferramentas/arte/mapa.mjs <mapa.json> <saida.svg>
// Dados de terra: Natural Earth (domínio público), pacote world-atlas (npm i em ferramentas/arte).
// mapa.json:
// { "bbox": [lonO, latS, lonL, latN],
//   "titulo": "THE PACIFIC — OCTOBER 1944", "t_titulo": 0.2,
//   "rotulos": [{"texto": "JAPAN", "lon": 138, "lat": 37, "t": 0.6, "estilo": "pais|mar|ilha"}],
//   "pontos":  [{"texto": "LEYTE GULF", "lon": 125.3, "lat": 10.8, "t": 1.5, "tipo": "alvo|base|ponto", "lado": "d|e|c|b"}],
//   "rotas":   [{"de": [130.85, 31.37], "para": [127.8, 26.5], "t": 2, "d": 1.6, "texto": "~350 MILES", "curva": 0.15}],
//   "aneis":   [{"lon": 127.8, "lat": 26.5, "raio_km": 90, "n": 12, "t": 2, "texto": "RADAR PICKETS", "destaque": [0]}] }
// Cada parte aparece no tempo "t" (segundos desde o início do mapa); rotas se desenham em "d" segundos.
import fs from 'node:fs';
import { createRequire } from 'node:module';
import { feature } from 'topojson-client';
import { geoMercator, geoPath, geoGraticule10, geoBounds } from 'd3-geo';
const require = createRequire(import.meta.url);

const [entrada, saida] = process.argv.slice(2);
const m = JSON.parse(fs.readFileSync(entrada, 'utf8'));
const W = 1920, H = 1080;
const [o, s, l, n] = m.bbox;
const larg = l - o;
const topo = require(larg > 30 ? 'world-atlas/land-50m.json' : 'world-atlas/land-10m.json');
const terraTudo = feature(topo, topo.objects.land);
// só os polígonos perto da área do mapa (evita polígonos gigantes que invertem o preenchimento)
const mg = 6, polys = [];
for (const f of terraTudo.features) {
  const g = f.geometry; const lista = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
  for (const c of lista) {
    const [[a0, b0], [a1, b1]] = geoBounds({ type: 'Polygon', coordinates: c });
    if (a1 - a0 > 180) continue;
    if (a1 >= m.bbox[0] - mg && a0 <= m.bbox[2] + mg && b1 >= m.bbox[1] - mg && b0 <= m.bbox[3] + mg) polys.push(c);
  }
}
const terra = { type: 'MultiPolygon', coordinates: polys };
const caixa = { type: 'MultiPoint', coordinates: [[o, s], [l, s], [l, n], [o, n]] };
const proj = geoMercator().fitExtent([[0, 0], [W, H]], caixa).clipExtent([[-260, -260], [W + 260, H + 260]]);
const caminho = geoPath(proj);
const P = (lon, lat) => proj([lon, lat]).map(v => +v.toFixed(1));
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const out = [];
out.push(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">`);
out.push(`<defs><radialGradient id="vin" cx="50%" cy="50%" r="75%"><stop offset="55%" stop-color="#000" stop-opacity="0"/><stop offset="100%" stop-color="#000" stop-opacity=".75"/></radialGradient>
<filter id="papel"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .45  0 0 0 0 .35  0 0 0 .09 0"/></filter></defs>`);
out.push(`<g class="cam">`);
out.push(`<rect x="-200" y="-200" width="${W + 400}" height="${H + 400}" fill="#141617"/>`);
out.push(`<path d="${caminho(geoGraticule10())}" fill="none" stroke="#EFE6D2" stroke-opacity=".07" stroke-width="1.2"/>`);
out.push(`<path d="${caminho(terra)}" fill="#3b372f" stroke="#a8996f" stroke-width="1.6" stroke-linejoin="round"/>`);
for (const r of m.rotulos || []) {
  const [x, y] = P(r.lon, r.lat); const e = r.estilo || 'pais';
  const st = e === 'mar' ? `font:italic 400 34px 'Special Elite';fill:#8f9ba0;letter-spacing:10px`
    : e === 'ilha' ? `font:500 26px Oswald;fill:#d8ccae;letter-spacing:4px`
    : `font:600 40px Oswald;fill:#EFE6D2;fill-opacity:.85;letter-spacing:12px`;
  out.push(`<text data-t="${r.t ?? 0}" x="${x}" y="${y}" text-anchor="middle" style="${st}">${esc(r.texto)}</text>`);
}
for (const a of m.aneis || []) {
  const [cx, cy] = P(a.lon, a.lat);
  const pts = [];
  for (let i = 0; i < a.n; i++) {
    const ang = (i / a.n) * 2 * Math.PI; const dlat = (a.raio_km / 111) * Math.cos(ang);
    const dlon = (a.raio_km / (111 * Math.cos(a.lat * Math.PI / 180))) * Math.sin(ang);
    pts.push(P(a.lon + dlon, a.lat + dlat));
  }
  const rpx = Math.hypot(pts[0][0] - cx, pts[0][1] - cy);
  out.push(`<circle data-t="${a.t}" cx="${cx}" cy="${cy}" r="${rpx.toFixed(1)}" fill="none" stroke="#E8A33D" stroke-opacity=".45" stroke-width="2.5" stroke-dasharray="10 12"/>`);
  pts.forEach(([x, y], i) => {
    const d = (a.destaque || []).includes(i);
    out.push(`<g data-t="${(a.t + 0.25 + i * 0.08).toFixed(2)}" data-pulso="${d ? 1 : 0}"><circle cx="${x}" cy="${y}" r="${d ? 15 : 10}" fill="${d ? '#E8A33D' : '#EFE6D2'}"/>${d ? `<circle class="pulso" cx="${x}" cy="${y}" r="15" fill="none" stroke="#E8A33D" stroke-width="4"/>` : ''}</g>`);
  });
  if (a.texto) out.push(`<text data-t="${a.t + 0.6}" x="${cx}" y="${(cy - rpx - 34).toFixed(1)}" text-anchor="middle" style="font:600 34px Oswald;fill:#E8A33D;letter-spacing:8px">${esc(a.texto)}</text>`);
  for (const r of a.rotulos || []) {
    const [x, y] = pts[r.i];
    out.push(`<text data-t="${r.t ?? a.t + 1}" x="${x + (r.dx ?? 26)}" y="${y + (r.dy ?? 10)}" style="font:400 30px 'Special Elite';fill:#EFE6D2">${esc(r.texto)}</text>`);
  }
}
for (const r of m.rotas || []) {
  const [x1, y1] = P(...r.de), [x2, y2] = P(...r.para);
  const c = r.curva ?? 0.15; const mx = (x1 + x2) / 2 - (y2 - y1) * c, my = (y1 + y2) / 2 + (x2 - x1) * c;
  const len = Math.hypot(x2 - x1, y2 - y1) * 1.05;
  out.push(`<path class="rota" data-t="${r.t}" data-d="${r.d ?? 1.5}" data-len="${len.toFixed(0)}" d="M${x1},${y1} Q${mx.toFixed(1)},${my.toFixed(1)} ${x2},${y2}" fill="none" stroke="#E8A33D" stroke-width="6" stroke-linecap="round" stroke-dasharray="${len.toFixed(0)}" stroke-dashoffset="${len.toFixed(0)}"/>`);
  if (r.texto) {
    const tx = (x1 + 2 * mx + x2) / 4 + (r.dx ?? 30), ty = (y1 + 2 * my + y2) / 4 + (r.dy ?? 0);
    out.push(`<g data-t="${r.t + (r.d ?? 1.5)}"><rect x="${(tx - 8).toFixed(1)}" y="${(ty - 40).toFixed(1)}" width="${(r.texto.length * 22 + 16)}" height="54" fill="#121212" fill-opacity=".8"/><text x="${tx.toFixed(1)}" y="${ty.toFixed(1)}" style="font:700 40px Oswald;fill:#E8A33D;letter-spacing:3px">${esc(r.texto)}</text></g>`);
  }
}
for (const p of m.pontos || []) {
  const [x, y] = P(p.lon, p.lat); const tipo = p.tipo || 'ponto'; const lado = p.lado || 'd';
  let marca;
  if (tipo === 'alvo') marca = `<circle cx="${x}" cy="${y}" r="13" fill="#E8A33D"/><circle class="pulso" cx="${x}" cy="${y}" r="13" fill="none" stroke="#E8A33D" stroke-width="4"/>`;
  else if (tipo === 'base') marca = `<rect x="${x - 11}" y="${y - 11}" width="22" height="22" fill="#E8A33D" transform="rotate(45 ${x} ${y})"/>`;
  else marca = `<circle cx="${x}" cy="${y}" r="10" fill="#EFE6D2" stroke="#121212" stroke-width="3"/>`;
  const dx = lado === 'e' ? -28 : lado === 'c' || lado === 'b' ? 0 : 28; const dy = lado === 'c' ? -30 : lado === 'b' ? 52 : 11;
  const anc = lado === 'e' ? 'end' : lado === 'c' || lado === 'b' ? 'middle' : 'start';
  const sub = p.sub ? `<text x="${x + dx}" y="${y + dy + 36}" text-anchor="${anc}" style="font:400 26px 'Special Elite';fill:#d8ccae;paint-order:stroke;stroke:#141617;stroke-width:6px">${esc(p.sub)}</text>` : '';
  out.push(`<g data-t="${p.t ?? 0}">${marca}<text x="${x + dx}" y="${y + dy}" text-anchor="${anc}" style="font:600 36px Oswald;fill:#EFE6D2;letter-spacing:3px;paint-order:stroke;stroke:#141617;stroke-width:7px">${esc(p.texto || '')}</text>${sub}</g>`);
}
out.push(`</g>`);
out.push(`<rect width="${W}" height="${H}" filter="url(#papel)"/><rect width="${W}" height="${H}" fill="url(#vin)"/>`);
if (m.titulo) out.push(`<g data-t="${m.t_titulo ?? 0.2}"><rect x="96" y="80" width="10" height="64" fill="#E8A33D"/><text x="128" y="132" style="font:400 52px 'Special Elite';fill:#EFE6D2;letter-spacing:2px">${esc(m.titulo)}</text></g>`);
out.push(`</svg>`);
fs.writeFileSync(saida, out.join('\n'));
console.log('ok', saida);
