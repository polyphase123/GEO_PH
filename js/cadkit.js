/* Puts the 3D Builds machine shapes into the plant. Shapes are stored in metres, y up, shaft or pipe axis along x. */
(function (root) {
'use strict';
const T = THREE, { S, A } = root.CADDATA, G = {}; let bin = null;
function geo(k) {
  if (G[k]) return G[k];
  if (!bin) { const s = atob(root.CADBIN), b = new Uint8Array(s.length); for (let i = 0; i < b.length; i++) b[i] = s.charCodeAt(i); bin = b.buffer; root.CADBIN = null; }
  const [o, n, m, x, y, z, a, b, c] = S[k], q = new Uint16Array(bin, o, n * 3), lo = [x, y, z], e = [a, b, c], P = new Float32Array(n * 3);
  for (let j = 0; j < 3; j++) for (let i = 0; i < n; i++) P[i * 3 + j] = lo[j] + q[j * n + i] / 65535 * e[j];
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setIndex(new T.BufferAttribute(new Uint16Array(bin, o + n * 6, m), 1)); g.computeVertexNormals();
  return G[k] = g;
}
/* turbine blade: three aerofoil outlines, each turned further. Same outlines as in the 3D Builds file */
function blade() {
  if (G.blade) return G.blade;
  const R = [[[-100, -42], [-60, 26], [0, 46], [70, 6], [110, -52], [10, -4]], [[-88, -58], [-56, 6], [0, 30], [62, 14], [104, -20], [8, -14]], [[-70, -70], [-48, -24], [-6, 8], [48, 26], [92, 28], [6, -14]]], P = [], I = [];
  R.forEach((r, j) => r.forEach(p => P.push(p[0] / 1000, j / 2, -p[1] / 1000)));
  for (let j = 0; j < 2; j++) for (let i = 0; i < 6; i++) { const a = j * 6 + i, b = j * 6 + (i + 1) % 6; I.push(a, a + 6, b, b, a + 6, b + 6); }
  for (let i = 1; i < 5; i++) I.push(12, 12 + i + 1, 12 + i);
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return G.blade = g;
}
/* v: the plant view, m: place, col: other colours by part name, skip: parts to leave out */
function put(v, name, m, col, skip, mode) { for (const [k, c] of A[name]) { if (skip && skip.includes(k)) continue; const q = col && (col[k] ?? col[k.replace('_cut', '')]); v.add(geo(k), m, q ?? c, /tyre|glass|lamps|trim/.test(k) ? 5 : mode ?? (/coil|core|shell|bands|pump_wheel|rotor|shaft|stem|rings|bushing|_cap$/.test(k) && !/well_cap/.test(k) ? 7 : 6), /glass/.test(k) ? { roughness: 0.12, metalness: 0.4 } : /tyre|trim/.test(k) ? { roughness: 0.9 } : /lamps/.test(k) ? { roughness: 0.2 } : undefined); } }
/* the same as loose meshes, for things that move */
function group(name, col, mat) { const g = new T.Group(); for (const [k, c] of A[name]) { const m = new T.Mesh(geo(k), mat ? mat(k, (col && col[k]) || c) : new T.MeshStandardMaterial({ color: (col && col[k]) || c, roughness: /glass/.test(k) ? 0.12 : /tyre|trim/.test(k) ? 0.9 : 0.45, metalness: /glass/.test(k) ? 0.4 : 0.15 })); m.castShadow = true; g.add(m); } return g; }
root.Cad = { geo, blade, put, group };
})(self);
