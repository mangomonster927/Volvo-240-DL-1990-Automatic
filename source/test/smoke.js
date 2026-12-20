// Headless smoke test: every circuit loads without errors, key behaviours simulate, screenshots.
const puppeteer = require('puppeteer-core');
const path = require('path');
const shots = process.argv.includes('--shots');
const only = (process.argv.find(a => a.startsWith('--only=')) || '').slice(7);
(async () => {
  const b = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage(); const errs = [];
  p.on('console', m => { if (m.type() === 'error' && !m.text().includes('ERR_UNKNOWN_URL_SCHEME')) errs.push(m.text()) }); p.on('pageerror', e => errs.push(String(e)));
  await p.setViewport({ width: 1400, height: 900 });
  const url = 'file://' + path.resolve(__dirname, '../index_local.html');
  await p.goto(url); await new Promise(r => setTimeout(r, 500));
  const ids = await p.evaluate(() => ALL.circuits.map(c => c.meta.id));
  const checks = require('./checks.js');
  let fail = 0;
  for (const id of ids) {
    if (only && id !== only) continue;
    await p.evaluate(id => openCircuit(id), id); await new Promise(r => setTimeout(r, 150));
    const res = await p.evaluate((id, cks) => {
      const out = []; const A = window.__app;
      const st = s => { A.setState(s) };
      for (const ck of cks) {
        if (ck.c !== id) continue;
        Object.assign(A.ctl, ck.ctl || {}); A.setTick(1); A.faults.clear(); for (const f of ck.faults || []) A.faults.add(f);
        st(ck.state);
        const R = A.R; let got;
        if (ck.run) { const C = A.D.components.find(x => x.id === ck.run); const ks = Array.isArray(C.active) ? C.active : [C.active]; got = false; for (const k of ks) { const e = R.E.find(e => k ? e.id === ck.run + ':' + k : (e.owner === ck.run && e.t === 'load')); if (e && R.closed(e) && Math.abs(R.v(e.a) - R.v(e.b)) >= (e.min_run_v || 3)) got = true; } }
        if (ck.energ) got = !!R.energ[ck.energ];
        if (ck.v) { const [a, b] = ck.v; got = R.v(a) - R.v(b); got = Math.round(got * 100) / 100 }
        const ok = ck.expect === undefined ? true : (typeof ck.expect === 'boolean' ? got === ck.expect : (got >= ck.expect[0] && got <= ck.expect[1]));
        out.push({ ok, msg: `${ck.name}: got ${got}` });
      }
      A.faults.clear();
      return out;
    }, id, checks);
    for (const r of res) { console.log((r.ok ? '  ok  ' : '  FAIL ') + id + ' · ' + r.msg); if (!r.ok) fail++ }
    // symptom scenarios: each fault must produce its observed symptom, and the fault-free car must not
    const sres = await p.evaluate(() => {
      const A = window.__app, D = A.D, out = [];
      if (D.meta.view === 'all') return out;
      const val = (ob) => { const R = A.R;
        if (ob.kind === 'run') { const C = D.components.find(x => x.id === ob.what); const ks = Array.isArray(C.active) ? C.active : [C.active]; for (const k of ks) { const e = R.E.find(e => k ? e.id === ob.what + ':' + k : (e.owner === ob.what && e.t === 'load')); if (e && R.closed(e) && Math.abs(R.v(e.a) - R.v(e.b)) >= (e.min_run_v || 3)) return true } return false }
        if (ob.kind === 'energ') return !!R.energ[ob.what];
        if (ob.kind === 'v') { const [a, b] = ob.what; const ra = R.reach.has(a) ? R.v(a) : 0, rb = R.reach.has(b) ? R.v(b) : 0; return Math.round((ra - rb) * 1000) / 1000 }
        if (ob.kind === 'i') return Math.round((R.I[ob.what] || 0) * 1000) / 1000 };
      const def = {}; for (const k of D.controls || []) def[k.id] = k.default || k.options[0].id;
      for (const sc of D.scenarios || []) for (const ob of sc.observe) {
        const run = (fl) => { Object.assign(A.ctl, def, sc.ctl || {}, ob.ctl || {}); A.setTick(1); A.faults.clear(); for (const f of fl) A.faults.add(f); A.setState(ob.state || sc.state || D.meta.default_state); return val(ob) };
        const b = run([]), f = run(sc.faults); const e = ob.expect; let ok;
        const inR = (x) => x >= e[0] && x <= e[1];
        if (typeof e === 'boolean') ok = f === e && (ob.same ? b === e : b !== e);
        else if (e === 'lower') ok = ob.same ? Math.abs(f - b) < 0.05 : f <= b - Math.max(0.05, 0.08 * Math.abs(b));
        else if (e === 'higher') ok = ob.same ? Math.abs(f - b) < 0.05 : f >= b + Math.max(0.05, 0.08 * Math.abs(b));
        else ok = inR(f) && (ob.same || !inR(b));
        out.push({ ok, msg: `scenario ${sc.id}: ${ob.kind} ${JSON.stringify(ob.what)} expect ${JSON.stringify(e)}${ob.same ? ' (same)' : ''}: no fault ${b}, fault ${f}` });
      }
      A.faults.clear(); return out;
    });
    for (const r of sres) { if (!r.ok || process.argv.includes('--verbose')) console.log((r.ok ? '  ok  ' : '  FAIL ') + id + ' · ' + r.msg); if (!r.ok) fail++ }
    if (sres.length) console.log(`  ${id}: ${sres.filter(r => r.ok).length}/${sres.length} scenario checks ok`);
    if (shots) {
      await p.evaluate(() => { window.__app.setState(window.__app.D.meta.default_state || window.__app.D.states[0].id) });
      await p.screenshot({ path: `test/shot_${id}_2d.png` });
    }
  }
  if (shots) {
    // 3D and phone views of the first circuit
    await p.evaluate(() => openCircuit('power_start')); await p.click('#tab3'); await new Promise(r => setTimeout(r, 2500));
    await p.screenshot({ path: 'test/shot_3d.png' });
    await p.setViewport({ width: 390, height: 844, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
    await p.evaluate(() => openCircuit('injection')); await new Promise(r => setTimeout(r, 400)); await p.click('#tab2'); await new Promise(r => setTimeout(r, 600));
    await p.screenshot({ path: 'test/shot_phone.png' });
    await p.screenshot({ path: 'test/shot_phone_full.png', fullPage: true });
    await p.evaluate(() => openCircuit('windows')); await new Promise(r => setTimeout(r, 600));
    await p.screenshot({ path: 'test/shot_phone_windows.png' });
    await p.evaluate(() => openCircuit('srs')); await new Promise(r => setTimeout(r, 400)); await p.click('#tab3'); await new Promise(r => setTimeout(r, 2500));
    await p.screenshot({ path: 'test/shot_phone_srs3d.png' });
  }
  console.log(errs.length ? 'ERRORS:\n' + [...new Set(errs)].join('\n') : 'no console errors');
  await b.close(); process.exit(fail || errs.length ? 1 : 0);
})();
