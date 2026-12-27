/* node tests/physics.js : checks the plant model against published figures and expected behaviour */
const G = require('../js/model.js'), run = (p, s) => { for (let i = 0; i < s * 10; i++) p.step(0.1); return p; };
let bad = 0; const ok = (n, c, v) => { console.log((c ? 'ok   ' : 'FAIL ') + n + (v !== undefined ? '  ' + v : '')); if (!c) bad++; }, near = (n, v, a, tol) => ok(n, Math.abs(v - a) <= tol, `${v.toFixed(2)} (want ${a} ± ${tol})`);
let p = run(new G.Plant('base'), 600);
near('gross power, both units, MW (filed rating 32)', p.o.gross, 32, 0.4); near('net power, both units, MW (filed record: 7 % own use)', p.o.net, 29.9, 0.3); near('own use, % (filed 2025 record: 7.0)', (p.o.gross - p.o.net) / p.o.gross * 100, 7, 0.4); near('steam rate, kg/s per MW (published 2.07 to 2.2)', p.o.sr, 2.13, 0.07); near('fence pressure, kg/cm2 gauge (published 6 to 7)', (p.s.P - 1.013) / 0.980665, 6.5, 0.5);
ok('enthalpy inside 1,500 to 2,300 kJ/kg', p.o.h > 1500 && p.o.h < 2300, p.o.h.toFixed(0)); near('saturation at 7 bar, °C (steam tables 164.95)', G.tsat(7), 164.95, 0.1); near('separator level, %', p.s.lvl, 50, 2);
near('steam plus brine equals well flow', p.o.Wst + p.o.Wb, p.o.Wt, 0.01); ok('no fault, no alarm trip', p.u.every(u => !u.trip));
p = new G.Plant('hot'); ok('start accepted', p.start(0)); run(p, 7200); let lo = 99, hi = 0; for (let i = 0; i < 3600; i++) { run(p, 1); lo = Math.min(lo, p.u[0].net); hi = Math.max(hi, p.u[0].net); } ok('Unit 1 alone holds 18.7 MW net for an hour', lo > 18.4 && hi < 19, lo.toFixed(2) + ' to ' + hi.toFixed(2));
p = run(new G.Plant('base'), 60); p.trip(0, 'Test'); let pk = 0; for (let i = 0; i < 300; i++) { run(p, 1); pk = Math.max(pk, p.o.vent); } ok('a trip opens the breaker', !p.u[0].brk && p.u[0].net <= 0); ok('steam goes to the rock muffler', pk > 30, pk.toFixed(1) + ' kg/s at the peak'); ok('header stays under 9.5 bar', p.s.P < 9.5, p.s.P.toFixed(2));
p = run(new G.Plant('base'), 60); p.fault('line'); run(p, 120); ok('line loss trips both units', p.u.every(u => u.trip));
p = run(new G.Plant('base'), 60); p.fault('cwp'); run(p, 900); ok('half cooling water spoils the vacuum', p.u[0].Pc > 0.16 || !!p.u[0].trip, (p.u[0].Pc * 1000).toFixed(0) + ' mbar');
p = run(new G.Plant('base'), 60); p.fault('well'); run(p, 900); ok('losing MB-18D costs output', p.o.net < 27, p.o.net.toFixed(1) + ' MW');
p = run(new G.Plant('base'), 60); p.u[0].load = 6.5; run(p, 60); const a0 = p.u[0].set; run(p, 120); near('Unit 1 unloads at the filed 1.27 MW a minute', (a0 - p.u[0].set) / 2, 1.27, 0.02);
p = new G.Plant('cold'); for (const k of G.PW) p.w[k].on = true, p.w[k].v = 1; run(p, 2400); p.start(0); run(p, 5400); ok('cold start reaches the grid at the slower filed rate', p.u[0].brk && p.u[0].net > 5, p.u[0].net.toFixed(1) + ' MW');
for (const k in G.FAULTS) { p = run(new G.Plant('base'), 10); p.fault(k); run(p, 900); p.crew(k); run(p, G.FAULTS[k][2] + 5); ok('the crew clears: ' + k, !p.faults[k] && isFinite(p.o.net) && isFinite(p.s.P)); }
let s = 7; const r = () => (s = s * 16807 % 2147483647) / 2147483647, o = G.Field.odds(4, 1, 25, 20000, r); near('mean size of a good well, MW (IFC 7.3)', o.mean / 4, 7.3, 0.4);
console.log(bad ? bad + ' failed' : 'all passed'); process.exit(bad ? 1 : 0);
