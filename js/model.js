/* Plant model: wells, separator station, two condensing units, cooling towers, reinjection, protection.
   Everything runs in plain JavaScript with a 0.1 s step. No 3D code here, so Node can test it. */
(function (root) {
'use strict';
const cl = (v, a, b) => Math.min(b, Math.max(a, v)), lag = (x, to, dt, tau) => x + (to - x) * Math.min(1, dt / tau);
/* ---- water and steam: IAPWS-IF97 saturation line, enthalpy and entropy from a 20 °C table ---- */
const N = [1167.0521452767, -724213.16703206, -17.073846940092, 12020.82470247, -3232555.0322333, 14.91510861353, -4823.2657361591, 405113.40542057, -0.23855557567849, 650.17534844798];
function psat(t) { const T = t + 273.15, q = T + N[8] / (T - N[9]), A = q * q + N[0] * q + N[1], B = N[2] * q * q + N[3] * q + N[4], C = N[5] * q * q + N[6] * q + N[7]; return 10 * Math.pow(2 * C / (-B + Math.sqrt(B * B - 4 * A * C)), 4); }
function tsat(p) { const b = Math.pow(p / 10, 0.25), E = b * b + N[2] * b + N[5], F = N[0] * b * b + N[3] * b + N[6], G = N[1] * b * b + N[4] * b + N[7], D = 2 * G / (-F - Math.sqrt(F * F - 4 * E * G)); return (N[9] + D - Math.sqrt((N[9] + D) * (N[9] + D) - 4 * (N[8] + N[9] * D))) / 2 - 273.15; }
const TB = [[0, 0, 2500.9, 0, 9.1555], [20, 83.9, 2537.4, .2965, 8.666], [40, 167.5, 2573.5, .5724, 8.2556], [60, 251.2, 2608.8, .8313, 7.9081], [80, 335, 2643, 1.0756, 7.6111], [100, 419.1, 2675.6, 1.3072, 7.3541], [120, 503.8, 2705.9, 1.5279, 7.1291], [140, 589.2, 2733.4, 1.7392, 6.9293], [160, 675.5, 2757.4, 1.9426, 6.7491], [180, 763.1, 2777.2, 2.1392, 6.584], [200, 852.3, 2792, 2.3305, 6.4302], [220, 943.6, 2800.9, 2.5177, 6.284], [240, 1037.6, 2802.9, 2.702, 6.1423], [260, 1135, 2796.6, 2.8849, 6.0017], [280, 1236.7, 2779.8, 3.0685, 5.8579], [300, 1344.8, 2749.6, 3.2552, 5.7059], [320, 1462.1, 2700.6, 3.4494, 5.5372]];
function tab(t, k) { const i = cl(Math.round(t / 20), 1, TB.length - 2), u = t / 20 - i, a = TB[i - 1][k], b = TB[i][k], c = TB[i + 1][k]; return b + u * (c - a) / 2 + u * u * (a - 2 * b + c) / 2; }
const hf = t => tab(t, 1), hg = t => tab(t, 2), sf = t => tab(t, 3), sg = t => tab(t, 4);
/* silica, mg/kg: quartz sets the reservoir water, amorphous silica sets the scaling limit (Fournier's fits) */
const quartz = t => Math.pow(10, 5.19 - 1309 / (t + 273.15)), amorph = t => Math.pow(10, 4.52 - 731 / (t + 273.15));
const wetBulb = (t, r) => t * Math.atan(0.151977 * Math.sqrt(r + 8.313659)) + Math.atan(t + r) - Math.atan(r - 1.676331) + 0.00391838 * Math.pow(r, 1.5) * Math.atan(0.023101 * r) - 4.686035;

/* ---- wells. Names, duty and status are published. Flow, enthalpy and shut-in pressure are our assumptions ---- */
const WELLS = {
  m6: { n: 'Mai-6D', kind: 'p', W: 31.5, Pm: 27, h: 2050 }, m12: { n: 'MB-12D', kind: 'p', W: 57, Pm: 32, h: 2000 }, m18: { n: 'MB-18D', kind: 'p', W: 40, Pm: 29, h: 1850 },
  r19: { n: 'MB-19R', kind: 'r', cap: 82 }, r17: { n: 'MB-17RD', kind: 'r', cap: 42 }, r14: { n: 'MB-14RD', kind: 'r', cap: 30 }, r15: { n: 'MB-15D', kind: 'r', cap: 26 }
};
const PW = ['m6', 'm12', 'm18'], RW = ['r19', 'r17', 'r14', 'r15'], KV = 18, TRES = 300;
/* rated: MW at the generator. min: lowest stable load. up, cold, down: MW per minute (cold = stopped for more than 10 hours). All filed with the ERC.
   net: what is left after the plant's own use, about 7 % in the yearly record */
const UN = [{ n: 'Unit 1', rated: 20, net: 18.7, gross: 20.1, min: 6.5, up: 1.27, cold: 0.76, down: 1.27, W: 39.1, cw: 1500, fans: 3, ncgD: 0.98 }, { n: 'Unit 2', rated: 12, net: 11.2, gross: 12.05, min: 3, up: 0.76, cold: 0.46, down: 0.76, W: 23.5, cw: 920, fans: 2, ncgD: 0.585 }];
const PSET = 7.4;

const FAULTS = {
  scale: ['MB-12D scales up', 'Calcite narrows the well casing. The flow of the biggest well falls slowly.', 1500],
  well: ['MB-18D master valve closes', 'One production well drops out. The header pressure falls and Unit 2 must unload.', 500],
  inj: ['MB-19R takes less brine', 'Silica plugs the only reinjection well in use. Open a standby well.', 1800],
  lcv: ['Separator level valve sticks', 'The brine valve stops moving. Watch the separator level.', 500],
  pcv: ['Rock muffler valve sticks shut', 'Nothing shows until a unit trips. Then the steam has no way out but the rupture disc.', 500],
  ncg: ['Gas content doubles', 'More carbon dioxide comes with the steam. The vacuum gets worse.', 1200],
  ejA: ['Unit 1 gas removal train A stops', 'Gas collects in the condenser of Unit 1.', 450],
  blade: ['Silica on the Unit 1 blades', 'Deposits block the first nozzles. Unit 1 loses output. Send the wash water.', 900],
  cwp: ['Unit 1 cooling water pump A trips', 'Half of the cooling water is gone. The vacuum falls fast.', 450],
  fan: ['Unit 2 cooling tower fan 1 stops', 'The cooling water of Unit 2 gets warmer.', 450],
  lube: ['Unit 2 lube oil runs hot', 'The oil cooler is fouled. Bearing metal heats up.', 600],
  vib: ['Unit 1 vibration rises', 'A blade shroud is loose. Unload or trip before the limit.', 900],
  line: ['115 kV line trips', 'The plant loses the grid. Both units trip and the steam goes to the rock muffler.', 600],
  h2s: ['Hydrogen sulphide leak', 'A seal leaks at the gas removal area of Unit 1. Keep people away and upwind.', 600]
};
/* protection: per unit unless noted */
const PF = {
  vac: { name: 'Condenser pressure', u: 'mbar', hi: 300, v: (p, u) => u.Pc * 1000, when: u => u.n > 1000 }, os: { name: 'Overspeed', u: 'rpm', hi: 3960, v: (p, u) => u.n },
  vib: { name: 'Shaft vibration', u: 'mm/s', hi: 11, v: (p, u) => u.vib }, brg: { name: 'Bearing metal', u: '°C', hi: 115, v: (p, u) => u.Tb }, lvl: { name: 'Separator level', u: '%', hi: 92, v: p => p.s.lvl },
  plo: { name: 'Steam header low', u: 'bar', lo: 4.6, v: p => p.s.P, when: u => u.brk }
};
const START = [['Lube oil and turning gear', 90], ['Cooling water pumps', 60], ['Gland steam', 60], ['Pull vacuum below 200 mbar', 0], ['Warm the steam line above 140 °C', 0], ['Roll to 3,600 rpm', 0], ['Synchronise and close the breaker', 0], ['Load to the target', 0]];
const STOP = [['Unload to 1 MW', 0], ['Open the breaker', 0], ['Coast down', 0], ['Break vacuum, stop cooling water', 0]];

class Unit {
  constructor(i) { this.i = i; this.d = UN[i]; Object.assign(this, { n: 0, on: false, brk: false, vlv: 0, Pe: 0, net: 0, W: 0, Pc: 1.013, Pn: 0.96, Tw: 30, Tc: 29, Tl: 30, lube: false, gland: false, cwp: [false, false], fan: Array(this.d.fans).fill(true), fansOn: false, ej: [true, false], ejOn: false, load: this.d.net, set: 0, off: 3600, cold: false, foul: 0, vib: 0.2, Tb: 40, trip: null, seq: { on: false, dir: 1, i: 0, t: 0, msg: '' }, roll: false, aux: 0, hex: 2200, xex: 0.85, eta: 0, evap: 0, cond: 0, basin: 80, mwh: 0 }); }
  get ramp() { return this.cold ? this.d.cold : this.d.up; }
  get cw() { const c = this.cwp.filter(Boolean).length; return c === 2 ? this.d.cw : c === 1 ? this.d.cw * 0.6 : 0; }
  get nf() { return this.fansOn ? this.fan.filter(Boolean).length : 0; }
}

class Plant {
  constructor(ic) { this.init(ic || 'base'); }
  init(ic) {
    this.s = { t: 0, P: ic === 'cold' ? 1.1 : PSET, lvl: 50, lcv: 0.5, dump: 0, vent: 0, pond: 35, f: 60, line: true, disc: true, master: { base: 0.42, u1: 0.2, hot: 0.1 }[ic] || 1, muf: 0 };
    this.c = { Ta: 27, RH: 82, tod: 10, auto: true, pset: PSET, vset: 8.1, dose: true, price: 5.5, lvlSet: 50 };
    this.w = {}; for (const k of PW) this.w[k] = { v: ic === 'cold' ? 0 : 1, pos: ic === 'cold' ? 0 : 1, k: 1, W: 0, Pw: WELLS[k].Pm, x: 0, on: ic !== 'cold' }; for (const k of RW) this.w[k] = { on: k === 'r19', k: 1, W: 0 };
    this.u = [new Unit(0), new Unit(1)]; this.faults = {}; this.alarms = []; this.log = []; this.first = null; this.rs = 12345; this.fT = {}; this.o = {}; this.e = { mwh: 0, php: 0, co2: 0, tin: 0, tout: 0 };
    if (ic === 'base' || ic === 'u1') this.u.forEach((u, i) => { if (ic === 'u1' && i) return; Object.assign(u, { n: 3600, on: true, brk: true, lube: true, gland: true, cwp: [true, true], fansOn: true, ejOn: true, ej: [true, true], Pn: 0.013, off: 0, Pc: 0.115, Tc: 30, Tw: 44, Tl: 165, vlv: 0.9, W: u.d.W, Pe: u.d.gross, set: u.d.net, roll: true, Tb: 72, vib: 2.4 }); });
    if (ic === 'cold') this.u.forEach(u => { u.off = 2e5; });
    if (ic === 'hot') this.u.forEach(u => { Object.assign(u, { Tl: 120 }); });
    const t = this.s.t; for (let i = 0; i < (ic === 'cold' ? 10 : 12000); i++) this.step(0.1, true); this.s.t = t; this.alarms = []; this.log = []; this.first = null; this.e = { mwh: 0, php: 0, co2: 0, tin: 0, tout: 0 }; this.u.forEach(u => { u.mwh = 0; });
  }
  rnd() { this.rs = (this.rs * 16807) % 2147483647; return this.rs / 2147483647; }
  say(m, k) { if (this.quiet) return; this.log.push({ t: this.s.t, m, k: k || 'info' }); if (this.log.length > 600) this.log.splice(0, 100); }
  act(m) { this.say(m, 'op'); }
  alarm(id, msg, pr, on) { let a = this.alarms.find(q => q.id === id); if (on) { if (!a) { a = { id, msg, pr, on: false, ack: false, t: 0 }; this.alarms.push(a); } if (!a.on) { a.on = true; a.ack = false; a.t = this.s.t; this.say(msg, 'alarm'); } } else if (a && a.on) { a.on = false; if (a.ack) this.alarms.splice(this.alarms.indexOf(a), 1); } }
  ack() { this.alarms.forEach(a => { a.ack = true; }); this.alarms = this.alarms.filter(a => a.on); this.act('Alarms acknowledged'); }
  fault(k, on) { if (!FAULTS[k]) return; if (on === undefined) on = !this.faults[k]; if (on) { this.faults[k] = true; this.fT[k] = 0; this.say(FAULTS[k][0], 'fault'); if (k === 'line') this.s.line = false; if (k === 'lcv') this.s.lcv *= 0.78; if (k === 'cwp') this.u[0].cwp[0] = false; if (k === 'ejA') this.u[0].ej[0] = false; if (k === 'fan') this.u[1].fan[0] = false; }
    else if (this.faults[k]) { delete this.faults[k]; delete this.fT[k]; this.say('Cleared: ' + FAULTS[k][0].toLowerCase(), 'op'); if (k === 'line') this.s.line = true; if (k === 'cwp') this.u[0].cwp[0] = true; if (k === 'ejA') this.u[0].ej[0] = true; if (k === 'fan') this.u[1].fan[0] = true; if (k === 'scale') this.w.m12.k = 1; if (k === 'inj') this.w.r19.k = 1; if (k === 'blade') this.u[0].foul = 0; } }
  crew(k) { if (this.faults[k] && !this.jobs) this.jobs = {}; if (this.faults[k] && !this.jobs[k]) { this.jobs[k] = FAULTS[k][2]; this.act('Crew sent: ' + FAULTS[k][0].toLowerCase()); } }
  trip(i, why) { const u = this.u[i]; if (u.trip || (!u.on && u.n < 60)) return; u.trip = why; u.brk = false; u.on = false; u.roll = false; u.vlv = 0; u.seq.on = false; this.say(`${u.d.n} tripped: ${why.toLowerCase()}`, 'trip'); if (!this.first) this.first = { why: `${u.d.n}, ${why.toLowerCase()}`, t: this.s.t }; }
  hot(i, k) { const q = PF[k], u = this.u[i]; if (q.when && !q.when(u)) return false; const v = q.v(this, u); return q.hi !== undefined ? v > q.hi : v < q.lo; }
  reset() { let ok = true; this.u.forEach((u, i) => { if (!u.trip) return; if (Object.keys(PF).some(k => this.hot(i, k)) || !this.s.line) { ok = false; return; } u.trip = null; }); if (this.u.every(u => !u.trip)) this.first = null; this.act(ok ? 'Trips reset' : 'Reset refused, a cause is still there'); return ok; }
  redisc() { if (!this.s.disc) { this.s.disc = true; this.act('New rupture disc fitted'); } }
  start(i) { const u = this.u[i]; if (u.trip) { this.say(`${u.d.n}: reset the trip first`, 'alarm'); return false; } if (u.brk) return false; u.seq = { on: true, dir: 1, i: 0, t: 0, msg: '' }; this.act(`${u.d.n} start sequence`); return true; }
  stop(i) { const u = this.u[i]; if (!u.on) return false; u.seq = { on: true, dir: -1, i: u.brk ? 0 : 2, t: 0, msg: '' }; this.act(`${u.d.n} stop sequence`); return true; }
  seq(u, dt) {
    const q = u.seq; if (!q.on) return; q.t += dt; const nx = () => { q.i++; q.t = 0; q.msg = ''; const L = q.dir > 0 ? START : STOP; if (q.i >= L.length) { q.on = false; this.say(`${u.d.n} ${q.dir > 0 ? 'is on load' : 'is stopped'}`); } };
    if (q.dir > 0) switch (q.i) {
      case 0: u.lube = true; q.msg = `Oil warming, ${Math.max(0, 90 - q.t | 0)} s`; if (q.t > 90) nx(); break;
      case 1: u.cwp = [true, !(this.faults.cwp && !u.i)]; if (this.faults.cwp && !u.i) u.cwp = [false, true]; u.fansOn = true; if (q.t > 60) nx(); break;
      case 2: u.gland = true; if (q.t > 60) nx(); break;
      case 3: u.ejOn = true; u.ej = [!(this.faults.ejA && !u.i), true]; q.msg = `${Math.round(u.Pc * 1000)} mbar`; if (this.s.P < 5) q.msg = 'The ejectors need steam. Open the wells.'; if (u.Pc < 0.2) nx(); break;
      case 4: q.msg = `${Math.round(u.Tl)} °C`; if (this.s.P < 5) q.msg = 'No steam in the header. Open the wells.'; if (u.Tl > 140) nx(); break;
      case 5: u.on = true; u.roll = true; q.msg = `${Math.round(u.n)} rpm`; if (u.n > 3590) nx(); break;
      case 6: q.msg = this.s.line ? 'Matching voltage and phase' : 'The 115 kV line is dead'; if (q.t > 40 && this.s.line) { u.brk = true; u.cold = u.off > 36000; u.off = 0; u.set = 1; this.say(`${u.d.n} breaker closed`); nx(); } break;
      case 7: q.msg = `${u.net.toFixed(1)} of ${u.load} MW`; if (u.net > u.load - 0.6 || (q.t > 60 && u.vlv > 0.985)) { u.cold = false; nx(); } break;
    } else switch (q.i) {
      case 0: u.load = 1; q.msg = `${u.net.toFixed(1)} MW`; if (u.net < 1.6) nx(); break;
      case 1: u.brk = false; u.on = false; u.roll = false; u.load = u.d.net; this.say(`${u.d.n} breaker opened`); nx(); break;
      case 2: u.on = false; u.roll = false; q.msg = `${Math.round(u.n)} rpm`; if (u.n < 300) nx(); break;
      case 3: u.ejOn = false; u.gland = false; if (q.t > 90) { u.cwp = [false, false]; u.fansOn = false; nx(); } break;
    }
  }
  step(dt, quiet) {
    this.quiet = quiet; const s = this.s, c = this.c, F = this.faults; s.t += dt; c.tod = (c.tod + dt / 3600) % 24;
    if (this.jobs) for (const k in this.jobs) { this.jobs[k] -= dt; if (this.jobs[k] <= 0 || !F[k]) { delete this.jobs[k]; if (F[k]) this.fault(k, false); this.fixed = (this.fixed || 0) + 1; } }
    for (const k in F) this.fT[k] += dt; const twb = this.twb = wetBulb(c.Ta, c.RH);
    /* slow faults */
    if (F.scale) this.w.m12.k = Math.max(0.35, this.w.m12.k - dt / 5200); if (F.inj) this.w.r19.k = Math.max(0.4, this.w.r19.k - dt / 2200); if (F.blade) this.u[0].foul = Math.min(0.24, this.u[0].foul + dt / 7000);
    const ncg = this.ncg = F.ncg ? lag(this.ncg || 0.025, 0.052, dt, 400) : lag(this.ncg || 0.025, 0.025, dt, 400);
    /* wells and header. The auto mode trims all wells together to hold the header pressure */
    const Ts = tsat(Math.max(0.7, s.P)), lf = hf(Ts), lg = hg(Ts); let Wt = 0, Wst = 0, Wb = 0, Hs = 0;
    s.dP = lag(s.dP || 0, (s.P - (s.Pl || s.P)) / dt, dt, 8); s.Pl = s.P; if (c.auto) s.master = cl(s.master + cl((c.pset - s.P) * 0.0006 * (0.3 + s.master) - s.dP * 0.35 * (0.3 + s.master), -1 / 120, 1 / 240) * dt, 0.1, 1); else s.master = lag(s.master, 1, dt, 60);
    for (const k of PW) { const w = this.w[k], d = WELLS[k]; const to = k === 'm18' && F.well ? 0 : w.on ? w.v * cl(s.master + (c.auto ? (c.pset - s.P) * 0.25 * (0.3 + s.master) : 0), 0.08, 1) : 0; w.pos += cl(to - w.pos, -dt / 90, dt / 180); const Ph = s.P + 0.25, kv = KV * Math.pow(Math.max(0.001, w.pos), 1.6), a = w.pos > 0.004 && Ph < d.Pm ? Math.sqrt(Math.max(0, 1 - Ph * Ph / (d.Pm * d.Pm)) / (1 / (d.W * d.W) + 1 / Math.pow(d.Pm * kv, 2))) : 0; w.W = lag(w.W, a * w.k, dt, 12); w.Pw = w.pos > 0.004 ? Math.sqrt(Ph * Ph + Math.pow(w.W / kv, 2)) : lag(w.Pw, d.Pm, dt, 300); w.x = cl((d.h - lf) / (lg - lf), 0, 1); w.mw = w.W * w.x / 2.07; Wt += w.W; Wst += w.W * w.x; Hs += w.W * d.h; }
    Wb = Wt - Wst;
    /* separator level and the brine side */
    const cap = RW.reduce((a, k) => a + (this.w[k].on ? WELLS[k].cap * this.w[k].k : 0), 0), exc = this.u.reduce((a, u) => a + Math.max(0, u.cond - u.evap), 0);
    if (!F.lcv) s.lcv = cl(s.lcv + ((s.lvl - c.lvlSet) * 0.0022 + (Wb - (this.o.inj || 0) - (this.o.dump || 0)) * 0.0007) * dt, 0, 1);
    const room = Math.max(0, cap - exc), inj = Math.min(s.lcv * 105 * Math.sqrt(Math.max(0.05, s.P / PSET)), room) * (s.lvl > 2 ? 1 : 0);
    s.dump = lag(s.dump, cl((s.lvl - 70) / 14, 0, 1), dt, 6); const dump = s.dump * 80; s.lvl = cl(s.lvl + (Wb - inj - dump) / 95 * dt, 0, 100); s.pond = cl(s.pond + (dump * 0.75 - 6) * dt / 9000, 20, 100);
    let left = inj + Math.min(exc, cap); for (const k of RW) { const w = this.w[k], q = w.on && cap > 0 ? WELLS[k].cap * w.k / cap * left : 0; w.W = lag(w.W, q, dt, 5); }
    /* silica */
    const xr = cl((hf(TRES) - lf) / (lg - lf), 0, 0.6), si = quartz(TRES) / (1 - xr), sat = si / amorph(Ts); if (sat > 1 && !c.dose) for (const k of RW) if (this.w[k].on) this.w[k].k = Math.max(0.3, this.w[k].k - (sat - 1) * dt / 9e4);
    /* steam relief */
    const vt = F.pcv ? 0 : cl((s.P - c.vset) / 0.5, 0, 1); s.vent = lag(s.vent, vt, dt, 2.5); if (s.disc && s.P > 10.8) { s.disc = false; this.say('Rupture disc burst', 'alarm'); } const vent = (s.vent * 95 + (s.disc ? 0 : 70)) * s.P / 8; if (!s.disc && s.P < 3) s.disc = true;
    let Wu = 0; this.u.forEach(u => { this.unit(u, dt, Ts, lg, ncg, twb, cap, exc); Wu += u.W + u.Wej; });
    s.P = cl(s.P + (Wst - Wu - vent - 0.35) * 0.0075 * dt, 1.0, 14); if (s.P <= 1.0 && Wst < 1) s.P = lag(s.P, 1.05, dt, 50);
    /* grid */
    s.f = cl(s.f + ((this.rnd() - 0.5) * 0.02 + (60 - s.f) * 0.02) * dt, 59.6, 60.4);
    const o = this.o; o.Wt = Wt; o.Wst = Wst; o.Wb = Wb; o.inj = inj; o.exc = exc; o.cap = cap; o.dump = dump; o.vent = vent; o.Ts = Ts; o.sat = sat; o.si = si; o.net = this.u.reduce((a, u) => a + u.net, 0); o.gross = this.u.reduce((a, u) => a + u.Pe, 0); o.pot = PW.reduce((a, k) => { const d = WELLS[k], w = this.w[k], Ph = PSET + 0.25; return a + d.W * w.k * w.x * Math.sqrt(1 - Ph * Ph / (d.Pm * d.Pm)) * 0.985 / 2.07; }, 0); o.sr = o.gross > 1 ? Wu / o.gross : 0; o.ret = Wt > 1 ? (inj + Math.min(exc, cap)) / Wt : 0; o.co2 = o.net > 1 ? Wu * ncg * 0.97 * 3600 / o.net : 0; o.h = Wt ? Hs / Wt : 0; o.twb = twb; o.Wu = Wu; o.q = Wt * (o.h - 105) / 1000; o.eta = o.q > 1 ? o.net / o.q * 100 : 0;
    const E = this.e; E.mwh += Math.max(0, o.net) * dt / 3600; E.php += Math.max(0, o.net) * 1000 * c.price * dt / 3600; E.co2 += o.co2 * Math.max(0, o.net) * dt / 3.6e6; E.tin += (inj + Math.min(exc, cap)) * dt / 1000; E.tout += Wt * dt / 1000;
    this.alT = (this.alT || 0) + dt; if (this.alT > 0.5) { this.alT = 0; this.guard(); }
  }
  unit(u, dt, Ts, lg, ncg, twb, cap, exc) {
    const s = this.s, c = this.c, d = u.d, F = this.faults; this.seq(u, dt); if (!u.brk) u.off += dt; const st = s.P > 1.5;
    u.Tl = lag(u.Tl, st && (u.seq.on || u.on || u.brk) ? Ts - 2 : c.Ta + 5, dt, st && (u.seq.on || u.on) ? 330 : 9000);
    /* cooling water, tower and condenser */
    const cw = u.cw, nf = u.nf, rg = Math.max(0, u.Tw - u.Tc); const app = cl(5.6 * Math.pow(Math.max(0.05, cw / d.cw), 0.45) * Math.pow(Math.max(0.05, rg / 14), 0.7) * Math.pow(d.fans / Math.max(0.22, nf), 1.1), 0.5, 30); u.Tc = lag(u.Tc, Math.min(twb + app, Math.max(u.Tw - 0.2, twb)), dt, 260);
    const Q = u.W * (u.hex - hf(u.Tw)); u.Tw = cl(lag(u.Tw, cw > 1 ? u.Tc + Q / (cw * 4.19) : u.Tw + Q / 900, dt, 22), 10, 99);
    u.Wej = u.ejOn && st ? u.ej.filter(Boolean).length * 0.016 * d.W : 0; const gin = (u.W * ncg + (u.gland ? 0.006 : u.n > 50 ? 0.5 : 0.35)), gcap = u.ejOn && s.P > 4 ? u.ej.filter(Boolean).length * 0.72 * d.ncgD : 0; u.Pn = cl(u.Pn + (gin - gcap * Math.min(u.Pn / 0.018, 4)) * 6.2e-4 * (1.03 / d.ncgD) * dt, 0.004, 1.013 - Math.min(0.9, psat(u.Tw))); u.Pc = Math.min(1.013, psat(u.Tw + 2.5) + u.Pn);
    /* turbine */
    if (u.brk) { u.set += cl(u.load - u.set, -d.down / 60 * dt, u.ramp / 60 * dt); const lim = cl((s.P - 5.4) / 0.9, 0, 1); u.vlv = cl(u.vlv + cl((u.set - u.net) * 0.02, -0.05, 0.02) * dt, 0.02, Math.max(0.03, lim)); } else if (!u.on) u.vlv = 0;
    const cv = d.W * 1.075 / PSET * (1 - u.foul), P1 = Math.max(1.02, s.P - 0.25); let W = u.brk ? cv * P1 * 1.035 * u.vlv : u.on ? d.W * (0.02 + 0.05 * Math.pow(u.n / 3600, 2)) : 0; if (!st) W = 0; u.W = lag(u.W, W, dt, 1.5);
    const Pe1 = P1 * Math.min(1, 0.52 + 0.55 * u.vlv), T1 = tsat(Pe1), h1 = lg, s1 = sg(T1) + (lg - hg(T1)) / (T1 + 273), T2 = tsat(Math.max(0.02, u.Pc)), xs = cl((s1 - sf(T2)) / (sg(T2) - sf(T2)), 0.4, 1), h2s = hf(T2) + xs * (hg(T2) - hf(T2)), eta = 0.876 * (1 - 0.87 * (1 - xs) / 2) * (1 - u.foul * 0.25) * (u.brk ? 0.86 + 0.14 * Math.min(1, u.W / d.W) : 0.6); u.hex = h1 - (h1 - h2s) * eta; u.xex = cl((u.hex - hf(T2)) / (hg(T2) - hf(T2)), 0, 1); u.eta = eta;
    const Pm = u.W * (h1 - u.hex) / 1000 * 0.975; u.Pe = u.brk ? Math.max(0, Pm) : 0; u.aux = (cw / d.cw * 0.039 + nf / d.fans * 0.02 + (u.lube ? 0.011 : 0.003)) * d.gross; u.net = u.Pe - (u.brk ? u.aux : 0);
    if (u.brk) u.n = s.f * 60; else if (u.on && u.roll && st) u.n = Math.min(3600, u.n + (u.n > 1500 && u.n < 2500 ? 7 : 4) * dt); else u.n = Math.max(0, u.n - (0.6 + u.n / 420) * dt * (1 + (u.Pc > 0.5 ? 1.5 : 0)));
    if (u.trip && u.n < 5) u.n = 0;
    u.cond = u.W; u.evap = Math.min(u.W * 0.86, Q / 2430 * (0.72 + 0.006 * (c.Ta - 20))); u.basin = lag(u.basin, 80, dt, 900);
    const cr = Math.exp(-Math.pow((u.n - 2050) / 260, 2)) * 4.5; const vx = 0.2 + 2.1 * Math.pow(u.n / 3600, 2) + cr + (F.vib && !u.i ? cl(this.fT.vib / 90, 0, 10) * u.n / 3600 * (0.45 + 0.55 * u.Pe / d.gross) : 0); u.vib = lag(u.vib, vx, dt, 8); u.Tb = lag(u.Tb, c.Ta + 12 + 34 * u.n / 3600 + (F.lube && u.i ? cl(this.fT.lube / 14, 0, 60) * u.n / 3600 : 0), dt, 90);
    u.mwh += Math.max(0, u.net) * dt / 3600;
  }
  guard() {
    const s = this.s, o = this.o, F = this.faults, A = (a, b, c, d) => this.alarm(a, b, c, d); if (this.quiet) return;
    this.u.forEach((u, i) => { for (const k in PF) if ((u.on || u.brk) && this.hot(i, k)) this.trip(i, PF[k].name + (PF[k].hi !== undefined ? ' high' : '')); if (!s.line && u.brk) this.trip(i, 'Loss of the 115 kV line'); const n = u.d.n; A('vac' + i, n + ' vacuum poor', 2, u.n > 1500 && u.Pc > 0.17); A('trip' + i, n + ' tripped', 1, !!u.trip); A('vib' + i, n + ' vibration high', 2, u.vib > 7 && u.n > 2600); A('tb' + i, n + ' bearing metal hot', 2, u.Tb > 95); A('ct' + i, n + ' cooling water warm', 3, u.nf < u.d.fans && u.fansOn); A('ej' + i, n + ' gas removal train off', 3, u.brk && u.ej.filter(Boolean).length < 2 && !!F.ejA && !i); A('cw' + i, n + ' cooling water flow low', 2, u.on && u.cw < u.d.cw * 0.9); });
    A('lvh', 'Separator level high', 2, s.lvl > 68); A('lvhh', 'Separator level near the trip', 1, s.lvl > 84); A('lvl', 'Separator level low', 2, s.lvl < 22 && o.Wb > 2); A('ph', 'Header pressure high', 2, s.P > 8.7); A('phh', 'Header pressure near the rupture disc', 1, s.P > 10); A('pl', 'Header pressure low', 2, s.P < 6.3 && this.u.some(u => u.brk)); A('vent', 'Steam goes to the rock muffler', 3, o.vent > 3); A('dump', 'Brine goes to the silencer and pond', 3, o.dump > 3); A('inj', 'Reinjection wells are full', 2, o.cap - o.exc < o.Wb * 0.98 && o.Wb > 5); A('pond', 'Thermal pond nearly full', 2, s.pond > 88); A('sil', 'Silica dosing off, scale forms', 3, !this.c.dose && o.sat > 1); A('h2s', 'Hydrogen sulphide at the gas removal area', 1, !!this.faults.h2s); A('line', '115 kV line dead', 1, !s.line); A('ncg', 'Gas content high', 3, this.ncg > 0.038); A('disc', 'Rupture disc burst', 1, !s.disc); A('well', 'MB-18D master valve closed', 2, !!this.faults.well);
  }
}

/* ---- field over the years: decline, make-up wells, and the drilling odds of the IFC study ---- */
const IFC = { n: 2613, fields: 52, ok: 0.78, first: 0.5, exp: 0.59, dev: 0.74, op: 0.83, mean: 7.3, mode: 3, a: 0.07, b: 0.48 };
const sig = Math.sqrt(Math.log(IFC.mean / IFC.mode) / 1.5), mu = Math.log(IFC.mode) + sig * sig;
class Field {
  constructor(r) { this.r = r || Math.random; this.d = 3; this.ret = 75; this.reset(); }
  reset() { this.y = 2026; this.w = PW.map(k => ({ n: WELLS[k].n, mw: { m6: 9.3, m12: 16.6, m18: 10.2 }[k], new: 0 })); this.h = [[2026, this.pot(), 32]]; this.log = []; this.k = 0; }
  gauss() { return Math.sqrt(-2 * Math.log(1 - this.r())) * Math.cos(6.28318 * this.r()); }
  size() { return Math.min(30, Math.exp(mu + sig * this.gauss())); }
  rate() { return this.d * (1.5 - this.ret / 150) / 100; }
  pot() { return this.w.reduce((a, w) => a + w.mw, 0); }
  year() { const d = this.rate(); this.w.forEach(w => { w.mw *= 1 - d * (w.new ? 1.3 : 1); if (w.new) w.new--; }); this.y++; this.h.push([this.y, this.pot(), 32]); }
  drill(p) { this.k++; const ok = this.r() < p, mw = ok ? this.size() : 0; const n = 'New well ' + this.k; if (ok) this.w.push({ n, mw, new: 3 }); this.log.unshift([this.y, n, mw]); this.h.push([this.y + 0.001 * this.k, this.pot(), 32]); return mw; }
  static odds(wells, p, need, runs, r) { r = r || Math.random; const f = new Field(r); let hit = 0, sum = 0; const B = new Array(16).fill(0); for (let i = 0; i < runs; i++) { let t = 0; for (let j = 0; j < wells; j++) if (r() < p) t += f.size(); sum += t; if (t >= need) hit++; B[Math.min(15, Math.floor(t / 5))]++; } return { p: hit / runs, mean: sum / runs, B: B.map(x => x / runs) }; }
}
root.GEOM = { Plant, Unit, Field, IFC, WELLS, PW, RW, UN, FAULTS, PF, START, STOP, PSET, TRES, cl, lag, psat, tsat, hf, hg, sf, sg, quartz, amorph, wetBulb };
if (typeof module !== 'undefined') module.exports = root.GEOM;
})(typeof self !== 'undefined' ? self : globalThis);
