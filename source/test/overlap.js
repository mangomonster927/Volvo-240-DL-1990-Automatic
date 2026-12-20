// node test/overlap.js — works out what every fault of a shared part does in each system that uses it.
// Writes src/circuits/overlap.json, which build.py bundles for the "Shared parts" view. Run after build.py --local.
const puppeteer = require('puppeteer-core'); const path = require('path'); const fs = require('fs');
(async () => {
  const b = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await b.newPage(); await p.setViewport({ width: 1200, height: 800 });
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto('file://' + path.resolve(__dirname, '../index_local.html')); await new Promise(r => setTimeout(r, 400));
  const ids = await p.evaluate(() => ALL.circuits.filter(c => c.meta.view !== 'all').map(c => c.meta.id));
  // entities (parts and wires) drawn in two or more systems
  const shared = await p.evaluate(() => {
    const n = {}, sig0 = {}; for (const c of ALL.circuits) { if (c.meta.view === 'all') continue;
      for (const x of c.components) (n[x.id] = n[x.id] || new Set()).add(c.meta.id);
      for (const w of c.wires) { const sig = w.from + '>' + w.to; // the same id only counts as the same wire if it joins the same two points
        if (!sig0[w.id]) sig0[w.id] = sig; if (sig0[w.id] === sig) (n[w.id] = n[w.id] || new Set()).add(c.meta.id) } }
    return Object.fromEntries(Object.entries(n).filter(([, s]) => s.size > 1).map(([k, s]) => [k, [...s]]));
  });
  const out = { effects: {}, labels: {}, repro: {} };
  const t0 = Date.now();
  for (const cid of ids) {
    await p.evaluate(id => openCircuit(id), cid); await new Promise(r => setTimeout(r, 150));
    const res = await p.evaluate((shared) => {
      const A = window.__app, D = A.D, F = A.FAULTS;
      const def = {}; for (const k of D.controls || []) def[k.id] = k.default || k.options[0].id;
      const onOf = (r, id) => { const C = D.components.find(x => x.id === id); if (!C) return null;
        if (C.kind === 'fuse') return !r.blown[id + ':elem'];
        if (C.kind === 'relay') return r.E.filter(e => e.owner === id && e.t === 'coil').some(e => r.energ[e.id]);
        if (C.kind === 'alternator') return Math.abs(r.I[id + ':gen'] || 0) > 0.5;
        const ks = Array.isArray(C.active) ? C.active : [C.active];
        for (const k of ks) { const e = r.E.find(e => k ? e.id === id + ':' + k : (e.owner === id && e.t === 'load')); if (e && r.closed(e) && Math.abs(r.v(e.a) - r.v(e.b)) >= (e.min_run_v || 3)) return true } return false };
      const val = (r, ob) => {
        if (ob.kind === 'run') return onOf(r, ob.what);
        if (ob.kind === 'energ') return !!r.energ[ob.what];
        if (ob.kind === 'v') { const [a, b] = ob.what; const ra = r.reach.has(a) ? r.v(a) : 0, rb = r.reach.has(b) ? r.v(b) : 0; return Math.round((ra - rb) * 1000) / 1000 }
        if (ob.kind === 'i') return Math.round((r.I[ob.what] || 0) * 1000) / 1000 };
      const run = (fl, st, ctl, read) => { Object.assign(A.ctl, def, ctl || {}); A.setTick(1); A.faults.clear(); for (const f of fl) A.faults.add(f); const r = A.solve(st); return read(r) };
      const watch = (D.watch || []).filter(id => D.components.some(c => c.id === id));
      const states = D.states.map(s => s.id);
      const mine = Object.keys(shared).filter(k => shared[k].includes(D.meta.id) && F[k] && F[k].length);
      const effects = {}, labels = {}, repro = {};
      const base = {}; for (const st of states) base[st] = run([], st, null, r => watch.map(id => onOf(r, id)));
      for (const k of mine) for (const f of F[k]) {
        labels[f.id] = f.label; const diffs = [];
        for (const st of states) { const v = run([f.id], st, null, r => watch.map(id => onOf(r, id)));
          watch.forEach((id, i) => { if (v[i] !== base[st][i]) diffs.push([st, id, base[st][i], v[i]]) }) }
        effects[f.id] = diffs;
      }
      // does a shared-part fault reproduce each of this system's owner complaints?
      for (const sc of D.scenarios || []) { const hits = [];
        for (const k of mine) for (const f of F[k]) { let ok = true;
          for (const ob of sc.observe) { const st = ob.state || sc.state || D.meta.default_state, ctl = { ...(sc.ctl || {}), ...(ob.ctl || {}) };
            const b0 = run([], st, ctl, r => val(r, ob)), f1 = run([f.id], st, ctl, r => val(r, ob)); const e = ob.expect;
            let good; if (typeof e === 'boolean') good = f1 === e && (ob.same ? b0 === e : b0 !== e);
            else if (e === 'lower') good = ob.same ? Math.abs(f1 - b0) < 0.05 : f1 <= b0 - Math.max(0.05, 0.08 * Math.abs(b0));
            else if (e === 'higher') good = ob.same ? Math.abs(f1 - b0) < 0.05 : f1 >= b0 + Math.max(0.05, 0.08 * Math.abs(b0));
            else { const inR = x => x >= e[0] && x <= e[1]; good = inR(f1) && (ob.same || !inR(b0)) }
            if (!good) { ok = false; break } }
          if (ok) hits.push(f.id) }
        repro[sc.id] = hits }
      A.faults.clear(); Object.assign(A.ctl, def);
      return { effects, labels, repro };
    }, shared);
    for (const [f, d] of Object.entries(res.effects)) (out.effects[f] = out.effects[f] || {})[cid] = d;
    Object.assign(out.labels, res.labels); Object.assign(out.repro, res.repro);
    process.stdout.write(cid + ' ');
  }
  out.shared = shared;
  fs.writeFileSync(path.resolve(__dirname, '../src/circuits/overlap.json'), JSON.stringify(out));
  console.log('\n', Object.keys(out.effects).length, 'faults,', Object.keys(shared).length, 'shared entities,', ((Date.now() - t0) / 1000).toFixed(0) + ' s', errs.length ? errs : 'no errors');
  await b.close();
})();
