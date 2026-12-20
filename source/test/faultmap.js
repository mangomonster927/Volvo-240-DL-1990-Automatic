// node test/faultmap.js — for every system, works out what every fault does to that system's watched outputs
// in every key position and with each control moved on its own. Writes src/circuits/faultmap.json, which build.py
// bundles for "Find the cause" (triangulating a fault from several symptoms). Run after build.py --local.
const puppeteer = require('puppeteer-core'); const path = require('path'); const fs = require('fs');
(async () => {
  const b = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await b.newPage(); await p.setViewport({ width: 1200, height: 800 });
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto('file://' + path.resolve(__dirname, '../index_local.html')); await new Promise(r => setTimeout(r, 400));
  const ids = await p.evaluate(() => ALL.circuits.filter(c => c.meta.view !== 'all').map(c => c.meta.id));
  // a wire id only means the same wire in two systems if it joins the same two points
  const sig0 = await p.evaluate(() => { const s = {}; for (const c of ALL.circuits) { if (c.meta.view === 'all') continue; for (const w of c.wires) if (!s[w.id]) s[w.id] = w.from + '>' + w.to } return s });
  const out = { circuits: {}, labels: {} }; const t0 = Date.now(); let nf = 0;
  for (const cid of ids) {
    await p.evaluate(id => openCircuit(id), cid); await new Promise(r => setTimeout(r, 150));
    const res = await p.evaluate((sig0) => {
      const A = window.__app, D = A.D, F = A.FAULTS;
      const def = {}; for (const k of D.controls || []) def[k.id] = k.default || k.options[0].id;
      const onOf = (r, id) => { const C = D.components.find(x => x.id === id); if (!C) return null;
        if (C.kind === 'fuse') return !r.blown[id + ':elem'];
        if (C.kind === 'relay') return r.E.filter(e => e.owner === id && e.t === 'coil').some(e => r.energ[e.id]);
        if (C.kind === 'alternator') return Math.abs(r.I[id + ':gen'] || 0) > 0.5;
        const ks = Array.isArray(C.active) ? C.active : [C.active];
        for (const k of ks) { const e = r.E.find(e => k ? e.id === id + ':' + k : (e.owner === id && e.t === 'load')); if (e && r.closed(e) && Math.abs(r.v(e.a) - r.v(e.b)) >= (e.min_run_v || 3)) return true } return false };
      const watch = (D.watch || []).filter(id => D.components.some(c => c.id === id));
      // every combination of the controls when there are few, otherwise each control moved on its own
      let combos = [{}]; for (const k of D.controls || []) combos = combos.flatMap(c => k.options.map(o => ({ ...c, [k.id]: o.id })));
      if (combos.length > 24) { combos = [{}]; for (const k of D.controls || []) for (const o of k.options) if (o.id !== def[k.id]) combos.push({ [k.id]: o.id }) }
      const conds = []; for (const s of D.states) for (const c of combos) conds.push([s.id, c]);
      const run = (fl, c) => { Object.assign(A.ctl, def, c[1]); A.setTick(1); A.faults.clear(); for (const f of fl) A.faults.add(f); const r = A.solve(c[0]); return watch.map(id => onOf(r, id)) };
      const base = conds.map(c => run([], c));
      const f = {}, key = {}, labels = {};
      for (const ent in F) for (const x of F[ent]) {
        const flips = []; conds.forEach((c, ci) => { const v = run([x.id], c); v.forEach((y, wi) => { if (y !== base[ci][wi]) flips.push([ci, wi]) }) });
        if (!flips.length) continue;
        const w = D.wires.find(w => w.id === ent); const k = w && sig0[ent] !== w.from + '>' + w.to ? x.id + '@' + D.meta.id : x.id;
        f[x.id] = flips; if (k !== x.id) key[x.id] = k; labels[k] = x.label }
      A.faults.clear(); Object.assign(A.ctl, def);
      return { watch, conds, base: base.map(r => r.map(Number)), f, key, labels };
    }, sig0);
    nf += Object.keys(res.f).length; Object.assign(out.labels, res.labels); delete res.labels;
    out.circuits[cid] = res; process.stdout.write(cid + ' ');
  }
  fs.writeFileSync(path.resolve(__dirname, '../src/circuits/faultmap.json'), JSON.stringify(out));
  console.log('\n', nf, 'faults with an effect,', ((Date.now() - t0) / 1000).toFixed(0) + ' s', errs.length ? errs : 'no errors');
  await b.close();
})();
