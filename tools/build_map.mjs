// build_map.mjs: Natural Earth 50m (public domain) -> projected SVG paths for the app (data/world.json)
import fs from 'fs';
import { geoNaturalEarth1, geoPath } from 'd3-geo';
import { topology } from 'topojson-server';
import { neighbors } from 'topojson-client';
const T = '/workspace/geo-app/tools/';
const full = JSON.parse(fs.readFileSync(T + 'raw/full.json'));
const simp = JSON.parse(fs.readFileSync(T + 'raw/simp.json'));
simp.features.forEach(f => { const g = f.geometry; if (!g) return; const polys = g.type === 'Polygon' ? [g.coordinates] : g.type === 'MultiPolygon' ? g.coordinates : []; polys.forEach(P => P.forEach(R => R.reverse())); });
const UN = fs.readFileSync(T + 'un.txt', 'utf8').trim().split(/\s+/);
const NAMES = JSON.parse(fs.readFileSync(T + 'names_he.json', 'utf8'));
const W = 2000;
const proj = geoNaturalEarth1().rotate([-11, 0]).fitWidth(W, { type: 'FeatureCollection', features: simp.features });
const path = geoPath(proj);
const H = Math.ceil(path.bounds({ type: 'FeatureCollection', features: simp.features })[1][1]) + 2;
const r1 = v => Math.round(v * 10) / 10;
const rp = d => d.replace(/-?\d+\.\d+/g, m => String(r1(+m)));
const CONT_FIX = { MV: 'Asia', SC: 'Africa', MU: 'Africa', RU: 'Europe' };
const CONT = { Asia: 'asia', Europe: 'europe', Africa: 'africa', 'North America': 'namer', 'South America': 'samer', Oceania: 'oceania', Antarctica: 'antarctica' };
const LBL = { KI: [173, 1.4], FR: [2.5, 46.6], NO: [9, 61.5], US: [-98, 39], RU: [45, 57], FJ: [178, -17.8], NZ: [172.5, -41.5], CL: [-71, -33], MY: [102, 4], ID: [115, -2.5], CA: [-100, 57], DK: [9.3, 56], GB: [-1.8, 52.8], PT: [-8, 39.6], ES: [-3.5, 40], EC: [-78.4, -1.4], GQ: [10.4, 1.6], TV: [179.2, -8.5], MH: [171.2, 7.1], FM: [158.2, 6.9], PW: [134.5, 7.5], NR: [166.93, -0.53], TO: [-175.2, -21.2], WS: [-172.1, -13.7] };
// pick, per ISO code, the main feature (largest population) so overseas bits listed separately do not win
const byIso = {};
for (const f of full.features) { const p = f.properties, k = p.ISO_A2_EH; if (!k || k === '-99') continue; if (!byIso[k] || (p.POP_EST || 0) > (byIso[k].properties.POP_EST || 0)) byIso[k] = f; }
const simpBy = {}; simp.features.forEach(f => { simpBy[f.properties.ADM0_A3] = f; });
// neighbours from the unsimplified topology
const topo = topology({ c: full }, 1e5);
const geoms = topo.objects.c.geometries, nb = neighbors(geoms);
const a3iso = {}; full.features.forEach(f => { a3iso[f.properties.ADM0_A3] = f.properties.ISO_A2_EH; });
const nbr = {}; geoms.forEach((g, i) => { const k = full.features[i].properties.ISO_A2_EH; nbr[k] = nbr[k] || new Set(); nb[i].forEach(j => { const o = full.features[j].properties.ISO_A2_EH; if (o && o !== k) nbr[k].add(o); }); });
const countries = [], other = [];
for (const f of simp.features) {
  const p = f.properties, iso = p.ISO_A2_EH, d = path(f); if (!d) continue;
  const isT = UN.includes(iso) && byIso[iso] && byIso[iso].properties.ADM0_A3 === p.ADM0_A3;
  if (!isT) { other.push({ a3: p.ADM0_A3, iso, n: p.NAME_HE, d: rp(d), cont: CONT[p.CONTINENT] || 'other' }); continue; }
  const b = path.bounds(f), lp = LBL[iso] || [p.LABEL_X, p.LABEL_Y], c = proj(lp);
  const cont = CONT[CONT_FIX[iso] || p.CONTINENT];
  countries.push({ id: iso, n: NAMES[iso] || p.NAME_HE, en: p.NAME, cont, sub: p.SUBREGION, pop: p.POP_EST, d: rp(d), c: [r1(c[0]), r1(c[1])],
    bb: b.flat().map(r1), area: Math.round(path.area(f)), nb: [...(nbr[iso] || [])].filter(x => UN.includes(x)).sort(),
    tiny: Math.max(b[1][0] - b[0][0], b[1][1] - b[0][1]) < 16 ? 1 : 0 });
}
const box = (a, b, c, d) => { const p1 = proj([a, d]), p2 = proj([c, b]), p3 = proj([a, b]), p4 = proj([c, d]);
  const xs = [p1[0], p2[0], p3[0], p4[0]], ys = [p1[1], p2[1], p3[1], p4[1]]; return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)].map(Math.round); };
const regions = { world: [0, 0, W, H], europe: box(-25, 34, 45, 71), mideast: box(24, 26, 52, 41), israel: box(33.6, 29.2, 36.6, 33.6), africa: box(-20, -36, 55, 38),
  asia: box(25, -11, 150, 60), namer: box(-168, 6, -50, 75), carib: box(-93, 7, -59, 27), samer: box(-85, -56, -33, 13), oceania: box(110, -48, 189, 10) };
// Israel landmarks (projected)
const PTS = { jerusalem: [35.22, 31.78], telaviv: [34.78, 32.08], hermon: [35.86, 33.41], kinneret: [35.59, 32.82], deadsea: [35.5, 31.5], negev: [34.85, 30.6], eilat: [34.95, 29.56], haifa: [34.99, 32.79], jordanN: [35.6, 33.0], jordanS: [35.55, 31.76] };
const pts = {}; for (const k in PTS) pts[k] = proj(PTS[k]).map(r1);
const OC = { pacific: [[-150, 5], [-130, -30], [170, 15], [-160, 30]], atlantic: [[-40, 25], [-20, -20], [-50, 40]], indian: [[78, -15], [65, -30], [95, -25]], arctic: [[20, 84], [-160, 80], [150, 80]], southern: [[0, -60], [120, -62], [-100, -62]] };
const oceans = {}; for (const k in OC) oceans[k] = OC[k].map(p => proj(p).map(r1));
const CL = { asia: [90, 48], europe: [18, 52], africa: [20, 5], namer: [-100, 45], samer: [-60, -15], oceania: [135, -25], antarctica: [40, -80] };
const clab = {}; for (const k in CL) clab[k] = proj(CL[k]).map(r1);
const det = {}; const DET = ['ISR', 'PSX', 'JOR', 'LBN', 'SYR', 'EGY', 'CYP', 'SAU'];
for (const f of full.features) if (DET.includes(f.properties.ADM0_A3)) { const g = JSON.parse(JSON.stringify(f)); const G = g.geometry; (G.type === 'Polygon' ? [G.coordinates] : G.coordinates).forEach(P => P.forEach(R => R.reverse())); det[f.properties.ADM0_A3] = path(g).replace(/-?\d+\.\d+/g, m => String(Math.round(+m * 100) / 100)); }
const out = { W, H, regions, pts, oceans, clab, det, countries, other };
fs.writeFileSync('/workspace/geo-app/data/world.json', JSON.stringify(out));
console.log('countries', countries.length, 'other', other.length, 'H', H, 'bytes', JSON.stringify(out).length, 'tiny', countries.filter(c => c.tiny).map(c => c.id).join(','));
console.log('by cont', JSON.stringify(countries.reduce((a, c) => (a[c.cont] = (a[c.cont] || 0) + 1, a), {})));
console.log('IL nb', countries.find(c => c.id === 'IL').nb, 'regions', JSON.stringify(regions));
